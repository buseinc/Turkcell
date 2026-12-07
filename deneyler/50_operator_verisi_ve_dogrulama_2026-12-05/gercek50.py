"""Windows, experiment 50 part 4 (KURALLAR.md): what really happened when site 200 was off (27 Oct 2025, 11:15-16:30),
from the per-cell KPI (deney 09), and what the fast model predicts for the same closure.

Real: per site, RRC-connected users summed over its cells, mean over the outage slots. Change = outage day minus the mean
of the two reference Mondays (20 Oct, 3 Nov) in the same slots, corrected by the same difference in the morning before
the outage (07:00-11:00): change = (out - ref)_window - (out - ref)_morning (difference in differences).
Carried share = sum of the changes of the other sites within R km / site 200's normal users in the window.

Model: experiment 44/47 model (main variant, 10 draws), typical Monday load of 11:00-16:00 (mean of those hours),
site 200 closed. Of the users served by 200 with no outage: share that gets service from each other site, share without service.
Writes gercek50.json."""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
DEN = HERE.parent
sys.path.insert(0, str(DEN/'47_iha_kirsal_2026-12-03'))
import hizli47 as h47  # noqa: E402

k44, h44, h43, m40 = h47.k44, h47.h44, h47.h43, h47.m40
SITE = 'SITE_000200'
DAY, REFS = '2025-10-27', ('2025-10-20', '2025-11-03')
WIN = ('11:15', '16:15')        # slot start times inside the outage (11:15 ... 16:15)
PRE = ('07:00', '10:45')
R_KM = 12.0
U = 'Avg_Sim_RRC_Connected_User_Num_ERI'


def real():
    k = pd.read_csv(DEN/'09_kpi_yuk_profili_2026-11-12/kpi_cells.csv.gz', parse_dates=['DATETIME'],
                    usecols=['site', 'DATETIME', 'CELL', U, 'EUtranCell_Availability_PC_ERI'])
    k['day'] = k.DATETIME.dt.strftime('%Y-%m-%d')
    k['t'] = k.DATETIME.dt.strftime('%H:%M')
    k = k[k.day.isin((DAY,) + REFS)]
    site = k.groupby(['site', 'day', 't'])[U].sum().reset_index()

    def mean_in(a, b):
        w = site[(site.t >= a) & (site.t <= b)]
        return w.pivot_table(index='site', columns='day', values=U, aggfunc='mean')
    win, pre = mean_in(*WIN), mean_in(*PRE)
    ref_w, ref_p = win[list(REFS)].mean(1), pre[list(REFS)].mean(1)
    did = (win[DAY] - ref_w) - (pre[DAY] - ref_p)
    simple = win[DAY] - ref_w
    xy = pd.read_csv(DEN/'07_guncel_envanter_kontrolu_2026-11-12/inputs/sites_48_42.csv').set_index('site')[['x_m', 'y_m']]
    c = xy.loc[SITE].to_numpy(float)
    dist = np.hypot(xy.x_m - c[0], xy.y_m - c[1])/1e3
    avail = k[(k.site == SITE) & (k.day == DAY) & (k.t >= WIN[0]) & (k.t <= WIN[1])]['EUtranCell_Availability_PC_ERI'].mean()
    t = pd.DataFrame({'km': dist, 'normal': ref_w, 'outage_day': win[DAY], 'change': simple, 'change_did': did}).dropna()
    t = t.sort_values('km')
    near = t[(t.index != SITE) & (t.km <= R_KM)]
    # placebo: same calculation for the reference Mondays against each other (noise level of a site sum)
    noise = ((win[REFS[0]] - win[REFS[1]]) - (pre[REFS[0]] - pre[REFS[1]])).reindex(near.index)
    out = {'site_normal_users': float(ref_w[SITE]), 'site_outage_users': float(win[DAY][SITE]), 'site_availability': float(avail),
           'carried_share': float(near.change.sum()/ref_w[SITE]), 'carried_share_did': float(near.change_did.sum()/ref_w[SITE]),
           'noise_sum_did_ref_mondays': float(noise.sum()/ref_w[SITE]),
           'by_site': {s: {k2: round(float(v), 3) for k2, v in r.items()} for s, r in t.head(12).iterrows()}}
    return out


def model():
    sites, *_ = h44.inputs()
    users = pd.concat([h47.hour_load(sites, h)[0] for h in range(11, 17)], axis=1).mean(1)
    prb = pd.concat([h47.hour_load(sites, h)[1] for h in range(11, 17)], axis=1).mean(1)
    ta = k44.sc.ta_records()
    k44.CASES = {'K0': [], 'K200': [SITE]}
    sid = sites.site.to_numpy()
    recs = []
    for seed in m40.DRAWS:
        keep = {}
        k44.one(sites, users, prb, ta, seed, k44.VARIANTS['ana_model'], keep=keep)
        sec, allu, base, st = keep['sec'], keep['allu'], keep['base'], keep['K200']
        is_user = (allu.kind == 'user').to_numpy()
        csite = sec.site.to_numpy()
        aff = is_user & (csite[base['srv']] == SITE) & (base['cqi'] > 0)
        to = pd.Series(np.where(st['cqi'][aff] > 0, csite[st['srv'][aff]], 'servis yok')).value_counts()/aff.sum()
        recs.append(to.to_dict() | {'_n': int(aff.sum())})
    df = pd.DataFrame(recs).fillna(0.0)
    m = df.mean()
    return {'affected_users_mean': float(m['_n']), 'no_service_share': float(m.get('servis yok', 0.0)),
            'carried_share': float(1 - m.get('servis yok', 0.0)),
            'to_site': {s: round(float(v), 3) for s, v in m.drop(['_n', 'servis yok'], errors='ignore').sort_values(ascending=False).items() if v > 0.005},
            'model_sites': list(sid)}


def main():
    out = {'real': real()}
    print(json.dumps(out['real'], indent=1, ensure_ascii=False), flush=True)
    out['model'] = model()
    print(json.dumps({k: v for k, v in out['model'].items() if k != 'model_sites'}, indent=1, ensure_ascii=False), flush=True)
    (HERE/'gercek50.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main()
