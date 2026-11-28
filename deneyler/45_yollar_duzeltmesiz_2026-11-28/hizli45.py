"""Windows, fast model, step 1 of KURALLAR.md: coverage along the Sındırgı roads without distance correction.
Network, users and loads exactly as experiment 44 kesinti44.py (27 Oct quake load, per-cell rate tuned to the KPI PRB,
120 m / 60 m shadow / LOS change distance) for each antenna draw and variant; the cell loads of K0-K3 come from
those users. Road points (experiment 34: every 50 m within 6 km of a core site; routes A and B every 10 m) add no
load. Main variant: every road point is inside a car, N(9, 5) dB (TR 38.901 7.4.3.2), drawn per point;
'kayip_yok': no car loss (and the experiment 44 users without indoor/car loss).
No service = CQI 0 (SINR < -6.7 dB on the scheduled RBs). Writes hizli45.json (resumable)."""
from pathlib import Path
import json
import sys
import time

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
DEN = HERE.parent
D34 = DEN/'34_yol_hareketi_2026-11-21'
sys.path.insert(0, str(DEN/'44_sindirgi_duzeltmesiz_2026-11-28'))
import kesinti44 as k44  # noqa: E402
h44, m40, sc, h42, hm, sinr_f = k44.h44, k44.m40, k44.sc, k44.h42, k44.hm, k44.sinr_f

ROUTES = {'A': ('SITE_000130', 'K2'), 'B': ('SITE_000482', 'K1')}
OUT = HERE/'hizli45.json'


def road_points(sites):
    p = pd.read_csv(D34/'inputs/yol_noktalari.csv')
    core = sites[sites.role == 'core']
    d = np.hypot(p.x_m.to_numpy()[:, None] - core.x_m.to_numpy()[None], p.y_m.to_numpy()[:, None] - core.y_m.to_numpy()[None])
    p = p[d.min(1) <= 6000].reset_index(drop=True)
    routes = {k: pd.read_csv(D34/f'inputs/rota_{k}.csv') for k in ROUTES}
    return p, routes


def gaps(bad, step_m):
    runs, cur = [], 0
    for v in bad:
        if v:
            cur += 1
        elif cur:
            runs.append(cur*step_m); cur = 0
    if cur:
        runs.append(cur*step_m)
    return runs


def evaluate(pts, sec, seed, load, off, car, rng):
    q = pd.DataFrame({'x_m': pts.x_m, 'y_m': pts.y_m, 'z_m': m40.H_UT,
                      'extra_loss_db': (9.0 + 5.0*rng.normal(0, 1, len(pts)))*car})
    r = m40.Model40(sec, q, seed, np.full(len(q), 'RMa')).rsrp_all()
    r = np.where(off[None, :], -np.inf, r)
    srv = r.argmax(1)
    _, sched = sinr_f(r, srv, load, h42.F_ON)
    return hm.mcs_from_sinr_db(sched)[1] == 0


def main():
    sites, _, _, _, _ = h44.inputs()
    users, prb = k44.quake_load(sites)
    ta = sc.ta_records()
    pts, routes = road_points(sites)
    print('road points', len(pts), '=', round(len(pts)*0.05, 1), 'km;', {k: round(len(v)*0.01, 1) for k, v in routes.items()}, flush=True)
    res = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    for var, ls in k44.VARIANTS.items():
        for seed in m40.DRAWS:
            key = f'{var}_{seed}'
            if key in res:
                continue
            t0 = time.time()
            keep = {}
            k44.one(sites, users, prb, ta, seed, ls, keep)
            sec = keep['sec']
            rec = {}
            for case, closed in k44.CASES.items():
                off = sec.site.isin(closed).to_numpy()
                load = keep[case]['load']
                rng = np.random.default_rng(seed*100 + 4501)     # same car losses in every case
                bad = evaluate(pts, sec, seed, load, off, ls, rng)
                c = {'km_no_service': float(bad.sum()*0.05),
                     'by_class_km': {k: float(bad[(pts.highway == k).to_numpy()].sum()*0.05) for k in ['trunk', 'primary', 'secondary', 'tertiary']}}
                for rk, (site, rcase) in ROUTES.items():
                    if case in ('K0', rcase):
                        b = evaluate(routes[rk], sec, seed, load, off, ls, np.random.default_rng(seed*100 + 4502))
                        g = gaps(b, 10.0)
                        c[f'route_{rk}'] = {'km_no_service': float(b.sum()*0.01), 'longest_gap_km': max(g, default=0)/1000, 'gaps': len(g)}
                rec[case] = c
            res[key] = rec
            OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
            print(key, f'{time.time() - t0:.0f} s', {c: round(v['km_no_service'], 1) for c, v in rec.items()},
                  {f'{c}_{r}': v[f'route_{r}']['km_no_service'] for c, v in rec.items() for r in ROUTES if f'route_{r}' in v}, flush=True)


if __name__ == '__main__':
    main()
