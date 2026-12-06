import json, pathlib
RAW=pathlib.Path.home()/'dust-ews/data/raw'
def airports():
    out={}
    for line in open(RAW/'metar/stations.geojsonl'):
        line=line.strip()
        if not line: continue
        for f in json.loads(line)['features']:
            p=f['properties']; sid=p.get('sid') or p.get('id')
            lon,lat=f['geometry']['coordinates'][:2]
            out[sid]=(lat,lon)
    return out
def pm10_stations():
    S=json.load(open(pathlib.Path(__file__).parent.parent/'data/openaq_sensors.json'))
    return {f"pm10_{s['sensor']}":(s['lat'],s['lon'],s['name']) for s in S if s['param']=='pm10' and s['provider']=='Abu Dhabi'}
if __name__=='__main__':
    a=airports(); want=['OBBI','OEAB','OEAH','OEBH','OEDF','OEGN','OEGS','OEHL','OEJN','OEKJ','OEMA','OEPA','OERF','OERK','OESH','OETB','OETF','OEWD','OEYN','OMAA','OMDB','OOMS','OTHH']
    print({k:a.get(k) for k in want}); print(len(pm10_stations()))
