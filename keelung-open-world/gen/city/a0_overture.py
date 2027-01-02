import sys,re,io,time,requests,concurrent.futures as cf,pyarrow as pa,pyarrow.parquet as pq,pyarrow.compute as pc
B='https://overturemaps-us-west-2.s3.amazonaws.com/'; rel='release/2026-12-16.0'
b=(121.618,25.045,121.815,25.202); S=requests.Session()
S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=40,max_retries=5))
class F(io.RawIOBase):
    def __init__(s,u,n): s.u=u;s.n=n;s.p=0
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def tell(s): return s.p
    def seekable(s): return True
    def readable(s): return True
    def read(s,k=-1):
        if k<0:k=s.n-s.p
        if k==0:return b''
        r=S.get(s.u,headers={'Range':f'bytes={s.p}-{min(s.n,s.p+k)-1}'},timeout=90); r.raise_for_status(); s.p+=len(r.content); return r.content
def ls(p):
    o=[];t=None
    while 1:
        q={'list-type':2,'prefix':p}
        if t:q['continuation-token']=t
        x=S.get(B,params=q).text; o+=[(a,int(n)) for a,n in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',x)]
        m=re.search(r'<NextContinuationToken>([^<]+)',x)
        if not m:return o
        t=m[1]
def one(kn):
    f=pq.ParquetFile(F(B+kn[0],kn[1])); m=f.metadata; idx={m.schema.column(i).path:i for i in range(m.num_columns)}; out=[]
    for g in range(m.num_row_groups):
        rg=m.row_group(g); st=lambda c:rg.column(idx['bbox.'+c]).statistics
        if st('xmin').min>b[2] or st('xmax').max<b[0] or st('ymin').min>b[3] or st('ymax').max<b[1]: continue
        t=f.read_row_group(g); bb=t['bbox'].combine_chunks()
        k=pc.and_(pc.and_(pc.less(bb.field('xmin'),b[2]),pc.greater(bb.field('xmax'),b[0])),pc.and_(pc.less(bb.field('ymin'),b[3]),pc.greater(bb.field('ymax'),b[1])))
        t=t.filter(k)
        if len(t): out.append(t)
    return out
for th,ty in [x.split('/') for x in sys.argv[1:]]:
    t0=time.time(); fs=[k for k in ls(f'{rel}/theme={th}/type={ty}/') if k[0].endswith('.parquet')]
    with cf.ThreadPoolExecutor(24) as ex: r=[t for l in ex.map(one,fs) for t in l]
    if r: t=pa.concat_tables(r); pq.write_table(t,ty+'.parquet'); print(ty,len(t),round(time.time()-t0),flush=True)
    else: print(ty,'none',len(fs),flush=True)
