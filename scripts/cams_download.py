"""CAMS global composition forecasts (00 UTC run) over the Arabian Peninsula, monthly files.
Key read from ~/.adsapirc (never committed). Leads 0-72 h every 6 h; Aug 2022 -> Nov 2026."""
import cdsapi, os, sys, pathlib, datetime as dt, calendar
W,NW=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,1)
OUT=pathlib.Path.home()/'dust-ews/data/raw/cams'; OUT.mkdir(parents=True,exist_ok=True)
cfg=dict(l.split(': ',1) for l in open(os.path.expanduser('~/.adsapirc')).read().strip().splitlines())
c=cdsapi.Client(url=cfg['url'],key=cfg['key'].strip(),quiet=True)
VARS=['dust_aerosol_optical_depth_550nm','total_aerosol_optical_depth_550nm','particulate_matter_10um','particulate_matter_2.5um',
      '10m_u_component_of_wind','10m_v_component_of_wind','2m_temperature','surface_pressure']
LEADS=[str(h) for h in range(0,73,6)]
y,m=2022,8; i=-1
while (y,m)<=(2026,11):
    f=OUT/f'cams_{y}{m:02d}.zip'
    i+=1
    if i%NW==W and not f.exists():
        last=calendar.monthrange(y,m)[1]
        c.retrieve('cams-global-atmospheric-composition-forecasts',{'variable':VARS,'date':[f'{y}-{m:02d}-01/{y}-{m:02d}-{last}'],
            'time':['00:00'],'leadtime_hour':LEADS,'type':['forecast'],'area':[35,34,12,60],'data_format':'netcdf_zip'},str(f))
        print(f.name,f.stat().st_size,flush=True)
    m+=1
    if m==13: y,m=y+1,1
print('DONE')
