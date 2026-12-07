"""Windows: ns-3 inputs of experiment 47 (KURALLAR.md) for draw 42 of one variant: the case's site left out, the
UAV placements chosen by hizli47.py (all draws together), and the same users, losses, packet intervals and per-user
UAV LoS numbers (uav_u) as hizli47/kesinti44 (same random streams, rural spacing 120 m / 60 m).
Usage: python hazirla47.py --variant ana_model --case K2 [--seed 42]   (seed != 42: file names get _s<seed>)
Outputs: inputs/sites_<case>.csv, inputs/ues_<variant>.csv, inputs/uav_<variant>_<case>_<n>.csv (n UAVs at the best
height; also _1_h120 for one UAV at 120 m), inputs/fast_<variant>_<case>.csv (fast-model values per user and run),
plan47_<variant>_<case>.json."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hizli47 as h47  # noqa: E402
k44, h44, m40 = h47.k44, h47.h44, h47.m40



def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--variant', default='ana_model')
    ap.add_argument('--case', default='K2')
    ap.add_argument('--seed', type=int, default=42)
    a = ap.parse_args()
    SEED = a.seed
    sfx = '' if SEED == 42 else f'_s{SEED}'
    res = json.loads((HERE/'hizli47.json').read_text(encoding='utf-8'))[f'{a.variant}_{a.case}']
    (HERE/'inputs').mkdir(exist_ok=True)
    sites, _, _, _, _ = h44.inputs()
    users, prb = k44.quake_load(sites)
    data = h47.prepare(sites, users, prb, k44.sc.ta_records(), a.variant, [SEED], [a.case])[a.case][0]
    keep = {}
    k44.one(sites, users, prb, k44.sc.ta_records(), SEED, k44.VARIANTS[a.variant], keep=keep)
    allu, sec, iv, pk = keep['allu'], keep['sec'], keep['iv'], keep['pk']
    assert np.allclose(allu[['x_m', 'y_m']].to_numpy(float), data['xy'])
    rot = dict(zip(sorted(sites.site), np.random.default_rng(SEED).uniform(0, 120, len(sites))))
    s = sites[~sites.site.isin(k44.CASES[a.case])]
    pd.DataFrame({'site': s.site, 'role': s.role, 'x_m': s.x_m, 'y_m': s.y_m, 'rotation_deg': s.site.map(rot),
                  'sector_count': 3, 'carriers': 'B3'}).to_csv(HERE/f'inputs/sites_{a.case}{sfx}.csv', index=False,
                                                                lineterminator='\n', float_format='%.9f')
    pd.DataFrame({'ue_id': np.arange(len(allu)), 'x_m': allu.x_m.map(lambda v: f'{v:.9f}'),
                  'y_m': allu.y_m.map(lambda v: f'{v:.9f}'), 'z_m': '1.500000000', 'kind': allu.kind,
                  'home_site': allu.placement_site, 'env': allu.env,
                  'extra_loss_db': allu.extra_loss_db.map(lambda v: f'{v:.6f}'), 'dl_earfcn': 1651,
                  'packet_size_bytes': pk.astype(int), 'udp_interval_ms': [f'{v:.6f}' for v in iv],
                  'uav_u': [f'{v:.9f}' for v in data['u_los']]}
                 ).to_csv(HERE/f'inputs/ues_{a.variant}{sfx}.csv', index=False, lineterminator='\n')
    runs = {}
    chain = []
    for n in sorted(res['uav'], key=int):
        b = res['uav'][n]
        chain.append((b['best']['x_m'], b['best']['y_m'], b['best_height']))
        runs[f'{n}'] = list(chain)
    h1 = res['uav']['1']['by_height'].get('120')
    if h1 and res['uav']['1']['best_height'] != 120:
        runs['1_h120'] = [(h1['x_m'], h1['y_m'], 120)]
    site_of, sector_of = sec.site.to_numpy(), sec.sector.to_numpy()
    fast = pd.DataFrame({'ue_id': np.arange(len(allu)), 'kind': allu.kind, 'home_site': allu.placement_site,
                         'idle': keep['idle'], 'affected': data['aff']})
    st0 = data['case']
    fast['none_site'], fast['none_rsrp'], fast['none_sinr'], fast['none_cqi'] = site_of[st0['srv']], st0['rsrp'].round(3), st0['sinr'].round(3), st0['cqi']
    for name, uavs in runs.items():
        pd.DataFrame(uavs, columns=['x_m', 'y_m', 'z_m']).to_csv(HERE/f'inputs/uav_{a.variant}_{a.case}_{name}.csv',
                                                               index=False, lineterminator='\n', float_format='%.6f')
        cols = np.column_stack([h47.uav_rsrp(data['xy'], data['extra'], data['u_los'], np.array([[x, y]]), h)[0] for x, y, h in uavs])
        st, k = h47.evaluate(data, cols)
        lab = np.r_[site_of, [f'UAV_{i}' for i in range(k)]]
        fast[f'{name}_site'], fast[f'{name}_rsrp'] = lab[st['srv']], st['rsrp'].round(3)
        fast[f'{name}_sinr'], fast[f'{name}_cqi'] = st['sinr'].round(3), st['cqi']
        print(name, uavs, h47.metrics(data, st, k), flush=True)
    fast.to_csv(HERE/f'inputs/fast_{a.variant}_{a.case}{sfx}.csv', index=False, lineterminator='\n')
    plan = {'seed': SEED, 'variant': a.variant, 'case': a.case, 'users': int(data['is_user'].sum()),
            'load_users': int((~data['is_user']).sum()), 'runs': runs,
            'input_hashes': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((HERE/'inputs').glob('*.csv'))}}
    (HERE/f'plan47_{a.variant}_{a.case}{sfx}.json').write_text(json.dumps(plan, indent=1, ensure_ascii=False, default=float), encoding='utf-8')


if __name__ == '__main__':
    main()
