"""Forecast verification and decision value.

Relative economic value (Richardson 2000; Murphy 1977 cost-loss model):
for a user with cost/loss ratio a = C/L and climatological base rate s,
V = (E_clim - E_fcst) / (E_clim - E_perfect), with expenses per unit L
E_clim = min(a, s), E_perfect = s*a, E_fcst = a*(H+F) + M  (H,F,M = hit, false alarm, miss frequencies).
"""
import numpy as np

def contingency(warn, obs):
    warn=np.asarray(warn,bool); obs=np.asarray(obs,bool); n=len(obs)
    H=(warn&obs).sum()/n; F=(warn&~obs).sum()/n; M=(~warn&obs).sum()/n; C=(~warn&~obs).sum()/n
    return H,F,M,C

def scores(warn, obs):
    H,F,M,C=contingency(warn,obs); eps=1e-12
    pod=H/(H+M+eps); far=F/(H+F+eps); csi=H/(H+M+F+eps); pofd=F/(F+C+eps)
    return dict(POD=pod,FAR=far,CSI=csi,POFD=pofd,HK=pod-pofd,base_rate=H+M,warn_rate=H+F)

def rev(warn, obs, a):
    H,F,M,C=contingency(warn,obs); s=H+M
    e_clim=min(a,s); e_perf=s*a; e_f=a*(H+F)+M
    return (e_clim-e_f)/(e_clim-e_perf) if e_clim>e_perf else np.nan

def rev_envelope(p, obs, a_grid, thresholds=None):
    """Max REV over probability thresholds for each user cost/loss ratio (potential value)."""
    p=np.asarray(p); thresholds=np.linspace(0,1,101) if thresholds is None else thresholds
    return np.array([np.nanmax([rev(p>=t,obs,a) for t in thresholds]) for a in a_grid])
