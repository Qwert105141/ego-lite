"""Build every sculpted model and pack them. usage: models.py OUT_DIR"""
import sys, json, base64, numpy as np
from multiprocessing import Pool
def job(k):
    import people, things
    if k in ('hero', 'npcM', 'npcF', 'npcE'): return k, people.person(k), dict(bones=[[b[0], [round(float(x), 4) for x in b[1]], b[3]] for b in people.BONES]) if k == 'hero' else {}
    m, i = things.car(k) if k in ('sedan', 'hatch', 'truck') else getattr(things, k)(); return k, m, i
def lod(ms, r):
    import fast_simplification as fs; from scipy.spatial import cKDTree
    o = []
    for m in ms:
        if len(m['t']) < 90 or m['slot'] == 'eye': continue
        q = dict(m); v, t = fs.simplify(m['v'], m['t'].astype(np.int32), target_reduction=1-max(.02, min(1, max(40/len(m['t']), r)))); i = cKDTree(m['v']).query(v)[1]
        for x in 'ncbw':
            if x in m: q[x] = m[x][i]
        q['v'], q['t'] = v, t.astype(np.uint32); o.append(q)
    return o
LOD = dict(hero=.1, sedan=.085, hatch=.085, truck=.085, bus=.14, scooter=.1, npcM=.12, npcF=.12, npcE=.12, xuantian=.14, lion=.12, dragonhead=.25, tiger=.2)
N = 'hero sedan hatch truck bus xuantian dragonhead tiger lion scooter guanyin npcM npcF npcE egret'.split()
if __name__ == '__main__':
    H, blob = {}, bytearray()
    with Pool(4) as p:
        L = [];
        for k, ms, info in p.imap(job, N): L.append((k, ms, info)); k in LOD and L.append((k+'_l', lod(ms, LOD[k]), {}))
        for k, ms, info in L:
            v, n, c = [np.concatenate([m[x] for m in ms]) for x in 'vnc']; o = np.cumsum([0]+[len(m['v']) for m in ms]); t = np.concatenate([m['t']+o[i] for i, m in enumerate(ms)]); sl = sorted({m['slot'] for m in ms}); s = np.concatenate([np.full(len(m['v']), sl.index(m['slot'])) for m in ms])
            lo, hi = v.min(0), v.max(0); sc = float((hi-lo).max()); nv = len(v); sk = 'b' in ms[0]; r = np.zeros((nv, 24 if sk else 16), np.uint8)
            r[:, 0:6] = np.round((v-lo)/sc*65535).astype('<u2').view(np.uint8).reshape(nv, 6); r[:, 6] = s; r[:, 8:11] = np.round(np.clip(n, -1, 1)*127).astype(np.int8).view(np.uint8); r[:, 12:15] = np.round(np.clip(c, 0, 1)*255).astype(np.uint8)
            if sk: b, w = np.concatenate([m['b'] for m in ms]), np.concatenate([m['w'] for m in ms]); W = np.round(w*255).astype(int); W[:, 0] += 255-W.sum(1); r[:, 16:20] = b; r[:, 20:24] = W
            w2 = nv > 65535; H[k] = dict(o=len(blob), nv=nv, st=r.shape[1], nt=int(t.size), w=4 if w2 else 2, lo=[round(float(x), 5) for x in lo], sc=round(sc, 6), slots=sl, **info); blob += r.tobytes()+t.astype('<u4' if w2 else '<u2').tobytes(); blob += b'\0'*(-len(blob) % 4); print(k, nv, len(t))
    h = json.dumps(H, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); raw = len(h).to_bytes(4, 'little')+h+blob; open(f'{sys.argv[1]}/models.json', 'w').write('[\n'+',\n'.join(json.dumps(base64.b64encode(raw[i:i+98304]).decode()) for i in range(0, len(raw), 98304))+'\n]\n'); print(len(blob)//1024, 'KB')
