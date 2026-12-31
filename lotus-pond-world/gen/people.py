"""People: jointed bodies in a relaxed A pose, one mesh per garment, skin weights from bone distance."""
from sdf import *
S40, C40 = np.sin(np.radians(38)), np.cos(np.radians(38)); AD = A(S40, -C40, 0); AN = A(C40, S40, 0)
SH, EL = A(.185, 1.445, -.005), A(.185, 1.445, -.005)+AD*.285; WR = EL+AD*.255+A(0, 0, .012); HA = WR+AD*.09
HIP, KN, AK, TO = A(.093, .93, 0), A(.1, .505, .008), A(.104, .085, -.02), A(.112, .03, .115)
BONES = [('hips', A(0, .95, 0), A(0, 1.06, 0), -1), ('spine', A(0, 1.06, 0), A(0, 1.24, -.01), 0), ('chest', A(0, 1.24, -.01), A(0, 1.47, -.015), 1), ('neck', A(0, 1.49, -.015), A(0, 1.57, .0), 2), ('head', A(0, 1.58, 0), A(0, 1.76, .01), 3)]
mx = A(-1, 1, 1)
for s, m, b in (('L', A(1, 1, 1), 5), ('R', mx, 8)): BONES += [('arm'+s, SH*m, EL*m, 2), ('fore'+s, EL*m, WR*m, b), ('hand'+s, WR*m, (WR+AD*.17)*m, b+1)]
for s, m, b in (('L', A(1, 1, 1), 11), ('R', mx, 15)): BONES += [('thigh'+s, HIP*m, KN*m, 0), ('shin'+s, KN*m, AK*m, b), ('foot'+s, AK*m, TO*m, b+1), ('toe'+s, TO*m, (TO+A(0, 0, .07))*m, b+2)]
def sx(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
def weights(v, allow=None, pw=5):
    D = np.stack([cap(v, b[1], b[2], 0) for b in BONES], 1); 
    if allow is not None: D[:, [i for i in range(len(BONES)) if i not in allow]] = 9
    side = np.array([1 if b[0].endswith('L') else -1 if b[0].endswith('R') else 0 for b in BONES]); D = D+np.where((side[None]*np.sign(v[:, :1]) < 0) & (np.abs(v[:, :1]) > .012), .5, 0)
    w = 1/np.maximum(D, .012)**pw; i = np.argsort(-w, 1)[:, :4]; w = np.take_along_axis(w, i, 1); w /= w.sum(1, keepdims=True); w[w < .02] = 0; w /= w.sum(1, keepdims=True); return i.astype(np.uint8), w
def fold(p, a, f, dirv, ph=0): return a*np.sin((p@np.asarray(dirv, float))*f+ph+2.2*np.sin(p[..., 0]*31+p[..., 2]*23))
def person(kind='hero'):
    hero = kind == 'hero'; fem = kind == 'npcF'; eld = kind == 'npcE'; vx = 1 if hero else 1.75; T = lambda n: int(n*(1 if hero else .24)); out = []
    # ---- head
    def head(p):
        q = sx(p); jw = .049 if fem else .055
        d = smin(.05, ell(q, (0, 1.688, -.008), (.076, .098, .094)), ell(q, (0, 1.635, .02), (.062, .08, .074)), ell(q, (0, 1.588, .03), (jw, .036, .052)))
        d = smin(.02, d, ell(q, (0, 1.566, .066), (.024, .017, .02))); d = smin(.018, d, cap(q, (0, 1.695, .083), (.045, 1.692, .068), .011, .008)); d = smin(.022, d, ell(q, (.043, 1.638, .066), (.02, .017, .018)))
        d = smax(.012, d, -ell(q, (.031, 1.669, .099), (.0175, .0105, .017)))
        d = smin(.012, d, cap(q, (0, 1.682, .09), (0, 1.643, .108), .0075, .0115), ell(q, (.0115, 1.638, .099), (.0085, .0068, .009))); d = smax(.004, d, -ell(q, (.0065, 1.632, .107), (.0038, .003, .005)))
        d = smin(.008, d, ell(q, (0, 1.6115, .0835), (.024, .005, .0115)), ell(q, (0, 1.602, .082), (.02, .0056, .0115))); d = smax(.003, d, -cap(q, (0, 1.607, .097), (.023, 1.6078, .087), .0016))
        ear = smax(.006, ell(q, (.079, 1.658, -.004), (.0105, .031, .0195), rot('y', .25)), -ell(q, (.09, 1.66, .002), (.007, .02, .0115))); d = smin(.008, d, ear)
        d = smin(.03, d, cap(q, (0, 1.47, -.012), (0, 1.6, -.012), .056 if not fem else .049, .05 if not fem else .045)); d = smin(.02, d, cap(q, (.02, 1.49, .035), (.052, 1.59, -.01), .012))
        return smin(.012, d, cap(q, (.031, 1.677, .081), (.041, 1.673, .073), .005))
    def cskin(v, n):
        c = np.tile(A(1, 1, 1.), (len(v), 1)); q = np.abs(v[:, 0]); y, z = v[:, 1], v[:, 2]; lip = np.exp(-((q/.023)**4+((y-1.6065)/.0095)**4))*(z > .075); c = c*(1-lip[:, None]*A(.1, .24, .2))
        bw = np.exp(-(((q-.033)/.02)**4+((y-(1.7-.12*np.maximum(q-.036, 0)))/(.0045 if fem else .006))**4))*(z > .05); c = c*(1-bw[:, None]*A(.78, .8, .8)); ch = np.exp(-(((q-.045)/.022)**2+((y-1.632)/.02)**2))*(z > .03); c = c*(1-ch[:, None]*A(.0, .1, .09))
        if not fem: sb = np.exp(-((y-1.575)/.03)**2)*(z > .0)*(y < 1.622)*(1-lip); c = c*(1-sb[:, None]*A(.17, .13, .09))
        lid = np.exp(-(((q-.031)/.019)**4+((y-1.6745)/.004)**4))*(z > .06); return c*(1-lid[:, None]*A(.45, .5, .5))
    out.append((mesh(head, (-.11, 1.47, -.13), (.11, 1.81, .13), .0036*vx, T(17000), 'skin', cskin), [2, 3, 4]))
    for s in (1, -1):
        def eye(n): 
            r = np.sqrt((n[:, 0]-.03*s)**2+n[:, 1]**2)*(1)+(n[:, 2] < 0)*2; return np.where((r < .22)[:, None], A(.02, .02, .02), np.where((r < .46)[:, None], A(.13, .07, .035), A(.86, .84, .82)))
        out.append((ico((.0305*s, 1.6695, .0735), .0142, 'eye', eye, 3 if hero else 1), [4]))
    # ---- hands (and bare forearms for short sleeves)
    bare = not hero
    def hand(p):
        q = sx(p)-WR; u, w, z = q@AD, q@AN, q[..., 2]; h = np.stack([u, w, z], -1); d = rbox(h, (.048, 0, .002), (.047, .0135, .039), .013)
        for i, (z0, l, r) in enumerate([(-.031, .058, .0078), (-.011, .074, .0086), (.0105, .08, .0088), (.031, .07, .0085)]): k = (.09, -.002, z0); m = (.09+l*.55, -.008, z0*1.06); e = (.09+l*.98, -.026, z0*1.08); d = smin(.008, d, smin(.004, cap(h, k, m, r*1.06, r), cap(h, m, e, r, r*.82)))
        d = smin(.018, d, cap(h, (.02, -.003, .034), (.055, -.014, .06), .0125, .0105)); d = smin(.006, d, cap(h, (.055, -.014, .06), (.085, -.024, .066), .0102, .0085)); d = smin(.02, d, cap(h, (-.06, 0, 0), (.012, 0, 0), .029, .0265))
        if bare: d = smin(.03, d, cap(q+WR, EL+AD*.03, WR, .041, .029), cap(q+WR, SH+AD*.14, EL, .045, .04))
        return d
    lo = np.minimum(WR+AD*.0-.09, HA-.1) if hero else SH+AD*.15-.07
    lo, hi = np.minimum(lo, HA+AD*.12-.05), np.maximum(WR+.06, HA+AD*.12+.05)
    if bare: hi = np.maximum(hi, SH+AD*.15+.06)
    lo[2], hi[2] = -.075, .09
    hd = mesh(hand, lo, hi, .0036*vx*(1 if hero else 1.15), T(5200), 'skin', lambda v, n: np.tile(A(1, .97, .95), (len(v), 1))); out += [(hd, [5, 6, 7]), (mirror(hd), [8, 9, 10])]
    # ---- torso clothing
    def torso(p, g=0):
        q = sx(p); hw = .0 if not fem else -.012
        d = smin(.09, ell(q, (0, 1.33, -.012), (.158+hw+g, .17, .108+g)), ell(q, (0, 1.12, .0), (.138+hw+g+(.012 if eld else 0), .16, .1+g+(.03 if eld else 0))), ell(q, (0, .93, -.004), (.163+g, .19, .118+g))); d = smin(.05, d, cap(q, (.02, 1.45, -.015), SH-A(.012, .008, 0), .058+g, .052+g))
        if fem: d = smin(.04, d, ell(q, (.062, 1.315, .075), (.052+g, .05, .045)))
        return d
    if hero:
        def jacket(p):
            q = sx(p); d = torso(p, .016); arm = smin(.03, cap(q, SH, EL, .066, .056), cap(q, EL, WR-AD*.012, .056, .043)); arm = arm-.0045*np.sin((q-SH)@AD*58+4*np.sin(q[..., 2]*26))*np.exp(-(((q-EL)@AD)/.1)**2)-.003*np.sin((q-WR)@AD*110)*np.exp(-(((q-WR)@AD+.05)/.05)**2)
            d = smin(.045, d, arm); d = d-.0042*np.sin(p[..., 1]*52+3.2*np.sin(p[..., 0]*17)+p[..., 2]*12)*np.exp(-((p[..., 1]-1.08)/.1)**2)-.003*np.sin(p[..., 0]*36+p[..., 1]*44)*np.exp(-((p[..., 1]-1.3)/.1)**2)
            hem = rbox(p, (0, .915, -.002), (.2, .028, .15), .01); d = np.maximum(d, .895-p[..., 1]); d = smin(.012, d, np.maximum(torso(p, .021), np.abs(p[..., 1]-.915)-.02)); cuff = np.maximum(cap(q, WR-AD*.05, WR-AD*.008, .0465), np.maximum(-((q-WR)@AD)-.05, (q-WR)@AD+.004)); d = smin(.006, d, cuff)
            hood = smax(.02, smin(.04, ell(q, (0, 1.47, -.105), (.118, .062, .062)), ell(q, (.075, 1.5, -.035), (.044, .036, .075))), -ell(q, (0, 1.53, -.055), (.078, .05, .062))); d = smin(.02, d, hood); d = smax(.01, d, -cap(p, (0, 1.42, .03), (0, 1.62, -.02), .066)); 
            open_ = np.abs(p[..., 0])-(.012+.085*np.clip((p[..., 1]-1.16)/.3, 0, 1)); d = smax(.012, d, -np.maximum(np.maximum(open_, .02-p[..., 2]), 1.14-p[..., 1]))
            pk = np.maximum(np.abs((q@A(.86, .5, 0))-(.095*.86+1.05*.5))-.004, np.abs((q@A(-.5, .86, 0))-(-.095*.5+1.05*.86))-.07); d = smax(.006, d, -np.maximum(np.maximum(pk, .06-p[..., 2]), -torso(p, .012)))
            return np.maximum(d, -(torso(p, .003)))
        def cj(v, n):
            c = np.ones((len(v), 3)); q = np.abs(v[:, 0]); u = (np.c_[q, v[:, 1:]]-SH)@AD; on = (q > .2); st = on & (np.abs(((np.c_[q, v[:, 1:]]-SH)@AN)-.052) < .012) & (u > .02) & (u < .5)
            z = (v[:, 2] > .05) & (q < .009) & (v[:, 1] < 1.17) & (v[:, 1] > .93); c[z] = A(.5, .5, .5); rib = (v[:, 1] < .938) | ((np.c_[q, v[:, 1:]]-WR)@AD > -.05); c[rib] *= .62; return c*.38
        J = mesh(jacket, (-.66, .87, -.2), (.66, 1.6, .17), .0062, 17000, 'jacket', cj); J['c'] = J['c']/.38*.38; out.append((J, [0, 1, 2, 5, 6, 8, 9]))
        # only where the open jacket and the collar show it: anything wider would poke through the sleeves once the arms hang down
        tee = mesh(lambda p: np.maximum(smax(.012, smin(.03, torso(p, .004), cap(p, (0, 1.44, -.01), (0, 1.5, -.012), .066)), -cap(p, (0, 1.485, .01), (0, 1.62, -.0), .06)), np.minimum(np.maximum(np.abs(p[..., 0])-.112, -p[..., 2]), 1.445-p[..., 1])), (-.23, 1.0, -.15), (.23, 1.54, .15), .006, 6000, 'tee'); out.append((tee, [0, 1, 2]))
        def bag(p):
            d = rbox(p, (-.03, 1.2, -.165), (.085, .125, .036), .03, rot('z', -.32)); return smax(.01, d, -rbox(p, (-.03, 1.2, -.206), (.07, .003, .012), 0, rot('z', -.32)))
        out.append((mesh(bag, (-.2, 1.0, -.22), (.14, 1.4, -.1), .006, 1800, 'bag'), [1, 2]))
        def strap(p):
            q = p; pl = np.abs(q@A(.62, .784, 0)-(.02*.62+1.24*.784)); return np.maximum(np.abs(torso(p, .027))-.004, pl-.019)
        out.append((mesh(lambda p: np.maximum(strap(p), -(p[..., 1]-.95)), (-.3, .93, -.2), (.3, 1.56, .19), .0062, 2600, 'strap'), [1, 2]))
    else:
        def tee(p):
            q = sx(p); d = torso(p, .02); arm = cap(q, SH-A(.01, 0, 0), SH+AD*(.17 if not eld else .2), .061, .06); arm = np.maximum(arm, ((q-SH)@AD)-(.175 if not eld else .205)); d = smin(.04, d, arm)-.004*np.sin(p[..., 1]*48+3*np.sin(p[..., 0]*16))*np.exp(-((p[..., 1]-1.08)/.12)**2); d = np.maximum(d, (.86 if fem else .9)-p[..., 1]);
            return smax(.01, d, -cap(p, (0, 1.485, .01), (0, 1.62, .0), .062))
        out.append((mesh(tee, (-.42, .84, -.18), (.42, 1.55, .18), .012, 1700, 'npcTop'), [0, 1, 2, 5, 8]))
    # ---- legs
    short = kind == 'npcM'
    def pants(p):
        q = sx(p); d = smin(.05, np.maximum(torso(p, .006), p[..., 1]-1.02), smin(.03, cap(q, HIP+A(.004, -.01, -.005), KN, .092, .064 if not short else .074), cap(q, KN, AK+A(0, .02, 0), .062, .051)))
        d = d-.0045*np.sin(q[..., 1]*62+3.5*np.sin(q[..., 0]*28+q[..., 2]*16))*np.exp(-((q[..., 1]-.53)/.09)**2)-.0065*np.sin(q[..., 1]*74+2.6*np.sin(q[..., 0]*31))*np.exp(-((q[..., 1]-.13)/.055)**2)-.004*np.sin(q[..., 0]*40+q[..., 1]*60)*np.exp(-((q[..., 1]-.87)/.06)**2)
        if hero: d = smax(.008, d, torso(p, -.004)-1.7*np.maximum(0, .9-p[..., 1]))  # tucked under the jacket hem
        else: d = smax(.008, d, torso(p, -.012)-1.7*np.maximum(0, (.89 if fem else .93)-p[..., 1]))
        cut = .055 if not short else .47; return np.maximum(np.maximum(d, cut-p[..., 1]), p[..., 1]-1.0)
    def cp(v, n):
        c = np.ones((len(v), 3)); q = np.abs(v[:, 0]); y = v[:, 1]; f = np.exp(-(((y-.7)/.17)**2))*(n[:, 2] > .2)*.55+np.exp(-((y-.52)/.05)**2)*(n[:, 2] > .3)*.35; c *= (.62+f)[:, None]; sm = (np.abs(v[:, 2]+.004) < .0065) & (n[:, 0]*np.sign(v[:, 0]) > .7); c[sm] *= .55; return c
    out.append((mesh(pants, (-.24, .04, -.17), (.24, 1.03, .17), .0068*(1 if hero else 1.9), 11000 if hero else 1700, 'jeans' if hero else 'npcBot', cp if hero else None), [0, 1, 11, 12, 13, 15, 16, 17]))
    if short: ls = mesh(lambda p: smin(.03, cap(p, KN+A(0, .05, 0), KN, .058, .05), ell(p, KN+A(0, -.12, -.018), (.048, .11, .055)), cap(p, KN, AK, .046, .034), ell(p, (.106, .045, .03), (.04, .032, .1))), (.02, .0, -.11), (.2, .58, .15), .009, 700, 'skin'); out += [(ls, [11, 12, 13, 14]), (mirror(ls), [15, 16, 17, 18])]
    def shoe(p):
        q = p-A(.108, 0, .02); d = smin(.035, ell(q, (.003, .042, .075), (.045, .04, .078)), ell(q, (0, .05, -.035), (.038, .052, .068)), cap(q, (-.003, .075, -.045), (-.003, .108, -.045), .041, .043)); d = smin(.012, d, ell(q, (0, .088, .025), (.022, .026, .05), rot('x', .55))); d = smax(.01, d, -cap(q, (-.003, .1, -.045), (-.003, .2, -.05), .034)); d = np.maximum(d, .022-p[..., 1])
        for i in range(4): d = smin(.003, d, cap(q, (-.019, .073+.011*i, .058-.018*i), (.019, .073+.011*i, .058-.018*i), .0032))
        return d
    def sole(p): q = p-A(.108, 0, .02); w = .0395+.009*np.clip(q[..., 2]/.09, -.5, 1); return smax(.008, np.sqrt((q[..., 0]/w)**2+((q[..., 2]-.018)/.137)**2)**.98*w-w, np.abs(p[..., 1]-.0165)-.0165)
    s1 = mesh(shoe, (.03, 0, -.12), (.19, .17, .19), .0046*vx, T(3400), 'shoe', lambda v, n: np.where(((v[:, 1] > .062) & (v[:, 1] < .076) & (v[:, 2] < .05))[:, None], .45, 1.)*np.ones((len(v), 3))); s2 = mesh(sole, (.03, -.004, -.14), (.19, .045, .2), .0046*vx, T(1500), 'sole')
    for m in (s1, s2) if not short else (s2,): out += [(m, [13, 14]), (mirror(m), [17, 18])]
    # ---- hair / hat
    def hair(p):
        q = sx(p); d = ell(p, (0, 1.7, -.016), (.088, .102, .106)); d = d-.0055*np.sin(p[..., 0]*105+p[..., 1]*40+3*np.sin(p[..., 2]*36))-.004*np.sin(p[..., 2]*88+p[..., 1]*70)
        if fem: d = smin(.04, d, ell(p, (0, 1.6, -.062), (.086, .15, .054))-.004*np.sin(p[..., 0]*120)); d = smin(.03, d, ell(q, (.076, 1.61, .0), (.022, .1, .034)))
        else: d = smin(.03, d, ell(p, (.012, 1.772, .03), (.072, .034, .075))-.007*np.sin(p[..., 0]*92+p[..., 2]*52))
        fr = 1.712-.02*np.cos(p[..., 0]*38+.6) if not fem else 1.722-.25*np.abs(p[..., 0]); d = smax(.012, d, -np.maximum(np.maximum(p[..., 1]-fr, .012-p[..., 2]+.35*np.maximum(0, 1.7-p[..., 1])), -.2)); 
        if not fem: d = smax(.01, d, 1.612+.22*np.maximum(p[..., 2]+.05, 0)-p[..., 1])
        return np.maximum(d, -(head(p)-.001))
    if eld:
        out.append((mesh(lambda p: np.maximum(smin(.02, ell(p, (0, 1.722, -.004), (.098, .078, .108)), np.maximum(ell(p, (0, 1.7, .004), (.168, .024, .172)), -(p[..., 1]-1.69))), -ell(p, (0, 1.66, -.004), (.09, .118, .1))), (-.19, 1.6, -.19), (.19, 1.83, .2), .009, 700, 'npcHat'), [4]))
    out.append((mesh(hair, (-.13, 1.42 if fem else 1.55, -.15), (.13, 1.84, .14), .0048*vx, T(7000), 'hair'), [2, 3, 4] if fem else [4])) if not eld else None
    ms = []
    for m, al in out: m['b'], m['w'] = weights(m['v'], al); ms.append(m)
    return ms
