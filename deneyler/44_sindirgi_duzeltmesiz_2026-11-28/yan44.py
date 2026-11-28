"""Windows: side checks of step 1 (SONUCLAR.md), added after the main result only to explain it:
no indoor/car loss, always-on 0 %. Same draws as hizli44.py. Writes yan44.json."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hizli44 as h  # noqa: E402
m40 = h.m40


def main():
    sites, prb, _, targets, x = h.inputs()
    orig = dict(m40.MAIN)
    out = {}
    for name, over in {'kayip_yok': {'loss_scale': 0.0}, 'surekli_yayin_0': {'f_on': 0.0}}.items():
        m40.MAIN.clear(); m40.MAIN.update(orig); m40.MAIN.update(over)
        d = pd.DataFrame([h.one(sites, prb, targets, x, s)[0] for s in m40.DRAWS])
        out[name] = {k: round(float(d[k].mean()), 2) for k in
                     ['sinr_abs', 'rsrp_abs', 'sinr_bias', 'rsrp_bias', 'no_service_share', 'model_rsrp_median', 'model_sinr_median']}
        print(name, out[name], flush=True)
    m40.MAIN.clear(); m40.MAIN.update(orig)
    (HERE/'yan44.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main()
