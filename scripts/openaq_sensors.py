import json,glob,sys
keep_loc={7673,8688,8103,309834,7479,3185012,3186714,1285339}
out=[]
for f in glob.glob('data/raw/openaq/loc_*.json'):
    for x in json.load(open(f))['results']:
        if x['country']['code'] not in ('SA','AE','KW','QA','BH','OM'): continue
        if x['provider']['name']=='Abu Dhabi' or x['id'] in keep_loc:
            for s in x['sensors']:
                if s['parameter']['name'] in ('pm10','pm25'):
                    out.append(dict(loc=x['id'],name=x['name'],provider=x['provider']['name'],lat=x['coordinates']['latitude'],lon=x['coordinates']['longitude'],sensor=s['id'],param=s['parameter']['name']))
json.dump(out,open('data/raw/openaq/sensors.json','w'),indent=1)
print(len(out))
