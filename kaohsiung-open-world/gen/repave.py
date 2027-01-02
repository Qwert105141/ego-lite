"""Footways that cross a paved square take the paving of the square: on the ground map they were strips of brick with edges of one-metre steps.
repave(S, ID) changes the surface map in place. Run alone, it does the same to the pages already written: python3 repave.py DIR"""
import sys, os, json, gzip, base64, struct, numpy as np
from scipy import ndimage as nd
HARDS = ('tilepave', 'concrete', 'apron', 'quay')
def repave(S, ID, B=1024, M=24, R=4, road=5):
    pv = ID['paver']; hs = [ID[k] for k in HARDS if k in ID]; n = 0; out = []
    for z in range(0, S.shape[0], B):
        for x in range(0, S.shape[1], B):
            z0, x0 = max(0, z - M), max(0, x - M); s = S[z0:z + B + M, x0:x + B + M]; p = s == pv
            if not p.any(): continue
            d, (iz, ix) = nd.distance_transform_edt(p, return_indices=True); near = s[iz, ix]; rd = nd.binary_dilation(s == ID['asphalt'], iterations=road)
            m = p & np.isin(near, hs) & (d <= R) & ~rd; m = m[z - z0:z - z0 + B, x - x0:x - x0 + B]; out.append((z, x, m, near[z - z0:z - z0 + B, x - x0:x - x0 + B][m]))
    for z, x, m, v in out: S[z:z + B, x:x + B][m] = v; n += int(m.sum())      # all blocks are read before any is changed
    return n
if __name__ == '__main__':
    d = sys.argv[1]; names = json.load(open(f'{d}/z1-world.json'))['names'] if len(sys.argv) < 3 else json.load(open(sys.argv[2])); ID = {k: i for i, k in enumerate(names)}
    P = 512; raw = {}; fl = sorted(f for f in os.listdir(d) if f.startswith('p-')); packs = {f: json.load(open(f'{d}/{f}')) for f in fl}; S = np.full((32 * P, 32 * P), ID['mud'], 'u1')
    def parts(b):
        n = struct.unpack('<I', b[:4])[0]; o = 4 + n
        for k, l in json.loads(b[4:4 + n]): yield k, o, l; o += l + (-l & 3)
    for f, v in packs.items():
        for k, t in v.items():
            b = gzip.decompress(base64.b64decode(t)); o = next(o for q, o, l in parts(b) if q == 's'); raw[f, k] = [b, o]; i = int(k); S[(i >> 5) * P:(i >> 5) * P + P, (i & 31) * P:(i & 31) * P + P] = np.frombuffer(b, 'u1', P * P, o).reshape(P, P)
    old = S.copy(); print('cells', repave(S, ID)); ch = set()
    for (f, k), (b, o) in raw.items():
        i = int(k); sl = (slice((i >> 5) * P, (i >> 5) * P + P), slice((i & 31) * P, (i & 31) * P + P))
        if (S[sl] != old[sl]).any(): packs[f][k] = base64.b64encode(gzip.compress(b[:o] + S[sl].tobytes() + b[o + P * P:], 9, mtime=0)).decode(); ch.add(f)
    for f in ch: json.dump(packs[f], open(f'{d}/{f}', 'w'), separators=(',', ':'))
    print('files', len(ch), 'of', len(fl))
