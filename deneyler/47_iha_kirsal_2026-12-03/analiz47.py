"""Windows: compare the ns-3 runs N47_<case>_<n> with the fast model on the same users (KURALLAR.md, ns-3 step).
No service in ns-3 as experiment 44: not RRC-connected, no samples, or mean (linear) reported SINR < -6.7 dB.
Target users: column 'affected' of inputs/fast_ana_model_<case>.csv. Writes analiz47.json."""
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


def score(name, col, fast):
    f = RES/name
    u = pd.read_csv(f/'ues.csv')
    g = pd.read_csv(f/'radio_samples.csv').groupby('ue_id')
    u = u.join(pd.DataFrame({'sinr': g.sinr_db.apply(db_mean), 'rsrp': g.rsrp_dbm.apply(db_mean)}), on='ue_id')
    u = u.merge(fast, on='ue_id')
    u = u[u.kind == 'user']
    sec = pd.read_csv(f/'sectors.csv')
    uav_cells = set(sec.loc[sec.role == 'uav', 'synthetic_cell_id'])
    ns3 = ((u.rrc_connected != 1) | u.sinr.isna() | (u.sinr < -6.7)).to_numpy()
    fast_ns = (u[f'{col}_cqi'] == 0).to_numpy()
    aff = u.affected.to_numpy(bool)
    prb = pd.read_csv(f/'prb_usage.csv')
    return {'users': int(len(u)), 'target_users': int(aff.sum()), 'not_connected': int((u.rrc_connected != 1).sum()),
            'no_service_target': {'ns3': float(ns3[aff].mean()), 'fast': float(fast_ns[aff].mean())},
            'no_service_all': {'ns3': float(ns3.mean()), 'fast': float(fast_ns.mean())},
            'agree_all': float((ns3 == fast_ns).mean()), 'agree_target': float((ns3 == fast_ns)[aff].mean()),
            'target_on_uav_ns3': int(u.synthetic_cell_id[aff].isin(uav_cells).sum()),
            'target_on_uav_fast': int(u[f'{col}_site'][aff].astype(str).str.startswith('UAV').sum()),
            'sinr_median_target': {'ns3': float(u.sinr[aff].median()), 'fast': float(u[f'{col}_sinr'][aff].median())},
            'prb_mean_ns3': float(prb.dl_prb_utilization.mean()), 'wall_s': json.loads((f/'result.json').read_text())['wall_seconds']}


def main():
    out = {}
    for case in ['K1', 'K2']:
      for seed in [42, 7, 99]:
        sfx = '' if seed == 42 else f'_s{seed}'
        if not (HERE/f'inputs/fast_ana_model_{case}{sfx}.csv').exists():
            continue
        fast = pd.read_csv(HERE/f'inputs/fast_ana_model_{case}{sfx}.csv')
        for n in ['0', '1', '3']:
            name = f'N47_{case}_{n}{sfx}'
            if (RES/name/'result.json').exists():
                out[name] = score(name, 'none' if n == '0' else n, fast)
                print(name, out[name]['no_service_target'], 'agree', round(out[name]['agree_target'], 3), flush=True)
    (HERE/'analiz47.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main()
