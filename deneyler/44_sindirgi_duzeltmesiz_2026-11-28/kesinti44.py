"""Windows, fast model, step 2 of KURALLAR.md: earthquake-time outages in Sındırgı without distance correction.
Load: 27 Oct 2025 quake window (22:48-01:15). Users per site = KPI connected users per cell (window mean) x 3, at
Experia TA distances (buffer sites: the 8 core sites' records pooled), best-server directions (experiment 40 rule).
Per-cell common packet rate tuned so that each cell's PRB = its site's KPI PRB in the window (experiment 42/43 method).
Cases K0-K3; two variants: main model and 'kayip_yok' (no indoor/car loss). 10 antenna draws. Writes kesinti44.json.
Usage: python kesinti44.py"""
from pathlib import Path
import json
import sys
import time

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
DEN = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(DEN/'43_sehir_kesinti_2026-11-25'))
sys.path.insert(0, str(DEN/'32_kesinti_hazirligi_2026-11-20'))
import hizli44 as h44  # noqa: E402
import hizli43 as h43  # noqa: E402
import senaryo as sc  # noqa: E402
m40, h42, hm, sinr_f = h43.m40, h43.h42, h43.hm, h43.sinr_f

CASES = {'K0': [], 'K1': ['SITE_000482'], 'K2': ['SITE_000130'], 'K3': ['SITE_000482', 'SITE_000130']}
VARIANTS = {'ana_model': 1.0, 'kayip_yok': 0.0}
OUT = HERE/'kesinti44.json'


def quake_load(sites):
    k = sc.kpi()
    a, b, _ = sc.QUAKES['2025-10-27']
    w = k[(k.DATETIME >= pd.Timestamp(a).floor('15min')) & (k.DATETIME < pd.Timestamp(b))]
    users = w.groupby(['site', 'DATETIME'])[sc.U].mean().groupby('site').mean().reindex(sites.site)
    prb = w.groupby('site')[sc.P].mean().reindex(sites.site)
    return users, prb.fillna(prb.mean())


def place(sites, users, ta, rng):
    rows = []
    for _, s in sites.iterrows():
        u = users.get(s.site)
        if pd.isna(u):
            continue
        n = int(round(3*u))
        own = ta[ta.site == s.site]
        pool = (own if len(own) else ta).d.to_numpy()
        d = pool[rng.integers(len(pool), size=n)]
        a = rng.uniform(0, 2*np.pi, n)
        rows.append(pd.DataFrame({'x_m': s.x_m + d*np.cos(a), 'y_m': s.y_m + d*np.sin(a), 'z_m': m40.H_UT,
                                  'placement_site': s.site, 'placement_distance_m': d}))
    return pd.concat(rows, ignore_index=True)


def one(sites, users, prb, ta, seed, loss_scale, keep=None):
    cfg = dict(m40.MAIN, loss_scale=loss_scale)
    rng = np.random.default_rng(seed*100 + 4402)
    ues = place(sites, users, ta, rng)
    ue_env = ues.placement_site.map(sites.set_index('site').env).to_numpy()
    loss, is_in = m40.user_loss(ue_env, cfg, np.random.default_rng(seed*100 + 4403))
    m40.H_BS = h44.H_BS
    hm.TILT, hm.H_BS, hm.H_UT = cfg['tilt'], h44.H_BS, m40.H_UT
    sec = m40.sectors(sites, seed)
    usig = m40.SIGMA['UMa_36873']
    ues, matched = m40.best_server_dirs(ues, sites, sec, seed, ue_env, rng, usig)
    ues['extra_loss_db'], ues['env'], ues['kind'] = loss, ue_env, 'user'
    r = m40.Model40(sec, ues, seed, ue_env, usig).rsrp_all()
    srv0 = r.argmax(1)
    target = sec.site.map(prb).to_numpy(float)
    _, s0 = sinr_f(r, srv0, target, h42.F_ON)
    ok0 = hm.mcs_from_sinr_db(s0)[1] > 0
    served = np.bincount(srv0, weights=ok0.astype(float), minlength=len(sec)) > 0
    h42.SEED = seed
    lp = h42.load_points(sites, sec, served, usig) if (~served).any() else pd.DataFrame()
    allu = pd.concat([ues, lp], ignore_index=True)
    r_all = m40.Model40(sec, allu, seed, allu.env.to_numpy(), usig).rsrp_all()
    srv = r_all.argmax(1)
    n_cells = len(sec)
    _, sched = sinr_f(r_all, srv, target, h42.F_ON)
    idle = hm.mcs_from_sinr_db(sched)[1] == 0
    rate = np.full(n_cells, 0.01)

    def traffic(rate):
        u = rate[srv]
        iv = np.where(idle, h42.IDLE_IV, np.clip(1.0/u, h42.IV_MIN, h42.IV_MAX))
        return iv, np.round(np.where(idle, h42.PK, h42.PK*np.maximum(u*h42.IV_MIN, 1.0)))
    for _ in range(120):
        iv, pk = traffic(rate)
        load = h42.cell_load(r_all, srv, iv, pk, n_cells)
        err = float(np.max(np.abs(load - target)))
        if err < 0.002:
            break
        rate = np.clip(rate*np.where(load > 0, target/np.maximum(load, 1e-6), 2.0)**0.5, 1.0/h42.IV_MAX, 50.0)
    is_user = (allu.kind == 'user').to_numpy()
    base = h43.state(r_all, iv, pk, np.zeros(n_cells, bool), idle)
    out = {'seed': seed, 'users': int(is_user.sum()), 'load_users': int((~is_user).sum()), 'idle_users': int((idle & is_user).sum()),
           'unmatched_share': float(1 - matched.mean()), 'tuning_max_prb_error': err, 'cases': {}}
    for case, closed in CASES.items():
        off = sec.site.isin(closed).to_numpy()
        st = base if not off.any() else h43.state(r_all, iv, pk, off, idle)
        aff = is_user & off[base['srv']]
        ns = st['cqi'] == 0
        rec = {'no_service_all': float(ns[is_user].mean()), 'weak_all': float((st['rsrp'] < h43.WEAK_DBM)[is_user].mean()),
               'full_cells': int(((st['demand'] >= h43.FULL) & ~off).sum()), 'max_prb_open': float(st['load'][~off].max())}
        if aff.any():
            took = np.unique(st['srv'][aff])
            rec.update({'affected_users': int(aff.sum()),
                        'no_service_affected_before': float((base['cqi'] == 0)[aff].mean()),
                        'no_service_affected': float(ns[aff].mean()),
                        'weak_affected': float((st['rsrp'] < h43.WEAK_DBM)[aff].mean()),
                        'taking_cells': int(len(took)), 'taking_prb_before': float(base['load'][took].mean()),
                        'taking_prb_after': float(st['load'][took].mean())})
        out['cases'][case] = rec
        if keep is not None:
            keep[case] = st
    if keep is not None:
        keep.update({'allu': allu, 'sec': sec, 'iv': iv, 'pk': pk, 'idle': idle, 'target': target, 'base': base})
    return out


def main():
    sites, _, _, _, _ = h44.inputs()
    users, prb = quake_load(sites)
    ta = sc.ta_records()
    print('users per site x3:', int((3*users.fillna(0)).round().sum()), '| no KPI:', list(users.index[users.isna()]),
          '| mean PRB', round(float(prb.mean()), 3), flush=True)
    res = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    for var, ls in VARIANTS.items():
        for seed in m40.DRAWS:
            key = f'{var}_{seed}'
            if key in res:
                continue
            t0 = time.time()
            res[key] = one(sites, users, prb, ta, seed, ls)
            OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
            c = res[key]['cases']
            print(key, f'{time.time() - t0:.0f} s', {k: round(v.get('no_service_affected', v['no_service_all']), 3) for k, v in c.items()}, flush=True)


if __name__ == '__main__':
    main()
