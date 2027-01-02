# tiles of the national map server for every 256 m square of the city that holds a house or a road, plus one ring
import sys,math,os,time,requests,concurrent.futures as cf,pickle
L,Z=sys.argv[1],int(sys.argv[2]); N=int(sys.argv[3]) if len(sys.argv)>3 else 10
LA1,LO0=25.1590,121.7366; MX,MZ=2176/.0216,3456/.0312
f=lambda la,lo:((lo+180)/360*2**Z,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*2**Z)
U=pickle.load(open('tiles.pkl','rb')); T=set()
for x,z in U:
    a=f(LA1-z*256/MZ,LO0+x*256/MX); b=f(LA1-(z+1)*256/MZ,LO0+(x+1)*256/MX)
    for i in range(int(a[0]),int(b[0])+1):
        for j in range(int(a[1]),int(b[1])+1): T.add((i,j))
d=f't/{L}_{Z}'; os.makedirs(d,exist_ok=True); have=set(os.listdir(d)); T=[t for t in sorted(T) if f'{t[0]}_{t[1]}' not in have]
S=requests.Session(); S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=N,max_retries=3)); t0=time.time(); bad=0; n=0
def g(t):
    for k in range(4):
        try:
            r=S.get(f'https://wmts.nlsc.gov.tw/wmts/{L}/default/GoogleMapsCompatible/{Z}/{t[1]}/{t[0]}',timeout=30)
            if r.status_code==200 and r.content[:4] in(b'\x89PNG',b'\xff\xd8\xff\xe0',b'\xff\xd8\xff\xdb',b'\xff\xd8\xff\xe1') : open(f'{d}/{t[0]}_{t[1]}','wb').write(r.content); return 1
            if r.status_code in(404,204) or (r.status_code==200 and len(r.content)<50): open(f'{d}/{t[0]}_{t[1]}','wb').close(); return 1
        except Exception: pass
        time.sleep(.6*(k+1))
    return 0
print(L,Z,'need',len(T),flush=True)
with cf.ThreadPoolExecutor(N) as ex:
    for ok in ex.map(g,T):
        n+=1; bad+=not ok
        if n%2000==0: print(n,'bad',bad,round(time.time()-t0),'s',flush=True)
print('END',n,'bad',bad,round(time.time()-t0),'s',flush=True)
