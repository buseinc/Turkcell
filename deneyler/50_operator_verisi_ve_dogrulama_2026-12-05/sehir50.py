"""Windows, fast model, experiment 50 parts 1 and 2, city (KURALLAR.md): 16 core sites closed, 21:15, 3 draws,
1..N UAVs (N = experiment 48's count). Every placement is scored in the full model (hizli48.evaluate / metrics).
  operator         greedy on the operator's pseudo users of the closed sites (KPI users, TA of that hour, antenna
                   azimuths, mean path loss): each new UAV goes where it takes the most pseudo users not yet on a UAV
                   (UAV becomes their strongest cell and SINR >= -6.7 dB with the KPI loads); heights 30/60/90/120
  sites            above the N closed sites with the most KPI users, 60 m and 120 m
  kmeans           k-means of the true positions of the closed sites' users (all draws together), 60 m and 120 m
  kmeans_operator  weighted k-means of the operator's pseudo users, 60 m and 120 m
  random           N random grid points (20 sets) at n = 1, 3, 6, N, 120 m
Full-knowledge search: experiment 48 (hizli48.json). Writes sehir50.json."""
from pathlib import Path
import json
import sys
import time

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
D48 = HERE.parent/'48_iha_sehir_2026-12-04'
sys.path.insert(0, str(D48))
import hizli48 as h48  # noqa: E402

h43, h42, m40, hm = h48.h43, h48.h42, h48.m40, h48.hm
HOUR, CASE, DRAWS = 'kapasite_zirvesi', 'K16', [42, 7, 99]
M_D, M_A = 12, 5
N_RANDOM = 20
OUT = HERE/'sehir50.json'


def mean_extra(env):
    loss, _ = m40.user_loss(np.full(200000, env), dict(m40.MAIN), np.random.default_rng(5002))
    return float(loss.mean())


def pseudo(sites, users_n, x, closed, sec, extra):
    """Pseudo users of the closed sites (TA quantiles x azimuth spread per cell), weights = model users of the site / 3 per cell."""
    s = sites.set_index('site')
    rows = []
    for site in closed:
        pool = (x.loc[x.site == site, 'AVG(TAAVG)'].dropna()*m40.TS_M).clip(m40.DMIN, m40.DMAX).to_numpy()
        if len(pool) == 0:
            continue
        d = np.quantile(pool, (np.arange(M_D) + 0.5)/M_D)
        for az in sec.loc[sec.site == site, 'orientation_ccw_from_east_deg']:
            a = np.radians(az + np.linspace(-60, 60, M_A))
            dd, aa = np.meshgrid(d, a)
            n = dd.size
            rows.append(pd.DataFrame({'x_m': s.at[site, 'x_m'] + dd.ravel()*np.cos(aa.ravel()),
                                      'y_m': s.at[site, 'y_m'] + dd.ravel()*np.sin(aa.ravel()), 'z_m': m40.H_UT,
                                      'env': s.at[site, 'env'], 'w': users_n[site]/3/n}))
    p = pd.concat(rows, ignore_index=True)
    p['extra_loss_db'] = p.env.map(extra)
    net = m40.Model40(sec, p, 0, p.env.to_numpy())
    r = net.fixed_db - (net.p_los*net.los_db + (1 - net.p_los)*net.nlos_db)
    return p, r


def uav_mean(p, cand, h):
    dz = h - m40.H_UT
    xy = p[['x_m', 'y_m']].to_numpy(float)
    d2 = np.maximum(np.hypot(xy[None, :, 0] - cand[:, None, 0], xy[None, :, 1] - cand[:, None, 1]), 1.0)
    theta = np.degrees(np.arctan2(dz, d2))
    urb = (p.env == 'UMa').to_numpy()[None, :]
    a, b, el, en = (np.where(urb, h48.AH['urban'][i], h48.AH['suburban'][i]) for i in range(4))
    q = 1.0/(1.0 + a*np.exp(-b*(theta - a)))
    pl = h48.fspl(np.sqrt(d2**2 + dz**2)) + q*el + (1 - q)*en
    return h48.RS_UAV + h48.G_UAV_DBI - p.extra_loss_db.to_numpy()[None, :] - pl


def operator_chain(views, cand, n_max):
    chosen = []
    for n in range(n_max):
        best = None
        for h in h48.HEIGHTS:
            score = np.zeros(len(cand))
            for v in views:
                prev = [uav_mean(v['p'], np.array([[x, y]]), hh)[0] for x, y, hh in chosen]
                p_g = np.where(v['off'][None, :], 0.0, 10**(v['r']/10))
                load = np.where(v['off'], 0.0, v['prb'])
                pu_prev = np.column_stack([10**(c/10) for c in prev]) if prev else np.zeros((len(p_g), 0))
                on_prev = (pu_prev.max(1) > p_g.max(1)) if prev else np.zeros(len(p_g), bool)
                i_tot = p_g @ np.maximum(load, h42.F_ON) + pu_prev.sum(1)*v['uav_load']
                pu = 10**(uav_mean(v['p'], cand, h)/10)
                best_other = np.maximum(p_g.max(1), pu_prev.max(1) if prev else 0.0)
                s_uav = pu/(hm.NOISE_MW + hm.EVM**2*pu + i_tot[None, :])
                take = (pu > best_other[None, :]) & (s_uav >= h48.SINR_OK) & ~on_prev[None, :]
                score += (take*v['p'].w.to_numpy()[None, :]).sum(1)
            score /= len(views)
            j = int(np.argmax(score))
            if best is None or score[j] > best[0]:
                best = (float(score[j]), (float(cand[j, 0]), float(cand[j, 1]), h))
        chosen.append(best[1])
        print(f'   operator n={n + 1}: {best[1]} takes {best[0]:.1f}', flush=True)
    return chosen


def score_full(data, pl):
    recs = []
    for d in data:
        cols = np.column_stack([h48.uav_rsrp(d, np.array([[x, y]]), hh)[0] for x, y, hh in pl])
        st, k = h48.evaluate(d, cols)
        recs.append(h48.metrics(d, st, k))
    return h48.mean_rec(recs)


def short(r):
    return {k: r[k] for k in ('data_affected', 'no_service_affected', 'data_all', 'no_service_users')}


def main():
    t0 = time.time()
    sites, prb, users_n, e = h48.inputs()
    center, closed, dist = h48.closed_sites(sites)
    closed = closed[CASE]
    ref = json.loads((D48/'hizli48.json').read_text(encoding='utf-8'))[f'{HOUR}_{CASE}']
    n_max = len(ref['uav'])
    base = h48.prepared(sites, prb, users_n, e, HOUR, DRAWS)
    data = [h48.case_data(b, closed) for b in base]
    _, ehour = h43.HOURS[HOUR]
    _, x = m40.experia_hour(e, ehour)
    un = users_n[HOUR]
    extra = {'UMa': mean_extra('UMa'), 'RMa': mean_extra('RMa')}
    r_grid = float(dist.loc[closed].max()) + h48.GRID_MARGIN
    v = np.arange(-r_grid, r_grid + 1, h48.GRID_STEP)
    gx, gy = np.meshgrid(v, v)
    keep = np.hypot(gx, gy) <= r_grid
    cand = np.c_[gx[keep] + center[0], gy[keep] + center[1]]
    out = {'settings': {'hour': HOUR, 'case': CASE, 'draws': DRAWS, 'n_max': n_max, 'mean_extra_loss_db': extra,
                        'pseudo_per_cell': [M_D, M_A], 'n_random': N_RANDOM},
           'no_uav': short(ref['no_uav']),
           'full_search': {n: short(b['best']) | {'h': b['best_height']} for n, b in ref['uav'].items()}}
    views = []
    for d in data:
        sec = m40.sectors(sites, d['seed'])
        p, r = pseudo(sites, un, x, closed, sec, extra)
        views.append({'p': p, 'r': r, 'off': sec.site.isin(closed).to_numpy(),
                      'prb': sec.site.map(prb[HOUR]).to_numpy(float), 'uav_load': 1.0})
    chain = operator_chain(views, cand, n_max)
    out['operator'] = {str(n): {'placement': chain[:n], **short(score_full(data, chain[:n]))} for n in range(1, n_max + 1)}
    print('operator', {n: out['operator'][n]['data_affected'] for n in out['operator']}, flush=True)
    s = sites.set_index('site')
    top_sites = sorted(closed, key=lambda q: -un[q])
    lost_xy = np.vstack([d['xy'][d['aff']] for d in data])
    pw = np.vstack([v['p'][['x_m', 'y_m']].to_numpy(float) for v in views])
    ww = np.concatenate([v['p'].w.to_numpy() for v in views])
    for h in (60, 120):
        for name in ('sites', 'kmeans', 'kmeans_operator'):
            out[f'{name}_{h}'] = {}
        for n in range(1, n_max + 1):
            out[f'sites_{h}'][str(n)] = short(score_full(data, [(s.at[q, 'x_m'], s.at[q, 'y_m'], h) for q in top_sites[:n]]))
            km = KMeans(n_clusters=n, n_init=10, random_state=50).fit(lost_xy)
            out[f'kmeans_{h}'][str(n)] = short(score_full(data, [(a, b, h) for a, b in km.cluster_centers_]))
            km = KMeans(n_clusters=n, n_init=10, random_state=50).fit(pw, sample_weight=ww)
            out[f'kmeans_operator_{h}'][str(n)] = short(score_full(data, [(a, b, h) for a, b in km.cluster_centers_]))
        for name in ('sites', 'kmeans', 'kmeans_operator'):
            print(name, h, {n: out[f'{name}_{h}'][n]['data_affected'] for n in out[f'{name}_{h}']}, flush=True)
        OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
    rng = np.random.default_rng(5003)
    out['random'] = {}
    for n in sorted({1, 3, 6, n_max}):
        recs = [score_full(data, [(a, b, 120) for a, b in cand[rng.choice(len(cand), n, replace=False)]]) for _ in range(N_RANDOM)]
        vals = [r['data_affected'] for r in recs]
        out['random'][str(n)] = {'data_affected': round(float(np.mean(vals)), 4), 'p10': round(float(np.percentile(vals, 10)), 4),
                                 'p90': round(float(np.percentile(vals, 90)), 4),
                                 'no_service_affected': round(float(np.mean([r['no_service_affected'] for r in recs])), 4)}
    print('random', {n: out['random'][n]['data_affected'] for n in out['random']}, flush=True)
    out['minutes'] = round((time.time() - t0)/60, 1)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
    print('done', out['minutes'], 'min', flush=True)


if __name__ == '__main__':
    main()
