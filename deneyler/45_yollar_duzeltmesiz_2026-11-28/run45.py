"""WSL: moving-vehicle ns-3 runs of experiment 45 (hazirla45.py, plan45.json). Experiment 42 scenario and private lib,
radio as experiment 44 (RMa via env, 35 m, 4/8 dB) with the rural shadow / LOS change distances 120 m / 60 m,
A3 handover. --only picks cases (comma list, run in parallel); S_A_K2 = first 3 s of Y_A_K2 (timing smoke)."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import json
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
SIM = HERE.parent/'42_sehir_modeli_ns3_2026-11-25'/'simulation'
sys.path.insert(0, str(HERE.parent/'42_sehir_modeli_ns3_2026-11-25'))
from run42 import RADIO  # noqa: E402


def radio():
    r = list(RADIO)
    for k, v in {'--enb-height': '35', '--shadow-spacing': '120', '--los-spacing': '60'}.items():
        r[r.index(k) + 1] = v
    return r + ['--handover', '1']


def cases():
    plan = json.loads((HERE/'plan45.json').read_text(encoding='utf-8'))
    c = {n: (n, HERE/f'inputs/{n}_waypoints.csv', v['duration_s']) for n, v in plan['cases'].items()}
    smoke = HERE/'inputs/S_A_K2_waypoints.csv'
    if not smoke.exists():
        lines = (HERE/'inputs/Y_A_K2_waypoints.csv').read_text(encoding='utf-8').splitlines()
        keep = [lines[0]] + [l for l in lines[1:] if float(l.split(',')[1]) <= 3.0]
        smoke.write_text('\n'.join(keep) + '\n', encoding='utf-8')
    c['S_A_K2'] = ('Y_A_K2', smoke, 3.0)
    return c


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--only', required=True)
    a.add_argument('--build', action='store_true')
    args = a.parse_args()
    (HERE/'logs').mkdir(exist_ok=True)
    C = cases()

    def one(name):
        base, wp, dur = C[name]
        if (SIM/'results'/name/'result.json').exists():
            return name
        ue = HERE/f'inputs/{base}_ues.csv'
        count = sum(1 for _ in ue.open(encoding='utf-8')) - 1
        cmd = [sys.executable, str(SIM/'run_baseline.py'), '--sites', '0', '--ues', str(count), '--duration', str(dur),
               '--sites-file', str(HERE/f'inputs/{base}_sites.csv'), '--ue-file', str(ue), '--name', name, '--traffic', '1',
               *radio(), '--waypoints', str(wp),
               # the scenario needs a site list for its moving-UE distance correction; k0 = k1 = 0 switches it off
               '--corr-sites', str(HERE/f'inputs/{base}_sites.csv'), '--corr-k0', '0', '--corr-k1', '0']
        if not args.build:
            cmd.append('--skip-build')
        print('START', name, time.strftime('%H:%M:%S'), flush=True)
        t0 = time.time()
        with (HERE/'logs'/f'{name}.log').open('w') as log:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
        print('DONE', name, f'{time.time() - t0:.0f} s', flush=True)
        return name
    names = args.only.split(',')
    with ThreadPoolExecutor(len(names)) as ex:
        list(ex.map(one, names))


if __name__ == '__main__':
    main()
