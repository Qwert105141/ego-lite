// models.bin -> shared geometry. Positions stay quantised; the shader unpacks them.
import * as T from './three.module.min.js'; import { SI } from './slots.js';
export function readModels(buf) {
  const n = new DataView(buf).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), base = 4 + n, out = {};
  for (const k in H) { const m = H[k], u8 = new Uint8Array(buf, base + m.o, m.nv * m.st), c = m.nv, P = new Uint16Array(c * 4), N = new Int8Array(c * 4), C = new Uint8Array(c * 4), S = new Uint8Array(c * 4), skin = m.st === 24, B = skin && new Uint8Array(c * 4), W = skin && new Uint8Array(c * 4), ids = m.slots.map(s => { if (SI[s] === undefined) throw Error('model slot ' + s); return SI[s]; }); const lo = [65535, 65535, 65535], hi = [0, 0, 0];
    for (let i = 0; i < c; i++) { const o = i * m.st, j = i * 4; for (let a = 0; a < 3; a++) { const v = u8[o + a * 2] | u8[o + a * 2 + 1] << 8; P[j + a] = v; if (v < lo[a]) lo[a] = v; if (v > hi[a]) hi[a] = v; N[j + a] = u8[o + 8 + a] << 24 >> 24; C[j + a] = u8[o + 12 + a]; } C[j + 3] = 255; S[j] = ids[u8[o + 6]]; S[j + 3] = 255; if (skin) for (let a = 0; a < 4; a++) { B[j + a] = u8[o + 16 + a]; W[j + a] = u8[o + 20 + a]; } }
    const ib = buf.slice(base + m.o + m.nv * m.st, base + m.o + m.nv * m.st + m.nt * m.w), g = new T.BufferGeometry(), a = (nm, t, z) => g.setAttribute(nm, new T.BufferAttribute(t, 4, z)); a('position', P, true); a('normal', N, true); a('aC', C, true); a('aS', S, false); if (skin) { a('aB', B, false); a('aW', W, true); } g.setIndex(new T.BufferAttribute(m.w === 2 ? new Uint16Array(ib) : new Uint32Array(ib), 1)); const f = m.sc / 65535; m.box = [lo.map((v, i) => v * f + m.lo[i]), hi.map((v, i) => v * f + m.lo[i])]; g.boundingSphere = new T.Sphere(new T.Vector3(), 1e6);
    m.geo = g; m.name = k; m.o3 = { flags: 'UNPACK TRI' + (skin ? ' SKIN' : ''), key: k, own: { uUn: { value: new T.Vector4(...m.lo, m.sc) } } }; out[k] = m; }
  return out;
}
