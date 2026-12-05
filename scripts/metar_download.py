"""Airport METAR (visibility, present weather, wind) from Iowa Environmental Mesonet ASOS archive."""
import urllib.request, urllib.parse, pathlib, time
OUT=pathlib.Path.home()/'dust-ews/data/raw/metar'; OUT.mkdir(parents=True,exist_ok=True)
ST=['OERK','OEJN','OEDF','OEMA','OEGS','OEHL','OEAH','OEKK','OETB','OEPA','OEAB','OEGN','OEWD','OESH','OERF','OETF','OEYN','OEBH','OEKJ',
    'OKBK','OTHH','OMAA','OMDB','OBBI','OOMS']
for s in ST:
    f=OUT/f'{s}.csv'
    if f.exists() and f.stat().st_size>1000: continue
    q=urllib.parse.urlencode([('station',s),('data','vsby'),('data','wxcodes'),('data','sknt'),('data','drct'),('data','gust'),('year1',2022),('month1',8),('day1',1),('year2',2026),('month2',12),('day2',1),('tz','Etc/UTC'),('format','onlycomma'),('missing','empty'),('trace','empty'),('report_type',3),('report_type',4)])
    for a in range(5):
        try:
            with urllib.request.urlopen('https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?'+q,timeout=300) as r: data=r.read()
            break
        except Exception as e: print('retry',s,e,flush=True); time.sleep(20*(a+1))
    f.write_bytes(data); print(s,data.count(b'\n'),flush=True); time.sleep(2)
