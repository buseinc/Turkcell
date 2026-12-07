"""Windows: figure of experiment 49 (fast model, 3 draws).
Left: data the crowd receives vs number of UAVs, for each crowd step (main search, same carrier, no bias).
Right: the same UAV placements, same carrier vs own carrier, with 0 and 9 dB bias (cre49.json).
Usage: python sekil49.py   Writes sekil49.png."""
from pathlib import Path
import json
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import numpy as np  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
TEXT, TEXT2 = '#191919', '#666666'
COL = {'F15': '#00b894', 'F2': '#f47230', 'F3': '#257de0'}
LAB = {'F15': 'kalabalık ×1,5', 'F2': 'kalabalık ×2', 'F3': 'kalabalık ×3'}
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#cccccc', 'axes.labelcolor': TEXT2, 'xtick.color': TEXT2,
                     'ytick.color': TEXT2, 'axes.titlesize': 10, 'axes.titlecolor': TEXT})


def chain(r):
    return [r['no_uav']['data_affected']] + [b['best']['data_affected'] for _, b in sorted(r['uav'].items(), key=lambda t: int(t[0]))]


def main():
    res = json.loads((HERE/'hizli49.json').read_text(encoding='utf-8'))
    cre = json.loads((HERE/'cre49.json').read_text(encoding='utf-8'))
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), constrained_layout=True)
    ax = axs[0]
    for s in ['F15', 'F2', 'F3']:
        y = np.array(chain(res[s]))*100
        ax.plot(range(len(y)), y, '-o', color=COL[s], lw=2, ms=5, label=LAB[s])
        ax.annotate(LAB[s], (len(y) - 1, y[-1]), xytext=(6, 0), textcoords='offset points', fontsize=8, color=TEXT, va='center')
    ax.set_title('Kalabalığın aldığı veri (aynı frekans)', loc='left')
    ax.set_xlim(-0.3, 15)
    ax = axs[1]
    styles = [('ayni_0', 'aynı frekans', '-', 'o'), ('ayri_0', 'ayrı frekans', '--', 's'), ('ayri_9', 'ayrı frekans + 9 dB', ':', '^')]
    for s in ['F2', 'F3']:
        base = res[s]['no_uav']['data_affected']
        ns = sorted(cre[s], key=int)
        for key, lab, ls, mk in styles:
            y = np.array([base] + [cre[s][n][key]['data_affected'] for n in ns])*100
            ax.plot(range(len(y)), y, ls=ls, marker=mk, color=COL[s], lw=1.8, ms=4,
                    label=f'{LAB[s]}, {lab}')
    ax.set_title('Aynı İHA yerleri: aynı / ayrı frekans', loc='left')
    ax.legend(frameon=False, fontsize=7, loc='lower right')
    for ax in axs:
        ax.set_xlabel('İHA sayısı')
        ax.set_ylabel('istenen verinin alınan kısmı, %')
        ax.set_ylim(30, 102)
        ax.grid(color='#eeeeee', lw=0.6)
        ax.spines[['top', 'right']].set_visible(False)
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    fig.suptitle('SITE_000269 çevresinde kalabalık, kesinti yok (21:15, hızlı model, 3 çekiliş)', x=0.01, ha='left',
                 color=TEXT, fontsize=11)
    fig.savefig(HERE/'sekil49.png', dpi=170)


if __name__ == '__main__':
    main()
