from s3_roads import *
import collections
S_=network(); c=collections.defaultdict(float)
for s in S_:
    for a,b,l in zip(s['pts'][:-1],s['pts'][1:],s['lv']):
        if l: c[(l,s['name'],s['c'],s['s'],s['foot'])]+=((a[2][0]-b[2][0])**2+(a[2][1]-b[2][1])**2)**.5
print(ZID,len(S_),sorted([(k,int(v)) for k,v in c.items() if v>25],key=lambda t:(t[0][0],-t[1])))
