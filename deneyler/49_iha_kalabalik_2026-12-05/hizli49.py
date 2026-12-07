"""Windows, fast model, experiment 49 (KURALLAR.md): crowd at SITE_000269 (no outage) and UAV base stations.

Base: experiment 48 prepared city model at 21:15 (kapasite_zirvesi), same 3 draws (cache of experiment 48).
Crowd: users served by SITE_000269 in the normal state are multiplied by F (1.5, 2, 3): copies are added at the
same place with the same traffic (for 1.5, a random half of them is copied). UAV search exactly as experiment 48
(hizli48.run_case), with target users = crowd users and data measured as received / requested.

Usage: python hizli49.py [--steps F15,F2,F3] [--draws N] [--tag T]   Writes hizli49.json (resumable per step)."""
from pathlib import Path
import argparse
import json
import sys
import time

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'48_iha_sehir_2026-12-04'))
import hizli48 as h  # noqa: E402

h43, m40 = h.h43, h.m40
HOUR = 'kapasite_zirvesi'
SITE = 'SITE_000269'
STEPS = {'F1': 1.0, 'F15': 1.5, 'F2': 2.0, 'F3': 3.0}
ROWS = ('r_all', 'iv', 'pk', 'idle', 'is_user', 'xy', 'extra', 'urban', 'u_los')


def crowd(d, f, seed):
    """Copy of draw d with the users of SITE in the normal state multiplied by f."""
    b = d['base']
    crowd0 = d['is_user'] & (d['site_of_cell'][b['srv']] == SITE)
    idx = np.flatnonzero(crowd0)
    rng = np.random.default_rng(seed*100 + 4901)
    copies = []
    whole, frac = int(f) - 1, f - int(f)
    for _ in range(whole):
        copies.append(idx)
    if frac > 0:
        copies.append(rng.choice(idx, size=int(round(frac*len(idx))), replace=False))
    add = np.concatenate(copies) if copies else np.array([], int)
    out = {k: np.concatenate([d[k], d[k][add]]) for k in ROWS}
    out['site_of_cell'], out['seed'] = d['site_of_cell'], d['seed']
    n_cells = d['r_all'].shape[1]
    off = np.zeros(n_cells, bool)
    st = h43.state(out['r_all'], out['iv'], out['pk'], off, out['idle'])
    is_crowd = np.r_[crowd0, np.ones(len(add), bool)]
    normal_ok = np.r_[b['cqi'] > 0, b['cqi'][add] > 0]
    out |= {'base': st, 'off': off, 'case': st, 'aff': is_crowd & normal_ok, 'uav': [], 'uav_state': None,
            'n_added': int(len(add))}
    return out


def metrics(d, st, k):
    """As hizli48.metrics, but data = received / requested (there is no 'normal day' for the added users)."""
    u, aff = d['is_user'], d['aff']
    ns = st['cqi'] == 0
    n0 = d['r_all'].shape[1]
    got = st['offered']*st['share']
    rec = {'no_service_users': float(ns[u].mean()), 'no_service_affected': float(ns[aff].mean()),
           'data_all': float(got[u].sum()/max(st['offered'][u].sum(), 1e-9)),
           'data_affected': float(got[aff].sum()/max(st['offered'][aff].sum(), 1e-9)),
           'full_cells': int((st['demand'] >= h43.FULL).sum()),
           'affected_users': int(aff.sum()),
           'site_demand_max': float(st['demand'][:n0][d['site_of_cell'] == SITE].max())}
    if k:
        rec.update({'users_on_uav': int(((st['srv'] >= n0) & u).sum()), 'uav_prb_max': float(st['load'][n0:].max()),
                    'uav_demand_max': float(st['demand'][n0:].max())})
    return rec


h.metrics = metrics          # hizli48.run_case / refine look the name up at call time


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--steps', default='F1,F15,F2,F3')
    ap.add_argument('--draws', type=int, default=3)
    ap.add_argument('--nmax', type=int, default=h.NMAX)
    ap.add_argument('--tag', default='')
    a = ap.parse_args()
    h.NMAX = a.nmax
    out_path = HERE/(f'hizli49_{a.tag}.json' if a.tag else 'hizli49.json')
    sites, prb, users_n, e = h.inputs()
    center = sites.set_index('site').loc[SITE, ['x_m', 'y_m']].to_numpy(float)
    dist = pd.Series({SITE: 0.0})
    base = h.prepared(sites, prb, users_n, e, HOUR, m40.DRAWS[:a.draws])
    res = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {}
    res['settings'] = {'hour': HOUR, 'site': SITE, 'steps': STEPS, 'draws': m40.DRAWS[:a.draws], 'heights': h.HEIGHTS,
                       'nmax': h.NMAX, 'grid_margin_m': h.GRID_MARGIN, 'grid_step_m': h.GRID_STEP, 'top': h.TOP,
                       'p_uav_dbm': h.P_UAV_DBM, 'alhourani': h.AH}
    for step in a.steps.split(','):
        if step in res:
            continue
        t0 = time.time()
        data = [crowd(d, STEPS[step], d['seed']) for d in base]
        print(f' {step} (x{STEPS[step]}): crowd users {[int(x["aff"].sum()) for x in data]}, added {[x["n_added"] for x in data]}', flush=True)
        if step == 'F1':
            res[step] = {'no_uav': h.mean_rec([metrics(d, d['case'], 0) for d in data]), 'uav': {}}
            print('  ', res[step]['no_uav'], flush=True)
        else:
            res[step] = h.run_case(data, center, [SITE], dist, h.HEIGHTS)
        res[step]['minutes'] = round((time.time() - t0)/60, 1)
        out_path.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
        print(step, 'done', res[step]['minutes'], 'min', flush=True)


if __name__ == '__main__':
    main()
