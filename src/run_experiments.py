"""Main experiment: probabilistic dust-day forecasts, risk-controlled warnings, decision value."""
import sys, json, pathlib, numpy as np, pandas as pd
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from dataset import load
from models import Clim, CamsRaw, Pers, GBM
from conformal import fnr_threshold, mondrian
from value import scores, rev, rev_envelope
from sklearn.metrics import roc_auc_score, brier_score_loss, average_precision_score
OUT=pathlib.Path(__file__).parent.parent/'results'; OUT.mkdir(exist_ok=True)
KIND=sys.argv[1] if len(sys.argv)>1 else 'airport'
SPLIT={'airport':('2025-01-01','2026-01-01'),'pm10':('2023-11-01','2024-02-01')}[KIND]
D=load(KIND); tr=D[D.issue<SPLIT[0]]; ca=D[(D.issue>=SPLIT[0])&(D.issue<SPLIT[1])]; te=D[D.issue>=SPLIT[1]]
print(KIND,'train/cal/test',len(tr),len(ca),len(te),'event rates',[round(x.y.mean(),4) for x in (tr,ca,te)],flush=True)
ALPHAS=[0.05,0.1,0.2]; A_GRID=np.round(np.linspace(0.02,0.5,25),3)
models={'Climatology':lambda s:Clim(),'Persistence':lambda s:Pers(),'CAMS-calibrated':lambda s:CamsRaw(),
        'GBM-local':lambda s:GBM(False,s),'GBM-transport':lambda s:GBM(True,s)}
SEEDS=[0,1,2,3,4]
res=[]; warn=[]; revs={}
for name,mk in models.items():
    seeds=SEEDS if name.startswith('GBM') else [0]
    for seed in seeds:
        m=mk(seed).fit(tr); pc=m.predict(ca); pt=m.predict(te)
        for k in (1,2):
            ic=(ca.lead_day==k).values; it=(te.lead_day==k).values; yc=ca.y.values[ic]; yt=te.y.values[it]; p_c=pc[ic]; p_t=pt[it]
            res.append(dict(model=name,seed=seed,lead=k,AUC=roc_auc_score(yt,p_t),AUPRC=average_precision_score(yt,p_t),Brier=brier_score_loss(yt,p_t),
                            BSS=1-brier_score_loss(yt,p_t)/brier_score_loss(yt,np.full_like(p_t,yc.mean()))))
            if seed==0: revs[(name,k)]=rev_envelope(p_t,yt,A_GRID)
            # warning rules
            ths=np.linspace(0,1,201); csi=[scores(p_c>=t,yc)['CSI'] for t in ths]
            rules={'p>=0.5':0.5,'max-CSI (cal)':ths[int(np.argmax(csi))]}
            for a in ALPHAS: rules[f'CRC FNR<={a}']=fnr_threshold(p_c,yc,a)
            for r,t in rules.items():
                s=scores(p_t>=t,yt); s.update(model=name,seed=seed,lead=k,rule=r,thr=t,miss_rate=1-s['POD'],
                    false_alarms_per_site_year=float(((p_t>=t)&(yt==0)).sum()/(te[it].site.nunique()*len(np.unique(te[it].issue))/365.25)))
                warn.append(s)
            # Mondrian (per season) CRC
            sc=ca.season.values[ic]; st=te.season.values[it]
            for a in ALPHAS:
                th=mondrian(fnr_threshold,p_c,yc,sc,a); w=np.array([p>=th.get(g,0) for p,g in zip(p_t,st)])
                s=scores(w,yt); s.update(model=name,seed=seed,lead=k,rule=f'Mondrian-CRC FNR<={a}',thr=np.nan,miss_rate=1-s['POD'],
                    false_alarms_per_site_year=float((w&(yt==0)).sum()/(te[it].site.nunique()*len(np.unique(te[it].issue))/365.25)))
                warn.append(s)
    print('done',name,flush=True)
R=pd.DataFrame(res); W=pd.DataFrame(warn)
R.to_csv(OUT/f'{KIND}_prob_scores.csv',index=False); W.to_csv(OUT/f'{KIND}_warnings.csv',index=False)
pd.DataFrame({f'{n}|lead{k}':v for (n,k),v in revs.items()},index=A_GRID).to_csv(OUT/f'{KIND}_rev_envelope.csv')
print(R.groupby(['model','lead'])[['AUC','AUPRC','Brier','BSS']].mean().round(4).to_string())
print(W[W.model=='GBM-transport'].groupby(['lead','rule'])[['miss_rate','FAR','CSI','warn_rate','false_alarms_per_site_year']].mean().round(3).to_string())
