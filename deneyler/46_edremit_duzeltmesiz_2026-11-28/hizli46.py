"""Windows, fast model, Edremit without distance correction (KURALLAR.md).
Experiment 40 model: per-site city/rural rule (931 m), UMa/RMa by the user's place, TR 38.901 indoor / car loss,
always-on 4.8 %, EVM 8 %, tower 25 m, shadow / LOS change distance 50 m (as the city model), 10 antenna draws.
Users only on land (OpenStreetMap coastline, experiment 35).
  step 1 'olcum': 100 points per evaluation site at Experia TA distances, best-server direction on land; load = KPI
          daily-mean DL PRB per site; compared with Experia (all records), cell medians -> site mean.
  step 2 'kesinti': 27 Oct quake window: users = KPI users per cell x 3 at the 24 inner sites, load users on the
          24 extra sites' cells; per-cell rate tuned to the site's KPI PRB in the window; E0 / E1 529 / E2 105;
          variants main and no indoor/car loss.
Usage: python hizli46.py olcum|kesinti   -> olcum46.json / kesinti46.json (resumable)"""
from pathlib import Path
import json
import sys
import time

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
DEN = HERE.parent
D35 = DEN/'35_bolge_secimi_2026-11-21'
sys.path.insert(0, str(D35))
sys.path.insert(0, str(DEN/'43_sehir_kesinti_2026-11-25'))
import kiyi  # noqa: E402
import hizli43 as h43  # noqa: E402
m40, h42, hm, sinr_f = h43.m40, h43.h42, h43.hm, h43.sinr_f
sn = m40.sn

QUAKE = ('2025-10-27 22:45', '2025-10-28 01:15')
CASES = {'E0': [], 'E1': ['SITE_000529'], 'E2': ['SITE_000105']}
VARIANTS = {'ana_model': 1.0, 'kayip_yok': 0.0}
U, P = 'Avg_Sim_RRC_Connected_User_Num_ERI', 'DL_PRB_Util_%_ERI'
SEG = kiyi.segments()


def inputs():
    s = pd.read_csv(DEN/'37_edremit_kesinti_2026-11-22/inputs/sites_E0.csv')
    s['role'] = s.role.map({'Evaluation': 'core', 'Interference buffer': 'inner', 'Extra buffer': 'buffer'})
    sites = m40.site_env(s[['site', 'role', 'x_m', 'y_m']])
    k = pd.read_csv(D35/'kpi_cells.csv.gz', parse_dates=['DATETIME'])
    e = pd.read_csv(D35/'experia_cells.csv.gz')
    return sites, k, e


def best_dirs_land(ues, sites, sec, seed, ue_env, rng):
    """As experiment 40 best_server_dirs, but a direction counts only if the point is on land. Order of preference:
    first direction on land where the own site is best; else first direction on land; else the first direction."""
    n = len(ues)
    s = sites.set_index('site').loc[ues.placement_site]
    d = ues.placement_distance_m.to_numpy()[:, None]
    a = rng.uniform(0, 2*np.pi, (n, m40.N_DIR))
    cx, cy = s.x_m.to_numpy()[:, None] + d*np.cos(a), s.y_m.to_numpy()[:, None] + d*np.sin(a)
    land = kiyi.on_land(cx.ravel(), cy.ravel(), SEG).reshape(n, m40.N_DIR)
    env = np.repeat(ue_env, m40.N_DIR)
    flat = pd.DataFrame({'x_m': cx.ravel(), 'y_m': cy.ravel(), 'z_m': m40.H_UT, 'extra_loss_db': 0.0})
    best = np.empty(len(flat), dtype=object)
    site_of = sec.site.to_numpy()
    for i in range(0, len(flat), m40.CHUNK):
        best[i:i + m40.CHUNK] = site_of[m40.Model40(sec, flat.iloc[i:i + m40.CHUNK], seed, env[i:i + m40.CHUNK]).rsrp_all().argmax(1)]
    ok = (best.reshape(n, m40.N_DIR) == ues.placement_site.to_numpy()[:, None]) & land
    pick = np.where(ok.any(1), ok.argmax(1), np.where(land.any(1), land.argmax(1), 0))
    out = ues.copy()
    out['x_m'], out['y_m'] = cx[np.arange(n), pick], cy[np.arange(n), pick]
    return out, ok.any(1), land.any(1)


def place(site_xy, counts, ta, rng, pool_all):
    rows = []
    for s, (sx, sy) in site_xy.items():
        n = int(counts.get(s, 0))
        if n == 0:
            continue
        pool = ta.get(s, pool_all)
        d = pool[rng.integers(len(pool), size=n)]
        a = rng.uniform(0, 2*np.pi, n)
        rows.append(pd.DataFrame({'x_m': sx + d*np.cos(a), 'y_m': sy + d*np.sin(a), 'z_m': m40.H_UT,
                                  'placement_site': s, 'placement_distance_m': d}))
    return pd.concat(rows, ignore_index=True)


def ta_pools(e):
    x = e.dropna(subset=['AVG(TAAVG)'])
    d = (x['AVG(TAAVG)']*m40.TS_M).clip(m40.DMIN, m40.DMAX)
    return {s: g.to_numpy() for s, g in d.groupby(x.site)}, d.to_numpy()


def olcum():
    sites, k, e = inputs()
    prb = k.groupby('site')[P].mean().reindex(sites.site)
    prb = prb.fillna(k[P].mean())
    n = e.groupby('FIRSTCELL').size()
    ee = e[e.FIRSTCELL.isin(n[n >= m40.MIN_ROWS].index)]
    targets = ee.groupby(['site', 'FIRSTCELL']).agg(rsrp=('AVG(MED_SERVINGRSRPMEDIAN)', 'mean'),
                                                   sinr=('AVG(MED_SINRMEDIAN)', 'mean')).groupby('site').mean()
    ta, pool_all = ta_pools(e)
    core = sites[sites.role == 'core']
    out = {'env': sites.groupby(['role', 'env']).size().astype(int).to_dict(), 'draws': {}}
    out['env'] = {f'{a}_{b}': int(v) for (a, b), v in out['env'].items()}
    for seed in m40.DRAWS:
        t0 = time.time()
        rng = np.random.default_rng(seed*100 + 46)
        ues = place(dict(zip(core.site, zip(core.x_m, core.y_m))), {s: m40.PER_SITE for s in core.site if s in ta}, ta, rng, pool_all)
        ue_env = ues.placement_site.map(sites.set_index('site').env).to_numpy()
        loss, is_in = m40.user_loss(ue_env, dict(m40.MAIN), np.random.default_rng(seed*100 + 47))
        hm.TILT, hm.H_BS, hm.H_UT = m40.MAIN['tilt'], m40.H_BS, m40.H_UT
        sec = m40.sectors(sites, seed)
        ues, matched, on_land = best_dirs_land(ues, sites, sec, seed, ue_env, rng)
        ues['extra_loss_db'] = loss
        r = m40.Model40(sec, ues, seed, ue_env).rsrp_all()
        srv = r.argmax(1)
        sinr = sn.sinr_on(r, srv, sec.site.map(prb).to_numpy(float), m40.MAIN['f_on'])
        rs = r[np.arange(len(r)), srv]
        ms, mr = m40.site_median(sec, srv, sinr), m40.site_median(sec, srv, rs)
        ev = [s for s in core.site if s in targets.index and s in ms.index]
        d_s = pd.Series({s: ms[s] - targets.sinr[s] for s in ev})
        d_r = pd.Series({s: mr[s] - targets.rsrp[s] for s in ev})
        out['draws'][str(seed)] = {'sites_compared': len(ev), 'unmatched_share': float(1 - matched.mean()),
                                   'not_on_land_share': float(1 - on_land.mean()),
                                   'sinr_abs': float(d_s.abs().mean()), 'rsrp_abs': float(d_r.abs().mean()),
                                   'sinr_bias': float(d_s.mean()), 'rsrp_bias': float(d_r.mean()),
                                   'no_service_share': float((sinr < m40.NO_SERVICE_DB).mean()),
                                   'model_rsrp_median': float(np.median(rs)), 'model_sinr_median': float(np.median(sinr)),
                                   'rsrp_by_site': d_r.round(2).to_dict(), 'sinr_by_site': d_s.round(2).to_dict()}
        print(seed, f'{time.time() - t0:.0f} s', {kk: round(v, 2) for kk, v in out['draws'][str(seed)].items() if isinstance(v, float)}, flush=True)
    d = pd.DataFrame(out['draws']).T
    out['summary'] = {c: round(float(d[c].astype(float).mean()), 2) for c in
                      ['sinr_abs', 'rsrp_abs', 'sinr_bias', 'rsrp_bias', 'no_service_share', 'unmatched_share', 'model_rsrp_median', 'model_sinr_median']}
    out['summary']['experia_rsrp_median'] = round(float(targets.rsrp.reindex(core.site).median()), 2)
    out['summary']['experia_sinr_median'] = round(float(targets.sinr.reindex(core.site).median()), 2)
    (HERE/'olcum46.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(out['summary'], ensure_ascii=False))


def kesinti_one(sites, users, prb, ta, pool_all, seed, loss_scale):
    cfg = dict(m40.MAIN, loss_scale=loss_scale)
    rng = np.random.default_rng(seed*100 + 4602)
    inner = sites[sites.role != 'buffer']
    ues = place(dict(zip(inner.site, zip(inner.x_m, inner.y_m))), (3*users).round().fillna(0).astype(int).to_dict(), ta, rng, pool_all)
    ue_env = ues.placement_site.map(sites.set_index('site').env).to_numpy()
    loss, _ = m40.user_loss(ue_env, cfg, np.random.default_rng(seed*100 + 4603))
    hm.TILT, hm.H_BS, hm.H_UT = cfg['tilt'], m40.H_BS, m40.H_UT
    sec = m40.sectors(sites, seed)
    ues, matched, _ = best_dirs_land(ues, sites, sec, seed, ue_env, rng)
    ues['extra_loss_db'], ues['env'], ues['kind'] = loss, ue_env, 'user'
    r = m40.Model40(sec, ues, seed, ue_env).rsrp_all()
    srv0 = r.argmax(1)
    target = sec.site.map(prb).to_numpy(float)
    _, s0 = sinr_f(r, srv0, target, h42.F_ON)
    ok0 = hm.mcs_from_sinr_db(s0)[1] > 0
    served = np.bincount(srv0, weights=ok0.astype(float), minlength=len(sec)) > 0
    h42.SEED = seed
    lp = h42.load_points(sites, sec, served, m40.SIGMA['UMa_36873']) if (~served).any() else pd.DataFrame()
    # load users (cells without a servable user, mostly the 24 extra sites): experiment 42 rule, antenna direction;
    # they only carry the cell's load, so a point over the sea is accepted
    allu = pd.concat([ues, lp], ignore_index=True)
    r_all = m40.Model40(sec, allu, seed, allu.env.to_numpy()).rsrp_all()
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
        rec = {'no_service_all': float(ns[is_user].mean()), 'full_cells': int(((st['demand'] >= h43.FULL) & ~off).sum()),
               'max_prb_open': float(st['load'][~off].max())}
        if aff.any():
            took = np.unique(st['srv'][aff])
            rec.update({'affected_users': int(aff.sum()), 'no_service_affected_before': float((base['cqi'] == 0)[aff].mean()),
                        'no_service_affected': float(ns[aff].mean()), 'weak_affected': float((st['rsrp'] < h43.WEAK_DBM)[aff].mean()),
                        'taking_cells': int(len(took)), 'taking_prb_before': float(base['load'][took].mean()),
                        'taking_prb_after': float(st['load'][took].mean())})
        out['cases'][case] = rec
    return out


def kesinti():
    sites, k, e = inputs()
    w = k[(k.DATETIME >= QUAKE[0]) & (k.DATETIME < QUAKE[1])]
    users = w.groupby(['site', 'DATETIME'])[U].mean().groupby('site').mean().reindex(sites.site[sites.role != 'buffer'])
    prb = w.groupby('site')[P].mean().reindex(sites.site)
    prb = prb.fillna(prb.mean())
    ta, pool_all = ta_pools(e)
    print('users x3:', int((3*users.fillna(0)).round().sum()), '| inner sites without KPI:', list(users.index[users.isna()]),
          '| mean PRB', round(float(prb.mean()), 3), flush=True)
    path = HERE/'kesinti46.json'
    res = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    for var, ls in VARIANTS.items():
        for seed in m40.DRAWS:
            key = f'{var}_{seed}'
            if key in res:
                continue
            t0 = time.time()
            res[key] = kesinti_one(sites, users, prb, ta, pool_all, seed, ls)
            path.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
            c = res[key]['cases']
            print(key, f'{time.time() - t0:.0f} s', {kk: round(v.get('no_service_affected', v['no_service_all']), 3) for kk, v in c.items()}, flush=True)


if __name__ == '__main__':
    {'olcum': olcum, 'kesinti': kesinti}[sys.argv[1]]()
