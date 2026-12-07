"""Windows, fast model, experiment 48 side question: the same UAV placements (hizli48 search, same carrier) evaluated
with the UAVs on a carrier of their own (another 20 MHz LTE carrier, same power, same air-to-ground model).
Two independent systems: a user camps on the carrier with the stronger RSRP; ground and UAV cells do not interfere
with each other; UAV cells interfere with each other. Everything else as hizli48 (3 draws).
Usage: python ayri_frekans48.py [--json hizli48.json]   Writes ayri_frekans48.json."""
from pathlib import Path
import argparse
import json
import sys

import numpy as np

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hizli48 as h  # noqa: E402

h43 = h.h43


def state_split(d, cols):
    """Fast-model state with UAV cells (cols, N x k) on their own carrier."""
    r = np.hstack([d['r_all'], cols])
    n0, k = d['r_all'].shape[1], cols.shape[1]
    off = np.r_[d['off'], np.zeros(k, bool)]
    r = np.where(off[None, :], -np.inf, r)
    on_uav = r[:, n0:].max(1) > r[:, :n0].max(1)
    out = {}
    for sub, keep in [(~on_uav, np.r_[np.ones(n0, bool), np.zeros(k, bool)]), (on_uav, np.r_[np.zeros(n0, bool), np.ones(k, bool)])]:
        if not sub.any():
            continue
        rs = np.where(keep[None, :], r[sub], -np.inf)
        st = h43.state(rs, d['iv'][sub], d['pk'][sub], off, d['idle'][sub])
        for key, v in st.items():
            if key in ('load', 'demand'):
                out[key] = out.get(key, np.zeros(n0 + k)) + np.where(keep, v, 0.0)
            else:
                if key not in out:
                    out[key] = np.zeros(len(r), dtype=v.dtype)
                out[key][sub] = v
    return out, k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default='hizli48.json')
    a = ap.parse_args()
    res = json.loads((HERE/a.json).read_text(encoding='utf-8'))
    sites, prb, users_n, e = h.inputs()
    center, closed, dist = h.closed_sites(sites)
    out = {'source': a.json}
    for hour in ['en_kalabalik', 'kapasite_zirvesi']:
        base = h.prepared(sites, prb, users_n, e, hour, h.m40.DRAWS[:len(res['settings']['draws'])])
        for case in ['K4', 'K8', 'K16']:
            key = f'{hour}_{case}'
            if key not in res:
                continue
            chain = [(b['best']['x_m'], b['best']['y_m'], b['best_height']) for _, b in sorted(res[key]['uav'].items(), key=lambda t: int(t[0]))]
            data = [h.case_data(d, closed[case]) for d in base]
            rows = {'0': {'ayni': h.mean_rec([h.metrics(d, d['case'], 0) for d in data])}}
            rows['0']['ayri'] = rows['0']['ayni']
            for n in range(1, len(chain) + 1):
                same, own = [], []
                for d in data:
                    cols = np.column_stack([h.uav_rsrp(d, np.array([[x, y]]), hh)[0] for x, y, hh in chain[:n]])
                    st, k = h.evaluate(d, cols)
                    same.append(h.metrics(d, st, k))
                    st2, k2 = state_split(d, cols)
                    own.append(h.metrics(d, st2, k2))
                rows[str(n)] = {'ayni': h.mean_rec(same), 'ayri': h.mean_rec(own)}
                print(key, n, {m: (rows[str(n)]['ayni'][m], rows[str(n)]['ayri'][m]) for m in ('no_service_affected', 'data_affected', 'data_all')}, flush=True)
            out[key] = rows
            (HERE/'ayri_frekans48.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main()
