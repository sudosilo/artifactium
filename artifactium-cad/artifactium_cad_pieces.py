"""Every Artifactium reference piece, drawn as real parts that fit together."""
import math, sys
from artifactium_cad_core import *
W = cq.Workplane
def rot(w, ax, deg, at=(0, 0, 0)):
    a = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[ax]
    return w.rotate(at, tuple(p + q for p, q in zip(at, a)), deg)
def slab(l, w, t, r=0, z=0):
    b = W('XY').workplane(offset=z).rect(l, w).extrude(t); return b.edges('|Z').fillet(r) if r else b
def cloth(l, w, t, z, r=2, hole=0):
    b = slab(l, w, t, r, z)
    if hole: b = b.faces('>Z').workplane(origin=(0, 0, 0)).hole(hole)
    return b.edges('|Z').fillet(0.01) if False else b
def cross_recess(z, d, deep):
    """Phillips style recess cutter, point down from z"""
    c = None
    for a in (0, 90):
        k = W('XY').workplane(offset=z + 0.02).rect(d, d * 0.27).workplane(offset=-deep).rect(d * 0.36, d * 0.16).loft()
        k = rot(k, 'z', a); c = k if c is None else c.union(k)
    return c
def screw(d, L, head='pan', pitch=None, z=0, wood=False):
    """Screw with its head underside (or flat top for countersunk) at z, shank pointing down."""
    p = pitch or d * 0.17 + 0.05; dk = d * (1.85 if head == 'pan' else 2.0); k = d * 0.62
    if head == 'pan':
        h = lathe([(0, 0), (dk/2, 0), (dk/2, k*0.45), (dk*0.40, k*0.86), (dk*0.24, k), (0, k)]).edges('%CIRCLE').edges('>Z').fillet(k*0.1)
        h = h.cut(cross_recess(k, d * 1.05, k * 0.85)); top = 0
    else:
        h = lathe([(0, 0), (dk/2, 0), (dk/2, -d*0.08), (d*0.42, -d*0.58), (0, -d*0.58)]); h = h.cut(cross_recess(0, d * 1.05, d * 0.5)); top = -d * 0.5
    dep = p * 0.62; core = d / 2 - dep
    if wood:
        th = thread(d/2, p*1.5, -L, top - d*0.25, p*0.8, 36, taper_lo=False); n = np.linalg.norm
        for i, v in enumerate(th.v):  # draw the thread down to a point
            f = min(1, (v[2] + L) / (d * 1.6) * 0.9 + 0.06); th.v[i, :2] *= f
        th.e = np.array([[*(np.array(e[:2]) * min(1, (e[2]+L)/(d*1.6)*0.9+0.06)), e[2], *(np.array(e[3:5]) * min(1, (e[5]+L)/(d*1.6)*0.9+0.06)), e[5]] for e in th.e])
        shank = W('XY').workplane(offset=top - d*0.3).circle(d*0.42).extrude(d*0.32)
        m = [h, shank, th]
    else:
        m = [h, W('XY').workplane(offset=-L).circle(core * 0.98).extrude(L + top + 0.01), thread(d/2, p, -L, top, dep, 40)]
    return join(m).moved((0, 0, z))
def nut(af, t, d, pitch, z=0):
    n = W('XY').polygon(6, af / math.cos(PI/6)).circle(d/2 * 1.0).extrude(t)
    ch = lathe([(0, -0.01), (af*0.5, -0.01), (af*0.62, af*0.07), (af*0.62, t - af*0.07), (af*0.5, t + 0.01), (0, t + 0.01)])
    n = n.intersect(ch)
    return join([n, thread(d/2 * 1.02, pitch, 0.02, t - 0.02, pitch*0.55, 40, inner=True, taper_lo=False)]).moved((0, 0, z))
def washer(di, do, t, z=0): return W('XY').workplane(offset=z).circle(do/2).circle(di/2).extrude(t).edges('>Z').fillet(t*0.25)

ALL = []
def piece(f): ALL.append(f); return f

# ---------------------------------------------------------------- closures
@piece
def zipper():
    p = Piece('art_zipper', 'Zipper slider on its chain', 'Closures', 'zipper-slider', 'Zipper', 'A metal zipper: the slider wedge parts the teeth going one way and presses them together going the other.', [0.75, 0.95, 1])
    pitch, N, L = 2.6, 25, 65.0
    tooth = W('XY').rect(1.2, 4.0).extrude(2.6).translate((0, 1.1, -1.3)).edges('|X').fillet(0.45)
    cup = W('XY').sphere(0.42).translate((0.5, -0.1, 0))
    slot = W('XY').rect(3, 2.2).extrude(0.7).translate((0, 3.2, -0.35))
    tooth = tooth.cut(slot).union(cup.translate((0.12, 0, 0)))
    tm = tomesh(tooth, 0.04, 0.5)
    left = join([tm.moved((-L/2 + 1.2 + i*pitch, 0, 0)) for i in range(N)])
    tr = Mesh(tm.v * [1, -1, 1], tm.n * [1, -1, 1], tm.f[:, ::-1], (tm.e.reshape(-1, 3) * [1, -1, 1]).reshape(-1, 6))
    right = join([tr.moved((-L/2 + 1.2 + pitch/2 + i*pitch, 0, 0)) for i in range(N - 1)])
    def tape(sg):
        sec = [(2.0, -0.33), (2.0, 0.33)] + [(2.1 + 0.9 * (i % 2 == 0) * 0 + i * 0.75, 0.33 + (0.09 if i % 2 else 0)) for i in range(1, 17)]
        sec += [(y, -z) for y, z in reversed(sec[2:])] + [(2.0, -0.33)]
        xs = np.linspace(-L/2, L/2, 66); P = np.array([[(x, sg*y, z) for x in xs] for y, z in sec])
        e = []
        for y, z in ((2.0, .33), (14.1, .42), (14.1, -.42)):
            e += [(xs[i], sg*y, z, xs[i+1], sg*y, z) for i in range(65)]
        m = grid_mesh(P, False, sg > 0, e); return m
    out = [(-6.6, 3.7), (-6.0, 4.6), (-1.0, 4.7), (2.2, 6.0), (4.6, 6.9), (6.4, 6.1), (7.2, 3.4)]
    def plate(z, t):
        w = W('XY').workplane(offset=z).moveTo(*out[0]).spline(out[1:], includeCurrent=True).lineTo(7.2, -3.4).spline([(x, -y) for x, y in reversed(out[:-1])], includeCurrent=True).close().extrude(t)
        return w
    top = plate(1.5, 1.15).edges('>Z').fillet(0.4); bot = plate(-2.65, 1.15).edges('<Z').fillet(0.4)
    chan = W('XY').workplane(offset=-3).moveTo(-9, 3.55).lineTo(-1.2, 3.55).lineTo(3.6, 5.7).lineTo(9, 5.7).lineTo(9, -5.7).lineTo(3.6, -5.7).lineTo(-1.2, -3.55).lineTo(-9, -3.55).close().extrude(6)
    lipT = plate(0.55, 1.0).cut(chan); lipB = plate(-1.55, 1.0).cut(chan)
    wedge = W('XY').workplane(offset=-1.6).moveTo(1.6, 0).spline([(3.6, 1.15), (5.4, 1.5), (7.0, 1.25)], includeCurrent=True).lineTo(7.0, -1.25).spline([(5.4, -1.5), (3.6, -1.15), (1.6, 0)], includeCurrent=True).close().extrude(3.2)
    arch = W('XZ').moveTo(-4.4, 2.5).lineTo(-4.4, 4.6).threePointArc((-3.6, 5.9), (-2.2, 6.2)).lineTo(2.4, 6.2).threePointArc((3.9, 5.9), (4.6, 4.6)).lineTo(4.6, 2.5).lineTo(3.3, 2.5).lineTo(3.3, 4.2).threePointArc((2.9, 5.0), (2.1, 5.2)).lineTo(-1.9, 5.2).threePointArc((-2.8, 5.0), (-3.2, 4.2)).lineTo(-3.2, 2.5).close().extrude(1.25, both=True)
    body = top.union(lipT).union(bot).union(lipB).union(wedge).union(arch)
    body = body.cut(W('XY').workplane(offset=1).center(2.35, 0).rect(1.0, 0.8).extrude(2))
    pull = W('XY').workplane(offset=3.25).moveTo(1.0, 2.6).lineTo(-5.4, 2.6).spline([(-9, 2.0), (-14, 2.6), (-22, 4.1), (-27.5, 3.9), (-30.2, 0), (-27.5, -3.9), (-22, -4.1), (-14, -2.6), (-9, -2.0), (-5.4, -2.6)], includeCurrent=True).lineTo(1.0, -2.6).close().extrude(1.3)
    pull = pull.edges('|Z').edges('>X').fillet(0.6).faces('>Z or <Z').edges().fillet(0.32)
    pull = pull.cut(W('XY').workplane(offset=3).center(-2.75, 0).rect(5.0, 3.0).extrude(3).edges('|Z').fillet(0.5)).cut(W('XY').workplane(offset=3).center(-25.2, 0).circle(1.7).extrude(3))
    pull = pull.cut(W('XY').workplane(offset=4.35).center(-17.2, 0).rect(7.5, 3.2).extrude(1).edges('|Z').fillet(0.9))
    leaf = W('XZ').moveTo(-2.6, 4.75).lineTo(1.7, 4.95).lineTo(2.2, 4.6).lineTo(2.2, 0.9).lineTo(2.55, 0.9).lineTo(2.55, 4.8).lineTo(1.9, 5.15).lineTo(-2.6, 4.98).close().extrude(0.32, both=True)
    p.part('Chain', 'Left teeth', left, 'brass', (0, 13, 0), N, chain=1, material='Brass', process='Stamped from flat wire and crimped to the tape', purpose='Each tooth has a bump that sits in the cup of the next one')
    p.part('Chain', 'Right teeth', right, 'brass', (0, -13, 0), N - 1, chain=-1, material='Brass', process='Stamped from flat wire and crimped to the tape')
    p.part('Tape', 'Left tape', tape(1), 'canvas', (0, 22, 0), chain=1, material='Woven polyester', process='Woven with a corded edge')
    p.part('Tape', 'Right tape', tape(-1), 'canvas', (0, -22, 0), chain=-1, material='Woven polyester', process='Woven with a corded edge')
    p.part('Slider', 'Slider body', body, 'nickel', (0, 0, 13), rides=1, finish=1, material='Zinc alloy', process='Zinc die cast, then plated', spec='Y shaped channel with a wedge', purpose='The wedge parts the teeth, the narrow end squeezes them shut')
    p.part('Slider', 'Lock leaf', leaf, 'spring', (0, 0, 32), rides=1, material='Spring steel', process='Stamped and bent', purpose='Drops a pin between teeth so the slider stays put until you lift the pull')
    p.part('Slider', 'Pull tab', pull, 'nickel', (-14, 0, 24), rides=1, finish=1, material='Zinc alloy', process='Die cast', spec='Logo pad on the face', purpose='The flat pad is where a maker stamps a name or initials')
    p.d['chainMotion'] = dict(travel=17, body=['Slider body', 'Lock leaf', 'Pull tab'], pull='Pull tab', pivot=[0, 3.9, 0], lift=38)
    return p

@piece
def snap():
    p = Piece('art_snap', 'Snap fastener', 'Closures', 'snap', 'Snap fastener', 'Four parts through two layers of cloth. The stud pops past a ring spring in the socket.', [0.8, 0.55, 1])
    cap = lathe([(0, 9.0), (4, 8.7), (6.6, 7.6), (7.5, 6.2), (7.1, 5.6), (6.7, 5.9), (6.4, 6.9), (3.8, 7.9), (2.0, 8.0), (2.0, 4.0), (2.75, 3.3), (2.5, 3.0), (1.55, 3.7), (1.55, 7.9), (0, 8.1)])
    sock = lathe([(2.1, 4.6), (6.4, 4.6), (6.7, 4.2), (6.4, 3.8), (4.6, 3.9), (4.5, 2.0), (4.0, 1.7), (3.0, 1.7), (3.0, 2.0), (3.9, 2.1), (3.9, 4.0), (2.1, 4.1)])
    ringp = [(3.05*math.cos(a), 3.05*math.sin(a), 2.65) for a in np.linspace(0.35, 2*PI - 0.35, 60)]
    stud = lathe([(1.9, 0.0), (6.0, 0.0), (6.4, 0.4), (6.0, 0.7), (2.7, 0.9), (2.5, 1.8), (2.95, 2.6), (2.8, 3.1), (1.6, 3.35), (1.6, 2.9), (2.3, 2.7), (2.0, 1.9), (2.1, 0.5), (1.9, 0.5)])
    post = lathe([(0, -2.2), (5.0, -2.2), (6.5, -1.9), (6.9, -1.4), (6.5, -1.2), (5.0, -1.5), (1.8, -1.6), (1.8, 1.9), (2.15, 2.5), (1.95, 2.75), (1.4, 2.2), (1.4, -1.5), (0, -1.6)])
    c1 = slab(26, 22, 1.25, 3, 4.55).cut(W('XY').circle(2.05).extrude(20)); c2 = slab(26, 22, 1.2, 3, -1.2).cut(W('XY').workplane(offset=-5).circle(1.85).extrude(20))
    up = ['Cap', 'Socket', 'Ring spring', 'Upper cloth']
    p.part('Socket side', 'Cap', cap, 'nickel', (0, 0, 20), finish=1, material='Brass, nickel plated', process='Drawn and rolled over a tube post', purpose='The face you see and press')
    p.part('Cloth', 'Upper cloth', c1, 'denim', (0, 0, 13), material='Cotton', process='Woven')
    p.part('Socket side', 'Socket', sock, 'nickel', (0, 0, 7), finish=1, material='Brass, nickel plated', process='Drawn and stamped')
    p.part('Socket side', 'Ring spring', tube_path(ringp, 0.28), 'spring', (0, 0, 2), material='Spring steel wire', process='Wire formed', purpose='Opens as the stud goes in, then closes around its neck')
    p.part('Stud side', 'Stud', stud, 'nickel', (0, 0, -5), finish=1, material='Brass, nickel plated', process='Drawn and stamped')
    p.part('Cloth', 'Lower cloth', c2, 'denim', (0, 0, -11), material='Cotton', process='Woven')
    p.part('Stud side', 'Post', post, 'nickel', (0, 0, -17), finish=1, material='Brass, nickel plated', process='Drawn', purpose='Punches through the cloth and gets rolled over inside the stud')
    p.move(up, 'slide', (0, 0, 1), amt=9, win=(0.05, 0.95), ramp=0.2)
    return p

@piece
def turnlock():
    p = Piece('art_turnlock', 'Turn lock clasp', 'Closures', 'turnlock', 'Turn lock clasp', 'The twist lock off a purse flap. Turn the oval crossways and the flap cannot lift past it.', [0.75, 1.0, 1])
    frame = slab(36, 24, 1.8, 6, 2.2).faces('>Z').edges().fillet(0.7)
    slotw = W('XY').slot2D(17.5, 7.6).extrude(20)
    rim = W('XY').workplane(offset=3.8).slot2D(21.5, 11.6).extrude(1.0).faces('>Z').edges().fillet(0.45)
    frame = frame.union(rim).cut(slotw)
    pos = [(sx*13.6, sy*7.6) for sx in (1, -1) for sy in (1, -1)]
    for x, y in pos: frame = frame.cut(W('XY').center(x, y).circle(0.95).extrude(10)).cut(lathe([(0, 4.1), (1.75, 4.1), (0.9, 3.1), (0, 3.1)]).translate((x, y, 0)))
    flap = slab(52, 36, 2.0, 5, 0.2).cut(slotw)
    base = slab(52, 36, 2.0, 5, -3.0).cut(W('XY').workplane(offset=-5).circle(3.0).extrude(10))
    for x in (9, -9): base = base.cut(W('XY').workplane(offset=-5).center(x, 0).rect(1.0, 4.4).extrude(10))
    seat = slab(27, 8.5, 0.9, 3, -1.0).cut(W('XY').workplane(offset=-3).circle(1.7).extrude(10))
    for x in (9, -9): seat = seat.union(W('XY').workplane(offset=-6.4).center(x, 0).rect(0.8, 4.0).extrude(5.6))
    back = slab(27, 11, 0.8, 3, -4.2).cut(W('XY').workplane(offset=-6).circle(3.1).extrude(8))
    for x in (9, -9): back = back.cut(W('XY').workplane(offset=-6).center(x, 0).rect(1.1, 4.4).extrude(5))
    knob = W('XY').workplane(offset=5.1).ellipse(8.0, 3.3).extrude(3.0).faces('>Z').edges().fillet(1.2).faces('<Z').edges().fillet(0.3)
    knob = knob.union(W('XY').workplane(offset=-0.05).circle(2.5).extrude(5.4)).union(W('XY').workplane(offset=-3.4).circle(1.55).extrude(4)).union(W('XY').workplane(offset=-4.1).circle(2.6).extrude(0.8))
    scr = [screw(1.7, 4.2, 'flat', 0.42, 4.1).moved((x, y, 0)) for x, y in pos]
    p.part('Flap side', 'Corner screws', scr, 'brass', (0, 0, 34), 4, tol=0.02, finish=1, material='Brass', thread='M1.6 class', process='Cold headed and rolled')
    p.part('Flap side', 'Frame', frame, 'gold', (0, 0, 25), finish=1, material='Zinc alloy or brass', process='Die cast, polished and plated', purpose='The slot only passes the turn piece when it lines up. Brand marks usually sit here')
    p.part('Leather', 'Flap', flap, 'leather', (0, 0, 14), material='Leather', process='Die cut and edge painted')
    p.part('Body side', 'Turn piece', knob, 'gold', (0, 0, 7), finish=1, material='Zinc alloy', process='Die cast, post riveted at the back', purpose='Oval, so a quarter turn locks it')
    p.part('Body side', 'Seat plate', seat, 'gold', (0, 0, -3), finish=1, material='Steel', process='Stamped with two bend over prongs')
    p.part('Leather', 'Bag body', base, 'leather', (0, 0, -13), material='Leather', process='Die cut')
    p.part('Body side', 'Back plate', back, 'nickel', (0, 0, -22), material='Steel', process='Stamped', purpose='The prongs fold over this on the inside of the bag')
    p.move(['Turn piece'], 'rot', (0, 0, 1), amt=90, win=(0, 1), ramp=0.16, invert=True)
    p.move(['Frame', 'Flap', 'Corner screws'], 'slide', (0, 0, 1), amt=16, win=(0.2, 0.8), ramp=0.3)
    return p

def rrect(l, w, r, n=10, z=0):
    pts = []
    for cx, cy, a0 in ((l/2-r, w/2-r, 0), (-l/2+r, w/2-r, 90), (-l/2+r, -w/2+r, 180), (l/2-r, -w/2+r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90*k/n); pts.append((cx + r*math.cos(a), cy + r*math.sin(a), z))
    return pts + [pts[0], ]
def loopwire(pts, r, seg=16):
    m = 6; out = []
    for a, b in zip(pts[:-1], pts[1:]):
        k = max(1, int(math.dist(a, b) / 1.5)); out += [tuple(np.array(a) + (np.array(b)-np.array(a))*i/k) for i in range(k)]
    out.append(out[0]); q = np.array(out[:-1]); T = np.roll(q, -1, 0) - np.roll(q, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    P = np.zeros((seg, len(q) + 1, 3)); up = np.array([0, 0, 1.0])
    for j in range(len(q) + 1):
        t = T[j % len(q)]; u = np.cross(t, up); u /= np.linalg.norm(u)
        for i in range(seg): a = 2*PI*i/seg; P[i, j] = q[j % len(q)] + r*(math.cos(a)*u + math.sin(a)*up)
    return grid_mesh(P, True, False)

@piece
def buckle():
    p = Piece('art_buckle', 'Roller buckle', 'Closures', 'buckle', 'Roller buckle', 'A belt or strap buckle. The prong hooks around the back bar and rests on a roller so leather slides instead of wearing.', [0.7, 0.95, 1])
    fr = loopwire(rrect(36, 44, 6), 2.0)
    roller = rot(W('XY').circle(3.0).circle(2.15).extrude(31), 'x', 90).translate((18, 15.5, 0)).edges().fillet(0.25)
    arc = [(-18 + 3.35*math.cos(a), 0, 3.35*math.sin(a)) for a in np.linspace(math.radians(-60), math.radians(-275), 26)]
    a = arc[-1]; tongue = arc + [(-14, 0, 3.5), (-6, 0, 3.9), (4, 0, 4.2), (13, 0, 4.3), (18, 0, 4.35), (21.0, 0, 3.9), (22.6, 0, 3.1)]
    # smooth the tongue
    q = np.array(tongue); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; from scipy.interpolate import PchipInterpolator as PI_
    ss = np.linspace(0, s[-1], 90); q2 = np.stack([PI_(s, q[:, i])(ss) for i in range(3)], 1)
    pr = tube_path(q2, 1.3, 16)
    strapB = slab(40, 30, 2.6, 2, 0).translate((-41, 0, -1.3))
    bent = W('XZ').moveTo(-22, -4.9).lineTo(-18, -4.9).threePointArc((-13.1, 0), (-18, 4.9)).lineTo(-60, 4.9).lineTo(-60, 2.3).lineTo(-18, 2.3).threePointArc((-15.7, 0), (-18, -2.3)).lineTo(-60, -2.3).lineTo(-60, -4.9).close().extrude(15, both=True)
    bent = bent.cut(W('XY').workplane(offset=-10).center(-16, 0).slot2D(16, 3.4).extrude(20))
    st = [rot(W('XY').circle(1.6).extrude(12), 'z', 0).translate((-30, y, -6)) for y in (8, -8)]
    riv = [lathe([(0, 6.0), (2.0, 5.8), (2.6, 4.95), (1.0, 4.95), (1.0, -4.95), (2.6, -4.95), (2.0, -5.8), (0, -6.0)]).translate((-31, y, 0)) for y in (8, -8)]
    for y in (8, -8): bent = bent.cut(W('XY').workplane(offset=-10).center(-31, y).circle(1.05).extrude(20))
    p.part('Buckle', 'Frame', fr, 'nickel', (0, 0, 0), finish=1, material='Zinc alloy or steel wire', process='Cast, or bent wire welded at the back bar')
    p.part('Buckle', 'Roller', roller, 'nickel', (20, 0, 0), finish=1, material='Steel tube', process='Rolled from sheet', purpose='Spins as the strap pulls through')
    p.part('Buckle', 'Prong', pr, 'nickel', (0, 0, 20), finish=1, material='Steel wire', process='Drawn wire, bent around the bar')
    p.part('Strap', 'Strap end', bent, 'leather', (-26, 0, 0), material='Leather', process='Folded and riveted, with a slot for the prong')
    p.part('Strap', 'Strap rivets', riv, 'nickel', (-26, 0, 18), 2, finish=1, material='Steel', process='Cold headed')
    p.move(['Prong'], 'rot', (0, 1, 0), (-18, 0, 0), -95, ramp=0.4)
    p.move(['Roller'], 'rot', (0, 1, 0), (18, 0, 0), 360, ramp=0.45)
    return p

@piece
def sidebuckle():
    p = Piece('art_sidebuckle', 'Side release buckle', 'Closures', 'buckle', 'Side release buckle', 'The plastic buckle on backpacks and luggage. Squeeze the two arms and they clear the windows.', [0.65, 1.1, 1])
    out = W('XY').workplane(offset=-5).polyline([(-15, -13), (-15, 13), (-10, 16), (15, 16), (15, -16), (-10, -16)]).close().extrude(10)
    out = out.edges('|Z').fillet(2.2).edges('>Z or <Z').fillet(1.5)
    cav = W('XY').workplane(offset=-3).center(3, 0).rect(26, 25.5).extrude(6)
    fem = out.cut(cav)
    for s in (1, -1): fem = fem.cut(W('XY').workplane(offset=-3).center(-1.5, s*14).rect(13, 7).extrude(6))
    bar = slab(6, 30, 5, 2, -2.5).translate((-22, 0, 0)); arms = slab(12, 4, 5, 0, -2.5)
    fem = fem.union(bar).union(arms.translate((-17, 13, 0))).union(arms.translate((-17, -13, 0)))
    arm = W('XY').workplane(offset=-2.6).moveTo(18, 11.9).lineTo(8, 11.6).lineTo(5.0, 13.6).spline([(0, 14.8), (-6, 13.0), (-7.2, 11.4)], includeCurrent=True).lineTo(-7.0, 9.6).spline([(-2, 10.6), (3, 9.4), (9, 8.6), (18, 7.4)], includeCurrent=True).close().extrude(5.2).edges('|X or |Y').chamfer(0.01) if False else \
          W('XY').workplane(offset=-2.6).polyline([(18, 11.9), (7.6, 11.6), (5.2, 14.6), (0, 14.4), (-4.5, 13.0), (-7.4, 10.8), (-6.6, 9.4), (-1, 10.6), (3, 9.6), (9, 8.6), (18, 7.4)]).close().extrude(5.2)
    arm = arm.edges('|Z').fillet(0.55)
    rail = slab(26, 4.6, 5.2, 1.5, -2.6).translate((5, 0, 0))
    head = slab(7, 32, 9.5, 2.5, -4.75).translate((19.6, 0, 0)).faces('>Z or <Z').edges().fillet(1.2)
    hb = slab(5, 30, 5, 2, -2.5).translate((31, 0, 0)); ha = slab(12, 4, 5, 0, -2.5)
    male = head.union(rail).union(arm).union(arm.mirror('XZ')).union(hb).union(ha.translate((26, 13, 0))).union(ha.translate((26, -13, 0)))
    def web(x, s):
        r = 3.6 if s < 0 else 3.6
        w = W('XZ').moveTo(x + s*30, -r-1.4).lineTo(x, -r-1.4).threePointArc((x - s*(r+1.4), 0), (x, r+1.4)).lineTo(x + s*30, r+1.4).lineTo(x + s*30, r).lineTo(x, r).threePointArc((x - s*r, 0), (x, -r)).lineTo(x + s*30, -r).close().extrude(11, both=True)
        return w
    p.part('Buckle', 'Socket half', fem, 'plastic', (-14, 0, 0), material='Acetal plastic', process='Injection molded', purpose='Two side windows catch the arms')
    p.part('Buckle', 'Prong half', male, 'plasticblue', (14, 0, 0), material='Acetal plastic', process='Injection molded', purpose='The arms are springs, molded in one piece')
    p.part('Webbing', 'Left strap', web(-22, -1), 'canvas', (-32, 0, 0), material='Nylon webbing', process='Woven')
    p.part('Webbing', 'Right strap', web(31, 1), 'canvas', (32, 0, 0), material='Nylon webbing', process='Woven')
    p.move(['Prong half', 'Right strap'], 'slide', (1, 0, 0), amt=26, ramp=0.35)
    return p

@piece
def toggle():
    p = Piece('art_toggle', 'Duffle coat toggle', 'Closures', 'toggle', 'Coat toggle', 'A turned wood toggle and its cord, off a duffle coat.', [0.7, 0.9, 1])
    pts = [(0, -25), (2.0, -24.6), (3.6, -22.5), (5.0, -16), (5.9, -8), (5.9, -4.5), (5.0, -3.2), (4.7, 0), (5.0, 3.2), (5.9, 4.5), (5.9, 8), (5.0, 16), (3.6, 22.5), (2.0, 24.6), (0, 25)]
    t = lathe(pts); t = t.edges('%CIRCLE').fillet(0.4) if False else t
    for z in (1.6, -1.6): t = t.cut(rot(W('XY').circle(1.35).extrude(20, both=True), 'x', 90).translate((0, 0, z)))
    t = rot(t, 'y', 90)
    c = []
    for s in (1, -1):
        ang = np.linspace(0, 1, 60); path = [(s*1.6, -46 + 0, -3.0)]
    def strand(s):
        k = [(s*2.2, 44, -3.6), (s*2.4, 30, -3.6), (s*2.2, 14, -3.4), (s*1.6, 7.6, -1.6), (s*1.6, 4.0, 0), (s*1.6, -4.0, 0), (s*1.6, -5.6, -0.4)]
        return k
    from scipy.interpolate import splprep, splev
    mid = [(1.6*math.cos(a), -6.0 - 1.3*math.sin(a), -0.5) for a in np.linspace(0, PI, 7)]
    K = strand(1) + mid + strand(-1)[::-1]; tck, _ = splprep(np.array(K).T, s=0.3, k=3); q = np.array(splev(np.linspace(0, 1, 220), tck)).T
    cord = tube_path(q, 1.2, 14)
    # twisted lay on the cord
    patch = slab(30, 26, 2.2, 5, -6.6).translate((0, 46, 0)); st = patch.faces('>Z').edges().fillet(0.5)
    p.part('Toggle', 'Toggle', t, 'wood', (0, 0, 16), material='Beech wood', process='Turned on a lathe, drilled and stained', purpose='Turns sideways to pass the loop')
    p.part('Cord', 'Cord', cord, 'cord', (0, 0, 0), material='Waxed cotton', process='Braided')
    p.part('Cord', 'Leather patch', st, 'leather', (0, 12, -10), material='Leather', process='Die cut', purpose='Sewn over the cord ends to hold them to the coat')
    p.move(['Toggle'], 'rot', (0, 0, 1), amt=90, ramp=0.4)
    return p

@piece
def swivel():
    p = Piece('art_swivel', 'Swivel snap hook', 'Closures', 'swivel-hook', 'Swivel snap hook', 'The clip on the end of a purse or luggage strap. The gate springs shut and the ring turns freely.', [0.8, 0.45, 1])
    from scipy.interpolate import splprep, splev
    k = [(0, 0, 0), (5.2, 0, 3.0), (8.2, 0, 9), (8.4, 0, 16), (6.0, 0, 22.4), (0.5, 0, 25.4), (-4.6, 0, 23.6), (-7.2, 0, 19.6)]
    tck, _ = splprep(np.array(k).T, s=0, k=3); q = np.array(splev(np.linspace(0, 1, 90), tck)).T
    hookm = tube_path(q, 2.1, 20)
    tip = W('XY').sphere(2.1).translate(tuple(q[-1]))
    neck = lathe([(0, -9), (3.2, -9), (3.8, -8.4), (3.8, -3), (4.6, 0), (4.0, 2.2), (0, 2.8)]).cut(W('XY').workplane(offset=-10).circle(1.75).extrude(7.4)).cut(W('XY').workplane(offset=-7.0).circle(2.75).extrude(2.6))
    ears = W('XZ').center(-4.4, 1.2).circle(2.6).extrude(2.2, both=True).union(W('XY').box(5, 4.4, 4).translate((-2.2, 0, 0.6))).cut(W('XZ').center(-4.4, 1.4).rect(5.4, 7).extrude(1.15, both=True))
    ears = ears.cut(W('XZ').center(-4.4, 1.2).circle(0.75).extrude(5, both=True))
    gate = W('XZ').moveTo(-5.5, 0.4).threePointArc((-4.4, -0.6), (-3.3, 0.6)).lineTo(-5.2, 17.6).threePointArc((-6.3, 18.4), (-7.6, 17.4)).lineTo(-6.6, 8).lineTo(-9.0, 7.2).lineTo(-8.6, 5.6).lineTo(-6.0, 4.6).close().extrude(1.0, both=True).edges('|Y').fillet(0.22)
    gate = gate.cut(W('XZ').center(-4.4, 1.2).circle(0.78).extrude(5, both=True))
    pin = W('XZ').center(-4.4, 1.2).circle(0.7).extrude(2.45, both=True).faces('>Y or <Y').edges().fillet(0.2)
    spr = helix_spring(1.25, 0.18, -0.9, 0.9, 4, 0.6, 22).moved((0, 0, 0), ('x', 90)).moved((-4.4, 0, 1.2))
    legs = join([spr, tube_path([(-3.2, 0.7, 1.4), (-4.4, 0.4, 5), (-5.6, 0.2, 9)], 0.18, 8), tube_path([(-3.2, -0.7, 1.2), (-1.8, -0.8, 2.6), (-0.6, -0.8, 3.2)], 0.18, 8)])
    stem = lathe([(0, -4.6), (2.4, -4.6), (2.5, -5.0), (2.5, -6.2), (1.5, -6.6), (1.5, -11.8), (0, -11.8)])
    D = [(-9, -14.2), (-10.4, -16), (-10.4, -20.5), (-9, -22.2), (9, -22.2), (10.4, -20.5), (10.4, -16), (9, -14.2)]
    ringd = W('XZ').center(0, -17.6).rect(24, 11.6).extrude(1.7, both=True).edges('|Y').fillet(3.6).cut(W('XZ').center(0, -17.6).rect(18.6, 6.2).extrude(4, both=True).edges('|Y').fillet(1.8)).edges().fillet(0.7).union(stem)
    p.part('Hook', 'Hook body', join([hookm, tip, neck.union(ears)]), 'gold', (0, 0, 0), finish=1, material='Zinc alloy', process='Die cast, polished and plated', purpose='Parting lines and a maker mark usually show on the flat of the neck')
    p.part('Gate', 'Gate', gate, 'gold', (-15, 0, 4), finish=1, material='Zinc alloy', process='Die cast')
    p.part('Gate', 'Gate spring', legs, 'spring', (-7, 0, -1), material='Spring steel wire', process='Coiled')
    p.part('Gate', 'Hinge pin', pin, 'nickel', (-4, -14, 0), material='Steel', process='Cut wire, peened over')
    p.part('Swivel', 'Swivel ring', ringd, 'gold', (0, 0, -15), finish=1, material='Zinc alloy', process='Die cast, stem riveted inside the neck', purpose='Strap loops through here')
    p.move(['Gate'], 'rot', (0, 1, 0), (-4.4, 0, 1.2), 24, win=(0, 0.5), ramp=0.35)
    p.move(['Swivel ring'], 'rot', (0, 0, 1), amt=360, win=(0.4, 1), ramp=0.5, once=True)
    return p

# ---------------------------------------------------------------- fasteners
@piece
def screwset():
    p = Piece('art_screwset', 'Machine screw, washers and nut', 'Fasteners', 'machine-screw', 'Machine screw set', 'An M5 pan head screw clamping two plates, with a flat washer, split lock washer and hex nut.', [0.8, 0.5, 1])
    p.part('Screw', 'Machine screw', screw(5, 22, 'pan', 0.8, 9), 'steel', (0, 0, 22), tol=0.02, finish=1, material='Steel, zinc plated', thread='M5 x 0.8', spec='Pan head, cross recess, 22 mm long', process='Cold headed, thread rolled, zinc plated')
    p.part('Clamped', 'Top plate', slab(26, 20, 4, 2.5, 5).cut(W('XY').circle(2.75).extrude(20)).faces('>Z').edges().chamfer(0.3), 'alu', (0, 0, 9), material='Aluminum', process='Sheared and drilled')
    p.part('Clamped', 'Bottom plate', slab(26, 20, 5, 2.5, 0).cut(W('XY').circle(2.75).extrude(20)).faces('<Z').edges().chamfer(0.3), 'alublue', (0, 0, 0), material='Aluminum, anodized', process='Sheared, drilled, anodized')
    p.part('Nut side', 'Flat washer', washer(5.3, 10, 1, -1), 'steel', (0, 0, -9), finish=1, material='Steel', spec='M5 flat', process='Stamped')
    sp = W('XY').workplane(offset=-2.3).circle(4.4).circle(2.6).extrude(1.25).cut(rot(W('XY').box(1.0, 5, 8), 'x', 0).rotate((0,0,0),(0,1,0),0).translate((0, 3.6, -1.6)).rotate((0, 3.6, -1.6), (0, 4.6, -1.6), 25))
    p.part('Nut side', 'Lock washer', sp, 'spring', (0, 0, -15), material='Spring steel', spec='M5 split', process='Coiled and cut', purpose='The split ends bite so the nut does not back off')
    p.part('Nut side', 'Hex nut', nut(8, 4, 5, 0.8, -6.35), 'steel', (0, 0, -22), finish=1, material='Steel, zinc plated', thread='M5 x 0.8', spec='8 mm across flats', process='Cold formed and tapped')
    p.move(['Hex nut'], 'screw', (0, 0, -1), amt=9.6, pitch=0.8, win=(0, 1), ramp=0.42)
    p.move(['Lock washer'], 'slide', (0, 0, -1), amt=4.5, win=(0, 1), ramp=0.42)
    return p

@piece
def rivet():
    p = Piece('art_rivet', 'Jeans rivet', 'Fasteners', 'rivet', 'Garment rivet', 'The copper rivet at a jeans pocket corner. The burr nail goes through the denim and mushrooms inside the cap.', [0.8, 0.6, 1])
    cap = lathe([(0, 5.7), (1.2, 5.7), (1.6, 6.05), (2.4, 6.05), (3.0, 5.8), (4.3, 5.3), (4.75, 4.4), (4.4, 4.0), (4.1, 4.5), (3.0, 5.05), (1.9, 5.1), (1.5, 4.3), (1.1, 4.3), (1.1, 5.0), (0, 5.1)])
    nail = lathe([(0, 0), (4.4, 0), (4.9, 0.3), (4.9, 0.7), (4.4, 0.95), (1.2, 0.95), (1.0, 1.4), (1.0, 3.9), (1.35, 4.7), (0.9, 5.0), (0, 5.0)])
    c = [slab(24, 20, 1.45, 2.5, 1.0 + i*1.5).cut(W('XY').circle(1.1).extrude(12)) for i in range(2)]
    p.part('Rivet', 'Cap', cap, 'copper', (0, 0, 15), finish=1, material='Copper', process='Stamped and drawn', purpose='Makers stamp their name around this ring')
    p.part('Denim', 'Outer denim', c[1], 'denim', (0, 0, 7), material='Cotton denim', process='Woven twill')
    p.part('Denim', 'Inner denim', c[0], 'denim', (0, 0, 0), material='Cotton denim', process='Woven twill')
    p.part('Rivet', 'Burr nail', nail, 'copper', (0, 0, -10), finish=1, material='Copper', process='Cold headed', purpose='Its tip spreads inside the cap and never comes back out')
    return p

@piece
def grommet():
    p = Piece('art_grommet', 'Two piece grommet', 'Fasteners', 'grommet', 'Grommet', 'A tarp eyelet. The barrel of one half is rolled down over the toothed washer of the other.', [0.8, 0.8, 1])
    eye = lathe([(5.0, 3.2), (5.1, 1.0), (5.8, 0.2), (8.0, 0), (9.6, 0.5), (9.9, 1.0), (9.5, 1.0), (8.0, 0.55), (6.3, 0.75), (5.75, 1.4), (5.7, 3.2), (6.2, 3.65), (6.9, 3.4), (7.2, 3.6), (6.3, 4.15), (5.4, 3.95)])
    w = lathe([(5.8, 2.9), (7.8, 2.85), (9.6, 2.35), (9.9, 2.0), (9.6, 1.8), (7.8, 2.3), (5.8, 2.4)])
    for i in range(8):
        a = i*45; w = w.union(W('XY').workplane(offset=1.3).polyline([(6.2, -0.9), (6.2, 0.9), (7.6, 0)]).close().extrude(1.3).rotate((0, 0, 0), (0, 0, 1), a))
    tarp = slab(34, 30, 0.75, 3, 1.05).cut(W('XY').circle(5.75).extrude(9))
    p.part('Grommet', 'Toothed washer', w, 'brass', (0, 0, 12), finish=1, material='Brass', process='Stamped', purpose='Eight spurs bite the cloth so it cannot tear out')
    p.part('Cloth', 'Tarp', tarp, 'tarp', (0, 0, 4), material='Coated canvas', process='Woven and coated')
    p.part('Grommet', 'Eyelet barrel', eye, 'brass', (0, 0, -7), finish=1, material='Brass', process='Deep drawn, then rolled over in the setting die')
    return p

@piece
def cotter():
    p = Piece('art_cotter', 'Cotter pin and clevis pin', 'Fasteners', 'cotter', 'Cotter pin', 'A split pin through a drilled clevis pin. Bend the legs and nothing slides out.', [0.9, 0.5, 1])
    clev = lathe([(0, 24), (4.6, 24), (5.4, 23.2), (5.4, 21), (3.5, 21), (3.5, -10.6), (2.9, -11.4), (0, -11.4)]).cut(W('XZ').center(0, -6.5).circle(1.35).extrude(10, both=True))
    fork = W('XZ').moveTo(-9, 20).lineTo(22, 20).lineTo(22, -2.4).lineTo(-9, -2.4).lineTo(-9, 2.6).lineTo(14, 2.6).lineTo(14, 15).lineTo(-9, 15).close().extrude(8, both=True).edges('|Z').fillet(3.0)
    fork = fork.cut(W('XY').workplane(offset=-10).circle(3.65).extrude(40)); eye = slab(30, 13, 9, 6.4, 4.3).translate((-9, 0, 0)).cut(W('XY').circle(3.65).extrude(30)).faces('>Z or <Z').edges().chamfer(0.4)
    # cotter: half round legs, looped eye
    r = 0.62; loop = [(2.0*math.cos(a), 0, 2.4*math.sin(a)) for a in np.linspace(-1.15, -2*PI + 1.15 + 0, 40)]
    def leg(s, bend):
        L = [(0.0, s*0, 0)]
        return None
    pts = []
    th = np.linspace(math.radians(-68), math.radians(-292), 44)
    lp = [(0, -6.6 + 0, 0)]
    eyeP = [(1.95*math.sin(t)*1.0, -7.6 + 2.3*math.cos(t), 0) for t in np.linspace(math.radians(18), math.radians(342), 46)]
    eyeP = [(x, -(-7.6 - y) - 15.2 if False else y, z) for x, y, z in eyeP]
    a0 = [(0.62, y, 0) for y in np.linspace(5.2, -5.2, 24)]; b0 = [(-0.62, y, 0) for y in np.linspace(-5.2, 5.6, 24)]
    bendA = [(0.62 + 5.2*math.sin(t)*0.9, 5.2 + 2.6*(1-math.cos(t))*0.5 + 1.1*t, 0) for t in np.linspace(0, 1.25, 14)][::-1]
    bendB = [(-0.62 - 5.2*math.sin(t)*0.9, 5.6 + 2.6*(1-math.cos(t))*0.5 + 1.1*t, 0) for t in np.linspace(0, 1.15, 14)]
    ey = [(x, -9.4 + y0, 0) for x, y0 in [(2.0*math.sin(t), 2.4*math.cos(t)) for t in np.linspace(math.radians(24), math.radians(336), 44)]]
    P = np.array(bendA + a0[1:] + ey + b0 + bendB[1:]); from scipy.interpolate import splprep, splev
    tck, _ = splprep(P.T, s=0.25, k=3); q = np.array(splev(np.linspace(0, 1, 230), tck)).T
    pin = tube_path(q, 0.6, 12); pin = pin.moved((0, 0, 0), ('y', 90)).moved((0, 0, -6.5))
    p.part('Pin', 'Clevis pin', clev, 'steel', (0, 0, 26), finish=1, material='Steel, zinc plated', process='Cold headed and cross drilled')
    p.part('Joint', 'Clevis', fork, 'iron', (14, 0, 0), material='Steel', process='Forged')
    p.part('Joint', 'Rod eye', eye, 'alu', (-16, 0, 0), material='Aluminum', process='Machined')
    p.part('Pin', 'Washer', washer(7.3, 13, 1.4, -3.9), 'steel', (0, 0, -9), finish=1, material='Steel', process='Stamped')
    p.part('Pin', 'Cotter pin', pin, 'spring', (0, -20, -9), finish=1, material='Soft steel', process='Half round wire folded back on itself', purpose='Soft on purpose, so the legs bend and stay bent')
    p.move(['Rod eye'], 'rot', (0, 0, 1), amt=38, win=(0, .5), ramp=0.4)
    p.move(['Rod eye'], 'rot', (0, 0, 1), amt=-38, win=(.5, 1), ramp=0.4)
    return p

# ---------------------------------------------------------------- springs, trim, sheet
@piece
def spring():
    p = Piece('art_spring', 'Compression spring', 'Springs', 'compression', 'Compression spring', 'A coil spring with closed ends, sitting on a guide pin between two seats.', [0.8, 0.45, 1])
    p.part('Spring', 'Spring', helix_spring(5, 0.6, 0, 30, 9, 1.0, 34), 'spring', (0, 0, 0), squash=1, material='Music wire', process='Coiled cold, ends closed, stress relieved', spec='1.2 mm wire, 11.2 mm outside, nine turns')
    seat = lathe([(0, 0), (7.5, 0), (7.5, -2.4), (7.0, -3), (0, -3)]).union(lathe([(0, -0.1), (3.6, -0.1), (3.6, 5), (3.0, 6), (0, 6)]))
    top = lathe([(1.7, 30), (7.5, 30), (7.5, 32.4), (7.0, 33), (1.7, 33)]).union(lathe([(1.7, 30.1), (3.9, 30.1), (3.9, 25), (3.4, 24.2), (1.7, 24.2)]))
    pin = lathe([(0, 5), (1.45, 5), (1.45, 40), (1.0, 40.6), (0, 40.6)])
    p.part('Seats', 'Lower seat', seat.union(pin), 'brass', (0, 0, -14), material='Brass', process='Turned')
    p.part('Seats', 'Upper seat', top, 'alublue', (0, 0, 16), material='Aluminum, anodized', process='Turned')
    p.move(['Upper seat'], 'slide', (0, 0, -1), amt=13, ramp=0.4); p.move(['Spring'], 'squash', (0, 0, 1), (0, 0, 0), 13/30, ramp=0.4)
    return p

@piece
def charm():
    p = Piece('art_charm', 'Stamped star charm', 'Trim and trinkets', 'charm', 'Star charm', 'A stamped pendant with a jump ring, the kind that falls off purses, zipper pulls and bracelets.', [0.45, 0.75, 1])
    def star(R, r, z, t, tp=0): 
        pts = [((R if i % 2 == 0 else r)*math.sin(i*PI/5), (R if i % 2 == 0 else r)*math.cos(i*PI/5)) for i in range(10)]
        return W('XY').workplane(offset=z).polyline(pts).close().extrude(t, taper=tp)
    b = star(11, 6.0, 0, 1.3).edges('|Z').fillet(0.9).faces('>Z or <Z').edges().fillet(0.3)
    rim = star(9.4, 5.0, 0.9, 2).edges('|Z').fillet(0.5); b = b.cut(rim); fac = star(8.0, 3.4, 0.85, 1.5, 38); b = b.union(fac)
    lug = W('XY').center(0, 12.0).circle(2.3).extrude(1.3).cut(W('XY').center(0, 12.3).circle(1.15).extrude(3)).edges().fillet(0.25); b = b.union(lug)
    jr = [(0, 15.2 + 3.4*math.sin(a), 0.65 + 3.4*math.cos(a)) for a in np.linspace(0.06, 2*PI-0.06, 70)]
    ch = []
    for i in range(7):
        c = 20.4 + i*4.0; L, r = 1.4, 1.35; pts = []
        for a in np.linspace(0, 2*PI, 44, endpoint=False):
            y = (L if math.sin(a) > 0 else -L) + r*math.sin(a) if abs(math.sin(a)) > 1e-9 else 0; pts.append((r*math.cos(a), y))
        pts.append(pts[0]); P = [((x, c + y, 0.65) if i % 2 == 0 else (0, c + y, 0.65 + x)) for x, y in pts]; ch.append(tube_path(P, 0.42, 10, False))
    p.part('Charm', 'Charm', b, 'nickel', (0, 0, 0), finish=1, material='Zinc alloy', process='Die struck, tumbled and plated', purpose='Look on the back for a tiny number or maker mark')
    p.part('Hanger', 'Jump ring', tube_path(jr, 0.55, 12), 'nickel', (0, 6, 4), finish=1, material='Steel wire', process='Coiled and sawn', purpose='The gap is where charms escape')
    p.part('Hanger', 'Chain', join(ch), 'nickel', (0, 13, 8), 7, finish=1, material='Steel wire', process='Machine linked')
    p.move(['Charm'], 'rot', (0, 1, 0), (0, 15, 0.6), 34, win=(0, .5), ramp=.4); p.move(['Charm'], 'rot', (0, 1, 0), (0, 15, 0.6), -34, win=(.5, 1), ramp=.4)
    return p

@piece
def flatbar():
    p = Piece('art_flatbar', 'Flat bar with two holes', 'Unsorted mysteries', 'flat-two-hole', 'Flat bar', 'Nobody has settled what this one is. A strap, a brace or a hanger. The rivet shows one guess at how it was mounted.', [0.7, 0.9, 1])
    b = slab(46, 8, 2, 3.98, 0).cut(W('XY').pushPoints([(18.5, 0), (-18.5, 0)]).circle(2.1).extrude(5)).faces('>Z').edges().fillet(0.35)
    b = b.cut(W('XY').workplane(offset=1.75).rect(18, 2.2).extrude(1).edges('|Z').fillet(1.0))
    r = lathe([(0, 4.1), (2.0, 3.8), (3.4, 2.9), (3.6, 2.05), (1.95, 2.05), (1.95, -2.4), (3.0, -2.4), (2.8, -3.1), (0, -3.1)]).translate((18.5, 0, 0))
    p.part('Bar', 'Bar', b, 'iron', (0, 0, 0), finish=1, material='Steel', process='Punched from strip')
    p.part('Mount', 'Rivet', r, 'steel', (0, 0, 13), finish=1, material='Steel', process='Cold headed', purpose='A guess, not a known part')
    p.move(['Bar'], 'rot', (0, 0, 1), (18.5, 0, 0), 60, ramp=.4)
    return p

# ---------------------------------------------------------------- mechanisms
def gear(m, z, t, bore, z0=0, spokes=0, cyc=False, phase=0, hub=None):
    rp = m*z/2; ra = rp + m*0.95; rf = rp - m*1.2; rb = rp*math.cos(math.radians(20)); pts = []
    inv = lambda r: math.sqrt(max((r/rb)**2 - 1, 0)) - math.atan(math.sqrt(max((r/rb)**2 - 1, 0)))
    half = PI/(2*z)*0.96 + inv(rp); rs = np.linspace(max(rb, rf), ra, 5)
    for i in range(z):
        c = 2*PI*i/z + phase; L = [(rf, c - half - 0.0)] if rf < rb else []
        L += [(r, c - half + inv(r)) for r in rs]; R = [(r, c + half - inv(r)) for r in rs[::-1]] + ([(rf, c + half)] if rf < rb else [])
        pts += [(r*math.cos(a), r*math.sin(a)) for r, a in L + R]
    g = W('XY').workplane(offset=z0).polyline(pts).close().extrude(t)
    if spokes:
        ro, ri = rf - m*2.0, (hub or bore*2.2)
        cut = W('XY').workplane(offset=z0 - 1).circle(ro).circle(ri).extrude(t + 2)
        for i in range(spokes): cut = cut.cut(W('XY').workplane(offset=z0 - 1).rect(ro*1.1, ro*0.13).extrude(t + 2).translate((ro*0.55, 0, 0)).rotate((0, 0, 0), (0, 0, 1), 360/spokes*i))
        g = g.cut(cut.edges('|Z').fillet(ro*0.035))
    return g.cut(W('XY').workplane(offset=z0 - 1).circle(bore/2).extrude(t + 2))

@piece
def gears():
    p = Piece('art_gear', 'Clock wheel and pinion', 'Mechanisms', 'gear', 'Clock gear train', 'A slice of a clock movement: a big wheel drives a small pinion, so the second wheel turns five times faster.', [0.55, 1.1, 1])
    m = 0.6; Z1, z2, Z3 = 60, 12, 45; d = m*(Z1 + z2)/2; A, B = (-9, 0), (-9 + d, 0)
    pl = W('XY').moveTo(-31, -20).lineTo(-31, 20).spline([(0, 23), (26, 17)], includeCurrent=True).lineTo(26, -17).spline([(0, -23), (-31, -20)], includeCurrent=True).close().extrude(2.0).edges('|Z').fillet(3).faces('>Z').edges().chamfer(0.35)
    posts = [(-26, 16), (-26, -16), (22, 0)]
    pl = pl.cut(W('XY').pushPoints([A, B]).circle(1.05).extrude(5))
    br = W('XY').workplane(offset=11).moveTo(-29, 19).threePointArc((-32, 16), (-29, 12.5)).lineTo(-12.5, 0).lineTo(-29, -12.5).threePointArc((-32, -16), (-29, -19)).lineTo(-24, -18.5).lineTo(-7, -4.8).lineTo(21, -4).threePointArc((26, 0), (21, 4)).lineTo(-7, 4.8).lineTo(-24, 18.5).close().extrude(1.8)
    br = br.cut(W('XY').pushPoints([A, B]).circle(1.05).extrude(20)).cut(W('XY').pushPoints(posts).circle(1.35).extrude(20))
    pil = [lathe([(0, 2), (2.4, 2), (2.4, 3.2), (1.7, 3.8), (1.7, 9.2), (2.4, 9.8), (2.4, 11), (0, 11)]).translate((x, y, 0)) for x, y in posts]
    w1 = gear(m, Z1, 1.4, 2.4, 3.6, 5, hub=4).union(lathe([(1.1, 3.0), (3.2, 3.0), (3.2, 5.6), (1.1, 5.6)])).translate((*A, 0))
    a1 = lathe([(0, 0.3), (0.95, 0.3), (0.95, 2.2), (1.25, 2.4), (1.25, 10.6), (0.95, 10.8), (0.95, 12.6), (0, 12.6)]).translate((*A, 0))
    ph = PI/z2 + PI if z2 % 2 == 0 else PI
    pn = gear(m, z2, 3.6, 0.2, 2.6, phase=PI/z2).union(lathe([(0, 0.3), (0.9, 0.3), (0.9, 2.2), (1.3, 2.6), (1.3, 10.4), (0.9, 10.8), (0.9, 12.6), (0, 12.6)])).translate((*B, 0))
    w2 = gear(m*0.62, Z3, 1.2, 2.55, 7.4, 4, hub=3.4).union(lathe([(1.28, 6.8), (2.7, 6.8), (2.7, 9.4), (1.28, 9.4)])).translate((*B, 0))
    sc = [screw(2.3, 4.5, 'pan', 0.45, 12.8).moved((x, y, 0)) for x, y in posts]
    p.part('Frame', 'Main plate', pl, 'brass', (0, 0, -9), material='Brass', process='Stamped, drilled and lapped', purpose='Makers engrave the trade name and serial here')
    p.part('Frame', 'Pillars', pil, 'brass', (0, 0, 2), 3, material='Brass', process='Turned')
    p.part('Train', 'Great wheel', w1, 'gold', (-4, 0, 9), finish=1, material='Brass', spec='Sixty teeth, five spokes', process='Punched, then teeth cut on a wheel engine')
    p.part('Train', 'Great arbor', a1, 'steel', (-4, 0, 9), material='Steel', process='Turned and burnished')
    p.part('Train', 'Pinion', pn, 'steel', (10, 0, 10), material='Hardened steel', spec='Twelve leaves', process='Cut from pinion wire')
    p.part('Train', 'Second wheel', w2, 'gold', (10, 0, 20), finish=1, material='Brass', spec='Forty five teeth, four spokes', process='Punched and cut')
    p.part('Frame', 'Bridge', br, 'brass', (0, 0, 27), material='Brass', process='Stamped and drilled')
    p.part('Frame', 'Bridge screws', sc, 'blued', (0, 0, 38), 3, tol=0.02, material='Blued steel', process='Turned, then heat blued')
    p.move(['Great wheel', 'Great arbor'], 'spin', (0, 0, 1), (*A, 0), 72); p.move(['Pinion', 'Second wheel'], 'spin', (0, 0, 1), (*B, 0), -360)
    return p

@piece
def lock():
    p = Piece('art_key', 'House key in its lock', 'Mechanisms', 'key-blank', 'Key and pin lock', 'A pin tumbler lock cut open. Each cut on the key lifts its pin to the exact height that frees the plug. Slice it to watch.', [0.85, 0.5, 1])
    Rp, L, xs = 6.4, 27.0, [5.2 + 4.0*i for i in range(5)]; cuts = [1.6, 3.2, 0.8, 2.6, 1.2]; topz, botz = 3.4, -4.4
    shell = W('YZ').circle(8.6).extrude(L).union(W('XY').box(L, 7.4, 17, centered=(False, True, False)))
    shell = shell.edges('|X').edges('>Z').fillet(1.0).cut(W('YZ').workplane(offset=-1).circle(Rp + 0.05).extrude(L + 2))
    for x in xs: shell = shell.cut(W('XY').workplane(offset=5).center(x, 0).circle(1.5).extrude(20))
    plug = W('YZ').circle(Rp).extrude(L).union(W('YZ').workplane(offset=-1.4).circle(7.6).extrude(1.4).edges('<X').fillet(0.4)).union(W('YZ').workplane(offset=L).circle(4.0).extrude(3))
    keyway = W('XY').box(L + 1.5, 2.15, 8.1, centered=(False, True, False)).translate((-2, 0, botz - 0.1)); plug = plug.cut(keyway)
    for x in xs: plug = plug.cut(W('XY').workplane(offset=-1.2).center(x, 0).circle(1.5).extrude(12))
    # key bitting profile along the blade
    def ztop(x):
        z = topz
        for c, px in zip(cuts, xs): z = min(z, topz - c + max(0, abs(x - px) - 0.55)*1.15)
        return min(z, topz - max(0, x - 22.4)*1.8)
    X = np.arange(-2.0, 26.01, 0.25); prof = [(float(x), float(ztop(x))) for x in X]
    # keep only corner points so the blade has clean flats
    keep = [prof[0]]
    for a, b, c in zip(prof, prof[1:], prof[2:]):
        if abs((b[1]-a[1]) - (c[1]-b[1])) > 1e-6: keep.append(b)
    keep.append(prof[-1])
    blade = W('XZ').moveTo(-6, botz).lineTo(-6, topz + 1.2).lineTo(-2.0, topz + 1.2).lineTo(-2.0, topz)
    for x, z in keep[1:]: blade = blade.lineTo(x, z)
    blade = blade.lineTo(24.5, botz).close().extrude(0.95, both=True)
    for s in (1, -1): blade = blade.cut(W('XY').box(28, 0.55, 1.5, centered=(False, True, True)).translate((-2, s*0.95, -1.6)))
    bow = W('XZ').center(-17.5, -0.2).circle(11.5).extrude(1.0, both=True).union(W('XZ').center(-6, -0.2).rect(6, 9.6).extrude(1.0, both=True)).edges('|Y').fillet(1.2).faces('>Y or <Y').edges().fillet(0.35)
    bow = bow.cut(W('XZ').center(-24.2, -0.2).circle(2.3).extrude(5, both=True)).cut(W('XZ').workplane(offset=0.75).center(-15.5, -0.2).rect(8, 10).extrude(1).edges('|Y').fillet(2)).cut(W('XZ').workplane(offset=-1.75).center(-15.5, -0.2).rect(8, 10).extrude(1).edges('|Y').fillet(2))
    key = blade.union(bow)
    names = []
    p.part('Cylinder', 'Shell', shell, 'nickel', (0, 16, 6), finish=1, material='Brass, nickel plated', process='Die cast or machined, then drilled')
    p.part('Cylinder', 'Plug', plug, 'brass', (0, -16, -4), material='Brass', process='Machined, keyway broached', purpose='Only turns when every pin gap sits on its edge')
    p.part('Key', 'Key', key, 'gold', (-26, 0, -4), finish=1, material='Brass', process='Stamped blank, cuts milled to code', purpose='An uncut blank shows its keyway code on the bow')
    kp, dp, sp = [], [], []
    for i, (x, c) in enumerate(zip(xs, cuts)):
        zb = topz - c; kpin = lathe([(0, zb), (0.35, zb), (1.35, zb + 0.9), (1.35, Rp - 0.25), (1.1, Rp - 0.02), (0, Rp - 0.02)]).translate((x, 0, 0))
        dpin = lathe([(0, Rp + 0.02), (1.1, Rp + 0.02), (1.35, Rp + 0.25), (1.35, Rp + 3.9), (1.1, Rp + 4.1), (0, Rp + 4.1)]).translate((x, 0, 0))
        spr = helix_spring(1.05, 0.14, Rp + 4.1, 16.2, 6, 0.8, 18).moved((x, 0, 0))
        n = i + 1
        p.part('Pins', f'Key pin {n}', kpin, 'copper', (0, 0, 9), material='Brass', spec=f'Cut depth {c} mm', process='Turned', purpose='Length matches the depth of its key cut')
        p.part('Pins', f'Driver pin {n}', dpin, 'steel', (0, 0, 17), material='Steel', process='Turned')
        p.part('Pins', f'Spring {n}', spr, 'spring', (0, 0, 25), material='Phosphor bronze wire', process='Coiled')
    cap = W('XY').box(24, 3.4, 0.8, centered=(False, True, False)).translate((1.5, 0, 16.2)).edges('|Z').fillet(0.5)
    p.part('Cylinder', 'Spring cover', cap, 'nickel', (0, 0, 33), finish=1, material='Brass', process='Stamped')
    p.d['lockMotion'] = dict(xs=xs, prof=[[round(a, 2), round(b, 3)] for a, b in prof], travel=31, floor=-0.2, spring=16.2 - Rp - 4.1, rest=[topz - c for c in cuts], top=topz)
    return p

@piece
def hinge():
    p = Piece('art_hinge', 'Butt hinge', 'Mechanisms', 'hinge', 'Box hinge', 'Two leaves with interlocking knuckles on one pin, screwed to a lid and a box.', [0.7, 0.95, 1])
    L, wd, t, R = 38.0, 15.0, 1.3, 2.1; k = L/5
    def leaf(s, idx):
        b = slab(L, wd, t, 0, 0).translate((0, s*(wd/2 + R*0.4), 0)); b = b.edges('|Z').edges('>Y' if s > 0 else '<Y').fillet(2.4)
        for i in range(5):
            x = -L/2 + k*i
            c = rot(W('XY').circle(R).extrude(k - 0.16), 'y', 90).translate((x + 0.08, 0, t/2))
            if i in idx: b = b.union(c)
            else: b = b.cut(W('XY').box(k, 2*R + 1.0, 8).translate((x + k/2, 0, 0)))
        b = b.cut(rot(W('XY').circle(1.05).extrude(L + 4), 'y', 90).translate((-L/2 - 2, 0, t/2)))
        for x in (-12.5, 12.5): b = b.cut(W('XY').workplane(offset=-2).center(x, s*10).circle(1.4).extrude(8)).cut(lathe([(0, t + .01), (2.75, t + .01), (1.35, t - 1.25), (0, t - 1.25)]).translate((x, s*10, 0)))
        return b
    pin = lathe([(0, -L/2 - 1.1), (1.5, -L/2 - 1.0), (1.7, -L/2 - 0.1), (1.0, -L/2), (1.0, L/2), (1.7, L/2 + 0.1), (1.5, L/2 + 1.0), (0, L/2 + 1.1)], 'x').translate((0, 0, t/2))
    def scr(s): return [screw(2.6, 9, 'flat', 0.75, t - 0.02, True).moved((x, s*10, 0)) for x in (-12.5, 12.5)]
    def wood(s):
        w = W('XY').box(48, 17, 7, centered=(True, False, False)).translate((0, 1.9, -7.02))
        for x in (-12.5, 12.5): w = w.cut(W('XY').workplane(offset=-8).center(x, 10).circle(0.95).extrude(10))
        w = w.edges('|Z').fillet(0.8); return w if s > 0 else w.mirror('XZ')
    p.part('Hinge', 'Left leaf', leaf(1, (0, 2, 4)), 'brass', (0, 14, 6), finish=1, material='Brass', process='Stamped, knuckles curled around a mandrel')
    p.part('Hinge', 'Right leaf', leaf(-1, (1, 3)), 'brass', (0, -14, 6), finish=1, material='Brass', process='Stamped, knuckles curled around a mandrel')
    p.part('Hinge', 'Pin', pin, 'steel', (30, 0, 6), material='Steel', process='Drawn wire, ends peened')
    p.part('Screws', 'Left screws', scr(1), 'brass', (0, 14, 22), 2, tol=0.02, finish=1, material='Brass', thread='Number three wood', process='Cold headed, thread rolled')
    p.part('Screws', 'Right screws', scr(-1), 'brass', (0, -14, 22), 2, tol=0.02, finish=1, material='Brass', thread='Number three wood', process='Cold headed, thread rolled')
    p.part('Box', 'Lid edge', wood(1), 'wood', (0, 14, -8), material='Walnut', process='Sawn and sanded')
    p.part('Box', 'Box edge', wood(-1), 'wood', (0, -14, -8), material='Walnut', process='Sawn and sanded')
    p.move(['Left leaf', 'Left screws', 'Lid edge'], 'rot', (1, 0, 0), (0, 0, t/2), 105, ramp=0.4)
    return p

@piece
def pen():
    p = Piece('art_pen', 'Click ballpoint pen', 'Mechanisms', 'pen-tip', 'Ballpoint pen', 'Everything inside a click pen, down to the carbide ball. Slice it and press run to watch the click.', [0.45, 0.75, 1])
    X = lambda pts: lathe(pts, 'x')
    cone = X([(1.35, -70), (1.75, -70), (3.6, -60.5), (4.3, -57), (4.3, -56), (3.5, -56), (3.5, -52), (2.9, -52), (2.9, -58), (1.9, -59.5), (1.35, -66)])
    fb = X([(3.55, -55.9), (4.3, -55.9), (4.6, -54), (4.6, -25), (5.1, -24), (5.3, -1), (4.4, -1), (4.4, 6), (3.6, 6), (3.55, -20)])
    gp = [(4.65, -53.5), (5.3, -53.2)]
    for i in range(11): x = -52 + i*2.4; gp += [(5.55, x), (5.55, x + 1.5), (5.25, x + 1.75), (5.25, x + 2.15)]
    gp += [(5.4, -25.2), (4.65, -25)]
    grip = X(gp); band = X([(4.45, -1), (5.45, -1), (5.6, -0.5), (5.6, 1.5), (5.45, 2), (4.45, 2)])
    rb = X([(4.5, 2.05), (5.3, 2.05), (5.2, 40), (4.7, 58), (4.2, 59.5), (2.75, 59.5), (2.75, 57.5), (3.9, 56), (3.9, 7), (4.5, 7)])
    clip = W('XZ').moveTo(55, 4.6).lineTo(56.6, 4.6).lineTo(56.6, 7.2).threePointArc((56.0, 8.0), (55, 8.1)).lineTo(24, 7.0).threePointArc((21.5, 6.2), (19.5, 7.1)).lineTo(19.2, 6.4).threePointArc((21.5, 5.35), (24, 6.2)).lineTo(54.4, 7.2).lineTo(55, 6.9).close().extrude(1.6, both=True)
    clip = clip.edges('|Y').edges('<X').fillet(0.2)
    btn = X([(0, 46), (3.4, 46), (3.4, 50), (2.6, 51), (2.6, 66.5), (2.1, 67.5), (0, 67.8)])
    for i in range(4): btn = btn.union(W('XY').box(8, 1.1, 7.5).translate((45, 0, 0)).rotate((0, 0, 0), (1, 0, 0), i*45))
    cam = X([(0, 33), (2.0, 33), (2.0, 36), (3.1, 36.5), (3.1, 41.2), (0, 41.2)])
    for i in range(4): cam = cam.union(W('XZ').moveTo(37, 2.4).lineTo(41.2, 2.4).lineTo(42.6, 3.75).lineTo(37, 3.75).close().extrude(0.6, both=True).rotate((0, 0, 0), (1, 0, 0), i*90))
    tube = X([(1.15, -50), (1.6, -50), (1.6, 33), (1.15, 33)]); ink = X([(0, -49.5), (1.1, -49.5), (1.1, 12), (0, 13)])
    tip = X([(0.36, -68.2), (0.55, -68.1), (1.12, -65.4), (1.12, -57), (1.55, -56.5), (1.55, -47), (1.1, -47), (1.1, -50.5), (0.3, -52), (0.3, -67.4)])
    ball = W('XY').sphere(0.37).translate((-68.2, 0, 0))
    ears = X([(1.62, -44.6), (2.4, -44.6), (2.4, -43.6), (1.62, -43.6)])
    spr = helix_spring(2.25, 0.2, -59.0, -44.7, 8, 0.8, 24).moved((0, 0, 0), ('y', 90)); spr = spr.moved((0, 0, 0))
    mv = ['Ink tube', 'Ink', 'Writing tip', 'Ball', 'Cam', 'Click button']
    p.part('Barrel', 'Nose cone', cone, 'nickel', (-32, 0, 0), finish=1, material='Brass, chrome plated', process='Turned')
    p.part('Barrel', 'Front barrel', fb, 'plasticblue', (0, 0, 17), material='Polycarbonate', process='Injection molded')
    p.part('Barrel', 'Grip', grip, 'rubber', (0, 0, 32), material='Rubber', process='Molded sleeve')
    p.part('Barrel', 'Center band', band, 'nickel', (0, 0, 32), finish=1, material='Brass, chrome plated', process='Turned')
    p.part('Barrel', 'Rear barrel', rb, 'plasticblue', (0, 0, 17), material='Polycarbonate', process='Injection molded', purpose='Pens get printed with a business name here')
    p.part('Barrel', 'Pocket clip', clip, 'nickel', (0, 0, 32), finish=1, material='Spring steel', process='Stamped and formed')
    p.part('Refill', 'Ink tube', tube, 'clear', (0, 0, 0), material='Polypropylene', process='Extruded')
    p.part('Refill', 'Ink', ink, 'ink', (0, 0, -9), material='Oil based ink')
    p.part('Refill', 'Writing tip', tip, 'brass', (-14, 0, 0), material='Brass', process='Machined, lip rolled over the ball')
    p.part('Refill', 'Ball', ball, 'carbide', (-22, 0, 0), material='Tungsten carbide', spec='0.7 mm', process='Sintered and lapped')
    p.part('Click', 'Return spring', join([spr, ears]), 'spring', (0, 0, -18), squashx=1, material='Spring steel', process='Coiled wire')
    p.part('Click', 'Cam', cam, 'plastic', (18, 0, -9), material='Acetal plastic', process='Injection molded', purpose='Ratchets round an eighth of a turn on each click')
    p.part('Click', 'Click button', btn, 'nickel', (36, 0, 0), finish=1, material='Acetal, chrome plated', process='Injection molded')
    p.move(mv, 'slide', (-1, 0, 0), amt=4.6, ramp=0.22)
    p.move(['Return spring'], 'squash', (1, 0, 0), (-59, 0, 0), 4.6/14.3, ramp=0.22)
    return p

if __name__ == '__main__':
    out = sys.argv[1]; only = sys.argv[2:]; os.makedirs(out, exist_ok=True)
    idxp = os.path.join(out, 'artifactium-pieces-v7.json'); index = []
    for f in ALL:
        if only and f.__name__ not in only: continue
        d = f().save(out); index.append({k: d[k] for k in ('id', 'label', 'cat', 'kind', 'name', 'about', 'size')} | {'parts': len(d['parts'])})
    if not only: json.dump(index, open(idxp, 'w'), indent=1)
