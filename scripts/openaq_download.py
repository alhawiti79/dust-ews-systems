"""Download hourly OpenAQ v3 data for sensors in sensors.json. Key read from ~/.openaq_key."""
import json, os, time, urllib.request, urllib.parse, pathlib
KEY=open(os.path.expanduser('~/.openaq_key')).read().strip()
OUT=pathlib.Path('data/raw/openaq'); sensors=json.load(open(OUT/'sensors.json'))
def get(url):
    for a in range(6):
        try:
            req=urllib.request.Request(url,headers={'X-API-Key':KEY})
            with urllib.request.urlopen(req,timeout=120) as r: return json.load(r)
        except Exception as e:
            print('retry',a,e,flush=True); time.sleep(10*(a+1))
    raise RuntimeError(url)
for s in sensors:
    f=OUT/f"sensor_{s['sensor']}.jsonl"
    if f.exists(): continue
    rows=[]
    import datetime as dt
    m=dt.date(2022,8,1)
    while m<dt.date(2026,12,1):
        n=(m.replace(day=28)+dt.timedelta(days=4)).replace(day=1)
        q=urllib.parse.urlencode(dict(datetime_from=f'{m}T00:00:00Z',datetime_to=f'{n}T00:00:00Z',limit=1000))
        d=get(f"https://api.openaq.org/v3/sensors/{s['sensor']}/hours?{q}")
        res=d.get('results',[])
        rows+= [dict(t=r['period']['datetimeFrom']['utc'],v=r['value'],cov=(r.get('coverage') or {}).get('percentComplete')) for r in res]
        time.sleep(1.05); m=n
    with open(f,'w') as fh:
        for r in rows: fh.write(json.dumps(r)+'\n')
    print(s['sensor'],s['name'],s['param'],len(rows),flush=True)
print('DONE')
