"""Windows: analysis of the moving-vehicle ns-3 runs of experiment 45, same rules as experiment 34 yol_analiz.py
(a 10 m road bin is 'no service' when the passing vehicles were not RRC-connected or their mean reported SINR there was
< -6.7 dB). Fast-model comparison: hizli45.json, main model, draw 42. Writes analiz45.json and yol45.png."""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
D34 = HERE.parent/'34_yol_hareketi_2026-11-21'
sys.path.insert(0, str(D34))
import yol_analiz as ya  # noqa: E402
ya.RES = HERE.parent/'42_sehir_modeli_ns3_2026-11-25'/'simulation'/'results'
ya.HERE = HERE                     # inputs/<case>_ues.csv from this experiment
NAMES = {'K0': 'kesinti yok', 'K1': '482 kapalı', 'K2': '130 kapalı'}


def main():
    plan = json.loads((HERE/'plan45.json').read_text(encoding='utf-8'))
    fast = json.loads((HERE/'hizli45.json').read_text(encoding='utf-8'))['ana_model_42']
    out = {}
    fig, axs = plt.subplots(2, 1, figsize=(11, 7))
    for case, pc in plan['cases'].items():
        route, scen = pc['route'], pc['case']
        r = pd.read_csv(D34/f'inputs/rota_{route}.csv')
        pc = dict(pc, stretch_m=r.d_along_m.iloc[-1]/pc['stretches'], target_eval_prb_mean=pc['target_core_prb_mean'])
        # yol_analiz reads the route from HERE/inputs; point it at experiment 34's copy
        (HERE/'inputs'/f'rota_{route}.csv').write_bytes((D34/f'inputs/rota_{route}.csv').read_bytes())
        res, no_srv, sinr, conn = ya.analyse(case, case, route, pc)
        prb = pd.read_csv(ya.RES/case/'prb_usage.csv').merge(pd.read_csv(ya.RES/case/'sectors.csv'))
        res['eval_prb'] = float(prb.dl_prb_utilization[prb.role == 'core'].mean())
        res['load_flag'] = abs(res['eval_prb'] - res['target_eval_prb']) > 0.05
        res['fast_model_draw42_km_no_service'] = fast[scen][f'route_{route}']['km_no_service']
        res['fast_model_draw42_longest_gap_km'] = fast[scen][f'route_{route}']['longest_gap_km']
        out[case] = res
        print(case, res, flush=True)
        ax = axs[0 if route == 'A' else 1]
        ax.plot(np.arange(len(sinr))*ya.BIN/1000, sinr.to_numpy(), lw=0.7,
                label=f'{NAMES[scen]} (servissiz {res["km_no_service"]} km)')
        ax.set_title(f'Rota {route} ({"il yolu, 130'un yanı" if route == "A" else "D240, 482'nin yanı"}): araçların gördüğü sinyal kalitesi, ns-3')
    for ax in axs:
        ax.axhline(-6.7, color='red', ls='--', lw=0.8, label='servis sınırı (−6,7 dB)')
        ax.set_xlabel('yol boyunca km'); ax.set_ylabel('sinyal kalitesi, SINR (dB)'); ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE/'yol45.png', dpi=120)
    (HERE/'analiz45.json').write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding='utf-8')


if __name__ == '__main__':
    main()
