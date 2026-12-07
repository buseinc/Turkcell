"""Windows, fast model, experiment 48 (KURALLAR.md): growing city outage in Balıkesir merkez and UAV base stations.

Base: experiment 43 city model (hizli43.one, same seeds: real user counts, TA placement, best-server directions,
traffic tuned to KPI PRB). Outage: the 1, 2, 4, 8, 16 core sites nearest SITE_000120, all cells.
UAV: one extra omni cell (38 dBm, 0 dBi, same carrier). Air-to-ground loss Al-Hourani et al. 2014 with the user's
environment: urban (UMa users) or suburban (RMa users); side model dense urban for all. LoS drawn per user.
Search as experiment 47: target = users served by the closed cells with no outage; grid screen with fixed loads,
best TOP refined with the full fast model; UAVs added one by one while they bring a gain (at most NMAX).

Usage: python hizli48.py [--hours en_kalabalik,kapasite_zirvesi] [--cases K1,K2,K4,K8,K16] [--draws N] [--tag T]
Writes hizli48.json (resumable per hour_case). Prepared draws are cached in cache/ (local only)."""
from pathlib import Path
import argparse
import json
import pickle
import sys
import time

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
DEN = HERE.parent
sys.path.insert(0, str(DEN/'43_sehir_kesinti_2026-11-25'))
import hizli43 as h43  # noqa: E402
h42, m40, hm, sinr_f = h43.h42, h43.m40, h43.hm, h43.sinr_f

AH = {'urban': (9.61, 0.16, 1.0, 20.0), 'suburban': (4.88, 0.43, 0.1, 21.0), 'dense': (12.08, 0.11, 1.6, 23.0)}
P_UAV_DBM, G_UAV_DBI = 38.0, 0.0
RS_UAV = P_UAV_DBM - 10*np.log10(hm.N_RB*12)
HEIGHTS = [30, 60, 90, 120]
GRID_MARGIN, GRID_STEP, TOP, NMAX = 2000.0, 150.0, 10, 12
CENTER = 'SITE_000120'
CASES = {'K4': 4, 'K8': 8, 'K16': 16}
SINR_OK = 10**(h43.NO_SERVICE_DB/10)
CACHE = HERE/'cache'


def fspl(d3):
    return 20*np.log10(4*np.pi*d3*hm.F_HZ/hm.C)


def uav_rsrp(d, cand, h, model='main'):
    """RSRP (dBm) of a UAV at each candidate (G x 2), height h, to every point: G x N."""
    xy = d['xy']
    dz = h - m40.H_UT
    d2 = np.maximum(np.hypot(xy[None, :, 0] - cand[:, None, 0], xy[None, :, 1] - cand[:, None, 1]), 1.0)
    d3 = np.sqrt(d2**2 + dz**2)
    theta = np.degrees(np.arctan2(dz, d2))
    if model == 'main':
        urb = d['urban'][None, :]
        a, b, el, en = (np.where(urb, AH['urban'][i], AH['suburban'][i]) for i in range(4))
    else:
        a, b, el, en = AH['dense']
    p_los = 1.0/(1.0 + a*np.exp(-b*(theta - a)))
    pl = fspl(d3) + np.where(d['u_los'][None, :] < p_los, el, en)
    return RS_UAV + G_UAV_DBI - d['extra'][None, :] - pl


def inputs():
    sites = m40.site_env(pd.read_csv(h43.D40/'inputs/sites.csv'))
    prb = pd.read_csv(h43.D40/'inputs/site_prb.csv').set_index('site')
    users_n = h43.site_users(sites)
    e = pd.read_csv(h43.D40/'experia_40.csv.gz', parse_dates=['DATE_ID'])
    e['weekday'] = e.DATE_ID.dt.weekday
    return sites, prb, users_n, e


def closed_sites(sites):
    core = sites[sites.role == 'core']
    c = core.set_index('site').loc[CENTER, ['x_m', 'y_m']].to_numpy(float)
    order = core.assign(d=np.hypot(core.x_m - c[0], core.y_m - c[1])).sort_values('d')
    return c, {k: order.site.iloc[:n].tolist() for k, n in CASES.items()}, order.set_index('site').d


def prepare_one(sites, prb, users_n, e, hour_key, seed):
    """hizli43.one up to the no-outage state, keeping the arrays."""
    _, ehour = h43.HOURS[hour_key]
    _, x = m40.experia_hour(e, ehour)
    core = sites[sites.role == 'core']
    rng = np.random.default_rng(seed*100 + ehour + 43)
    ues = h43.place(core, x, rng, users_n[hour_key])
    ue_env = ues.placement_site.map(sites.set_index('site').env).to_numpy()
    loss, is_in = m40.user_loss(ue_env, dict(m40.MAIN), np.random.default_rng(seed*100 + ehour + 50))
    hm.TILT, hm.H_BS, hm.H_UT = m40.MAIN['tilt'], m40.H_BS, m40.H_UT
    sec = m40.sectors(sites, seed)
    usig = m40.SIGMA['UMa_36873']
    ues, matched = m40.best_server_dirs(ues, sites, sec, seed, ue_env, rng, usig)
    ues['extra_loss_db'], ues['env'], ues['indoor'], ues['matched'], ues['kind'] = loss, ue_env, is_in, matched, 'user'
    r = m40.Model40(sec, ues, seed, ue_env, usig).rsrp_all()
    srv0 = r.argmax(1)
    target = sec.site.map(prb[hour_key]).to_numpy(float)
    _, s0 = sinr_f(r, srv0, target, h42.F_ON)
    ok0 = hm.mcs_from_sinr_db(s0)[1] > 0
    served = np.bincount(srv0, weights=ok0.astype(float), minlength=len(sec)) > 0
    h42.SEED = seed
    allu = pd.concat([ues, h42.load_points(sites, sec, served, usig)], ignore_index=True)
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
    lrng = np.random.default_rng(seed*100 + ehour + 4801)
    return {'seed': seed, 'r_all': r_all, 'iv': iv, 'pk': pk, 'idle': idle, 'is_user': is_user,
            'xy': allu[['x_m', 'y_m']].to_numpy(float), 'extra': np.nan_to_num(allu.extra_loss_db.to_numpy(float)),
            'urban': (allu.env == 'UMa').to_numpy(), 'u_los': lrng.random(len(allu)), 'base': base,
            'site_of_cell': sec.site.to_numpy(), 'tuning_err': err}


def prepared(sites, prb, users_n, e, hour_key, seeds):
    CACHE.mkdir(exist_ok=True)
    out = []
    for s in seeds:
        f = CACHE/f'{hour_key}_{s}.pkl'
        if f.exists():
            out.append(pickle.loads(f.read_bytes()))
            continue
        t0 = time.time()
        d = prepare_one(sites, prb, users_n, e, hour_key, s)
        f.write_bytes(pickle.dumps(d))
        out.append(d)
        print(f'  prepared {hour_key} draw {s}: {int(d["is_user"].sum())} users, {time.time() - t0:.0f} s', flush=True)
    return out


def case_data(d, closed):
    off = np.isin(d['site_of_cell'], closed)
    st = h43.state(d['r_all'], d['iv'], d['pk'], off, d['idle'])
    aff = d['is_user'] & off[d['base']['srv']] & (d['base']['cqi'] > 0)
    return d | {'off': off, 'case': st, 'aff': aff, 'uav': [], 'uav_state': None}


def evaluate(d, cols):
    r = np.hstack([d['r_all']] + ([cols] if cols is not None and cols.size else []))
    k = r.shape[1] - d['r_all'].shape[1]
    return h43.state(r, d['iv'], d['pk'], np.r_[d['off'], np.zeros(k, bool)], d['idle']), k


def metrics(d, st, k):
    u, aff, base = d['is_user'], d['aff'], d['base']
    ns = st['cqi'] == 0
    n0 = d['r_all'].shape[1]
    got = (st['offered']*st['share'])[aff].sum()
    tot = (st['offered']*st['share'])[u].sum()
    rec = {'no_service_users': float(ns[u].mean()), 'no_service_affected': float(ns[aff].mean()),
           'data_all': float(tot/max((base['offered']*base['share'])[u].sum(), 1e-9)),
           'data_affected': float(got/max((base['offered']*base['share'])[aff].sum(), 1e-9)),
           'full_cells': int(((st['demand'] >= h43.FULL) & ~np.r_[d['off'], np.zeros(k, bool)]).sum()),
           'affected_users': int(aff.sum())}
    if k:
        rec.update({'users_on_uav': int(((st['srv'] >= n0) & u).sum()), 'uav_prb_max': float(st['load'][n0:].max()),
                    'uav_demand_max': float(st['demand'][n0:].max())})
    return rec


def mean_rec(recs):
    out = {}
    for key in recs[0]:
        out[key] = round(float(np.mean([r[key] for r in recs])), 4)
    return out


def screen(data, cand, h):
    """Mean over draws of users that would move to the UAV with service (fixed loads) and are now without service
    (target users) or in a full cell (all users)."""
    score = np.zeros(len(cand))
    for d in data:
        st = d['uav_state'] or d['case']
        r = np.hstack([d['r_all']] + [c[:, None] for c in d['uav']])
        off = np.r_[d['off'], np.zeros(r.shape[1] - d['r_all'].shape[1], bool)]
        need = (d['aff'] & (st['cqi'] == 0)) | (d['is_user'] & (st['demand'][st['srv']] >= h43.FULL))
        if not need.any():
            continue
        p = np.where(off[None, :], 0.0, 10**(r/10))
        act = np.maximum(st['load'], h42.F_ON)
        i_tot = p @ act
        p_best = p[np.arange(len(p)), p.argmax(1)]
        sub = {k: d[k][need] for k in ('xy', 'extra', 'urban', 'u_los')}
        pu = 10**(uav_rsrp(sub, cand, h)/10)
        s_uav = pu/(hm.NOISE_MW + hm.EVM**2*pu + i_tot[need][None, :])
        score += ((pu > p_best[need][None, :]) & (s_uav >= SINR_OK)).sum(1)
    return score/len(data)


def key(rec):
    """Ranking: target users without service, then (higher is better) data received by all users."""
    return (round(rec['no_service_affected'], 4), -round(rec['data_all'], 4))


def refine(data, cand, h, model='main'):
    res = []
    for c in cand:
        recs = []
        for d in data:
            col = uav_rsrp(d, c[None, :], h, model)[0]
            st, k = evaluate(d, np.column_stack(d['uav'] + [col]))
            recs.append(metrics(d, st, k))
        res.append((key(mean_rec(recs)), recs))
    return res


def run_case(data, center, closed, dist, heights):
    r_grid = float(dist.loc[closed].max()) + GRID_MARGIN
    v = np.arange(-r_grid, r_grid + 1, GRID_STEP)
    gx, gy = np.meshgrid(v, v)
    keep = np.hypot(gx, gy) <= r_grid
    cand_all = np.c_[gx[keep] + center[0], gy[keep] + center[1]]
    out = {'closed': closed, 'grid_points': int(len(cand_all)), 'grid_r_m': r_grid,
           'no_uav': mean_rec([metrics(d, d['case'], 0) for d in data]), 'uav': {}}
    print(f'  closed {len(closed)}: no UAV {out["no_uav"]}', flush=True)
    best_h = None
    for n in range(1, NMAX + 1):
        hs = heights                     # every UAV: all heights (4 Aralık, see KURALLAR)
        per_h = {}
        for h in hs:
            t0 = time.time()
            sc = screen(data, cand_all, h)
            top = cand_all[np.argsort(-sc)[:TOP]]
            ref = refine(data, top, h)
            j = min(range(len(ref)), key=lambda i: ref[i][0])
            per_h[h] = {'x_m': float(top[j, 0]), 'y_m': float(top[j, 1]),
                        'from_center_m': round(float(np.hypot(*(top[j] - center))), 0),
                        'screen_score': round(float(sc.max()), 1), **mean_rec(ref[j][1])}
            print(f'  n={n} h={h}: {per_h[h]} ({time.time() - t0:.0f} s)', flush=True)
        best_h = min(per_h, key=lambda x: key(per_h[x]))
        prev = out['uav'][str(n - 1)]['best'] if n > 1 else out['no_uav']
        if key(per_h[best_h]) >= key(prev):
            out['stopped'] = {'at': n, 'tried': {str(k): v for k, v in per_h.items()}}
            print(f'  n={n}: no gain, stop', flush=True)
            break
        bx = np.array([per_h[best_h]['x_m'], per_h[best_h]['y_m']])
        side = refine(data, bx[None, :], best_h, model='dense')[0]
        out['uav'][str(n)] = {'by_height': {str(k): v for k, v in per_h.items()}, 'best_height': best_h,
                              'best': per_h[best_h], 'best_under_dense': mean_rec(side[1])}
        for d in data:
            d['uav'].append(uav_rsrp(d, bx[None, :], best_h)[0])
            d['uav_state'], _ = evaluate(d, np.column_stack(d['uav']))
        print(f'  n={n} best h={best_h} | dense side {out["uav"][str(n)]["best_under_dense"]}', flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--hours', default='en_kalabalik,kapasite_zirvesi')
    ap.add_argument('--cases', default=','.join(CASES))
    ap.add_argument('--draws', type=int, default=len(m40.DRAWS))
    ap.add_argument('--heights', default=','.join(map(str, HEIGHTS)))
    ap.add_argument('--tag', default='')
    a = ap.parse_args()
    out_path = HERE/(f'hizli48_{a.tag}.json' if a.tag else 'hizli48.json')
    sites, prb, users_n, e = inputs()
    center, closed, dist = closed_sites(sites)
    heights = [int(x) for x in a.heights.split(',')]
    res = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {}
    res['settings'] = {'draws': m40.DRAWS[:a.draws], 'heights': heights, 'nmax': NMAX, 'grid_margin_m': GRID_MARGIN,
                       'grid_step_m': GRID_STEP, 'top': TOP, 'p_uav_dbm': P_UAV_DBM, 'g_uav_dbi': G_UAV_DBI,
                       'alhourani': AH, 'center': CENTER, 'closed': closed}
    for hour in a.hours.split(','):
        todo = [c for c in a.cases.split(',') if f'{hour}_{c}' not in res]
        if not todo:
            continue
        base = prepared(sites, prb, users_n, e, hour, m40.DRAWS[:a.draws])
        for case in todo:
            key = f'{hour}_{case}'
            t0 = time.time()
            print(f' {key}', flush=True)
            data = [case_data(d, closed[case]) for d in base]
            res[key] = run_case(data, center, closed[case], dist, heights)
            res[key]['minutes'] = round((time.time() - t0)/60, 1)
            out_path.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
            print(key, 'done', res[key]['minutes'], 'min', flush=True)


if __name__ == '__main__':
    main()
