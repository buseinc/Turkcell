"""Windows, fast model, step 1 of KURALLAR.md: Sındırgı without distance correction against Experia.
Experiment 40 model (all 24 sites rural by the 931 m rule: RMa, shadow 4/8 dB, 50 % indoor / 50 % in car,
EVM 8 %, always-on 4.8 %), tower 35 m (TR 38.901 Table 7.2-3). No hour split (as experiments 21 and 26):
load = KPI daily-mean DL PRB per site, Experia = all records. 100 points per core site at Experia TA distances,
best-server directions, 10 antenna draws. Writes hizli44.json and users44.csv.gz (local only)."""
from pathlib import Path
import json
import sys
import time

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
DEN = HERE.parent
sys.path.insert(0, str(DEN/'40_sehir_modeli_2026-11-24'))
import model40 as m40  # noqa: E402
hm, sn = m40.hm, m40.sn

H_BS = 35.0
SPACING_M = (120.0, 60.0)        # shadow / LOS change distance, rural values of TR 38.901 (Tables 7.5-6, 7.6.3.1-2)
m40.SHADOW_SPACING, m40.LOS_SPACING = SPACING_M
SITES = DEN/'33_kesinti_ns3_2026-11-20/inputs/sites_K0.csv'
EXPERIA = DEN/'13_hucre_imzasi_2026-11-15/experia_cells.csv.gz'
KPI = DEN/'14_temel_s0_ve_cok_tasiyici_s2_2026-11-15/buffer_kpi_cells.csv.gz'
OUT = HERE/'hizli44.json'


def inputs():
    s = pd.read_csv(SITES)
    s['role'] = np.where(s.role == 'Evaluation', 'core', 'buffer')
    sites = m40.site_env(s[['site', 'role', 'x_m', 'y_m']])
    k = pd.read_csv(KPI)
    prb = k.groupby('site')['DL_PRB_Util_%_ERI'].mean()
    prb = prb.reindex(sites.site)
    prb_from_kpi = prb.notna()
    prb = prb.fillna(k['DL_PRB_Util_%_ERI'].mean())
    e = pd.read_csv(EXPERIA)
    n = e.groupby('FIRSTCELL').size()
    e = e[e.FIRSTCELL.isin(n[n >= m40.MIN_ROWS].index)]
    cell = e.groupby(['site', 'FIRSTCELL']).agg(rsrp=('AVG(MED_SERVINGRSRPMEDIAN)', 'mean'), sinr=('AVG(MED_SINRMEDIAN)', 'mean'))
    return sites, prb, prb_from_kpi, cell.groupby('site').mean(), e


def one(sites, prb, targets, x, seed):
    cfg = dict(m40.MAIN)
    core = sites[sites.role == 'core']
    rng = np.random.default_rng(seed*100 + 44)
    ues = m40.place(dict(zip(core.site, zip(core.x_m, core.y_m))), x, rng)
    ue_env = ues.placement_site.map(sites.set_index('site').env).to_numpy()
    loss, is_in = m40.user_loss(ue_env, cfg, np.random.default_rng(seed*100 + 51))
    m40.H_BS = H_BS
    hm.TILT, hm.H_BS, hm.H_UT = cfg['tilt'], H_BS, m40.H_UT
    sec = m40.sectors(sites, seed)
    usig = m40.SIGMA['UMa_36873']
    ues, matched = m40.best_server_dirs(ues, sites, sec, seed, ue_env, rng, usig)
    ues['extra_loss_db'] = loss
    r = m40.Model40(sec, ues, seed, ue_env, usig).rsrp_all()
    srv = r.argmax(1)
    load = sec.site.map(prb).to_numpy(float)
    sinr = sn.sinr_on(r, srv, load, cfg['f_on'])
    rs = r[np.arange(len(r)), srv]
    ms, mr = m40.site_median(sec, srv, sinr), m40.site_median(sec, srv, rs)
    ev = [s for s in core.site if s in targets.index and s in ms.index]
    d_s = pd.Series({s: ms[s] - targets.sinr[s] for s in ev})
    d_r = pd.Series({s: mr[s] - targets.rsrp[s] for s in ev})
    users = pd.DataFrame({'seed': seed, 'placement_site': ues.placement_site, 'matched': matched,
                          'distance_m': ues.placement_distance_m, 'indoor': is_in, 'o2i_db': loss.round(2),
                          'rsrp': rs.round(2), 'sinr': sinr.round(2), 'serving_site': sec.site.to_numpy()[srv]})
    res = {'seed': seed, 'sites_compared': len(ev), 'unmatched_share': float(1 - matched.mean()),
           'sinr_abs': float(d_s.abs().mean()), 'rsrp_abs': float(d_r.abs().mean()),
           'sinr_bias': float(d_s.mean()), 'rsrp_bias': float(d_r.mean()),
           'no_service_share': float((sinr < m40.NO_SERVICE_DB).mean()),
           'model_sinr_median': float(np.median(sinr)), 'model_rsrp_median': float(np.median(rs)),
           'sinr_by_site': d_s.round(2).to_dict(), 'rsrp_by_site': d_r.round(2).to_dict()}
    return res, users


def main():
    sites, prb, from_kpi, targets, x = inputs()
    print('env', sites.env.value_counts().to_dict(), '| PRB from KPI', int(from_kpi.sum()), 'of', len(sites),
          '| mean PRB', round(float(prb.mean()), 3), flush=True)
    res = {'h_bs_m': H_BS, 'prb_by_site': prb.round(4).to_dict(), 'prb_missing_sites': list(prb.index[~from_kpi]),
           'experia_sites': targets.round(2).to_dict('index'), 'draws': {}}
    allu = []
    for seed in m40.DRAWS:
        t0 = time.time()
        r, u = one(sites, prb, targets, x, seed)
        res['draws'][str(seed)] = r
        allu.append(u)
        OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
        print(seed, f'{time.time() - t0:.0f} s', {k: round(v, 2) for k, v in r.items() if isinstance(v, float)}, flush=True)
    pd.concat(allu).to_csv(HERE/'users44.csv.gz', index=False)
    d = pd.DataFrame(res['draws']).T
    summ = {k: round(float(d[k].astype(float).mean()), 2) for k in
            ['sinr_abs', 'rsrp_abs', 'sinr_bias', 'rsrp_bias', 'no_service_share', 'unmatched_share', 'model_sinr_median', 'model_rsrp_median']}
    summ['experia_rsrp_median'] = round(float(targets.rsrp.median()), 2)
    summ['experia_sinr_median'] = round(float(targets.sinr.median()), 2)
    res['summary'] = summ
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(summ, ensure_ascii=False))


if __name__ == '__main__':
    main()
