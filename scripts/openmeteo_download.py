"""CAMS (Open-Meteo air-quality API) + ERA5 (Open-Meteo archive) hourly series at station and dust-source points."""
import json, time, urllib.request, urllib.parse, pathlib, collections
OUT=pathlib.Path('data/raw/openmeteo'); OUT.mkdir(parents=True,exist_ok=True)
S=json.load(open('data/raw/openaq/sensors.json'))
pts=collections.OrderedDict()
for s in S: pts[f"loc{s['loc']}"]=(round(s['lat'],3),round(s['lon'],3))
pts.update({'src_RubAlKhali':(20.5,50.0),'src_Dahna':(25.5,47.5),'src_Nafud':(28.3,41.5),'src_SIraq':(31.0,46.0),'src_UAEdesert':(23.3,54.5),'src_Kuwait':(29.5,47.0)})
json.dump(pts,open(OUT/'points.json','w'),indent=1)
def get(url):
    for a in range(6):
        try:
            with urllib.request.urlopen(url,timeout=180) as r: return json.load(r)
        except Exception as e: print('retry',a,e,flush=True); time.sleep(15*(a+1))
    raise RuntimeError(url)
AQ='pm10,pm2_5,dust,aerosol_optical_depth'
WX='temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m,wind_gusts_10m,surface_pressure,precipitation,soil_moisture_0_to_7cm'
for k,(la,lo) in pts.items():
    f=OUT/f'{k}.json'
    if f.exists(): continue
    aq=get('https://air-quality-api.open-meteo.com/v1/air-quality?'+urllib.parse.urlencode(dict(latitude=la,longitude=lo,hourly=AQ,start_date='2022-08-01',end_date='2026-11-30',timezone='GMT')))
    wx=get('https://archive-api.open-meteo.com/v1/archive?'+urllib.parse.urlencode(dict(latitude=la,longitude=lo,hourly=WX,start_date='2022-08-01',end_date='2026-11-30',timezone='GMT',models='era5')))
    json.dump(dict(aq=aq['hourly'],wx=wx['hourly'],lat=la,lon=lo),open(f,'w'))
    print(k,len(aq['hourly']['time']),len(wx['hourly']['time']),flush=True); time.sleep(3)
print('DONE')
