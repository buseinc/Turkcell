"""Windows: ns-3 inputs for KURALLAR.md ns-3 step: Sındırgı K0 (no outage) and K1 (482 removed), main model, draw 42.
Same users, losses and packet intervals as kesinti44.py (same random streams; checked against kesinti44.json).
Outputs: inputs/sites_K0.csv, inputs/sites_K1.csv, inputs/ues_44.csv, inputs/fast_44.csv (fast-model values per user
for K0 and K1), plan44.json."""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kesinti44 as k44  # noqa: E402
h44, m40, sc = k44.h44, k44.m40, k44.sc

SEED = 42
NS3_CASES = {'K0': [], 'K1': ['SITE_000482']}


def main():
    # the ns-3 runs N_K0/N_K1 were set up with 50 m / 50 m (before the change to the rural standard values);
    # these inputs are kept as they are so that ns-3 and the fast model are compared with the same settings
    m40.SHADOW_SPACING, m40.LOS_SPACING = 50.0, 50.0
    (HERE/'inputs').mkdir(exist_ok=True)
    sites, _, _, _, _ = h44.inputs()
    users, prb = k44.quake_load(sites)
    keep = {}
    out = k44.one(sites, users, prb, sc.ta_records(), SEED, 1.0, keep)
    print('no service, all users (fast, 50 m):', {c: round(v['no_service_all'], 4) for c, v in out['cases'].items()}, flush=True)
    allu, sec, iv, pk = keep['allu'], keep['sec'], keep['iv'], keep['pk']
    rot = dict(zip(sorted(sites.site), np.random.default_rng(SEED).uniform(0, 120, len(sites))))
    for name, closed in NS3_CASES.items():
        s = sites[~sites.site.isin(closed)]
        pd.DataFrame({'site': s.site, 'role': s.role, 'x_m': s.x_m, 'y_m': s.y_m, 'rotation_deg': s.site.map(rot),
                      'sector_count': 3, 'carriers': 'B3'}).to_csv(HERE/f'inputs/sites_{name}.csv', index=False,
                                                                    lineterminator='\n', float_format='%.9f')
    pd.DataFrame({'ue_id': np.arange(len(allu)), 'x_m': allu.x_m.map(lambda v: f'{v:.9f}'),
                  'y_m': allu.y_m.map(lambda v: f'{v:.9f}'), 'z_m': '1.500000000', 'kind': allu.kind,
                  'home_site': allu.placement_site, 'env': allu.env,
                  'extra_loss_db': allu.extra_loss_db.map(lambda v: f'{v:.6f}'), 'dl_earfcn': 1651,
                  'packet_size_bytes': pk.astype(int), 'udp_interval_ms': [f'{v:.6f}' for v in iv]}
                 ).to_csv(HERE/'inputs/ues_44.csv', index=False, lineterminator='\n')
    site_of, sector_of = sec.site.to_numpy(), sec.sector.to_numpy()
    fast = pd.DataFrame({'ue_id': np.arange(len(allu)), 'kind': allu.kind, 'home_site': allu.placement_site,
                         'idle': keep['idle'], 'affected_K1': (allu.kind == 'user').to_numpy() & (site_of[keep['base']['srv']] == 'SITE_000482')})
    for c in NS3_CASES:
        st = keep[c]
        fast[f'{c}_site'], fast[f'{c}_sector'] = site_of[st['srv']], sector_of[st['srv']]
        fast[f'{c}_rsrp'], fast[f'{c}_sinr'], fast[f'{c}_cqi'] = st['rsrp'].round(3), st['sinr'].round(3), st['cqi']
    fast.to_csv(HERE/'inputs/fast_44.csv', index=False, lineterminator='\n')
    cells = pd.DataFrame({'site': site_of, 'sector': sector_of, 'target_prb': keep['target'],
                          'fast_prb_K0': keep['K0']['load'], 'fast_prb_K1': keep['K1']['load']})
    cells.to_csv(HERE/'inputs/cells_44.csv', index=False, lineterminator='\n', float_format='%.6f')
    plan = {'seed': SEED, 'users': out['users'], 'load_users': out['load_users'], 'idle_users': out['idle_users'],
            'tuning_max_prb_error': out['tuning_max_prb_error'], 'fast': out['cases'],
            'packets_per_second_total': float((1000.0/iv).sum()), 'max_packet_bytes': int(pk.max()),
            'input_hashes': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((HERE/'inputs').glob('*.csv'))}}
    (HERE/'plan44.json').write_text(json.dumps(plan, indent=1, ensure_ascii=False, default=float), encoding='utf-8')
    print(json.dumps({k: v for k, v in plan.items() if k not in ('input_hashes', 'fast')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
