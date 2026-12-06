"""Paired moving-block bootstrap (weekly blocks of issue dates) for GBM-transport vs comparators on the airport test set."""
import sys, pathlib, numpy as np, pandas as pd
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from dataset import load; from models import GBM, CamsRaw
from sklearn.metrics import roc_auc_score, brier_score_loss, average_precision_score
from conformal import fnr_threshold
OUT=pathlib.Path(__file__).parent.parent/'results'
D=load('airport'); tr=D[D.issue<'2025-01-01']; ca=D[(D.issue>='2025-01-01')&(D.issue<'2026-01-01')]; te=D[D.issue>='2026-01-01'].copy()
P={}
for s in range(5):
    for name,m in (('GBM-transport',GBM(True,s)),('GBM-local',GBM(False,s))):
        m.fit(tr); P.setdefault(name,[]).append((m.predict(ca),m.predict(te)))
m=CamsRaw().fit(tr); P['CAMS-calibrated']=[(m.predict(ca),m.predict(te))]
pc={k:np.mean([a for a,b in v],0) for k,v in P.items()}; pt={k:np.mean([b for a,b in v],0) for k,v in P.items()}
te['week']=te.issue.dt.isocalendar().week.values; weeks=te.week.unique(); rng=np.random.default_rng(42); rows=[]
for k in (1,2):
    it=(te.lead_day==k).values; ic=(ca.lead_day==k).values; yt=te.y.values[it]; wk=te.week.values[it]
    thr={n:fnr_threshold(pc[n][ic],ca.y.values[ic],0.1) for n in pt}
    def stats(idx):
        y=yt[idx]; o={}
        for n in pt:
            p=pt[n][it][idx]; o[n]=(roc_auc_score(y,p),average_precision_score(y,p),brier_score_loss(y,p),((p>=thr[n])&(y==0)).sum()/len(y))
        return o
    base=stats(np.arange(len(yt))); B=[]
    for b in range(1000):
        sel=rng.choice(weeks,len(weeks),replace=True); idx=np.concatenate([np.where(wk==w)[0] for w in sel]); B.append(stats(idx))
    for comp in ('GBM-local','CAMS-calibrated'):
        for j,met in enumerate(('AUC','AUPRC','Brier','FA_rate_at_FNR0.1')):
            d=np.array([b['GBM-transport'][j]-b[comp][j] for b in B]); d0=base['GBM-transport'][j]-base[comp][j]
            p=2*min((d<=0).mean(),(d>=0).mean())
            rows.append(dict(lead=k,vs=comp,metric=met,diff=d0,ci_lo=np.percentile(d,2.5),ci_hi=np.percentile(d,97.5),p_boot=p))
T=pd.DataFrame(rows); T.to_csv(OUT/'airport_significance.csv',index=False); print(T.round(4).to_string())
