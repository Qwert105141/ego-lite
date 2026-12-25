import pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow.compute as pc, sys, os, time
os.environ.setdefault('AWS_EC2_METADATA_DISABLED','true')
GEO=sys.argv[1]; X0,Z0,X1,Z1=120.250,22.520,120.372,22.640
px=os.environ.get('HTTPS_PROXY')
kw={}
if px:
    from urllib.parse import urlparse
    u=urlparse(px); kw['proxy_options']=dict(scheme=u.scheme,host=u.hostname,port=u.port,**({'username':u.username,'password':u.password} if u.username else {}))
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',tls_ca_file_path='/root/.ccr/ca-bundle.crt',**kw) if 'tls_ca_file_path' in (fs.S3FileSystem.__init__.__doc__ or '') else fs.S3FileSystem(anonymous=True,region='us-west-2',**kw)
R='overturemaps-us-west-2/release/2026-12-16.0'
T=dict(building=('buildings','building'),building_part=('buildings','building_part'),segment=('transportation','segment'),connector=('transportation','connector'),water=('base','water'),land_use=('base','land_use'),infrastructure=('base','infrastructure'),land=('base','land'),land_cover=('base','land_cover'),place=('places','place'))
b=lambda *k: ds.field(*k)
f=(b('bbox','xmin')<X1)&(b('bbox','xmax')>X0)&(b('bbox','ymin')<Z1)&(b('bbox','ymax')>Z0)
for n,(th,ty) in T.items():
    if len(sys.argv)>2 and n not in sys.argv[2:]: continue
    t=time.time()
    d=ds.dataset(f'{R}/theme={th}/type={ty}/',filesystem=s3,format='parquet'); tb=d.to_table(filter=f); pq.write_table(tb,f'{GEO}/{n}.parquet'); print(n,tb.num_rows,tb.column_names,round(time.time()-t),flush=True)
