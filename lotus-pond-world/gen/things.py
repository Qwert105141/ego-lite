"""Vehicles, statues and animals. x = side, y = up, z = forward, metres (statues: 1 unit = 1 m at life scale, scaled in the scene)."""
from sdf import *
def prof(p, side, top, front, k=.09, kk=.14):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; m = lambda q: np.r_[np.array(q), np.array(q)[::-1]*[-1, 1]]
    return smax(kk, smax(k, poly2(z, y, side), poly2(p[..., 0], z, m(top))), poly2(p[..., 0], y, m(front)))
def car(kind):
    if kind == 'sedan': L, zf, zr, R = 4.55, 1.36, -1.33, .325; low = [(-2.24, .3), (-2.26, .62), (-2.2, .95), (-1.95, 1.0), (-1.0, .98), (.95, .93), (1.75, .82), (2.18, .7), (2.27, .5), (2.24, .24)]; roof = [(-1.95, .9), (-1.62, 1.04), (-.95, 1.4), (-.3, 1.465), (.35, 1.42), (1.28, .9)]; W = .9; dl = (.97, -.08, -1.0)
    elif kind == 'hatch': L, zf, zr, R = 3.95, 1.2, -1.23, .315; low = [(-1.93, .3), (-1.98, .7), (-1.92, 1.02), (-1.0, 1.02), (.8, 1.0), (1.55, .88), (1.9, .74), (1.98, .5), (1.94, .24)]; roof = [(-1.9, .95), (-1.72, 1.3), (-1.3, 1.52), (-.3, 1.57), (.35, 1.5), (1.28, .95)]; W = .85; dl = (.86, -.12, -.95)
    else: L, zf, zr, R = 4.2, 1.25, -1.2, .31; low = [(-2.1, .42), (-2.1, .72), (.35, .72), (.42, .98), (1.95, .98), (2.08, .8), (2.08, .28), (.3, .28), (.2, .42)]; roof = [(.42, .9), (.46, 1.78), (.62, 1.88), (1.15, 1.88), (1.42, 1.7), (1.92, .95)]; W = .82; dl = (1.75, .55)
    truck = kind == 'truck'; z0, z1 = low[0][0], max(q[0] for q in low)
    top = [(W-.13, z0), (W-.02, z0+.45), (W, -.3), (W, .8), (W-.05, z1-.45), (W-.24, z1-.06), (W-.42, z1)] if not truck else [(W, z0), (W, 1.5), (W-.07, z1-.1), (W-.2, z1)]
    fr = [(W-.08, .2), (W, .45), (W, .7), (W-.045, .98), (W-.1, 1.1)] if not truck else [(W-.03, .2), (W, .5), (W, 1.02)]
    def wells(p): return np.minimum(cyl(p, (0, R, zf), 0, R+.055, 2), cyl(p, (0, R, zr), 0, R+.055, 2))
    def inner(p): return np.abs(p[..., 0])-(W-.24)
    def body(p):
        d = prof(p, low, top, fr, .1 if not truck else .05, .16 if not truck else .06); q = np.abs(p[..., 0])
        d = d-.018*np.exp(-((p[..., 1]-.78)/.05)**2)*np.clip(q-W+.3, 0, .3)/.3*(not truck)+.012*np.exp(-((p[..., 1]-.42)/.07)**2)*(q > W-.35)*(np.abs(p[..., 2]) < 1.0)
        for zc in (zf, zr): r = np.sqrt((p[..., 1]-R)**2+(p[..., 2]-zc)**2); d = d-.016*np.exp(-((r-R-.075)/.035)**2)*(q > W-.35)*(not truck)
        return smax(.012, d, -np.maximum(wells(p), -(inner(p))))
    def cabin(p, g=0): return prof(p, roof, [(W-.12+g, roof[0][0]-.1), (W-.1+g, 0), (W-.13+g, .8), (W-.26+g, roof[-1][0]+.1)] if not truck else [(W-.02+g, .3), (W-.02+g, 1.6), (W-.12+g, 2)], [(W-.06+g, .8), (W-.1+g, 1.0), (W-.27+g, roof[2][1]+.12)] if not truck else [(W+g, .8), (W-.02+g, 1.1), (W-.1+g, 2.0)], .09, .1)-g
    if not truck:
        ro = np.array(roof); c = ro.mean(0)
        side = lambda p: poly2(p[..., 2], p[..., 1], [(roof[0][0]+.42, .99), (roof[2][0]+(-.02 if kind == 'sedan' else -.28), roof[2][1]-.075), (roof[3][0], roof[3][1]-.085), (roof[4][0], roof[4][1]-.085), (roof[5][0]-.26, .985)])
        pil = lambda p: np.minimum(np.abs(p[..., 2]-dl[1])-.035, np.abs(p[..., 2]-dl[2])-.045)
        ws = lambda p: np.maximum(np.abs(p[..., 0])-(W-.24-.22*np.clip(p[..., 1]-.95, 0, 1)), .97-p[..., 1])
        win = lambda p: np.minimum(np.maximum(np.maximum(side(p), -pil(p)), .3-np.abs(p[..., 0])), np.maximum(np.maximum(ws(p), p[..., 1]-(roof[3][1]-.085)), np.minimum(roof[4][0]+.06-p[..., 2], p[..., 2]-roof[2][0]+(.05 if kind == 'sedan' else .28))))
    else:
        side = lambda p: poly2(p[..., 2], p[..., 1], [(.66, 1.1), (.68, 1.7), (1.12, 1.72), (1.6, 1.12)])
        win = lambda p: np.minimum(np.maximum(side(p), .3-np.abs(p[..., 0])), np.maximum(np.maximum(np.abs(p[..., 0])-(W-.2), np.abs(p[..., 1]-1.4)-.32), np.minimum(1.0-p[..., 2], p[..., 2]-.5)))
    out = [mesh(body, (-W-.06, .1, z0-.08), (W+.06, 1.12, z1+.08), .0235, 9000, 'paint'), mesh(lambda p: smax(.012, cabin(p, .012), -win(p)), (-W-.05, .84, roof[0][0]-.1), (W+.05, 2.0, roof[-1][0]+.12), .0215, 5000, 'paint'), mesh(lambda p: np.maximum(cabin(p, -.004), win(p)-.03), (-W-.05, .86, roof[0][0]-.1), (W+.05, 2.0, roof[-1][0]+.12), .021, 2600, 'glass')]
    ov = lambda reg, slot, off=.006, vox=.016, tr=500, lo=(-W-.05, .15, z0-.06), hi=(W+.05, 1.1, z1+.06), col=None: out.append(mesh(lambda p: smax(.008, body(p)-off, reg(p)), lo, hi, vox, tr, slot, col))
    fz, bz = z1-.5, z0+.42
    ov(lambda p: rbox(sx3(p), (W-.24, .7, z1-.14), (.2, .058, .26), .03, rot('y', .32)), 'headlamp', .008, .013, 700, (-W-.05, .5, fz), (W+.05, .95, z1+.06)); ov(lambda p: rbox(sx3(p), (W-.17, .82 if not truck else .62, z0+.05), (.17 if not truck else .06, .055, .16), .02), 'taillamp', .008, .013, 600, (-W-.05, .5, z0-.06), (W+.05, 1.05, bz))
    ov(lambda p: rbox(p, (0, .5 if not truck else .55, z1), (W-.36, .075, .14), .03), 'black', .006, .015, 400, (-W, .3, fz), (W, .8, z1+.06)); ov(lambda p: rbox(p, (0, .3, z1), (W-.22, .05, .3), .02), 'black', .007, .017, 400, (-W, .2, fz), (W, .5, z1+.06))
    if not truck: ov(lambda p: rbox(p, (0, .32, z0), (W-.2, .06, .3), .02), 'black', .007, .017, 400, (-W, .2, z0-.06), (W, .5, bz))
    out.append(mesh(lambda p: np.minimum(rbox(p, (0, .4, z1+.012), (.19, .052, .012), .004), rbox(p, (0, .56 if not truck else .42, z0-.022), (.19, .052, .012), .004)), (-.22, .3, z0-.06), (.22, .66, z1+.05), .012, 120, 'plate'))
    out.append(mesh(lambda p: np.minimum(rbox(sx3(p), (W+.065, 1.0 if not truck else 1.22, roof[-1][0]-.42 if not truck else 1.72), (.085, .062, .045), .03), cap(sx3(p), (W-.1, .95 if not truck else 1.15, roof[-1][0]-.4 if not truck else 1.65), (W+.05, .98 if not truck else 1.2, roof[-1][0]-.42 if not truck else 1.72), .018)), (-W-.2, .85, .5), (W+.2, 1.36, 2), .014, 500, 'paint'))
    out.append(mesh(lambda p: np.maximum(prof(p, low, top, fr, .1, .16)+.05, np.minimum(wells(p)-.01, p[..., 1]-.24)), (-W, .1, z0), (W, 1.0, z1), .04, 900, 'black'))
    if truck:
        def bed(p): o = rbox(p, (0, .93, -.9), (W+.02, .2, 1.19), .01); return np.maximum(o, -rbox(p, (0, 1.0, -.9), (W-.03, .2, 1.14), .005))
        out.append(mesh(bed, (-W-.06, .7, -2.14), (W+.06, 1.18, .34), .024, 700, 'paint'))
    for s in (1, -1):
        ys = np.linspace(.3, .97 if not truck else 1.08, 16); q = ((lambda p: np.minimum(body(p), cabin(p, .012))))
        for z in dl: out.append(ribbon(q, [(y, z) for y in ys], 'black', .011, .003, 0, s))
        out.append(ribbon(q, [(.31, z) for z in np.linspace(dl[-1], dl[0], 14)], 'black', .011, .003, 0, s)); out.append(ribbon(q, [(.86 if not truck else .92, z) for z in np.linspace(dl[1]+.07, dl[1]+.22, 6)], 'chrome', .026, .016, 0, s, col=(1, 1, 1)))
        if len(dl) > 2: out.append(ribbon(q, [(.86, z) for z in np.linspace(dl[2]+.07, dl[2]+.22, 6)], 'chrome', .026, .016, 0, s, col=(1, 1, 1)))
    return out, dict(wheels=[[W-.115, R, zf], [W-.115, R, zr]], r=R, size=[2*W, roof[3][1], z1-z0], head=[W-.25, .7, z1], tail=[W-.2, .82, z0], seat=[.36, .52 if not truck else .72, .02 if not truck else .85])
def sx3(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
def bus():
    W, H, L = 1.23, 3.05, 5.2; body = lambda p: rbox(p, (0, 1.72, 0), (W, 1.36, L), .14); R = .46
    w = lambda p: np.minimum(cyl(p, (0, R, 3.3), 0, R+.07, 3), cyl(p, (0, R, -2.6), 0, R+.07, 3)); b = lambda p: smax(.02, body(p), -np.maximum(w(p), .85-np.abs(p[..., 0])))
    side = lambda p: np.maximum(np.maximum(np.abs(p[..., 1]-2.05)-.5, np.abs(np.mod(p[..., 2]+.75, 1.5)-.75)-.7), np.maximum(np.abs(p[..., 2])-4.5, 1.0-np.abs(p[..., 0])))
    front = lambda p: np.maximum(np.maximum(np.abs(p[..., 1]-1.95)-.72, np.abs(p[..., 0])-1.08), 5.0-p[..., 2]); rear = lambda p: np.maximum(np.maximum(np.abs(p[..., 1]-2.2)-.4, np.abs(p[..., 0])-1.0), 5.0+p[..., 2])
    win = lambda p: np.minimum(np.minimum(side(p), front(p)), rear(p)); B = (-1.3, .3, -5.3), (1.3, 3.15, 5.3)
    out = [mesh(lambda p: smax(.02, b(p)-.012, -win(p)), *B, .045, 7000, 'paint'), mesh(lambda p: np.maximum(b(p)+.01, win(p)-.06), *B, .045, 3600, 'glass')]
    ov = lambda c, h, s, t=200, o=.02: out.append(mesh(lambda p: np.maximum(b(p)-o, rbox(sx3(p), c, h, .03)), (-1.3, .3, c[2]-h[2]-.05), (1.3, 3.2, c[2]+h[2]+.05), .025, t, s))
    ov((.88, .82, 5.2), (.24, .13, .2), 'headlamp', 300); ov((1.02, 1.0, -5.2), (.12, .28, .15), 'taillamp', 300); ov((0, 2.86, 5.2), (.85, .12, .14), 'led', 200); ov((0, .5, 5.2), (1.05, .1, .15), 'black')
    return out, dict(wheels=[[W-.17, R, 3.3], [W-.17, R, -2.6]], r=R, size=[2*W, H, 2*L], head=[.88, .82, 5.25], tail=[1.02, 1.0, -5.25], seat=[.6, 1.1, 4.2])
def scooter():
    o = []; q = sx3
    sh = lambda p: smin(.05, smax(.02, ell(p, (0, .62, .46), (.21, .34, .1), rot('x', -.32)), -ell(p, (0, .62, .36), (.24, .36, .1), rot('x', -.32))), rbox(p, (0, .3, .12), (.15, .035, .3), .03), ell(p, (0, .9, .4), (.17, .1, .11)))
    rear = lambda p: smin(.05, ell(p, (0, .52, -.42), (.165, .19, .42)), rbox(p, (0, .4, -.18), (.13, .16, .12), .05)); tailf = lambda p: smin(.03, rear(p), ell(p, (0, .66, -.78), (.09, .055, .16)))
    o.append(mesh(sh, (-.3, .2, -.3), (.3, 1.05, .7), .013, 3000, 'paint')); o.append(mesh(lambda p: np.maximum(tailf(p), .3-p[..., 1]), (-.25, .25, -1.0), (.25, .8, .1), .013, 2200, 'paint'))
    o.append(mesh(lambda p: smin(.04, ell(p, (0, .75, -.24), (.135, .06, .3)), ell(p, (0, .785, -.56), (.12, .055, .22))), (-.2, .65, -.85), (.2, .87, .1), .013, 900, 'seat'))
    o.append(mesh(lambda p: np.minimum(np.minimum(cap(q(p), (0, .98, .3), (.3, .99, .22), .012), cap(q(p), (.2, .985, .25), (.33, .985, .21), .018)), np.minimum(cap(q(p), (.17, .99, .27), (.24, 1.2, .24), .006), np.minimum(cap(p, (.0, .9, .4), (0, .3, .66), .03), np.minimum(cap(q(p), (.085, .27, .69), (.075, .55, .57), .017), cap(p, (.13, .3, -.3), (.14, .27, -.62), .045, .035))))), (-.4, .2, -.7), (.4, 1.25, .75), .012, 1800, 'black'))
    o.append(mesh(lambda p: ell(q(p), (.25, 1.24, .235), (.065, .042, .014)), (-.34, 1.18, .2), (.34, 1.3, .27), .009, 260, 'black')); o.append(mesh(lambda p: ell(p, (0, .85, .5), (.1, .06, .05)), (-.13, .77, .43), (.13, .93, .57), .01, 260, 'headlamp')); o.append(mesh(lambda p: rbox(p, (0, .66, -.93), (.065, .025, .02), .01), (-.1, .6, -1), (.1, .72, -.88), .009, 120, 'taillamp'))
    o.append(mesh(lambda p: smax(.02, cyl(p, (0, .235, .7), 0, .3, .075), -np.minimum(cyl(p, (0, .235, .7), 0, .265, 1), p[..., 1]-.36)) if False else np.maximum(np.maximum(cyl(p, (0, .235, .7), 0, .29, .07), -cyl(p, (0, .235, .7), 0, .262, 1)), .3-p[..., 1]), (-.1, .28, .38), (.1, .56, 1.02), .012, 500, 'paint'))
    o.append(mesh(lambda p: rbox(p, (0, .47, -.97), (.12, .06, .006), .004, rot('x', -.2)), (-.15, .38, -1.02), (.15, .56, -.92), .009, 100, 'plate'))
    return o, dict(wheels=[[0, .235, .7], [0, .235, -.55]], r=.235, size=[.7, 1.2, 1.95], head=[0, .85, .55], tail=[0, .66, -.95], seat=[0, .8, -.2], two=1)
# ---------- temple figures
def rob(p, *a): return a
def xuantian():
    """seated Xuantian Shangdi, sword raised, feet on tortoise and snake; about 1 unit tall per 22 m statue"""
    q = sx3
    robe = lambda p: smin(.06, ell(p, (0, .53, .0), (.135, .19, .1)), ell(p, (0, .3, .06), (.21, .12, .17)), cap(q(p), (.11, .3, .2), (.13, .08, .235), .078, .07), ell(p, (0, .2, 0), (.2, .2, .15)))-.006*np.sin(p[..., 1]*90+8*np.sin(p[..., 0]*14))*(p[..., 1] < .42)
    def sleeves(p): return smin(.03, cap(p, (.13, .63, 0), (.215, .5, .09), .055, .06), cap(p, (.215, .5, .09), (.2, .56, .2), .062, .045), cap(p, (-.13, .63, 0), (-.235, .47, .06), .055, .06), cap(p, (-.235, .47, .06), (-.15, .36, .19), .062, .05))
    skin = lambda p: smin(.015, ell(p, (0, .785, .03), (.052, .066, .056)), ell(p, (0, .765, .078), (.012, .018, .016)), cap(p, (0, .7, .01), (0, .75, .01), .032), ell(p, (.2, .585, .215), (.026, .03, .026)), ell(p, (-.15, .35, .215), (.028, .022, .034)))
    hair = lambda p: np.minimum(np.maximum(smin(.03, ell(p, (0, .81, .0), (.06, .062, .062)), ell(p, (0, .65, -.07), (.085, .19, .04)), cap(q(p), (.055, .77, -.01), (.085, .6, .02), .016, .01)), -ell(p, (0, .775, .075), (.05, .06, .05))), smin(.02, ell(p, (0, .7, .075), (.032, .075, .022)), cap(q(p), (.006, .75, .086), (.035, .735, .078), .007)))
    belt = lambda p: np.minimum(np.maximum(robe(p)-.012, np.abs(p[..., 1]-.44)-.02), np.minimum(np.maximum(robe(p)-.01, np.maximum(np.abs(p[..., 0])-.05, .42-p[..., 1]+0*p[..., 1])-.0) if False else np.maximum(robe(p)-.009, np.maximum(np.abs(p[..., 0])-.055, np.abs(p[..., 1]-.27)-.15)), smin(.02, ell(q(p), (.15, .64, .0), (.055, .035, .06)), ell(p, (0, .57, .09), (.07, .055, .025)))))
    crown = lambda p: np.minimum(np.maximum(ell(p, (0, .842, .012), (.058, .03, .056)), .825-p[..., 1]), np.minimum(ell(p, (0, .872, .01), (.022, .03, .02)), np.minimum(np.maximum(cyl(p, (0, .84, .02), 1, .085, .008), .045-p[..., 2]) if False else ell(p, (0, .848, .062), (.03, .022, .01)), cap(q(p), (0, .87, .01), (.07, .885, .01), .005))))
    sw = lambda p: np.minimum(np.minimum(rbox(p, (.2, .84, .22), (.013, .25, .004), .003), rbox(p, (.2, .6, .22), (.045, .012, .014), .006)), cap(p, (.2, .53, .22), (.2, .6, .22), .011))
    boot = lambda p: np.minimum(ell(q(p), (.125, .035, .27), (.05, .035, .085)), 9.)
    tort = lambda p: smin(.02, ell(p, (.14, -.005, .3), (.13, .055, .1)), ell(p, (.27, .015, .32), (.035, .03, .03)), ell(p, (.23, -.03, .38), (.03, .02, .03)), ell(p, (.05, -.03, .38), (.03, .02, .03)))
    def snake(p):
        d = 9.; t = np.linspace(0, 1, 26); P = np.c_[-.03-.24*t, -.02+.02*np.sin(t*9)+.09*np.clip(t-.8, 0, 1)*5*.35, .33+.06*np.sin(t*13)]
        for a, b in zip(P, P[1:]): d = np.minimum(d, cap(p, a, b, .02))
        return smin(.01, d, ell(p, P[-1]+A(-.01, .01, .02), (.025, .02, .035)))
    throne = lambda p: np.minimum(rbox(p, (0, .12, -.05), (.24, .12, .16), .02), np.minimum(rbox(p, (0, .4, -.17), (.22, .3, .03), .04), rbox(q(p), (.225, .3, -.02), (.03, .035, .13), .02)))
    gr = lambda a, b: lambda v, n: np.where((np.sin(v[:, 1]*70)+np.sin(v[:, 0]*50) > 1.25)[:, None], A(*b), A(*a))
    return [mesh(robe, (-.34, -.02, -.2), (.34, .76, .36), .009, 7000, 'stRobe', gr((.75, .12, .08), (1, .72, .2))), mesh(sleeves, (-.33, .28, -.1), (.33, .72, .28), .009, 3500, 'stRobe', gr((.12, .25, .55), (1, .75, .25))), mesh(skin, (-.2, .3, -.06), (.25, .87, .26), .006, 4000, 'stSkin', lambda v, n: np.where((((np.abs(np.abs(v[:, 0])-.02) < .011) & (np.abs(v[:, 1]-.795) < .005) & (v[:, 2] > .06)) | ((np.abs(np.abs(v[:, 0])-.022) < .015) & (np.abs(v[:, 1]-.808) < .004) & (v[:, 2] > .06)))[:, None], A(.08, .06, .05), A(1, 1, 1))), mesh(hair, (-.14, .45, -.13), (.14, .9, .13), .007, 3000, 'stHair'), mesh(belt, (-.26, .1, -.18), (.26, .7, .3), .008, 4000, 'gold'), mesh(crown, (-.1, .8, -.08), (.1, .92, .1), .006, 1200, 'gold'), mesh(sw, (.14, .5, .19), (.26, 1.11, .25), .0045, 700, 'chrome'), mesh(boot, (-.2, -.01, .15), (.2, .09, .37), .008, 800, 'stHair'), mesh(tort, (-.03, -.08, .17), (.33, .07, .43), .008, 1500, 'dragonBody'), mesh(snake, (-.33, -.07, .23), (0, .08, .44), .007, 1500, 'dragonBody', lambda v, n: np.tile(A(1.2, .8, .3), (len(v), 1))), mesh(throne, (-.28, -.02, -.23), (.28, .75, .14), .012, 1000, 'redwood')], {}
def guanyin():
    q = sx3; robe = lambda p: smin(.08, ell(p, (0, 1.05, 0), (.17, .36, .13)), ell(p, (0, .45, 0), (.2, .55, .16)), cap(q(p), (.15, 1.25, 0), (.2, .98, .1), .06, .07), cap(q(p), (.2, .98, .1), (.04, 1.05, .18), .065, .04))-.01*np.sin(p[..., 0]*46+4*np.sin(p[..., 1]*7))*(p[..., 1] < .85)
    hood = lambda p: np.maximum(smin(.06, ell(p, (0, 1.55, -.03), (.115, .17, .12)), ell(p, (0, 1.2, -.12), (.17, .4, .06))), -ell(p, (0, 1.52, .08), (.07, .1, .1)))
    skin = lambda p: smin(.02, ell(p, (0, 1.52, .015), (.068, .09, .075)), ell(p, (0, 1.505, .087), (.01, .02, .012)), cap(p, (0, 1.36, 0), (0, 1.45, 0), .04), ell(p, (0, 1.08, .2), (.035, .045, .03)))
    return [mesh(robe, (-.32, -.02, -.22), (.32, 1.45, .28), .018, 4000, 'stWhite'), mesh(hood, (-.2, .75, -.22), (.2, 1.75, .13), .015, 2500, 'stWhite'), mesh(skin, (-.09, 1.0, -.07), (.09, 1.63, .24), .01, 1800, 'stSkin', lambda v, n: np.where(((np.abs(np.abs(v[:, 0])-.027) < .014) & (np.abs(v[:, 1]-1.532) < .005) & (v[:, 2] > .05))[:, None], .1, 1.)*np.ones((len(v), 3))), mesh(lambda p: np.minimum(ell(p, (0, 1.64, .07), (.05, .05, .02)), ell(p, (0, 1.27, .115), (.06, .03, .02))), (-.08, 1.2, .02), (.08, 1.71, .15), .009, 500, 'gold')], {}
def dragonhead():
    """open-mouthed dragon head, about 1 unit long, mouth towards +z, walkable when scaled"""
    q = sx3
    up = lambda p: smin(.06, ell(p, (0, .62, -.12), (.27, .2, .32)), ell(p, (0, .6, .3), (.2, .1, .3)), ell(q(p), (.12, .67, .5), (.075, .07, .09)), ell(q(p), (.16, .74, .02), (.09, .06, .1)), cap(q(p), (.2, .6, -.2), (.27, .3, -.15), .12, .11))
    lo = lambda p: smin(.05, ell(p, (0, .1, .28), (.19, .06, .32)), cap(q(p), (.23, .3, -.18), (.17, .13, .2), .09, .06))
    mouth = lambda p: np.minimum(rbox(p, (0, .3, .1), (.165, .22, .7), .1), 9)
    head = lambda p: smax(.02, smin(.05, up(p), lo(p)), -mouth(p))-.005*np.sin(p[..., 2]*60)*np.sin(p[..., 0]*60)
    teeth = lambda p: np.min([np.minimum(cap(q(p), (.05+.03*i if i < 4 else .165, .52, .56-.035*i if i < 4 else .56-.09*(i-2)), (.05+.03*i if i < 4 else .165, .43 if i != 2 else .36, .57-.035*i if i < 4 else .56-.09*(i-2)), .02, .004), cap(q(p), (.04+.03*i if i < 4 else .16, .14, .53-.035*i if i < 4 else .53-.09*(i-2)), (.04+.03*i if i < 4 else .16, .22 if i != 2 else .27, .53-.035*i if i < 4 else .53-.09*(i-2)), .018, .004)) for i in range(7)], 0)
    horn = lambda p: smin(.02, cap(q(p), (.13, .78, -.2), (.2, .98, -.42), .042, .03), cap(q(p), (.2, .98, -.42), (.17, 1.14, -.62), .03, .008), cap(q(p), (.19, .95, -.4), (.3, 1.05, -.42), .022, .006))
    def mane(p):
        d = 9.
        for i in range(9): a = -.5+i*.35; d = np.minimum(d, cap(p, (.27*np.sin(a+3.1*0+(i-4)*.32), .62+.24*np.cos((i-4)*.42), -.33), (.5*np.sin((i-4)*.44), .55+.42*np.cos((i-4)*.42), -.72), .06, .012))
        return np.minimum(d, np.minimum(cap(q(p), (.2, .1, .1), (.32, -.02, -.12), .035, .008), cap(q(p), (.05, .06, .5), (.07, -.1, .55), .03, .006)))
    eye = lambda p: ell(q(p), (.185, .7, .12), (.045, .045, .05)); pup = lambda p: ell(q(p), (.215, .705, .145), (.02, .024, .026))
    wh = lambda p: smin(.01, cap(q(p), (.17, .62, .55), (.36, .72, .62), .014, .011), cap(q(p), (.36, .72, .62), (.5, .6, .5), .011, .004)); tongue = lambda p: smin(.02, cap(p, (0, .14, .1), (0, .17, .45), .05, .045), cap(p, (0, .17, .45), (0, .24, .6), .04, .012))
    B = (-.45, -.05, -.55), (.45, .9, .68)
    return [mesh(head, *B, .0135, 9000, 'dragonBody', lambda v, n: np.where((v[:, 1] < .2)[:, None], A(1.3, 1.15, .6), A(1, 1, 1))), mesh(teeth, (-.22, .1, .1), (.22, .56, .62), .009, 1600, 'stWhite'), mesh(horn, (-.36, .7, -.68), (.36, 1.18, -.1), .011, 1200, 'gold'), mesh(mane, (-.6, -.15, -.8), (.6, 1.1, .6), .014, 3000, 'mane'), mesh(eye, (-.26, .63, .04), (.26, .77, .2), .01, 500, 'stWhite'), mesh(pup, (-.26, .66, .1), (.26, .76, .2), .008, 200, 'stHair'), mesh(wh, (-.53, .55, .45), (.53, .76, .67), .01, 500, 'gold'), mesh(tongue, (-.08, .06, .02), (.08, .28, .64), .012, 400, 'mane')], {}
def tiger():
    """crouching tiger with a walk-through mouth; 1 unit tall head"""
    q = sx3
    head = lambda p: smax(.02, smin(.07, ell(p, (0, .55, 0), (.4, .42, .34)), ell(p, (0, .42, .28), (.27, .24, .16)), ell(p, (0, .56, .38), (.09, .06, .07)), ell(q(p), (.33, .93, -.04), (.11, .13, .06)), ell(p, (0, .1, .2), (.27, .09, .22))), -rbox(p, (0, .24, .3), (.19, .16, .8), .1))-.003*np.sin(p[..., 0]*80)*np.sin(p[..., 1]*70)
    body = lambda p: smin(.1, ell(p, (0, .42, -.75), (.36, .4, .75)), ell(q(p), (.32, .25, -.35), (.14, .27, .22)), ell(q(p), (.34, .25, -1.2), (.17, .28, .28)), ell(q(p), (.33, .05, -.08), (.13, .07, .2)))
    bd = lambda p: smax(.02, body(p), -rbox(p, (0, .24, -.3), (.19, .16, 2), .1))
    tail = lambda p: smin(.03, cap(p, (0, .6, -1.4), (.2, .95, -1.65), .06), cap(p, (.2, .95, -1.65), (.05, 1.25, -1.6), .055, .05))
    def st(v, n):
        s = np.sin(v[:, 2]*17+2.4*np.sin(v[:, 1]*7)+np.abs(v[:, 0])*4)+.35*np.sin(v[:, 1]*23+v[:, 2]*9); f = np.abs(np.sin(np.arctan2(v[:, 0], v[:, 1]-.5)*7))*(v[:, 2] > -.2); s = np.where(v[:, 2] > -.1, np.where((v[:, 2] < .22) & (np.sqrt(v[:, 0]**2+(v[:, 1]-.5)**2) > .3), f*1.4, 0), s); c = np.where((s > .62)[:, None], A(.05, .04, .035), A(.95, .5, .08)); w = (v[:, 1] < .33) & (np.abs(n[:, 0]) < .8) | ((v[:, 2] > .3) & (v[:, 1] < .5)); c[w & (s < .62)] = A(.95, .9, .8); return c
    teeth = lambda p: np.min([np.minimum(cap(q(p), (x, .42, .4), (x, .32 if x > .1 and x < .15 else .37, .41), .02, .005), cap(q(p), (x, .08, .4), (x, .17 if x > .1 and x < .15 else .12, .4), .02, .005)) for x in (.02, .055, .09, .13, .17)], 0)
    return [mesh(head, (-.5, -.02, -.4), (.5, 1.12, .5), .014, 9000, 'plaster', st), mesh(bd, (-.52, -.03, -1.55), (.52, .88, .15), .02, 8000, 'plaster', st), mesh(tail, (-.1, .5, -1.75), (.3, 1.35, -1.3), .016, 900, 'plaster', st), mesh(teeth, (-.22, .05, .35), (.22, .46, .46), .01, 700, 'stWhite'), mesh(lambda p: ell(q(p), (.15, .66, .29), (.06, .055, .04)), (-.24, .58, .22), (.24, .74, .35), .011, 400, 'gold'), mesh(lambda p: np.minimum(ell(q(p), (.15, .665, .325), (.026, .028, .016)), ell(p, (0, .585, .435), (.05, .028, .02))), (-.24, .54, .28), (.24, .74, .47), .009, 300, 'stHair')], {}
def lion():
    q = sx3
    b = lambda p: smin(.05, ell(p, (0, .55, -.08), (.17, .27, .2)), ell(p, (0, .35, -.16), (.2, .22, .24)), cap(q(p), (.12, .5, .1), (.12, .06, .19), .062, .055), ell(q(p), (.12, .035, .24), (.06, .04, .085)), ell(q(p), (.19, .16, -.08), (.09, .16, .18)), ell(p, (0, .86, .06), (.18, .17, .17)), ell(p, (0, .82, .2), (.1, .075, .075)), ell(q(p), (.13, .97, .02), (.05, .035, .03)), ell(p, (0, .62, -.36), (.1, .18, .06)))
    curls = lambda p: np.min([ell(q(p), (.17*np.sin(t)+.01, .84+.19*np.cos(t), z), (.047, .047, .047)) for t in np.linspace(.2, 2.6, 7) for z in (-.04, -.11)], 0)
    f = lambda p: smax(.01, smin(.015, b(p), curls(p), cap(q(p), (0, .7, .19), (.12, .68, .1), .02), ell(p, (0, .66, .22), (.032, .035, .03)), ell(q(p), (.068, .885, .205), (.03, .024, .024)), ell(q(p), (.068, .925, .195), (.045, .015, .03)), ell(p, (0, .85, .275), (.045, .028, .03))), -ell(p, (0, .785, .29), (.07, .017, .06)))
    ped = lambda p: np.minimum(np.minimum(rbox(p, (0, -.08, 0), (.29, .05, .38), .01), rbox(p, (0, -.3, 0), (.25, .2, .34), .01)), rbox(p, (0, -.52, 0), (.31, .06, .4), .012))
    return [mesh(f, (-.3, -.01, -.45), (.3, 1.08, .35), .011, 8000, 'stone'), mesh(ped, (-.33, -.6, -.42), (.33, -.02, .42), .02, 500, 'stone')], {}
def egret():
    b = lambda p: smin(.03, ell(p, (0, .42, -.02), (.065, .075, .17), rot('x', .35)), cap(p, (0, .47, .1), (0, .56, .17), .03, .02), cap(p, (0, .56, .17), (0, .66, .12), .018, .015), cap(p, (0, .66, .12), (0, .75, .17), .015), ell(p, (0, .77, .19), (.02, .021, .034))); l = lambda p: np.minimum(np.minimum(cap(p, (.025, .36, -.01), (.027, .01, .01), .006), cap(p, (-.025, .36, -.01), (-.03, .01, .03), .006)), np.minimum(cap(p, (0, .77, .21), (0, .755, .3), .008, .002), cap(sx3(p), (.028, .008, .02), (.045, .006, .06), .006)))
    return [mesh(b, (-.09, .3, -.25), (.09, .82, .25), .008, 900, 'stWhite'), mesh(l, (-.07, 0, -.04), (.07, .8, .32), .0055, 500, 'stHair')], {}
