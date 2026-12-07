"""Windows, fast model, experiment 50 part 2 addition (KURALLAR.md): fair k-means variants, rural.
  kmeans_pooled    k-means of the target users without service of all draws together -> one placement, 120 m
  kmeans_operator  weighted k-means of the operator's pseudo users predicted without service (mean model, site off) -> one placement, 120 m
Adds both to kirsal50.json."""
import json
import sys

import numpy as np
from sklearn.cluster import KMeans

import kirsal50 as k5

h47, k44, h44, m40, h42, hm = k5.h47, k5.k44, k5.h44, k5.m40, k5.h42, k5.hm


def predicted_lost(v):
    """Operator's mean-model SINR of each pseudo user with the site off; True where below the service limit."""
    p = np.where(v['off'][None, :], 0.0, 10**(v['r']/10))
    act = np.maximum(np.where(v['off'], 0.0, v['prb']), h42.F_ON)
    i_tot = p @ act
    best = p.argmax(1)
    pb = p[np.arange(len(p)), best]
    sinr = pb/(hm.NOISE_MW + hm.EVM**2*pb + i_tot - pb*act[best])
    return sinr < h47.SINR_OK


def main():
    sites, *_ = h44.inputs()
    users, prb = k44.quake_load(sites)
    ta = k44.sc.ta_records()
    res = json.loads(k5.OUT.read_text(encoding='utf-8'))
    extra = res['settings']['mean_extra_loss_db']
    data = h47.prepare(sites, users, prb, ta, 'ana_model', m40.DRAWS, ['K1', 'K2'])
    for case in ['K1', 'K2']:
        site, dd, out = h47.TARGET[case], data[case], res[f'ana_model_{case}']
        lost = np.vstack([d['xy'][d['aff'] & (d['case']['cqi'] == 0)] for d in dd])
        xs, ws = [], []
        for d in dd:
            sec = m40.sectors(sites, d['seed'])
            xy, w, r = k5.pseudo(sites, users, ta, site, sec, extra)
            v = {'r': r, 'off': sec.site.eq(site).to_numpy(), 'prb': sec.site.map(prb).to_numpy(float)}
            m = predicted_lost(v)
            xs.append(xy[m])
            ws.append(w[m])
        xo, wo = np.vstack(xs), np.concatenate(ws)
        if len(xo) < k5.NMAX:
            raise SystemExit(f'{case}: operator predicts fewer than {k5.NMAX} lost pseudo users')
        out['operator_predicted_lost_share'] = float(wo.sum()/(len(dd)*users[site]*3))
        for name, X, W in [('kmeans_pooled', lost, None), ('kmeans_operator', xo, wo)]:
            out[name] = {}
            for n in range(1, k5.NMAX + 1):
                km = KMeans(n_clusters=n, n_init=10, random_state=50).fit(X, sample_weight=W)
                pl = [(float(x), float(y), k5.H_BASE) for x, y in km.cluster_centers_]
                out[name][str(n)] = {'placement': pl, **k5.score_full(dd, [pl]*len(dd))}
            print(case, name, {n: out[name][n]['no_service_affected'] for n in out[name]}, flush=True)
        print(case, 'operator predicted lost share', round(out['operator_predicted_lost_share'], 3), flush=True)
        k5.OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding='utf-8')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
