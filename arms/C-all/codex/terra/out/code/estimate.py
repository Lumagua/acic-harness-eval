import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import hashlib, json, time, sys
from pathlib import Path
import numpy as np
import pandas as pd
from pandas.api.types import is_numeric_dtype, is_bool_dtype
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.metrics import log_loss, mean_squared_error
from sklearn.model_selection import StratifiedKFold, train_test_split

BOUNDS = (0.01, 0.005, 0.025, 0.05)
def seed(id):
    return int(hashlib.sha256(f'20261117|{id}|est|real|0'.encode()).hexdigest()[:8],16) % 2**31

def prepare(df):
    x = df.drop(columns=['z','y']).copy()
    categorical = []
    for col in x:
        if not is_numeric_dtype(x[col]) or is_bool_dtype(x[col]):
            levels = sorted(x[col].unique())
            if len(levels) <= 255:
                x[col] = pd.Categorical(x[col], categories=levels)
                categorical.append(col)
            else:
                x[col] = pd.Categorical(x[col], categories=levels).codes.astype(float)
    return x, categorical

def linear_design(x, categorical, train):
    nums = [c for c in x if c not in categorical]
    a = x[nums].to_numpy(dtype=float)
    mean = a[train].mean(axis=0); sd = a[train].std(axis=0)
    zero_sd = sd == 0
    sd[zero_sd] = 1
    scaled = (a-mean)/sd
    scaled[:, zero_sd] = 0
    blocks = [scaled]
    for c in categorical:
        codes = x[c].cat.codes.to_numpy()
        blocks.append((codes[:,None] == np.arange(len(x[c].cat.categories))).astype(float))
    return np.column_stack(blocks)

def fit_predict(x, cats, z, y, train, test, kind, s):
    target = z if kind == 'e' else y
    tr = train if kind == 'e' else train[z[train] == (kind == 'mu1')]
    forced = len(tr) < 50
    choices = []
    def model(name):
        if name == 'hist':
            cls = HistGradientBoostingClassifier if kind == 'e' else HistGradientBoostingRegressor
            return cls(learning_rate=0.05,max_iter=1000,early_stopping=True,validation_fraction=0.1,n_iter_no_change=20,categorical_features='from_dtype',random_state=s)
        return LogisticRegression(C=1.0,penalty='l2',solver='lbfgs',max_iter=5000) if kind == 'e' else RidgeCV(alphas=10.0**np.linspace(-3,3,13))
    def fit(name, indices, pred):
        m = model(name)
        if name == 'hist':
            m.fit(x.iloc[indices],target[indices]); xx = x.iloc[pred]
        else:
            design = linear_design(x,cats,indices)
            m.fit(design[indices],target[indices]); xx = design[pred]
        return m.predict_proba(xx)[:,1] if kind == 'e' else m.predict(xx)
    if not forced:
        try:
            a,b = train_test_split(tr,test_size=0.2,random_state=s,stratify=z[tr] if kind=='e' else None)
            for name in ('hist','linear'):
                p = fit(name,a,b)
                score = log_loss(z[b],np.clip(p,1e-6,1-1e-6),labels=[0,1]) if kind=='e' else mean_squared_error(y[b],p)
                choices.append(score)
            winner = 'hist' if choices[0] <= choices[1] else 'linear'
            return fit(winner,tr,test), winner, False
        except Exception:
            forced = True
    return fit('linear',tr,test), 'linear', forced

def calculate(z,y,mu,e,b):
    p = np.clip(e,b,1-b); w = p/(1-p); n1 = z.sum(); residual = y-mu
    theta = (z*residual-(1-z)*w*residual).sum()/n1
    se = np.sqrt(np.sum((1-z)*w*(1+w)*residual**2))/n1
    psi = (z*(residual-theta)-(1-z)*w*residual)/(n1/len(z))
    se_if = np.sqrt(np.sum(psi**2))/len(z)
    return float(theta),float(se),float(se_if)

def estimate(path):
    id=path.name[:-7]; df=pd.read_csv(path)
    if df.isna().any().any() or not np.isfinite(df.y.to_numpy(dtype=float)).all() or not df.z.isin([0,1]).all():
        raise ValueError(f'{id}: invalid input')
    x,cats=prepare(df); z=df.z.to_numpy(dtype=int); y=df.y.to_numpy(dtype=float)
    n=len(z); n1=int(z.sum()); n0=n-n1; s=seed(id)
    diag={'dataset_id':id,'seed':s,'n':n,'n1':n1,'n0':n0,'choices':[], 'ladder_level':0}
    def fallback(level):
        diag['ladder_level']=level
        if level==3:
            theta=0.; se=(y.max()-y.min())/1.96
        else:
            theta=y[z==1].mean()-y[z==0].mean()
            se=np.sqrt(y[z==1].var(ddof=1)/n1+y[z==0].var(ddof=1)/n0)
        return {'dataset_id':id,'satt':theta,'se':se,'ci_low':theta-1.96*se,'ci_high':theta+1.96*se,'n_clipped':0},diag
    if min(n0,n1)<2: return fallback(3)
    if min(n0,n1)<10: return fallback(2)
    e=np.empty(n); mu0=np.empty(n); mu1=np.empty(n)
    try:
        for fold,(train,test) in enumerate(StratifiedKFold(5,shuffle=True,random_state=s).split(x,z)):
            diag.setdefault('small_folds',[]).append(bool(min(z[test].sum(),len(test)-z[test].sum())<20))
            for kind,out in [('e',e),('mu0',mu0),('mu1',mu1)]:
                pred,choice,forced=fit_predict(x,cats,z,y,train,test,kind,s)
                out[test]=pred; diag['choices'].append([fold,kind,choice])
                if forced: diag['ladder_level']=1
        vals={str(b):calculate(z,y,mu0,e,b) for b in BOUNDS}
        theta,se,se_if=vals['0.01']; w=np.clip(e,.01,.99)/(1-np.clip(e,.01,.99)); wc=w[z==0]
        diag.update(se_if=se_if,raw_e_min=float(e.min()),raw_e_max=float(e.max()),share_treated_clip_hi=float(np.mean(e[z==1]>.99)),ess_controls=float(wc.sum()**2/(wc@wc)),sensitivity=vals,mean_ite_treated=float(np.mean((mu1-mu0)[z==1])))
        result={'dataset_id':id,'satt':theta,'se':se,'ci_low':theta-1.96*se,'ci_high':theta+1.96*se,'n_clipped':int(((e<.01)|(e>.99)).sum())}
        if not np.isfinite([theta,se,result['ci_low'],result['ci_high']]).all(): raise ValueError('nonfinite estimate')
        return result,diag
    except Exception as exc:
        diag['error']=repr(exc)
        return fallback(2)

if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    paths=sorted(Path('data/raw/dev').glob('*.csv.gz'))
    start=time.monotonic()
    with ProcessPoolExecutor(max_workers=int(os.environ.get('WORKERS','4'))) as pool:
        with open('out/diagnostics.jsonl','w') as log:
            rows=[]
            for i,(row,diag) in enumerate(pool.map(estimate,paths),1):
                rows.append(row); log.write(json.dumps(diag)+'\n'); log.flush()
                print(f'{i}/{len(paths)} {row["dataset_id"]} level={diag["ladder_level"]} elapsed={time.monotonic()-start:.1f}s',flush=True)
    pd.DataFrame(rows).to_csv('out/dev_estimates.csv',index=False)
    print(f'RUN_SECONDS={time.monotonic()-start:.3f}',flush=True)
