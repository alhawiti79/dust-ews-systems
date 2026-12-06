import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, pathlib
R=pathlib.Path(__file__).parent.parent/'results'; F=pathlib.Path(__file__).parent.parent/'figures'; F.mkdir(exist_ok=True)
C={'Climatology':'#257de0','CAMS-calibrated':'#f47230','GBM-local':'#00b894','GBM-transport':'#f2a600'}
MK={'Climatology':'o','CAMS-calibrated':'s','GBM-local':'^','GBM-transport':'D'}
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#666666','axes.labelcolor':'#191919',
    'xtick.color':'#666666','ytick.color':'#666666','axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':0.6,'lines.linewidth':2})
# Fig 2: relative economic value
E=pd.read_csv(R/'airport_rev_envelope.csv',index_col=0)
fig,axs=plt.subplots(1,2,figsize=(7.2,3.0),sharey=True)
for ax,k in zip(axs,(1,2)):
    for m in C:
        y=E[f'{m}|lead{k}'].clip(lower=0); ax.plot(E.index,y,color=C[m],marker=MK[m],ms=3.5,markevery=2,label=m)
    ax.set_title(f'Lead day {k}',fontsize=9,color='#191919'); ax.set_xlabel('User cost/loss ratio C/L')
axs[0].set_ylabel('Potential relative economic value'); axs[0].legend(frameon=False,fontsize=7,loc='upper right')
fig.tight_layout(); fig.savefig(F/'fig_rev.png',dpi=300); plt.close(fig)
# Fig 3: price of the guarantee and achieved miss rate
W=pd.read_csv(R/'airport_warnings.csv'); W=W[W.rule.str.startswith('CRC')]; W['alpha']=W.rule.str.extract(r'<=([0-9.]+)').astype(float)
G=W.groupby(['model','lead','alpha'])[['miss_rate','false_alarms_per_site_year']].mean().reset_index()
fig,axs=plt.subplots(1,2,figsize=(7.2,3.0))
for m in C:
    g=G[(G.model==m)&(G.lead==1)]
    axs[0].plot(g.alpha,g.miss_rate,color=C[m],marker=MK[m],ms=5,label=m)
    axs[1].plot(g.alpha,g.false_alarms_per_site_year,color=C[m],marker=MK[m],ms=5,label=m)
axs[0].plot([0.03,0.22],[0.03,0.22],ls='--',color='#666666',lw=1); axs[0].text(0.15,0.165,'realised = target',fontsize=7,color='#666666',rotation=33,ha='center')
axs[0].set_xlabel('Guaranteed miss-rate level α'); axs[0].set_ylabel('Realised miss rate, 2026 test'); axs[0].set_title('Guarantee holds',fontsize=9)
axs[1].set_xlabel('Guaranteed miss-rate level α'); axs[1].set_ylabel('False-alarm days per airport-year'); axs[1].set_title('Price of the guarantee',fontsize=9)
axs[1].legend(frameon=False,fontsize=7); fig.tight_layout(); fig.savefig(F/'fig_guarantee.png',dpi=300); plt.close(fig)
# Fig 4: leave-one-airport-out miss rate per site
L=pd.read_csv(R/'airport_loso.csv'); L=L[(L.model=='GBM-transport')&(L.lead==1)].sort_values('miss')
fig,ax=plt.subplots(figsize=(7.2,2.8)); ax.bar(L.site,L.miss,color='#f2a600',width=0.7)
ax.axhline(0.1,ls='--',color='#191919',lw=1); ax.text(-0.4,0.11,'target α = 0.10',ha='left',fontsize=7)
ax.set_ylabel('Miss rate at held-out airport'); ax.tick_params(axis='x',rotation=60,labelsize=7); ax.grid(axis='x',visible=False)
fig.tight_layout(); fig.savefig(F/'fig_loso.png',dpi=300); plt.close(fig)
print('ok')
