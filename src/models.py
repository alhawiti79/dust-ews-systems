import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.linear_model import LogisticRegression
from dataset import LOCAL, flux_cols
def _X(D,cols,sites=None):
    X=D[cols].copy()
    if sites is not None:
        for s in sites: X[f's_{s}']=(D.site==s).astype(float)
    return X.fillna(-1)
class Clim:
    def fit(self,D): self.r=D.groupby(['site','month']).y.mean(); self.g=D.y.mean(); return self
    def predict(self,D): return np.array([self.r.get((s,m),self.g) for s,m in zip(D.site,D.month)])
class CamsRaw:
    cols=['duaod550_max','pm10_max']
    def fit(self,D): self.m=LogisticRegression(max_iter=1000).fit(np.log1p(D[self.cols].clip(lower=0)),D.y); return self
    def predict(self,D): return self.m.predict_proba(np.log1p(D[self.cols].clip(lower=0)))[:,1]
class Pers:
    def fit(self,D):
        self.c=Clim().fit(D); X=np.c_[D.y_prev.fillna(0),self.c.predict(D)]; self.m=LogisticRegression().fit(X,D.y); return self
    def predict(self,D): return self.m.predict_proba(np.c_[D.y_prev.fillna(0),self.c.predict(D)])[:,1]
class GBM:
    def __init__(self,transport=True,seed=0): self.transport=transport; self.seed=seed
    def cols(self,D): return LOCAL+['y_prev','doy_s','doy_c','lead_day']+(flux_cols(D) if self.transport else [])
    def fit(self,D):
        self.sites=sorted(D.site.unique()); X=_X(D,self.cols(D),self.sites)
        self.m=lgb.LGBMClassifier(n_estimators=400,learning_rate=0.03,num_leaves=15,min_child_samples=40,subsample=0.8,subsample_freq=1,
                                  colsample_bytree=0.8,reg_lambda=1.0,random_state=self.seed,verbose=-1).fit(X,D.y); return self
    def predict(self,D): return self.m.predict_proba(_X(D,self.cols(D),self.sites))[:,1]
