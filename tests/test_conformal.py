import numpy as np, sys; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__file__),'..','src'))
from conformal import fnr_threshold, split_interval
from value import rev, scores
rng=np.random.default_rng(0); cover=[]
for rep in range(300):
    y=rng.random(4000)<0.1; p=np.clip(y*0.6+rng.normal(0.25,0.2,4000),0,1)
    lam=fnr_threshold(p[:2000],y[:2000],0.1)
    yt,pt=y[2000:],p[2000:]; cover.append(np.mean(pt[yt]<lam))
print('mean test FNR (target<=0.10):',round(np.mean(cover),4))
r=rng.normal(size=5000); q=split_interval(r[:2500],0.1); print('interval coverage (target>=0.90):',round(np.mean(np.abs(r[2500:])<=q),4))
y=rng.random(1000)<0.1; print('perfect REV=1:',rev(y,y,0.05),' never-warn REV=0:',round(rev(np.zeros(1000,bool),y,0.5),3))
