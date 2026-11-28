"""Windows: inputs of the moving-vehicle ns-3 runs (KURALLAR.md step 2), experiment 44 model, antenna draw 42.
Cases (as experiment 34): Y_A_K0 / Y_A_K2 = route A (il yolu past 130), nothing off / 130 off;
                          Y_B_K0 / Y_B_K1 = route B (D240 past 482), nothing off / 482 off.
Background load: one load user per working cell (experiment 42 rule: antenna direction, first point from 100 m where
that cell is best), its packet rate tuned with the fast model so that the cell's PRB = the fast-model PRB of the same
case in experiment 44 (kesinti44.py, main model, draw 42: 1,473 quake users). The quake users are not simulated one by
one (a 40 s run would take days). Vehicles as experiment 34: ~1 km stretches, one vehicle per stretch and direction,
1 s wait, 25 m/s, 512 B every 20 ms; each vehicle inside a car, loss N(9, 5) dB drawn once per vehicle.
Writes inputs/<case>_{sites,ues,waypoints}.csv and plan45.json."""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
DEN = HERE.parent
D34 = DEN/'34_yol_hareketi_2026-11-21'
sys.path.insert(0, str(DEN/'44_sindirgi_duzeltmesiz_2026-11-28'))
import kesinti44 as k44  # noqa: E402
h44, m40, sc, h42, hm = k44.h44, k44.m40, k44.sc, k44.h42, k44.hm

SEED = 42
CASES = {'Y_A_K0': ('A', 'K0'), 'Y_A_K2': ('A', 'K2'), 'Y_B_K0': ('B', 'K0'), 'Y_B_K1': ('B', 'K1')}
SPEED, STRETCH, PKT_MS, PKT_B = 25.0, 1000.0, 20.0, 512


def tune(sec, lp, target, off):
    """Per-cell rate of the single load user so that the fast-model PRB of each working cell = target."""
    r = m40.Model40(sec, lp, SEED, lp.env.to_numpy()).rsrp_all()
    r = np.where(off[None, :], -np.inf, r)
    srv = r.argmax(1)
    cell = lp.cell.to_numpy()
    if np.any(srv != cell):
        raise RuntimeError('a load user is not served by its own cell')
    n = len(sec)
    rate = np.full(len(lp), 0.05)
    for _ in range(200):
        iv = np.clip(1.0/rate, h42.IV_MIN, h42.IV_MAX)
        pk = np.round(h42.PK*np.maximum(rate*h42.IV_MIN, 1.0))
        load = h42.cell_load(r, srv, iv, pk, n)
        err = np.abs(load[cell] - target[cell])
        if err.max() < 0.002:
            break
        rate = np.clip(rate*np.where(load[cell] > 0, target[cell]/np.maximum(load[cell], 1e-6), 2.0)**0.5, 1.0/h42.IV_MAX, 50.0)
    return iv, pk, float(err.max()), load


def main():
    (HERE/'inputs').mkdir(exist_ok=True)
    sites, _, _, _, _ = h44.inputs()
    users, prb = k44.quake_load(sites)
    keep = {}
    k44.one(sites, users, prb, sc.ta_records(), SEED, 1.0, keep)
    sec = keep['sec']
    rot = dict(zip(sorted(sites.site), np.random.default_rng(SEED).uniform(0, 120, len(sites))))
    h42.SEED = SEED
    lp_all = h42.load_points(sites, sec, np.zeros(len(sec), bool), m40.SIGMA['UMa_36873'])
    lp_all['cell'] = np.arange(len(sec))
    rng_car = np.random.default_rng(4545)
    plan = {'rule': __doc__, 'cases': {}}
    for name, (route, case) in CASES.items():
        closed = k44.CASES[case]
        off = sec.site.isin(closed).to_numpy()
        target = np.maximum(keep[case]['load'], 0.01)
        lp = lp_all[~off[lp_all.cell]].reset_index(drop=True)
        iv, pk, err, load = tune(sec, lp, target, off)
        s = sites[~sites.site.isin(closed)]
        pd.DataFrame({'site': s.site, 'role': s.role, 'x_m': s.x_m, 'y_m': s.y_m, 'rotation_deg': s.site.map(rot),
                      'sector_count': 3, 'carriers': 'B3'}).to_csv(HERE/f'inputs/{name}_sites.csv', index=False,
                                                                    lineterminator='\n', float_format='%.9f')
        rows = [{'x_m': q.x_m, 'y_m': q.y_m, 'kind': 'load', 'home_site': q.placement_site, 'env': 'RMa', 'extra_loss_db': 0.0,
                 'packet_size_bytes': int(pk[i]), 'udp_interval_ms': iv[i]} for i, q in lp.iterrows()]
        r = pd.read_csv(D34/f'inputs/rota_{route}.csv')
        L = r.d_along_m.iloc[-1]
        n = int(round(L/STRETCH))
        edges = np.linspace(0, L, n + 1)
        dur = 1.0 + (L/n)/SPEED + 0.5
        wps = []
        car = 9.0 + 5.0*np.random.default_rng(4545 + (0 if route == 'A' else 1)).normal(0, 1, 2*n)   # same vehicles in both cases of a route
        k = 0
        for direction in (+1, -1):
            for i in range(n):
                s0, s1 = (edges[i], edges[i + 1]) if direction > 0 else (edges[i + 1], edges[i])
                x0, y0 = np.interp(s0, r.d_along_m, r.x_m), np.interp(s0, r.d_along_m, r.y_m)
                vid = len(rows)
                rows.append({'x_m': x0, 'y_m': y0, 'kind': 'vehicle', 'home_site': '', 'env': 'RMa', 'extra_loss_db': car[k],
                             'packet_size_bytes': PKT_B, 'udp_interval_ms': PKT_MS})
                k += 1
                ss = np.append(np.arange(s0, s1, 10.0*direction), s1)
                ts = 1.0 + np.abs(ss - s0)/SPEED
                xs, ys = np.interp(ss, r.d_along_m, r.x_m), np.interp(ss, r.d_along_m, r.y_m)
                wps.append(pd.DataFrame({'ue_id': vid, 'time_s': np.concatenate([[0.0], ts, [dur]]),
                                         'x_m': np.concatenate([[x0], xs, [xs[-1]]]), 'y_m': np.concatenate([[y0], ys, [ys[-1]]]),
                                         'z_m': 1.5, 'direction': direction, 'stretch': i}))
        u = pd.DataFrame(rows)
        u.insert(0, 'ue_id', np.arange(len(u)))
        out = pd.DataFrame({'ue_id': u.ue_id, 'x_m': u.x_m.map(lambda v: f'{v:.6f}'), 'y_m': u.y_m.map(lambda v: f'{v:.6f}'),
                            'z_m': '1.500000', 'kind': u.kind, 'home_site': u.home_site, 'env': u.env,
                            'extra_loss_db': u.extra_loss_db.map(lambda v: f'{v:.6f}'), 'dl_earfcn': 1651,
                            'packet_size_bytes': u.packet_size_bytes.astype(int), 'udp_interval_ms': u.udp_interval_ms.map(lambda v: f'{v:.6f}')})
        out.to_csv(HERE/f'inputs/{name}_ues.csv', index=False, lineterminator='\n')
        w = pd.concat(wps, ignore_index=True).drop_duplicates(['ue_id', 'time_s'])
        w_out = w[['ue_id', 'time_s', 'x_m', 'y_m', 'z_m']].copy()
        for c in ['time_s', 'x_m', 'y_m', 'z_m']:
            w_out[c] = w_out[c].map(lambda v: f'{v:.6f}')
        w_out.to_csv(HERE/f'inputs/{name}_waypoints.csv', index=False, lineterminator='\n')
        core = (sec.role == 'core').to_numpy() & ~off
        plan['cases'][name] = {'route': route, 'case': case, 'duration_s': round(dur, 3), 'stretches': n,
                               'vehicles': 2*n, 'load_users': len(lp), 'tuning_max_prb_error': err,
                               'target_core_prb_mean': float(target[core].mean()), 'fast_core_prb_mean': float(load[core].mean()),
                               'vehicle_meta': w[['ue_id', 'direction', 'stretch']].drop_duplicates().to_dict('list'),
                               'inputs': {f: hashlib.sha256((HERE/'inputs'/f).read_bytes()).hexdigest()
                                          for f in [f'{name}_ues.csv', f'{name}_waypoints.csv', f'{name}_sites.csv']}}
        print(name, {k: v for k, v in plan['cases'][name].items() if k not in ('vehicle_meta', 'inputs')}, flush=True)
    (HERE/'plan45.json').write_text(json.dumps(plan, indent=1, ensure_ascii=False, default=float), encoding='utf-8')


if __name__ == '__main__':
    main()
