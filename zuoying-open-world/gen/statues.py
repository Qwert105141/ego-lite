"""Sculpted figures of the pond (made for the first Lotus Pond page) packed for the landmark module: web/landmark.json"""
import json, base64, struct, gzip, sys, os, numpy as np
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../lotus-pond-world/web/models.json'); OUT = os.environ.get('KL_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../web'))
buf = b''.join(base64.b64decode(s) for s in json.load(open(SRC))); n = struct.unpack('<I', buf[:4])[0]; H = json.loads(buf[4:4 + n]); base = 4 + n
# surface -> [material class, colour the vertex colour is multiplied with]
SL = dict(dragonBody=('scale', '#3f9a78'), mane=('clay', '#c8432c'), plaster=('clay', '#ffffff'), stWhite=('marble', '#fbf7ee'), stRobe=('clay', '#ffffff'), stSkin=('clay', '#e2a37c'), stHair=('clay', '#23201f'), gold=('gilt', '#e2b23c'), stone=('speck', '#cfcbc2'), redwood=('lacquer', '#8f1d18'), chrome=('steel', '#c9ced2'))
CL = ['scale', 'clay', 'marble', 'gilt', 'speck', 'lacquer', 'steel']; lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055)
head, out = {}, bytearray()
for k, name in (('xuantian', 'xuantian'), ('dragonhead', 'dragonhead'), ('tiger', 'tiger'), ('guanyin', 'guanyin'), ('lion', 'lion'), ('egret', 'egret'), ('xuantian_l', 'xuantian_l'), ('dragonhead_l', 'dragonhead_l'), ('tiger_l', 'tiger_l'), ('lion_l', 'lion_l')):
    m = H[k]; nv, st = m['nv'], m['st']; a = np.frombuffer(buf, np.uint8, nv * st, base + m['o']).reshape(nv, st); pos = a[:, :6].copy().view('<u2').reshape(nv, 3); sl = a[:, 6]; nr = a[:, 8:11].copy().view(np.int8); col = a[:, 12:15] / 255.
    tint = np.array([[int(SL[s][1][i:i + 2], 16) / 255 for i in (1, 3, 5)] for s in m['slots']])[sl]; mt = np.array([CL.index(SL[s][0]) for s in m['slots']], np.uint8)[sl]; c = np.round(srgb(col * lin(tint)) * 255).astype(np.uint8)
    idx = np.frombuffer(buf, '<u2' if m['w'] == 2 else '<u4', m['nt'] // m['w'], base + m['o'] + nv * st).astype(np.uint16)
    while len(out) % 4: out.append(0)
    head[name] = dict(o=len(out), nv=nv, ni=len(idx), lo=m['lo'], sc=m['sc'])
    d = np.diff(idx.astype(int), prepend=0).astype(np.int32).astype('<i2')   # small steps pack better
    for q in (pos.T, nr.T, c.T, mt, ): out += np.ascontiguousarray(q).tobytes()
    while len(out) % 2: out.append(0)
    head[name]['i'] = len(out); out += d.tobytes()
g = base64.b64encode(gzip.compress(bytes(out), 9)).decode(); json.dump([dict(m=head, cl=CL), *[g[i:i + 90000] for i in range(0, len(g), 90000)]], open(f'{OUT}/landmark.json', 'w'), separators=(',', ':')); print({k: (v['nv'], v['ni'] // 3) for k, v in head.items()}, len(out), os.path.getsize(f'{OUT}/landmark.json'))
