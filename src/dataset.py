import pandas as pd, numpy as np, pathlib
P=pathlib.Path.home()/'dust-ews/data/proc'
def load(kind='airport'):
    F=pd.concat([pd.read_parquet(f) for f in sorted((P/'cams_feats').glob('*.parquet'))])
    if kind=='airport':
        L=pd.read_parquet(P/'labels_airport.parquet')[['site','day','dust5','dust_any','vis_min']].rename(columns={'dust5':'y'})
    else:
        L=pd.read_parquet(P/'labels_pm10.parquet')[['site','day','exc150','pm10_obs']].rename(columns={'exc150':'y'})
    F=F[F.site.isin(L.site.unique())].copy()
    F['day']=F.issue+pd.to_timedelta(F.lead_day,'D')
    D=F.merge(L,on=['site','day'],how='inner')
    prev=L[['site','day','y']].rename(columns={'y':'y_prev'}); prev['day']=prev.day+pd.Timedelta(days=1)  # obs on issue-1
    prev=prev.rename(columns={'day':'issue'})
    D=D.merge(prev,on=['site','issue'],how='left')
    D['y']=D.y.astype(int); D['y_prev']=D.y_prev.astype(float)
    D['doy_s']=np.sin(2*np.pi*D.day.dt.dayofyear/365.25); D['doy_c']=np.cos(2*np.pi*D.day.dt.dayofyear/365.25)
    D['month']=D.day.dt.month
    D['season']=D.month.map(lambda m:'MAM' if m in(3,4,5) else 'JJA' if m in(6,7,8) else 'SON' if m in(9,10,11) else 'DJF')
    return D.sort_values(['issue','site']).reset_index(drop=True)
LOCAL=['duaod550_mean','duaod550_max','aod550_mean','aod550_max','pm10_mean','pm10_max','pm2p5_mean','u10_mean','v10_mean','ws_mean','t2m_mean','t2m_max']
def flux_cols(D): return [c for c in D.columns if c.startswith('flux_')]
if __name__=='__main__':
    D=load(); print(D.shape, D.y.mean(), D.y_prev.isna().mean()); print(D.groupby('lead_day').y.mean())
