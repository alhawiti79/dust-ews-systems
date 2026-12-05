"""Split conformal tools for warnings and intervals.

- crc_threshold: Conformal Risk Control (Angelopoulos et al., ICLR 2024) for a monotone
  loss. For warnings, loss_i(lam) = 1[event_i and p_i < lam] (a missed event); choosing
  the largest lam with (n/(n+1)) * mean(loss) + B/(n+1) <= alpha guarantees
  E[missed-event loss] <= alpha on exchangeable test data. Here the risk is the
  per-day miss indicator, so the target is P(event and no warning) <= alpha; the
  event-conditional version (false-negative rate) is obtained by calibrating on event days only.
- mondrian: same, calibrated separately per group (e.g. season or regime).
- split_interval / cqr_interval: residual and conformalised-quantile intervals.
"""
import numpy as np

def crc_threshold(p_cal, y_cal, alpha, B=1.0, grid=None):
    p_cal=np.asarray(p_cal,float); y_cal=np.asarray(y_cal).astype(bool)
    n=len(p_cal)
    if grid is None: grid=np.unique(np.concatenate([[0.0],p_cal,[1.0+1e-9]]))
    best=0.0
    for lam in np.sort(grid):           # loss is non-decreasing in lam
        risk=(n/(n+1))*np.mean(y_cal & (p_cal<lam)) + B/(n+1)
        if risk<=alpha: best=lam
        else: break
    return best

def fnr_threshold(p_cal, y_cal, alpha):
    """Event-conditional CRC: guarantees false-negative rate <= alpha (calibrated on events)."""
    p=np.asarray(p_cal)[np.asarray(y_cal).astype(bool)]
    return crc_threshold(p, np.ones_like(p,bool), alpha)

def mondrian(fn, p_cal, y_cal, g_cal, alpha):
    return {g: fn(np.asarray(p_cal)[np.asarray(g_cal)==g], np.asarray(y_cal)[np.asarray(g_cal)==g], alpha) for g in np.unique(g_cal)}

def split_interval(res_cal, alpha):
    r=np.sort(np.abs(res_cal)); n=len(r); k=int(np.ceil((n+1)*(1-alpha)))-1
    return r[min(k,n-1)]

def cqr_interval(lo_cal, hi_cal, y_cal, alpha):
    s=np.maximum(np.asarray(lo_cal)-y_cal, np.asarray(y_cal)-hi_cal)
    s=np.sort(s); n=len(s); k=int(np.ceil((n+1)*(1-alpha)))-1
    return s[min(k,n-1)]
