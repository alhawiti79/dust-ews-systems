"""Daily targets. Airports: dust event day = any hour with dust weather code and visibility < 5 km.
PM10 stations: daily mean from >= 18 valid hours; exceedance = daily mean > 150 ug/m3 (US EPA 24-h PM10 standard)."""
import pandas as pd, numpy as np, json, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from sites import pm10_stations
P=pathlib.Path.home()/'dust-ews/data/proc'; RAW=pathlib.Path.home()/'dust-ews/data/raw'
m=pd.read_parquet(P/'metar_hourly.parquet'); m['day']=m.t.dt.normalize()
a=m.groupby(['station','day']).agg(n_obs=('t','size'),dust5=('dust_5km','max'),dust1=('dust_1km','max'),dust_any=('dust_any','max'),vis_min=('vsby_km','min')).reset_index()
a=a[a.n_obs>=12].rename(columns={'station':'site'}); a['kind']='airport'
rows=[]
for sid,(la,lo,name) in pm10_stations().items():
    d=pd.read_json(RAW/f"openaq/sensor_{sid.split('_')[1]}.jsonl",lines=True)
    d=d.dropna(subset=['v']); d=d[(d.v>=0)&(d.v<10000)]; d['day']=pd.to_datetime(d.t).dt.tz_localize(None).dt.normalize()
    g=d.groupby('day').v.agg(['mean','size']).reset_index(); g=g[g['size']>=18]
    g['site']=sid; rows.append(g)
s=pd.concat(rows).rename(columns={'mean':'pm10_obs'}); s['exc150']=s.pm10_obs>150; s['kind']='pm10'
a.to_parquet(P/'labels_airport.parquet'); s.to_parquet(P/'labels_pm10.parquet')
print('airport days',len(a),'event rate',round(a.dust5.mean(),4)); print('pm10 days',len(s),'exc rate',round(s.exc150.mean(),4)); print(s.groupby('site').size().describe())
