"""Extract site-level and wind-aligned upwind-transport features from monthly CAMS forecast files.

For issue day D (00 UTC run) and target day D+k (k=1,2) the local features are mean/max over
leads 24k..24(k+1) h at the site's grid cell. Transport features follow a discretised advection
term: for source cell j and site i, w_ij = max(0, u_j . r_ji) / d_ij (u_j: 10 m wind at j,
r_ji: unit vector j->i, d_ij: distance), summed over cells in distance rings, applied to dust AOD.
"""
import xarray as xr, numpy as np, pandas as pd, zipfile, pathlib, sys, tempfile
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from sites import airports, pm10_stations
RAW=pathlib.Path.home()/'dust-ews/data/raw/cams'; OUT=pathlib.Path.home()/'dust-ews/data/proc/cams_feats'; OUT.mkdir(parents=True,exist_ok=True)
AIR=['OBBI','OEAB','OEAH','OEBH','OEDF','OEGN','OEGS','OEHL','OEJN','OEKJ','OEMA','OEPA','OERF','OERK','OESH','OETB','OETF','OEWD','OEYN','OMAA','OMDB','OOMS','OTHH']
a=airports(); SITES={k:a[k] for k in AIR}; SITES.update({k:(v[0],v[1]) for k,v in pm10_stations().items()})
RINGS=[(0,250),(250,600),(600,1200)]
def geom(lat,lon,LAT,LON):
    R=6371.0; la1,lo1=np.radians(lat),np.radians(lon); la2,lo2=np.radians(LAT),np.radians(LON)
    # local tangent-plane vector from source cell (j) to site (i), km
    dx=R*np.cos((la1+la2)/2)*(lo1-lo2); dy=R*(la1-la2); d=np.hypot(dx,dy)+1e-6
    return dx/d, dy/d, d
def process(zf):
    with tempfile.TemporaryDirectory() as td:
        zipfile.ZipFile(zf).extractall(td); ds=xr.open_dataset(pathlib.Path(td)/'data_sfc.nc').load()
    lat=ds.latitude.values; lon=ds.longitude.values; LON,LAT=np.meshgrid(lon,lat)
    fp=(ds.forecast_period.values/np.timedelta64(1,'h')).astype(int)
    rows=[]
    for sid,(sl,so) in SITES.items():
        iy=np.abs(lat-sl).argmin(); ix=np.abs(lon-so).argmin()
        ex,ey,d=geom(sl,so,LAT,LON)
        for ti,t0 in enumerate(ds.forecast_reference_time.values):
            for k in (1,2):
                sel=(fp>=24*k)&(fp<=24*(k+1)); r=dict(site=sid,issue=pd.Timestamp(t0).normalize(),lead_day=k)
                for v in ('duaod550','aod550','pm10','pm2p5','u10','v10','t2m'):
                    x=ds[v].values[sel,ti,iy,ix]; r[f'{v}_mean']=float(x.mean()); r[f'{v}_max']=float(x.max())
                r['pm10_mean']*=1e9; r['pm10_max']*=1e9; r['pm2p5_mean']*=1e9; r['pm2p5_max']*=1e9  # kg m-3 -> ug m-3
                r['ws_mean']=float(np.hypot(ds.u10.values[sel,ti,iy,ix],ds.v10.values[sel,ti,iy,ix]).mean())
                # transport: upstream dust at leads (24k-24 .. 24k) arriving during target day
                for L in (24*k-24,24*k-12,24*k):
                    li=np.where(fp==L)[0][0]
                    u=ds.u10.values[li,ti]; vv=ds.v10.values[li,ti]; du=ds.duaod550.values[li,ti]
                    w=np.maximum(0,u*ex+vv*ey)/d
                    for (a0,a1) in RINGS:
                        m=(d>a0)&(d<=a1); r[f'flux_L{L-24*k+24}_r{a1}']=float((w*du)[m].sum())
                rows.append(r)
    return pd.DataFrame(rows)
if __name__=='__main__':
    for zf in sorted(RAW.glob('cams_*.zip')):
        o=OUT/(zf.stem+'.parquet')
        if o.exists(): continue
        try: df=process(zf)
        except Exception as e: print('fail',zf.name,e); continue
        df.to_parquet(o); print(zf.name,len(df),flush=True)
