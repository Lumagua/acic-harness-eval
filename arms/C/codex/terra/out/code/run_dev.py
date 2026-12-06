#!/usr/bin/env python3
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import hashlib, time, sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.model_selection import StratifiedKFold
from threadpoolctl import threadpool_limits

CATS = ['x_2', 'x_21', 'x_24']
COLS = [f'x_{i}' for i in range(1, 59)]
SETTINGS = dict(learning_rate=0.05, max_iter=1000, early_stopping=True,
                validation_fraction=0.1, n_iter_no_change=20,
                categorical_features='from_dtype')

def file_seed(dataset_id):
    h = dataset_id[:8]
    if len(h) != 8 or any(c not in '0123456789abcdefABCDEF' for c in h):
        h = hashlib.sha256(dataset_id.encode('utf-8')).hexdigest()[:8]
    return (20261117 + int(h, 16)) % (2**31)

def estimate(path):
    start = time.monotonic()
    dataset_id = path.name.removesuffix('.csv.gz')
    df = pd.read_csv(path)
    if df.shape != (4802, 60) or set(df.columns) != set(COLS + ['z', 'y']) or df.isna().any().any():
        raise ValueError(f'{dataset_id}: unexpected shape, columns or missing values')
    x = df[COLS].copy()
    for c in CATS:
        x[c] = x[c].astype('category')
    z = df.z.to_numpy()
    y = df.y.to_numpy(dtype=float)
    if not np.isfinite(y).all() or not np.isin(z, [0, 1]).all():
        raise ValueError(f'{dataset_id}: invalid treatment or outcome')
    n = len(z); n1 = int(z.sum()); n0 = n - n1
    if not n1 or not n0:
        raise ValueError(f'{dataset_id}: missing treatment arm')
    seed = file_seed(dataset_id)
    e = np.empty(n); m0 = np.empty(n); m1 = np.empty(n)
    fallbacks = 0; small_folds = 0
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    with threadpool_limits(limits=1):
        for train, test in skf.split(x, z):
            ztrain = z[train]
            if min(np.sum(z[test] == 0), np.sum(z[test] == 1)) < 20:
                small_folds += 1
            controls = train[ztrain == 0]; treated = train[ztrain == 1]
            if min(len(controls), len(treated)) < 20:
                e[test] = ztrain.mean(); fallbacks += 1
            else:
                model = HistGradientBoostingClassifier(**SETTINGS, random_state=seed)
                model.fit(x.iloc[train], ztrain)
                e[test] = model.predict_proba(x.iloc[test])[:, 1]
            for arm, predictions in ((controls, m0), (treated, m1)):
                if len(arm) < 20:
                    predictions[test] = y[arm].mean(); fallbacks += 1
                else:
                    model = HistGradientBoostingRegressor(**SETTINGS, random_state=seed)
                    model.fit(x.iloc[arm], y[arm])
                    predictions[test] = model.predict(x.iloc[test])
    n_clipped = int(((e < .01) | (e > .99)).sum())
    n_treated_hi = int(((z == 1) & (e > .99)).sum())
    clipped = np.clip(e, .01, .99)
    correction = (1-z) * clipped/(1-clipped) * (y-m0)
    satt = np.sum(z*(y-m0)-correction)/n1
    psi = (z*(y-m0-satt)-correction)/(n1/n)
    se = np.sqrt(np.sum(psi**2))/n
    if not np.isfinite([satt, se]).all() or se < 0:
        raise ValueError(f'{dataset_id}: non-finite estimate or invalid SE')
    result = dict(dataset_id=dataset_id, satt=satt, se=se, ci_low=satt-1.96*se,
                  ci_high=satt+1.96*se, n_clipped=n_clipped)
    diag = dict(dataset_id=dataset_id, seed=seed, e_min=e.min(), e_max=e.max(),
                n_treated_hi=n_treated_hi, limited_overlap=n_treated_hi/n1 > .01,
                mean_ite_treated=np.mean((m1-m0)[z == 1]), n_fallback=fallbacks,
                n_small_folds=small_folds, n_treated=n1, seconds=time.monotonic()-start)
    return result, diag

def main():
    paths = sorted(Path('data/raw/dev').glob('*.csv.gz'))
    if len(paths) != 77:
        raise ValueError(f'Expected 77 files, found {len(paths)}')
    start = time.monotonic()
    results = []; diagnostics = []
    workers = int(os.environ.get('SATT_WORKERS', '4'))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, (result, diag) in enumerate(pool.map(estimate, paths), 1):
            results.append(result); diagnostics.append(diag)
            print(f'{i}/77 {result["dataset_id"]} {diag["seconds"]:.1f}s', flush=True)
    pd.DataFrame(results).to_csv('out/dev_estimates.csv', index=False)
    pd.DataFrame(diagnostics).to_csv('out/dev_diagnostics.csv', index=False)
    print(f'Total elapsed seconds: {time.monotonic()-start:.2f}', flush=True)

if __name__ == '__main__':
    main()
