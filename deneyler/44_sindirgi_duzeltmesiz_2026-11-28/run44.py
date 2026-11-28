"""WSL: ns-3 runs of experiment 44 (KURALLAR.md), Sındırgı main model, draw 42, 27 Oct quake load.
N_K0: no outage. N_K1: 482 left out. 4 s, PRB counted after the first 1 s (scenario default prbWarmup).
Uses experiment 42's scenario and private lib; radio as experiment 42 except tower 35 m. --only picks cases."""
from pathlib import Path
import argparse
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
SIM = HERE.parent/'42_sehir_modeli_ns3_2026-11-25'/'simulation'
sys.path.insert(0, str(HERE.parent/'42_sehir_modeli_ns3_2026-11-25'))
from run42 import RADIO  # noqa: E402

i = RADIO.index('--enb-height')
RADIO = RADIO[:i + 1] + ['35'] + RADIO[i + 2:]
UES = HERE/'inputs/ues_44.csv'
CASES = {'N_K0': (HERE/'inputs/sites_K0.csv', 4.0), 'N_K1': (HERE/'inputs/sites_K1.csv', 4.0)}


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--only', required=True)
    args = a.parse_args()
    (HERE/'logs').mkdir(exist_ok=True)
    name = args.only
    if (SIM/'results'/name/'result.json').exists():
        print('skip (done)', name)
        return
    sites, dur = CASES[name]
    count = sum(1 for _ in UES.open(encoding='utf-8')) - 1
    cmd = [sys.executable, str(SIM/'run_baseline.py'), '--sites', '0', '--ues', str(count), '--duration', str(dur),
           '--sites-file', str(sites), '--ue-file', str(UES), '--name', name, '--traffic', '1', *RADIO, '--skip-build']
    print('START', name, time.strftime('%H:%M:%S'), flush=True)
    t0 = time.time()
    with (HERE/'logs'/f'{name}.log').open('w') as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    print('DONE', name, f'{time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    main()
