"""Windows, fast model, experiment 51 (KURALLAR.md): fast service map of the city outage.

Per draw and outage stage the ground network without UAVs is frozen (serving cell, own signal, interference from the
ground cells at their PRB loads, sampled over 100 RB positions as in sindirgi_f.sinr_f). A UAV placement is then scored by
adding the UAV signals (precomputed per user, candidate point and height), solving only the UAV cell loads, and
recomputing every user's SINR, CQI and data share. Ground loads stay at the no-UAV state (the one simplification).

Functions used by kontrol51.py; `freeze` builds the per-stage state, `score` evaluates one placement."""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'48_iha_sehir_2026-12-04'))
import hizli48 as h48  # noqa: E402

h43, h42, hm = h48.h43, h48.h42, h48.hm
SAMPLES = 100
X = (np.arange(SAMPLES) + 0.5)/SAMPLES
UAV_ITERS = 8
REL = 1e-3          # UAV interference below 0.1 % of noise + ground interference is ignored (< 0.005 dB)


def freeze(d, ground_load=None):
    """Frozen ground state of one draw and stage (d from hizli48.case_data). ground_load: optional PRB loads to use."""
    st = d['case']
    load = st['load'] if ground_load is None else ground_load
    p = np.where(d['off'][None, :], 0.0, 10**(d['r_all']/10))
    srv = st['srv']
    u = np.arange(len(p))
    act = h42.F_ON + (1 - h42.F_ON)*(X[:, None] < load[None, :])           # samples x cells
    i_all = p @ act.T                                                       # users x samples
    s_g = p[u, srv]
    i_excl = i_all - s_g[:, None]*act[:, srv].T
    own_g = X[None, :] < np.maximum(load[srv], hm.RBG/hm.N_RB)[:, None]
    mcs0, cqi0 = hm.mcs_from_sinr_db(_sched_db(s_g, i_excl, own_g))
    return {'d': d, 'srv': srv, 's_g': s_g, 'i_all': i_all, 'i_excl': i_excl, 'load': load, 'own_g': own_g,
            'n_cells': p.shape[1], 'floor': hm.NOISE_MW + i_excl.min(1), 'cqi0': cqi0,
            'rb0': np.nan_to_num(hm.rb_per_packet(mcs0, cqi0, d['pk']))}


def _sched_db(s, interf, own):
    db = 10*np.log10(s[:, None]/(hm.NOISE_MW + hm.EVM**2*s[:, None] + interf))
    return (db*own).sum(1)/own.sum(1)


def score(f, cols):
    """cols: k x N UAV RSRP (dBm). Returns the hizli43.state-like dict and k.
    Only users the UAVs touch are recomputed: those on a UAV, and ground users whose added UAV interference is at least
    REL of their noise + ground interference (others keep the frozen no-UAV values)."""
    d = f['d']
    iv, pk, idle = d['iv'], d['pk'], d['idle']
    pps = 1000.0/iv
    pu = 10**(np.atleast_2d(cols)/10)                                      # k x N
    k = pu.shape[0]
    best = pu.argmax(0)
    pmax = pu[best, np.arange(pu.shape[1])]
    on_uav = pmax > f['s_g']
    touch = ~on_uav & (pu.sum(0) >= REL*f['floor'])
    iu_idx, tg_idx = np.flatnonzero(on_uav), np.flatnonzero(touch)
    b_u, pm_u, pu_u = best[iu_idx], pmax[iu_idx], pu[:, iu_idx]
    i_u = f['i_all'][iu_idx]
    rb = f['rb0'].copy()
    cqi = f['cqi0'].copy()
    lu = np.full(k, 0.5)
    for _ in range(UAV_ITERS):
        act_u = h42.F_ON + (1 - h42.F_ON)*(X[:, None] < lu[None, :])      # samples x k
        iu_o = pu_u.T @ act_u.T - pm_u[:, None]*act_u[:, b_u].T
        own_u = X[None, :] < np.maximum(lu[b_u], hm.RBG/hm.N_RB)[:, None]
        m_u, c_u = hm.mcs_from_sinr_db(_sched_db(pm_u, i_u + iu_o, own_u))
        rb_u = np.nan_to_num(hm.rb_per_packet(m_u, c_u, pk[iu_idx]))
        new = np.minimum(np.bincount(b_u, weights=rb_u*pps[iu_idx], minlength=k)/(hm.N_RB*1000.0), 1.0)
        done = np.max(np.abs(new - lu)) < 1e-4 if k else True
        lu = new if done else 0.5*lu + 0.5*new
        if done:
            break
    rb[iu_idx], cqi[iu_idx] = rb_u, c_u
    if len(tg_idx):
        act_u = h42.F_ON + (1 - h42.F_ON)*(X[:, None] < lu[None, :])
        sched = _sched_db(f['s_g'][tg_idx], f['i_excl'][tg_idx] + pu[:, tg_idx].T @ act_u.T, f['own_g'][tg_idx])
        m_g, c_g = hm.mcs_from_sinr_db(sched)
        rb[tg_idx], cqi[tg_idx] = np.nan_to_num(hm.rb_per_packet(m_g, c_g, pk[tg_idx])), c_g
    n0 = f['n_cells']
    srv = np.where(on_uav, n0 + best, f['srv'])
    demand = np.bincount(srv, weights=rb*1000.0/iv, minlength=n0 + k)/(hm.N_RB*1000.0)
    share = np.where(cqi > 0, np.minimum(1.0, 1.0/np.maximum(demand[srv], 1e-9)), 0.0)
    return {'srv': srv, 'load': np.r_[f['load'], lu], 'demand': demand, 'cqi': cqi, 'share': share,
            'offered': pk*8*1000.0/iv*(~idle)}, k
