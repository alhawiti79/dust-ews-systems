"""Hourly dust indicators from METAR. Dust = present-weather code with DU/SA/DS/SS/BLDU/BLSA/PO (and HZ flagged separately)."""
import pandas as pd, numpy as np, pathlib, re
RAW=pathlib.Path.home()/'dust-ews/data/raw/metar'; OUT=pathlib.Path.home()/'dust-ews/data/proc'; OUT.mkdir(parents=True,exist_ok=True)
DUST=r'(?:DU|SA|DS|SS|PO)'
frames=[]
for f in sorted(RAW.glob('*.csv')):
    d=pd.read_csv(f,low_memory=False)
    if d.empty: continue
    d['t']=pd.to_datetime(d['valid']).dt.floor('h')
    d['vsby_km']=pd.to_numeric(d['vsby'],errors='coerce')*1.609
    wx=d['wxcodes'].fillna('').astype(str)
    d['dust_code']=wx.str.contains(DUST)
    d['haze']=wx.str.contains('HZ')
    d['sknt']=pd.to_numeric(d['sknt'],errors='coerce')
    h=d.groupby('t').agg(vsby_km=('vsby_km','min'),dust_code=('dust_code','max'),haze=('haze','max'),wind_kt=('sknt','max'))
    h['station']=f.stem; frames.append(h.reset_index())
m=pd.concat(frames)
m['dust_any']=m.dust_code & (m.vsby_km<10)
m['dust_5km']=m.dust_code & (m.vsby_km<5)
m['dust_1km']=m.dust_code & (m.vsby_km<1)
m.to_parquet(OUT/'metar_hourly.parquet')
s=m.groupby('station').agg(hours=('t','size'),p_dust=('dust_any','mean'),n5=('dust_5km','sum'),n1=('dust_1km','sum'))
print(s.round(4).to_string())
