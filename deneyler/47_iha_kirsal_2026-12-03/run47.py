"""WSL: ns-3 runs of experiment 47 (KURALLAR.md), Sındırgı main model, draw 42, quake load, inputs of hazirla47.py.
Radio as experiment 44 (tower 35 m) with the rural shadow / LoS spacing 120 m / 60 m (hizli44.SPACING_M), as the
fast model of experiments 44 and 47. 4 s, PRB counted after the first 1 s.
Run names: N47_<case>_<n>: case K1 (482 left out) or K2 (130 left out), n UAVs from plan47 (0 = no UAV).
Usage (WSL): python3 run47.py N47_K1_0 N47_K1_3 ...   Runs one after another; done runs are skipped."""
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
SIM = HERE.parent/'42_sehir_modeli_ns3_2026-11-25'/'simulation'
sys.path.insert(0, str(HERE.parent/'42_sehir_modeli_ns3_2026-11-25'))
from run42 import RADIO  # noqa: E402

RADIO = list(RADIO)
for flag, value in [('--enb-height', '35'), ('--shadow-spacing', '120'), ('--los-spacing', '60')]:
    RADIO[RADIO.index(flag) + 1] = value
INP = HERE/'inputs'
UES = INP/'ues_ana_model.csv'


def run(name):
    if (SIM/'results'/name/'result.json').exists():
        print('skip (done)', name, flush=True)
        return
    _, case, n = name.split('_')
    count = sum(1 for _ in UES.open(encoding='utf-8')) - 1
    cmd = [sys.executable, str(SIM/'run_baseline.py'), '--sites', '0', '--ues', str(count), '--duration', '4',
           '--sites-file', str(INP/f'sites_{case}.csv'), '--ue-file', str(UES), '--name', name, '--traffic', '1',
           *RADIO, '--skip-build']
    if n != '0':
        cmd += ['--uavs', str(INP/f'uav_ana_model_{case}_{n}.csv')]
    (HERE/'logs').mkdir(exist_ok=True)
    print('START', name, time.strftime('%H:%M:%S'), flush=True)
    t0 = time.time()
    with (HERE/'logs'/f'{name}.log').open('w') as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    print('DONE', name, f'{time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:]:
        run(name)
