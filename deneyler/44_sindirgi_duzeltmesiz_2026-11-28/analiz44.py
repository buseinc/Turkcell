"""Windows: compare the ns-3 runs N_K0 / N_K1 with the fast model on the same users (KURALLAR.md, ns-3 step).
No service: not RRC-connected, no samples, or mean (linear) reported SINR < -6.7 dB. Writes analiz44.json."""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
RES = HERE.parent/'42_sehir_modeli_ns3_2026-11-25'/'simulation'/'results'


def db_mean(x):
    return 10*np.log10(np.mean(10**(np.asarray(x)/10)))


def score(name, case, fast, cells):
    f = RES/name
    u = pd.read_csv(f/'ues.csv')
    rs = pd.read_csv(f/'radio_samples.csv')
    g = rs.groupby('ue_id')
    u = u.join(pd.DataFrame({'sinr': g.sinr_db.apply(db_mean), 'rsrp': g.rsrp_dbm.apply(db_mean)}), on='ue_id')
    u = u.merge(fast, on='ue_id')
    u = u[u.kind == 'user']
    ns3_nos = ((u.rrc_connected != 1) | u.sinr.isna() | (u.sinr < -6.7)).to_numpy()
    fast_nos = (u[f'{case}_cqi'] == 0).to_numpy()
    aff = u.affected_K1.to_numpy()
    sec = pd.read_csv(f/'sectors.csv')
    prb = pd.read_csv(f/'prb_usage.csv').merge(sec[['synthetic_cell_id', 'site', 'sector']], on='synthetic_cell_id')
    prb = prb.merge(cells, on=['site', 'sector'])
    core = prb.site.isin(u.home_site.unique()) & ~prb.site.isin(['SITE_000549'])
    out = {'users': int(len(u)), 'not_connected': int((u.rrc_connected != 1).sum()),
           'no_service_all': {'ns3': float(ns3_nos.mean()), 'fast': float(fast_nos.mean())},
           'no_service_agree_share': float((ns3_nos == fast_nos).mean()),
           'no_service_affected_K1': {'ns3': float(ns3_nos[aff].mean()), 'fast': float(fast_nos[aff].mean()), 'users': int(aff.sum())},
           'sinr_median': {'ns3': float(u.sinr.median()), 'fast': float(u[f'{case}_sinr'].median())},
           'rsrp_diff_median_db': float((u.rsrp - u[f'{case}_rsrp']).median()),
           'prb_mean': {'ns3': float(prb.dl_prb_utilization.mean()), 'fast': float(prb[f'fast_prb_{case}'].mean()),
                        'kpi_target': float(prb.target_prb.mean())},
           'prb_mean_abs_diff_ns3_fast': float((prb.dl_prb_utilization - prb[f'fast_prb_{case}']).abs().mean()),
           'cells_full_ns3': int((prb.dl_prb_utilization >= 0.95).sum()),
           'max_prb_ns3': float(prb.dl_prb_utilization.max()), 'core_cells': int(core.sum())}
    return out


def main():
    fast = pd.read_csv(HERE/'inputs/fast_44.csv')
    cells = pd.read_csv(HERE/'inputs/cells_44.csv')
    res = {c: score(f'N_{c}', c, fast, cells) for c in ['K0', 'K1'] if (RES/f'N_{c}'/'result.json').exists()}
    (HERE/'analiz44.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
