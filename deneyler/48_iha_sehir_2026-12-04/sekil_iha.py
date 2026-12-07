"""Windows: figures showing the UAV results (experiments 47 and 48), draw 42, fast model.
Maps: closed site(s) users (the target users) in three states: no outage / outage, no UAV / outage + UAVs.
Curves: target users without service and (city) data received vs number of UAVs.
Usage: python sekil_iha.py [--city-json hizli48_ilk.json]
Writes sekil_iha_harita.png and sekil_iha_egri.png next to this file."""
from pathlib import Path
import argparse
import json
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402,F401
import numpy as np  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
D47 = HERE.parent/'47_iha_kirsal_2026-12-03'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(D47))
import hizli48 as h48  # noqa: E402
import hizli47 as h47  # noqa: E402

GROUND, UAV, LOW, NONE = '#b8b8b8', '#257de0', '#f2a600', '#ec4647'
TEXT, TEXT2 = '#191919', '#666666'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#cccccc', 'axes.labelcolor': TEXT2, 'xtick.color': TEXT2,
                     'ytick.color': TEXT2, 'axes.titlesize': 10, 'axes.titlecolor': TEXT})


def classes(st, aff, n0, low=None):
    """Per target user: 0 ground, 1 UAV, 2 served but < half the data, 3 no service."""
    c = np.where(st['srv'] >= n0, 1, 0)
    if low is not None:
        c = np.where(st['share'] < low, 2, c)
    return np.where(st['cqi'] == 0, 3, c)[aff]


def panel(ax, xy, cls, sites_xy, closed_xy, uavs, center, half, title, km0):
    for k, col in enumerate([GROUND, UAV, LOW, NONE]):
        m = cls == k
        if m.any():
            ax.scatter((xy[m, 0] - km0[0])/1e3, (xy[m, 1] - km0[1])/1e3, s=6, c=col, lw=0, zorder=2 + (k > 0))
    ax.scatter((sites_xy[:, 0] - km0[0])/1e3, (sites_xy[:, 1] - km0[1])/1e3, marker='^', s=22, c=TEXT, lw=0, zorder=5)
    if closed_xy is not None:
        ax.scatter((closed_xy[:, 0] - km0[0])/1e3, (closed_xy[:, 1] - km0[1])/1e3, marker='x', s=26, c=TEXT, lw=1.2, zorder=5)
    for i, (x, y, h) in enumerate(uavs):
        ax.scatter((x - km0[0])/1e3, (y - km0[1])/1e3, marker='*', s=150, c=UAV, edgecolors='white', lw=1, zorder=6)
        if len(uavs) <= 3:
            ax.annotate(f'{h:.0f} m', ((x - km0[0])/1e3, (y - km0[1])/1e3), xytext=(5, 4), textcoords='offset points',
                        fontsize=7, color=TEXT2)
    c = (center - km0)/1e3
    ax.set_xlim(c[0] - half, c[0] + half)
    ax.set_ylim(c[1] - half, c[1] + half)
    ax.set_aspect('equal')
    ax.grid(color='#eeeeee', lw=0.6)
    ax.set_title(title, loc='left')
    n = len(cls)
    ax.text(0.02, 0.02, f'servissiz: %{100*(cls == 3).mean():.0f}' + (f'   az veri: %{100*(cls == 2).mean():.0f}' if (cls == 2).any() else ''),
            transform=ax.transAxes, fontsize=8, color=TEXT, bbox=dict(fc='white', ec='none', alpha=0.85))
    return n


def rural():
    sites, *_ = h47.h44.inputs()
    users, prb = h47.k44.quake_load(sites)
    d = h47.prepare(sites, users, prb, h47.k44.sc.ta_records(), 'ana_model', [42], ['K1'])['K1'][0]
    res = json.loads((D47/'hizli47.json').read_text(encoding='utf-8'))['ana_model_K1']
    chain = [(b['best']['x_m'], b['best']['y_m'], b['best_height']) for _, b in sorted(res['uav'].items(), key=lambda t: int(t[0]))]
    cols = np.column_stack([h47.uav_rsrp(d['xy'], d['extra'], d['u_los'], np.array([[x, y]]), hh)[0] for x, y, hh in chain])
    st, k = h47.evaluate(d, cols)
    n0 = d['r_all'].shape[1]
    s482 = sites.set_index('site').loc['SITE_000482', ['x_m', 'y_m']].to_numpy(float)
    open_xy = sites.loc[sites.site != 'SITE_000482', ['x_m', 'y_m']].to_numpy(float)
    aff = d['aff']
    return dict(xy=d['xy'][aff], states=[classes(d['normal'], aff, n0), classes(d['case'], aff, n0), classes(st, aff, n0)],
                sites=sites[['x_m', 'y_m']].to_numpy(float), open=open_xy, closed=s482[None, :], uavs=chain, center=s482)


def city(path):
    sites, prb, users_n, e = h48.inputs()
    center, closed, dist = h48.closed_sites(sites)
    base = h48.prepared(sites, prb, users_n, e, 'en_kalabalik', [42])[0]
    d = h48.case_data(base, closed['K16'])
    res = json.loads((HERE/path).read_text(encoding='utf-8'))['en_kalabalik_K16']
    chain = [(b['best']['x_m'], b['best']['y_m'], b['best_height']) for _, b in sorted(res['uav'].items(), key=lambda t: int(t[0]))]
    cols = np.column_stack([h48.uav_rsrp(d, np.array([[x, y]]), hh)[0] for x, y, hh in chain])
    st, k = h48.evaluate(d, cols)
    n0 = d['r_all'].shape[1]
    s = sites.set_index('site')
    cl = s.loc[closed['K16'], ['x_m', 'y_m']].to_numpy(float)
    op = sites.loc[~sites.site.isin(closed['K16']), ['x_m', 'y_m']].to_numpy(float)
    aff = d['aff']
    return dict(xy=d['xy'][aff], states=[classes(d['base'], aff, n0, 0.5), classes(d['case'], aff, n0, 0.5),
                                         classes(st, aff, n0, 0.5)],
                open=op, closed=cl, uavs=chain, center=center)


def maps(r, c):
    fig, axs = plt.subplots(2, 3, figsize=(11, 7.6), constrained_layout=True)
    for row, (dd, half, name) in enumerate([(r, 6.5, 'Kırsal: 482 (Sındırgı) arızası'), (c, 2.2, 'Şehir: merkezde 16 saha, 15:30')]):
        km0 = dd['center']
        titles = ['Kesinti yok', 'Kesinti, İHA yok', f'Kesinti + {len(dd["uavs"])} İHA']
        for j in range(3):
            panel(axs[row, j], dd['xy'], dd['states'][j], dd['open'] if j else np.vstack([dd['open'], dd['closed']]),
                  dd['closed'] if j else None, dd['uavs'] if j == 2 else [], km0, half, titles[j], km0)
        axs[row, 0].set_ylabel(f'{name}\nkm')
    for ax in axs[1]:
        ax.set_xlabel('km')
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker='o', ls='', color=GROUND, label='yerdeki sahadan servis'),
         Line2D([], [], marker='o', ls='', color=UAV, label="İHA'dan servis"),
         Line2D([], [], marker='o', ls='', color=LOW, label='servis var, verinin yarısından azı (şehir)'),
         Line2D([], [], marker='o', ls='', color=NONE, label='servis yok'),
         Line2D([], [], marker='^', ls='', color=TEXT, label='açık saha'),
         Line2D([], [], marker='x', ls='', color=TEXT, label='kapanan saha'),
         Line2D([], [], marker='*', ls='', color=UAV, markersize=11, label='İHA (yüksekliği)')]
    fig.legend(handles=h, loc='outside lower center', ncol=4, frameon=False, fontsize=8)
    fig.suptitle('Kapanan sahaların kullanıcıları (hızlı model, çekiliş 42)', x=0.01, ha='left', color=TEXT, fontsize=11)
    fig.savefig(HERE/'sekil_iha_harita.png', dpi=170)


def curves(path):
    r47 = json.loads((D47/'hizli47.json').read_text(encoding='utf-8'))
    r48 = json.loads((HERE/path).read_text(encoding='utf-8'))
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.6), constrained_layout=True)
    series = [('Kırsal 482', r47['ana_model_K1'], '#257de0'), ('Kırsal 130', r47['ana_model_K2'], '#f47230')]
    for name, r, col in series:
        y = [r['no_uav']['no_service_affected']] + [b['best']['no_service_affected'] for _, b in sorted(r['uav'].items(), key=lambda t: int(t[0]))]
        axs[0].plot(range(len(y)), np.array(y)*100, '-o', color=col, lw=2, ms=5, label=name)
        axs[0].annotate(name, (len(y) - 1, y[-1]*100), xytext=(6, 0), textcoords='offset points', fontsize=8, color=TEXT, va='center')
    axs[0].set_title('Kırsal: servissiz kalan (deprem gecesi)', loc='left')
    for j, (hour, lab) in enumerate([('en_kalabalik', '15:30'), ('kapasite_zirvesi', '21:15')]):
        for case, col in [('K4', '#00b894'), ('K8', '#f47230'), ('K16', '#257de0')]:
            r = r48[f'{hour}_{case}']
            ys = [r['no_uav']['data_affected']] + [b['best']['data_affected'] for _, b in sorted(r['uav'].items(), key=lambda t: int(t[0]))]
            axs[1 + j].plot(range(len(ys)), np.array(ys)*100, '-o', color=col, lw=2, ms=5, label=f'{case[1:]} saha')
            dy = {'K4': 5, 'K8': -5, 'K16': 0}[case] if abs(ys[-1] - 0.97) < 0.03 else 0
            axs[1 + j].annotate(f'{case[1:]} saha', (len(ys) - 1, ys[-1]*100), xytext=(6, dy), textcoords='offset points',
                                fontsize=8, color=TEXT, va='center')
        axs[1 + j].set_title(f'Şehir {lab}: aldıkları veri (normal = %100)', loc='left')
        axs[1 + j].set_ylim(50, 102)
    axs[0].set_ylim(0, None)
    axs[0].set_ylabel('kapanan sahaların kullanıcıları, %')
    for ax in axs:
        ax.set_xlabel('İHA sayısı')
        ax.grid(color='#eeeeee', lw=0.6)
        ax.spines[['top', 'right']].set_visible(False)
        ax.set_xlim(-0.3, None)
        ax.legend(frameon=False, fontsize=8, loc='lower right' if ax is not axs[0] else 'upper right')
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    axs[2].set_xlim(-0.3, 11.5)
    fig.savefig(HERE/'sekil_iha_egri.png', dpi=170)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--city-json', default='hizli48_ilk.json')
    ap.add_argument('--only-curves', action='store_true')
    a = ap.parse_args()
    curves(a.city_json)
    if not a.only_curves:
        maps(rural(), city(a.city_json))


if __name__ == '__main__':
    main()
