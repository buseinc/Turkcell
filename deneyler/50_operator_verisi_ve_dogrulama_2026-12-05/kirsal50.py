"""Windows, fast model, experiment 50 parts 1 and 2, rural (KURALLAR.md).
Same model and draws as experiment 47 (quake night, main model, 10 draws, cases K1 = 482 and K2 = 130 closed).
Placement methods, each giving 1..3 UAV positions; every placement is scored in the full model (hizli47.evaluate):
  operator  search on pseudo users built from KPI users per cell, TA distances and antenna azimuths only, with the
            mean path loss (no shadowing, LoS-probability-weighted loss, mean indoor/car loss); heights 30-120 m
  site      above the closed site (1 UAV); n UAVs evenly on a circle of radius = median TA distance (12 rotations)
  kmeans    k-means of the true positions of target users without service (per draw), 120 m
  random    n random grid points (20 sets), 120 m
The full-knowledge search is experiment 47 (hizli47.json). Writes kirsal50.json."""
from pathlib import Path
import json
import sys
import time

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'47_iha_kirsal_2026-12-03'))
import hizli47 as h47  # noqa: E402

k44, h44, h43, h42, m40, hm = h47.k44, h47.h44, h47.h43, h47.h42, h47.m40, h47.hm
NMAX, H_BASE = 3, 120
M_D, M_A = 12, 5                       # pseudo users per cell: distance quantiles x directions
N_RANDOM, N_ROT = 20, 12
OUT = HERE/'kirsal50.json'


def mean_extra():
    """Expected indoor/car loss of a rural user in the main model (operator knows the typical value)."""
    env = np.full(200000, 'RMa')
    loss, _ = m40.user_loss(env, dict(m40.MAIN, loss_scale=1.0), np.random.default_rng(5000))
    return float(loss.mean())


def pseudo(sites, users, ta, site, sec, extra):
    """Operator's view of the closed site's users: points at TA quantiles x azimuth spread, weight = KPI users/point."""
    s = sites.set_index('site').loc[site]
    d = np.quantile(ta[ta.site == site].d.to_numpy(), (np.arange(M_D) + 0.5)/M_D)
    pts = []
    for az in sec.loc[sec.site == site, 'orientation_ccw_from_east_deg']:
        a = np.radians(az + np.linspace(-60, 60, M_A))
        dd, aa = np.meshgrid(d, a)
        pts.append(np.c_[s.x_m + dd.ravel()*np.cos(aa.ravel()), s.y_m + dd.ravel()*np.sin(aa.ravel())])
    xy = np.vstack(pts)
    w = np.full(len(xy), users[site]/(M_D*M_A))
    ues = pd.DataFrame({'x_m': xy[:, 0], 'y_m': xy[:, 1], 'z_m': m40.H_UT, 'extra_loss_db': extra})
    net = hm.Network(sec, ues, 0, 0.0)
    r = net.fixed_db - (net.p_los*net.los_db + (1 - net.p_los)*net.nlos_db)
    return xy, w, r


def uav_mean_rsrp(xy, extra, cand, h):
    """Al-Hourani suburban mean RSRP (LoS-probability-weighted excess loss), G x N."""
    dz = h - m40.H_UT
    d2 = np.maximum(np.hypot(xy[None, :, 0] - cand[:, None, 0], xy[None, :, 1] - cand[:, None, 1]), 1.0)
    theta = np.degrees(np.arctan2(dz, d2))
    p = 1.0/(1.0 + h47.A_SUB*np.exp(-h47.B_SUB*(theta - h47.A_SUB)))
    pl = h47.fspl(np.sqrt(d2**2 + dz**2)) + p*h47.ETA_LOS + (1 - p)*h47.ETA_NLOS
    return h47.RS_UAV + h47.G_UAV_DBI - extra - pl


def op_score(views, cand, h, chosen, uav_load):
    """Operator score per candidate: (weighted pseudo users with SINR >= -6.7 dB, weighted capped SINR), mean over draws."""
    s1, s2 = np.zeros(len(cand)), np.zeros(len(cand))
    for v in views:
        prev = [uav_mean_rsrp(v['xy'], v['extra'], np.array([[x, y]]), hh)[0] for x, y, hh in chosen]
        r = np.column_stack([v['r']] + prev) if prev else v['r']
        load = np.r_[np.where(v['off'], 0.0, v['prb']), np.full(len(prev), uav_load)]
        p = np.where(np.r_[v['off'], np.zeros(len(prev), bool)][None, :], 0.0, 10**(r/10))
        act = np.maximum(load, h42.F_ON)
        i_tot = p @ act
        best = p.argmax(1)
        u = np.arange(len(p))
        p_best = p[u, best]
        own = p_best*act[best]
        pu = 10**(uav_mean_rsrp(v['xy'], v['extra'], cand, h)/10)
        s_uav = pu/(hm.NOISE_MW + hm.EVM**2*pu + i_tot[None, :])
        s_gnd = p_best[None, :]/(hm.NOISE_MW + hm.EVM**2*p_best[None, :] + (i_tot - own)[None, :] + pu*uav_load)
        sinr = np.where(pu > p_best[None, :], s_uav, s_gnd)
        s1 += ((sinr >= h47.SINR_OK)*v['w'][None, :]).sum(1)
        s2 += (np.minimum(10*np.log10(sinr), 20.0)*v['w'][None, :]).sum(1)
    return s1/len(views), s2/len(views)


def operator_chain(views, cand_all, heights, uav_load):
    chosen = []
    for n in range(NMAX):
        best = None
        for h in heights:
            s1, s2 = op_score(views, cand_all, h, chosen, uav_load)
            j = np.lexsort((-s2, -s1))[0]
            if best is None or (s1[j], s2[j]) > best[0]:
                best = ((s1[j], s2[j]), (float(cand_all[j, 0]), float(cand_all[j, 1]), h))
        chosen.append(best[1])
        print(f'   operator n={n + 1}: {best[1]} score {best[0][0]:.1f} ({best[0][1]:.0f})', flush=True)
    return chosen


def score_full(data, place_per_draw):
    """place_per_draw: list over draws of [(x, y, h), ...]; returns mean_rec of the full fast model."""
    recs = []
    for d, pl in zip(data, place_per_draw):
        cols = np.column_stack([h47.uav_rsrp(d['xy'], d['extra'], d['u_los'], np.array([[x, y]]), hh)[0] for x, y, hh in pl])
        st, k = h47.evaluate(d, cols)
        recs.append(h47.metrics(d, st, k))
    return h47.mean_rec(recs)


def main():
    sites, *_ = h44.inputs()
    users, prb = k44.quake_load(sites)
    ta = k44.sc.ta_records()
    draws = m40.DRAWS
    extra = mean_extra()
    print('mean indoor/car loss', round(extra, 2), flush=True)
    res = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    res['settings'] = {'draws': draws, 'nmax': NMAX, 'baseline_height_m': H_BASE, 'pseudo_per_cell': [M_D, M_A],
                       'mean_extra_loss_db': extra, 'n_random': N_RANDOM, 'n_rot': N_ROT}
    data = h47.prepare(sites, users, prb, ta, 'ana_model', draws, ['K1', 'K2'])
    for case in ['K1', 'K2']:
        t0 = time.time()
        site = h47.TARGET[case]
        dd = data[case]
        center = sites.set_index('site').loc[site, ['x_m', 'y_m']].to_numpy(float)
        cand_all = h47.grid(center)
        out = {'site': site, 'no_uav': h47.mean_rec([h47.metrics(d, d['case'], 0) for d in dd])}
        # operator
        views = []
        for d in dd:
            sec = m40.sectors(sites, d['seed'])
            xy, w, r = pseudo(sites, users, ta, site, sec, extra)
            views.append({'xy': xy, 'w': w, 'r': r, 'extra': extra, 'off': sec.site.eq(site).to_numpy(),
                          'prb': sec.site.map(prb).to_numpy(float)})
        chain = operator_chain(views, cand_all, h47.HEIGHTS, float(prb[site]))
        out['operator'] = {str(n): {'placement': chain[:n], **score_full(dd, [chain[:n]]*len(dd))} for n in range(1, NMAX + 1)}
        # site / circle
        r_med = float(np.median(ta[ta.site == site].d))
        out['site'] = {}
        for n in range(1, NMAX + 1):
            if n == 1:
                out['site']['1'] = score_full(dd, [[(center[0], center[1], H_BASE)]]*len(dd))
                continue
            recs = []
            for k in range(N_ROT):
                a0 = 2*np.pi/n*k/N_ROT
                pl = [(center[0] + r_med*np.cos(a0 + 2*np.pi*i/n), center[1] + r_med*np.sin(a0 + 2*np.pi*i/n), H_BASE) for i in range(n)]
                recs.append(score_full(dd, [pl]*len(dd)))
            out['site'][str(n)] = {key: round(float(np.mean([x[key] for x in recs])), 4) for key in recs[0] if not isinstance(recs[0][key], list)}
        # k-means on target users without service (true positions, per draw)
        out['kmeans'] = {}
        for n in range(1, NMAX + 1):
            pls = []
            for d in dd:
                lost = d['xy'][d['aff'] & (d['case']['cqi'] == 0)]
                km = KMeans(n_clusters=min(n, len(lost)), n_init=10, random_state=d['seed']).fit(lost)
                pls.append([(x, y, H_BASE) for x, y in km.cluster_centers_])
            out['kmeans'][str(n)] = score_full(dd, pls)
        # random
        rng = np.random.default_rng(5001)
        out['random'] = {}
        for n in range(1, NMAX + 1):
            recs = []
            for _ in range(N_RANDOM):
                pts = cand_all[rng.choice(len(cand_all), n, replace=False)]
                recs.append(score_full(dd, [[(x, y, H_BASE) for x, y in pts]]*len(dd)))
            v = [x['no_service_affected'] for x in recs]
            out['random'][str(n)] = {'no_service_affected': round(float(np.mean(v)), 4), 'p10': round(float(np.percentile(v, 10)), 4),
                                     'p90': round(float(np.percentile(v, 90)), 4),
                                     'no_service_users': round(float(np.mean([x['no_service_users'] for x in recs])), 4)}
        out['minutes'] = round((time.time() - t0)/60, 1)
        res[f'ana_model_{case}'] = out
        print(case, json.dumps({m: {n: out[m][n]['no_service_affected'] for n in out[m]} for m in ['operator', 'site', 'kmeans', 'random']}),
              out['no_uav']['no_service_affected'], out['minutes'], 'min', flush=True)
        OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding='utf-8')


if __name__ == '__main__':
    main()
