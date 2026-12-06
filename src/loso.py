"""Leave-one-airport-out: train and calibrate on 22 airports, test on the held-out one (2026). No site indicators."""
import sys, pathlib, numpy as np, pandas as pd
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from dataset import load; import models
from models import GBM
from conformal import fnr_threshold
from sklearn.metrics import roc_auc_score
OUT=pathlib.Path(__file__).parent.parent/'results'
D=load('airport'); rows=[]
class GBMns(GBM):
    def fit(self,D):
        import lightgbm as lgb; self.sites=[]; X=models._X(D,self.cols(D),None)
        self.m=lgb.LGBMClassifier(n_estimators=400,learning_rate=0.03,num_leaves=15,min_child_samples=40,subsample=0.8,subsample_freq=1,colsample_bytree=0.8,random_state=self.seed,verbose=-1).fit(X,D.y); return self
    def predict(self,D): return self.m.predict_proba(models._X(D,self.cols(D),None))[:,1]
for s in sorted(D.site.unique()):
    o=D[D.site!=s]; h=D[D.site==s]
    tr=o[o.issue<'2025-01-01']; ca=o[(o.issue>='2025-01-01')&(o.issue<'2026-01-01')]; te=h[h.issue>='2026-01-01']
    if te.y.sum()<3: continue
    for name,tp in (('GBM-transport',True),('GBM-local',False)):
        m=GBMns(tp,0).fit(tr); pc=m.predict(ca); pt=m.predict(te)
        for k in (1,2):
            ic=(ca.lead_day==k).values; it=(te.lead_day==k).values; yt=te.y.values[it]; p=pt[it]
            if yt.sum()<2: continue
            th=fnr_threshold(pc[ic],ca.y.values[ic],0.1)
            rows.append(dict(site=s,model=name,lead=k,events=int(yt.sum()),AUC=roc_auc_score(yt,p),miss=float(((p<th)&(yt==1)).sum()/yt.sum()),warn_rate=float((p>=th).mean())))
    print(s,flush=True)
T=pd.DataFrame(rows); T.to_csv(OUT/'airport_loso.csv',index=False)
print(T.groupby(['model','lead'])[['AUC','miss','warn_rate']].agg(['mean','median']).round(3).to_string())
ev=T.groupby(['model','lead']).apply(lambda g:(g.miss*g.events).sum()/g.events.sum()).round(3); print('pooled miss rate\n',ev)
