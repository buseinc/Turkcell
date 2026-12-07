"""Windows: figure of experiment 50. Left three panels: UAV placement methods vs number of UAVs (rural 482, rural 130:
target users without service; city 16 sites: data received). Right panel: site 200 outage, real KPI vs model.
Usage: python sekil50.py   Writes sekil50.png."""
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
D47 = HERE.parent/'47_iha_kirsal_2026-12-03'
TEXT, TEXT2, GRAY = '#191919', '#666666', '#b0b0b0'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#cccccc', 'axes.labelcolor': TEXT2, 'xtick.color': TEXT2,
                     'ytick.color': TEXT2, 'axes.titlesize': 10, 'axes.titlecolor': TEXT})
# method: label, color, line style, marker
M = {'full': ('tam bilgiyle arama', '#257de0', '-', 'o'),
     'operator': ('operatör verisiyle arama', '#f47230', '-', 's'),
     'kmeans_operator': ('operatör verisiyle kümeleme', '#f47230', ':', 'v'),
     'kmeans': ('kümeleme (kullanıcı yerleri)', '#00b894', '--', '^'),
     'site': ('sahanın üstü / kalabalık sahalar', '#8e44ad', '--', 'D'),
     'random': ('rastgele', GRAY, '-', 'x')}


def curve(ax, key, xs, ys, scale=100):
    lab, col, ls, mk = M[key]
    ax.plot(xs, np.array(ys)*scale, ls=ls, marker=mk, color=col, lw=2.2 if key == 'full' else 1.6, ms=4, label=lab)


def rural(ax, r47, r50, case, title):
    o, f = r50[f'ana_model_{case}'], r47[f'ana_model_{case}']
    base = o['no_uav']['no_service_affected']
    n = [0, 1, 2, 3]
    curve(ax, 'full', n, [base] + [f['uav'][k]['best']['no_service_affected'] for k in '123'])
    curve(ax, 'operator', n, [base] + [o['operator'][k]['no_service_affected'] for k in '123'])
    curve(ax, 'kmeans_operator', n, [base] + [o['kmeans_operator'][k]['no_service_affected'] for k in '123'])
    curve(ax, 'kmeans', n, [base] + [o['kmeans_pooled'][k]['no_service_affected'] for k in '123'])
    curve(ax, 'site', n, [base] + [o['site'][k]['no_service_affected'] for k in '123'])
    curve(ax, 'random', n, [base] + [o['random'][k]['no_service_affected'] for k in '123'])
    ax.set_title(title, loc='left')
    ax.set_ylabel('kapanan sahanın kullanıcıları,\nservissiz kalan %')
    ax.set_ylim(0, None)


def city(ax, c):
    base = c['no_uav']['data_affected']
    ns = sorted(c['full_search'], key=int)
    x = [0] + [int(k) for k in ns]
    curve(ax, 'full', x, [base] + [c['full_search'][k]['data_affected'] for k in ns])
    curve(ax, 'operator', x, [base] + [c['operator'][k]['data_affected'] for k in ns])
    curve(ax, 'kmeans_operator', x, [base] + [c['kmeans_operator_120'][k]['data_affected'] for k in ns])
    curve(ax, 'kmeans', x, [base] + [c['kmeans_120'][k]['data_affected'] for k in ns])
    curve(ax, 'site', x, [base] + [c['sites_120'][k]['data_affected'] for k in ns])
    rn = sorted(c['random'], key=int)
    curve(ax, 'random', [0] + [int(k) for k in rn], [base] + [c['random'][k]['data_affected'] for k in rn])
    ax.set_title('Şehir, 16 saha kapalı (21:15)', loc='left')
    ax.set_ylabel('kapanan sahaların kullanıcıları,\naldığı veri % (normal = 100)')
    ax.set_ylim(55, 95)


def site200(ax, g):
    real, model = g['real']['by_site'], g['model']['to_site']
    norm = g['real']['site_normal_users']
    names = ['SITE_000206', 'SITE_000204', 'SITE_000224', 'SITE_000198', 'SITE_000554']
    y = np.arange(len(names))
    lo = np.array([min(real[s]['change'], real[s]['change_did']) for s in names])/norm*100
    hi = np.array([max(real[s]['change'], real[s]['change_did']) for s in names])/norm*100
    md = np.array([model.get(s, 0.0) for s in names])*100
    ax.barh(y - 0.2, hi, height=0.36, color='#257de0', label='gerçek (KPI), üst değer')
    ax.barh(y - 0.2, lo, height=0.36, color='#9cc4f0', label='gerçek (KPI), alt değer')
    ax.barh(y + 0.2, md, height=0.36, color='#f47230', label='model')
    ax.set_yticks(y, [s[-3:] for s in names])
    ax.invert_yaxis()
    ax.set_xlabel("200'ün kullanıcılarından bu sahaya geçen, %")
    ax.set_title('Saha 200 kesintisi (27 Ekim): gerçek / model', loc='left')
    ax.legend(frameon=False, fontsize=8, loc='lower right')
    ax.text(0.98, 0.35, f"komşulara geçen toplam:\ngerçek %{100*g['real']['carried_share_did']:.0f}–{100*g['real']['carried_share']:.0f}"
            f"\nmodel %{100*g['model']['carried_share']:.0f}", transform=ax.transAxes, ha='right', fontsize=8, color=TEXT)
    ax.grid(axis='x', color='#eeeeee', lw=0.6)
    ax.spines[['top', 'right']].set_visible(False)


def main():
    r47 = json.loads((D47/'hizli47.json').read_text(encoding='utf-8'))
    r50 = json.loads((HERE/'kirsal50.json').read_text(encoding='utf-8'))
    c = json.loads((HERE/'sehir50.json').read_text(encoding='utf-8'))
    g = json.loads((HERE/'gercek50.json').read_text(encoding='utf-8'))
    fig, axs = plt.subplots(1, 4, figsize=(15, 4.2), constrained_layout=True, gridspec_kw={'width_ratios': [1, 1, 1.25, 1.1]})
    rural(axs[0], r47, r50, 'K1', 'Kırsal, 482 kapalı')
    rural(axs[1], r47, r50, 'K2', 'Kırsal, 130 kapalı')
    city(axs[2], c)
    for ax in axs[:3]:
        ax.set_xlabel('İHA sayısı')
        ax.grid(color='#eeeeee', lw=0.6)
        ax.spines[['top', 'right']].set_visible(False)
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    site200(axs[3], g)
    h, lab = axs[2].get_legend_handles_labels()
    fig.legend(h, lab, loc='outside lower center', ncol=6, frameon=False, fontsize=8)
    fig.suptitle('İHA yerleşim yöntemleri ve modelin gerçek kesintiyle sınanması (hızlı model)', x=0.01, ha='left',
                 color=TEXT, fontsize=11)
    fig.savefig(HERE/'sekil50.png', dpi=170)


if __name__ == '__main__':
    main()
