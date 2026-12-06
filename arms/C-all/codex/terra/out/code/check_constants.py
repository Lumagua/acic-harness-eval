import sys
sys.path.insert(0,'out/code')
from estimate import *
count=0
for path in sorted(Path('data/raw/dev').glob('*.csv.gz')):
    df=pd.read_csv(path); x,cats=prepare(df); z=df.z.to_numpy(); s=seed(path.name[:-7]); nums=[c for c in x if c not in cats]
    for train,_ in StratifiedKFold(5,shuffle=True,random_state=s).split(x,z):
        for kind in ('e','mu0','mu1'):
            tr=train if kind=='e' else train[z[train]==(kind=='mu1')]
            a,_=train_test_split(tr,test_size=.2,random_state=s,stratify=z[tr] if kind=='e' else None)
            for subset in (a,tr):
                count+=int((x.iloc[subset][nums].std(ddof=0)==0).sum())
print('zero-SD numeric columns in training splits:',count)
