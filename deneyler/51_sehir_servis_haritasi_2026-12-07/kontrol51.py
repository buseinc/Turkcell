"""Windows, fast model, experiment 51 accuracy check (KURALLAR.md): service map (harita51.score) vs full fast model
(hizli48.evaluate) on the same placements.
  21:15, stages K4/K8/K16, 3 draws: n = 1,2,3,4,6,8,11 x 8 random placements (grid of K16, random height) + experiment 48's
  best placements (1..its count). Side: 15:30, K16, n = 3 and 11 x 8 random.
Writes kontrol51.json (resumable per hour_stage) and prints the acceptance table.
Usage: python kontrol51.py"""
from pathlib import Path
import json
import sys
import time

import numpy as np
from scipy.stats import spearmanr

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harita51 as H  # noqa: E402

h48 = H.h48
OUT = HERE/'kontrol51.json'
KEYS = ('data_affected', 'no_service_affected', 'data_all')
RUNS = [('kapasite_zirvesi', 'K4', [1, 2, 3, 4, 6, 8, 11], True), ('kapasite_zirvesi', 'K8', [1, 2, 3, 4, 6, 8, 11], True),
        ('kapasite_zirvesi', 'K16', [1, 2, 3, 4, 6, 8, 11], True), ('en_kalabalik', 'K16', [3, 11], False)]
N_RAND = 8
DRAWS = [42, 7, 99]          # experiment 48's draws (KURALLAR)


def grid(center, closed16, dist):
    r = float(dist.loc[closed16].max()) + h48.GRID_MARGIN
    v = np.arange(-r, r + 1, h48.GRID_STEP)
    gx, gy = np.meshgrid(v, v)
    keep = np.hypot(gx, gy) <= r
    return np.c_[gx[keep] + center[0], gy[keep] + center[1]]


def placements(cand, ns, ref_uav, rng):
    out = []
    for n in ns:
        for i in range(N_RAND):
            pts = cand[rng.choice(len(cand), n, replace=False)]
            hs = rng.choice(h48.HEIGHTS, n)
            out.append({'kind': 'random', 'n': n, 'pl': [(float(x), float(y), int(h)) for (x, y), h in zip(pts, hs)]})
    if ref_uav:
        chain = [(v['best']['x_m'], v['best']['y_m'], v['best_height']) for _, v in sorted(ref_uav.items(), key=lambda q: int(q[0]))]
        for n in range(1, len(chain) + 1):
            out.append({'kind': 'best48', 'n': n, 'pl': chain[:n]})
    return out


def summary(rows):
    a = {q: np.array([r['map'][q] for r in rows]) for q in KEYS}
    b = {q: np.array([r['full'][q] for r in rows]) for q in KEYS}
    dd, dn = 100*np.abs(a['data_affected'] - b['data_affected']), 100*np.abs(a['no_service_affected'] - b['no_service_affected'])
    within = []
    for n in sorted({r['n'] for r in rows}):
        idx = [i for i, r in enumerate(rows) if r['n'] == n]
        if len(idx) >= 4 and np.ptp(b["data_affected"][idx]) >= 0.01:
            within.append(float(spearmanr(a['data_affected'][idx], b['data_affected'][idx])[0]))
    return {'placements': len(rows), 'data_mean_abs_pt': round(float(dd.mean()), 3), 'data_max_abs_pt': round(float(dd.max()), 3),
            'nosvc_mean_abs_pt': round(float(dn.mean()), 3), 'nosvc_max_abs_pt': round(float(dn.max()), 3),
            'data_bias_pt': round(float(100*(a['data_affected'] - b['data_affected']).mean()), 3),
            'spearman_all': round(float(spearmanr(a['data_affected'], b['data_affected'])[0]), 4),
            'spearman_within_n': [round(x, 4) for x in within],
            'spearman_within_n_median': round(float(np.median(within)), 4) if within else None,
            'map_s_mean': round(float(np.mean([r['map_s'] for r in rows])), 4)}


def main():
    sites, prb, users_n, e = h48.inputs()
    center, closed, dist = h48.closed_sites(sites)
    cand = grid(center, closed['K16'], dist)
    ref = json.loads((HERE.parent/'48_iha_sehir_2026-12-04/hizli48.json').read_text(encoding='utf-8'))
    res = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    res['settings'] = {'grid_points': len(cand), 'heights': h48.HEIGHTS, 'draws': DRAWS, 'n_random': N_RAND,
                       'rel_ignore': H.REL, 'uav_iters': H.UAV_ITERS}
    for hour, stage, ns, with_best in RUNS:
        key = f'{hour}_{stage}'
        if key in res and 'summary' in res[key]:
            continue
        t0 = time.time()
        rng = np.random.default_rng(5100 + len(key))
        pls = placements(cand, ns, ref[key]['uav'] if with_best else None, rng)
        base = h48.prepared(sites, prb, users_n, e, hour, DRAWS)
        data = [h48.case_data(b, closed[stage]) for b in base]
        frozen = [H.freeze(d) for d in data]
        rows = []
        for i, p in enumerate(pls):
            rm, rf, ts = [], [], []
            for d, f in zip(data, frozen):
                cols = np.vstack([h48.uav_rsrp(d, np.array([[x, y]]), hh)[0] for x, y, hh in p['pl']])
                t = time.time()
                sm, k = H.score(f, cols)
                ts.append(time.time() - t)
                rm.append(h48.metrics(d, sm, k))
                sf, k2 = h48.evaluate(d, cols.T)
                rf.append(h48.metrics(d, sf, k2))
            mm, mf = h48.mean_rec(rm), h48.mean_rec(rf)
            rows.append(p | {'map': {q: mm[q] for q in KEYS}, 'full': {q: mf[q] for q in KEYS}, 'map_s': float(np.mean(ts))})
            print(f'{key} {i + 1}/{len(pls)} {p["kind"]} n={p["n"]}: data {mm["data_affected"]:.3f}/{mf["data_affected"]:.3f}'
                  f' nosvc {mm["no_service_affected"]:.3f}/{mf["no_service_affected"]:.3f} ({time.time() - t0:.0f} s)', flush=True)
            res[key] = {'rows': rows}
            if i % 5 == 4:
                OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
        res[key] = {'rows': rows, 'summary': summary(rows), 'minutes': round((time.time() - t0)/60, 1)}
        OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
        print(key, res[key]['summary'], flush=True)
    main_rows = [r for k in ('kapasite_zirvesi_K4', 'kapasite_zirvesi_K8', 'kapasite_zirvesi_K16') for r in res[k]['rows']]
    res['overall_21_15'] = summary(main_rows)
    res['overall_21_15']['spearman_within_stage_n_median'] = round(float(np.median(
        [x for k in ('kapasite_zirvesi_K4', 'kapasite_zirvesi_K8', 'kapasite_zirvesi_K16') for x in res[k]['summary']['spearman_within_n']])), 4)
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
    print('overall', res['overall_21_15'], flush=True)


if __name__ == '__main__':
    main()
