"""Windows, fast model, experiment 49 side check: cell range expansion (CRE) for the UAV cells.
The same UAV placements (hizli49.json) are evaluated with a bias of B dB added to the UAV cells' RSRP for cell
selection only (signal and interference stay the real RSRP). B = 0 (main result), 6, 9 dB; UAVs on the same carrier and on their own carrier (ayri_frekans48).
Usage: python cre49.py [--json hizli49.json]   Writes cre49.json."""
from pathlib import Path
import argparse
import json
import sys

import numpy as np

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hizli49 as h49  # noqa: E402

h, h43 = h49.h, h49.h43
h42, hm, sinr_f = h43.h42, h43.hm, h43.sinr_f
BIASES = [0, 6, 9]


def state_bias(d, cols, bias):
    """h43.state with UAV cells chosen as if bias dB stronger; SINR from the real RSRP."""
    r = np.hstack([d['r_all'], cols])
    n0, n = d['r_all'].shape[1], r.shape[1]
    srv = (r + np.r_[np.zeros(n0), np.full(n - n0, float(bias))][None, :]).argmax(1)
    iv, pk, idle = d['iv'], d['pk'], d['idle']
    load = h42.cell_load(r, srv, iv, pk, n)
    rep, sched = sinr_f(r, srv, load, h42.F_ON)
    mcs, cqi = hm.mcs_from_sinr_db(sched)
    rb = hm.rb_per_packet(mcs, cqi, pk)
    demand = np.bincount(srv, weights=np.nan_to_num(rb)*1000.0/iv, minlength=n)/(hm.N_RB*1000.0)
    share = np.where(cqi > 0, np.minimum(1.0, 1.0/np.maximum(demand[srv], 1e-9)), 0.0)
    return {'srv': srv, 'load': load, 'demand': demand, 'sinr': rep, 'cqi': cqi,
            'rsrp': r[np.arange(len(r)), srv], 'share': share, 'offered': pk*8*1000.0/iv*(~idle)}, n - n0


def state_split_bias(d, cols, bias):
    """UAVs on their own carrier (as ayri_frekans48.state_split); a user camps on the UAV carrier if its best UAV
    RSRP + bias beats its best ground RSRP."""
    r = np.hstack([d['r_all'], cols])
    n0, k = d['r_all'].shape[1], cols.shape[1]
    off = np.zeros(n0 + k, bool)
    on_uav = r[:, n0:].max(1) + bias > r[:, :n0].max(1)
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
    ap.add_argument('--json', default='hizli49.json')
    a = ap.parse_args()
    res = json.loads((HERE/a.json).read_text(encoding='utf-8'))
    sites, prb, users_n, e = h.inputs()
    base = h.prepared(sites, prb, users_n, e, h49.HOUR, h.m40.DRAWS[:len(res['settings']['draws'])])
    out = {'source': a.json, 'biases_db': BIASES}
    for step, f in h49.STEPS.items():
        if step not in res or not res[step]['uav']:
            continue
        chain = [(b['best']['x_m'], b['best']['y_m'], b['best_height']) for _, b in sorted(res[step]['uav'].items(), key=lambda t: int(t[0]))]
        data = [h49.crowd(d, f, d['seed']) for d in base]
        rows = {}
        for n in range(1, len(chain) + 1):
            rows[str(n)] = {}
            cols_d = [np.column_stack([h.uav_rsrp(d, np.array([[x, y]]), hh)[0] for x, y, hh in chain[:n]]) for d in data]
            for mode, fn in [('ayni', state_bias), ('ayri', state_split_bias)]:
                for bias in BIASES:
                    recs = [h49.metrics(d, *fn(d, c, bias)) for d, c in zip(data, cols_d)]
                    rows[str(n)][f'{mode}_{bias}'] = h.mean_rec(recs)
            print(step, n, {m: (v['data_affected'], v['no_service_users'], v['users_on_uav']) for m, v in rows[str(n)].items()}, flush=True)
        out[step] = rows
        (HERE/'cre49.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main()
