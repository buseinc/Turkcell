"""Windows, fast model, experiment 47 (KURALLAR.md): UAV base stations replacing a closed Sındırgı site.

Base: experiment 44 earthquake-time outage model (kesinti44.one: users, load, tuning, two variants). A UAV is one
extra omni cell (38 dBm, 0 dBi, same carrier) whose RSRP to every user is computed with the Al-Hourani et al. 2014
air-to-ground model (suburban: a 4.88, b 0.43, eta LOS 0.1 dB / NLOS 21 dB; LOS drawn per user with P_LoS of the
elevation angle) plus the user's own indoor/car loss. Side model: TR 38.901 RMa with h_BS = UAV height.

Search (per case, per variant, all draws together): 250 m grid within 6 km of the closed site, heights 30-120 m.
Goal: restore the closed site's users (the 'affected' users: served by it with no outage). Screening score = mean
over draws of affected users with SINR >= -6.7 dB (fixed loads, new UAV load 1). The best TOP candidates per height
are evaluated with the full fast model (kesinti44/hizli43 state: loads solved) and ranked by affected users without
service, then all users without service. UAVs are added one at a time: each new UAV goes where it restores most
affected users with the earlier ones in place.

Usage: python hizli47.py [--draws N] [--variants ana_model,kayip_yok] [--cases K2,K1] [--heights 30,...] [--nmax 3]
Writes hizli47.json (or hizli47_<tag>.json with --tag)."""
from pathlib import Path
import argparse
import json
import sys
import time

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
DEN = HERE.parent
sys.path.insert(0, str(DEN/'44_sindirgi_duzeltmesiz_2026-11-28'))
import kesinti44 as k44  # noqa: E402
h44, h43, h42, m40, hm = k44.h44, k44.h43, k44.h42, k44.m40, k44.hm

A_SUB, B_SUB = 4.88, 0.43                 # Al-Hourani suburban LoS S-curve (theta in degrees)
ETA_LOS, ETA_NLOS = 0.1, 21.0             # excess loss over free space, dB (2 GHz values)
P_UAV_DBM, G_UAV_DBI = 38.0, 0.0          # TS 36.104 medium range BS limit; omni antenna (assumption)
RS_UAV = P_UAV_DBM - 10*np.log10(hm.N_RB*12)
HEIGHTS = list(range(30, 121, 10))
GRID_R, GRID_STEP, TOP = 6000.0, 250.0, 5
TARGET = {'K2': 'SITE_000130', 'K1': 'SITE_000482'}
SINR_OK = 10**(m40.NO_SERVICE_DB/10)


def fspl(d3):
    return 20*np.log10(4*np.pi*d3*hm.F_HZ/hm.C)


def uav_rsrp(xy, extra, u_los, cand, h, model='alhourani', shadow=None):
    """RSRP (dBm) of a UAV at each candidate (G x 2) and height h to each point (N): G x N."""
    dz = h - m40.H_UT
    d2 = np.maximum(np.hypot(xy[None, :, 0] - cand[:, None, 0], xy[None, :, 1] - cand[:, None, 1]), 1.0)
    d3 = np.sqrt(d2**2 + dz**2)
    if model == 'alhourani':
        theta = np.degrees(np.arctan2(dz, d2))
        p_los = 1.0/(1.0 + A_SUB*np.exp(-B_SUB*(theta - A_SUB)))
        pl = fspl(d3) + np.where(u_los[None, :] < p_los, ETA_LOS, ETA_NLOS)
    else:                                   # TR 38.901 RMa with h_BS = h
        keep = hm.H_BS
        hm.H_BS = h
        los, nlos = hm.rma_loss(d2, d3)
        hm.H_BS = keep
        p_los = np.where(d2 <= 10, 1.0, np.exp(-(d2 - 10)/1000))
        is_los = u_los[None, :] < p_los
        pl = np.where(is_los, los, nlos) + shadow[None, :]*np.where(is_los, m40.SIGMA['RMa'][0], m40.SIGMA['RMa'][1])
    return RS_UAV + G_UAV_DBI - extra[None, :] - pl


def grid(center):
    v = np.arange(-GRID_R, GRID_R + 1, GRID_STEP)
    gx, gy = np.meshgrid(v, v)
    keep = np.hypot(gx, gy) <= GRID_R
    return np.c_[gx[keep] + center[0], gy[keep] + center[1]]


G1_DAYS = ('2025-10-20', '2025-11-03', '2025-10-27')     # deney 39: tipik pazartesi
G1_END = '2025-10-27 22:45'                                 # 27 Ekim depremden önce


def hour_load(sites, hour):
    """Typical Monday load at one clock hour (deney 39 G1 days, the four 15-min slots of that hour)."""
    k = k44.sc.kpi()
    w = k[k.DATETIME.dt.strftime('%Y-%m-%d').isin(G1_DAYS) & (k.DATETIME < pd.Timestamp(G1_END))
          & (k.DATETIME.dt.hour == hour)]
    users = w.groupby(['site', 'DATETIME'])[k44.sc.U].mean().groupby('site').mean().reindex(sites.site)
    prb = w.groupby('site')[k44.sc.P].mean().reindex(sites.site)
    return users, prb.fillna(prb.mean())


def load_for(sites, name):
    return k44.quake_load(sites) if name == 'quake' else hour_load(sites, int(name[1:]))


def prepare(sites, users, prb, ta, variant, draws, cases):
    """Per draw: experiment 44 model (kesinti44.one, same seeds); one entry list per case."""
    out = {c: [] for c in cases}
    for seed in draws:
        t0 = time.time()
        keep = {}
        k44.one(sites, users, prb, ta, seed, k44.VARIANTS[variant], keep=keep)
        allu, sec = keep['allu'], keep['sec']
        r_all = m40.Model40(sec, allu, seed, allu.env.to_numpy(), m40.SIGMA['UMa_36873']).rsrp_all()
        is_user = (allu.kind == 'user').to_numpy()
        rng = np.random.default_rng(seed*100 + 4701)
        common = {'seed': seed, 'r_all': r_all, 'iv': keep['iv'], 'pk': keep['pk'], 'idle': keep['idle'], 'is_user': is_user,
                  'xy': allu[['x_m', 'y_m']].to_numpy(float), 'extra': np.nan_to_num(allu.extra_loss_db.to_numpy(float)),
                  'u_los': rng.random(len(allu)), 'shadow': rng.normal(0, 1, len(allu)), 'normal': keep['base']}
        for case in cases:
            off = sec.site.isin(k44.CASES[case]).to_numpy()
            out[case].append(common | {'off': off, 'aff': is_user & off[keep['base']['srv']] & (keep['base']['cqi'] > 0), 'case': keep[case],
                                       'uav': [], 'uav_load': []})
        print(f'  prepared {variant} draw {seed}: {int(is_user.sum())} users, {time.time() - t0:.0f} s', flush=True)
    return out


def evaluate(d, uav_cols):
    """Full fast-model state with the case's site closed and UAV columns (N x k) added."""
    r = np.hstack([d['r_all']] + ([uav_cols] if uav_cols is not None and uav_cols.size else []))
    k = r.shape[1] - d['r_all'].shape[1]
    off = np.r_[d['off'], np.zeros(k, bool)]
    return h43.state(r, d['iv'], d['pk'], off, d['idle']), k


def metrics(d, st, k):
    u, aff = d['is_user'], d['aff']
    ns = st['cqi'] == 0
    n0 = d['r_all'].shape[1]
    rec = {'no_service_users': float(ns[u].mean()), 'no_service_affected': float(ns[aff].mean()),
           'weak_affected': float((st['rsrp'] < h43.WEAK_DBM)[aff].mean()),
           'full_cells': int(((st['demand'] >= h43.FULL) & ~np.r_[d['off'], np.zeros(k, bool)]).sum())}
    if k:
        on_uav = st['srv'] >= n0
        rec.update({'users_on_uav': int((on_uav & u).sum()), 'uav_prb': [float(x) for x in st['load'][n0:]],
                    'uav_demand': [float(x) for x in st['demand'][n0:]]})
    return rec


def screen(data, cand, h):
    """Mean over draws of users with SINR >= -6.7 dB for each candidate (fixed loads, new UAV load 1)."""
    score = np.zeros(len(cand))
    for d in data:
        cols = [d['r_all']] + [c for c in d['uav']]
        loads = np.r_[d['case']['load'] if not d['uav'] else d['uav_state']['load'][:d['r_all'].shape[1]], d['uav_load']]
        r = np.hstack([c if c.ndim == 2 else c[:, None] for c in cols])
        off = np.r_[d['off'], np.zeros(r.shape[1] - d['r_all'].shape[1], bool)]
        p = np.where(off[None, :], 0.0, 10**(r/10))
        act = np.maximum(loads, h42.F_ON)
        i_tot = p @ act
        best = p.argmax(1)
        u = np.arange(len(p))
        p_best = p[u, best]
        own = p_best*act[best]
        pu = 10**(uav_rsrp(d['xy'], d['extra'], d['u_los'], cand, h)/10)       # G x N
        s_uav = pu/(hm.NOISE_MW + hm.EVM**2*pu + i_tot[None, :])
        s_gnd = p_best[None, :]/(hm.NOISE_MW + hm.EVM**2*p_best[None, :] + (i_tot - own)[None, :] + pu)
        ok = np.where(pu > p_best[None, :], s_uav, s_gnd) >= SINR_OK
        score += ok[:, d['aff']].sum(1)
    return score/len(data)


def refine(data, cand, h, model='alhourani'):
    """Full evaluation of each candidate over all draws; returns mean no-service users and per-draw records."""
    res = []
    for c in cand:
        recs = []
        for d in data:
            col = uav_rsrp(d['xy'], d['extra'], d['u_los'], c[None, :], h, model, d['shadow'])[0][:, None]
            prev = [x[:, None] if x.ndim == 1 else x for x in d['uav']]
            st, k = evaluate(d, np.hstack(prev + [col]))
            recs.append(metrics(d, st, k))
        res.append(((float(np.mean([r['no_service_affected'] for r in recs])),
                     float(np.mean([r['no_service_users'] for r in recs]))), recs))
    return res


def mean_rec(recs):
    keys = ['no_service_users', 'no_service_affected', 'weak_affected', 'full_cells']
    out = {k: round(float(np.mean([r[k] for r in recs])), 4) for k in keys}
    if 'users_on_uav' in recs[0]:
        out['users_on_uav'] = round(float(np.mean([r['users_on_uav'] for r in recs])), 1)
        out['uav_prb_max'] = round(float(np.mean([max(r['uav_prb']) for r in recs])), 3)
    return out


def run_case(sites, data, variant, case, heights, nmax):
    center = sites.set_index('site').loc[TARGET[case], ['x_m', 'y_m']].to_numpy(float)
    cand_all = grid(center)
    out = {'site': TARGET[case], 'grid_points': int(len(cand_all)),
           'normal': mean_rec([metrics(d, d['normal'], 0) | {'no_service_affected': float((d['normal']['cqi'] == 0)[d['aff']].mean())}
                               for d in data]),
           'no_uav': mean_rec([metrics(d, d['case'], 0) for d in data]), 'uav': {}}
    print(f' {variant} {case}: normal {out["normal"]} | no UAV {out["no_uav"]}', flush=True)
    best_h = None
    for n in range(1, nmax + 1):
        hs = heights if n == 1 else sorted({best_h, max(heights)})
        per_h = {}
        for h in hs:
            t0 = time.time()
            sc = screen(data, cand_all, h)
            top = cand_all[np.argsort(-sc)[:TOP]]
            ref = refine(data, top, h)
            j = min(range(len(ref)), key=lambda i: ref[i][0])
            per_h[h] = {'x_m': float(top[j, 0]), 'y_m': float(top[j, 1]),
                        'from_site_m': round(float(np.hypot(*(top[j] - center))), 0),
                        'screen_score': round(float(sc.max()), 1), **mean_rec(ref[j][1])}
            print(f'  n={n} h={h}: {per_h[h]} ({time.time() - t0:.0f} s)', flush=True)
        best_h = min(per_h, key=lambda x: (per_h[x]['no_service_affected'], per_h[x]['no_service_users']))
        prev = out['uav'][str(n - 1)]['best'] if n > 1 else out['no_uav']
        if n > 1 and (per_h[best_h]['no_service_affected'], per_h[best_h]['no_service_users']) >=                 (prev['no_service_affected'], prev['no_service_users']):
            out['stopped'] = {'at': n, 'tried': {str(k): v for k, v in per_h.items()}}
            print(f'  n={n}: no gain over {n - 1} UAV(s), stop', flush=True)
            break
        bx = np.array([per_h[best_h]['x_m'], per_h[best_h]['y_m']])
        side = refine(data, bx[None, :], best_h, model='rma')[0]
        out['uav'][str(n)] = {'by_height': {str(k): v for k, v in per_h.items()}, 'best_height': best_h,
                              'best': per_h[best_h], 'best_under_rma': mean_rec(side[1])}
        for d in data:                    # fix this UAV for the next one
            col = uav_rsrp(d['xy'], d['extra'], d['u_los'], bx[None, :], best_h)[0]
            d['uav'].append(col)
            st, _ = evaluate(d, np.column_stack(d['uav']))
            d['uav_state'] = st
            d['uav_load'] = list(st['load'][d['r_all'].shape[1]:])
        print(f'  n={n} best h={best_h}: {per_h[best_h]} | RMa side {out["uav"][str(n)]["best_under_rma"]}', flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--draws', type=int, default=len(m40.DRAWS))
    ap.add_argument('--variants', default='ana_model,kayip_yok')
    ap.add_argument('--cases', default='K2,K1')
    ap.add_argument('--heights', default=','.join(map(str, HEIGHTS)))
    ap.add_argument('--nmax', type=int, default=3)
    ap.add_argument('--tag', default='')
    ap.add_argument('--load', default='quake', help="quake (27 Ekim deprem gecesi) or hHH (tipik pazartesi, saat HH)")
    a = ap.parse_args()
    out_path = HERE/(f'hizli47_{a.tag}.json' if a.tag else 'hizli47.json')
    sites, _, _, _, _ = h44.inputs()
    users, prb = load_for(sites, a.load)
    ta = k44.sc.ta_records()
    heights = [int(x) for x in a.heights.split(',')]
    res = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {}
    res['settings'] = {'draws': m40.DRAWS[:a.draws], 'heights': heights, 'nmax': a.nmax, 'grid_r_m': GRID_R,
                       'grid_step_m': GRID_STEP, 'top': TOP, 'p_uav_dbm': P_UAV_DBM, 'g_uav_dbi': G_UAV_DBI,
                       'alhourani_suburban': [A_SUB, B_SUB, ETA_LOS, ETA_NLOS], 'load': a.load,
                       'target': 'kapanan sahadan normalde servis alan kullanicilar'}
    for var in a.variants.split(','):
        todo = [c for c in a.cases.split(',') if f'{var}_{c}' not in res]
        if not todo:
            continue
        data = prepare(sites, users, prb, ta, var, m40.DRAWS[:a.draws], todo)
        for case in todo:
            key = f'{var}_{case}'
            t0 = time.time()
            res[key] = run_case(sites, data[case], var, case, heights, a.nmax)
            res[key]['minutes'] = round((time.time() - t0)/60, 1)
            out_path.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
            print(key, 'done', res[key]['minutes'], 'min', flush=True)


if __name__ == '__main__':
    main()
