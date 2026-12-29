"""Artifactium CAD core: turns CadQuery solids into small mesh files for the 3D view.
Models are drawn in millimeters with Z up. The web page is Y up, so (x, y, z) becomes (x, z, -y)."""
import base64, json, math, os
import numpy as np
import cadquery as cq
from OCP.TopExp import TopExp
from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
from OCP.BRep import BRep_Tool

PI = math.pi

class Mesh:
    """Plain triangle mesh: v, n (N x 3), f (M x 3), e (K x 6 line segments)."""
    def __init__(s, v, n, f, e=None):
        s.v = np.asarray(v, float); s.n = np.asarray(n, float); s.f = np.asarray(f, int)
        s.e = np.zeros((0, 6)) if e is None or len(e) == 0 else np.asarray(e, float)
    def moved(s, d=(0, 0, 0), rot=None):
        v, n, e = s.v, s.n, s.e.reshape(-1, 3)
        if rot is not None:
            R = rotm(*rot); v = v @ R.T; n = n @ R.T; e = e @ R.T
        d = np.asarray(d, float)
        return Mesh(v + d, n, s.f, (e + d).reshape(-1, 6))

def rotm(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array({'x': [[1,0,0],[0,c,-s],[0,s,c]], 'y': [[c,0,s],[0,1,0],[-s,0,c]], 'z': [[c,-s,0],[s,c,0],[0,0,1]]}[axis])

def join(ms):
    v, n, f, e, k = [], [], [], [], 0
    for m in ms:
        m = tomesh(m); v.append(m.v); n.append(m.n); f.append(m.f + k); e.append(m.e); k += len(m.v)
    return Mesh(np.vstack(v), np.vstack(n), np.vstack(f), np.vstack(e))

def tomesh(s, tol=0.03, ang=0.28, crease=24):
    if isinstance(s, Mesh): return s
    if isinstance(s, (list, tuple)): return join([tomesh(x, tol, ang, crease) for x in s])
    shapes = s.vals() if isinstance(s, cq.Workplane) else [s]
    V, N, F, E, k = [], [], [], [], 0
    for sh in shapes:
        size = sh.BoundingBox().DiagonalLength
        t = min(tol, size * 0.004)
        sh.mesh(t, ang)
        for face in sh.Faces():
            from OCP.TopLoc import TopLoc_Location
            loc = TopLoc_Location(); tri = BRep_Tool.Triangulation_s(face.wrapped, loc)
            if tri is None: continue
            T = loc.Transformation()
            pts = np.array([[p.X(), p.Y(), p.Z()] for p in (tri.Node(i).Transformed(T) for i in range(1, tri.NbNodes() + 1))])
            idx = np.array([tri.Triangle(i).Get() for i in range(1, tri.NbTriangles() + 1)]) - 1
            if face.wrapped.Orientation().name == 'TopAbs_REVERSED': idx = idx[:, ::-1]
            fn = np.cross(pts[idx[:, 1]] - pts[idx[:, 0]], pts[idx[:, 2]] - pts[idx[:, 0]])
            nn = np.zeros_like(pts)
            # weight by corner angle so long thin triangles do not skew the shading
            ln = np.linalg.norm(fn, axis=1, keepdims=True); un = fn / np.where(ln == 0, 1, ln)
            for c in range(3):
                a = pts[idx[:, (c+1) % 3]] - pts[idx[:, c]]; b = pts[idx[:, (c+2) % 3]] - pts[idx[:, c]]
                d = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
                w = np.arccos(np.clip((a*b).sum(1) / np.where(d == 0, 1, d), -1, 1))
                np.add.at(nn, idx[:, c], un * w[:, None])
            l = np.linalg.norm(nn, axis=1, keepdims=True); nn = nn / np.where(l == 0, 1, l)
            V.append(pts); N.append(nn); F.append(idx + k); k += len(pts)
        # keep only the edges a draftsman would draw: where two faces really meet at an angle
        mp = TopTools_IndexedDataMapOfShapeListOfShape()
        TopExp.MapShapesAndAncestors_s(sh.wrapped, TopAbs_EDGE, TopAbs_FACE, mp)
        for i in range(1, mp.Extent() + 1):
            ed = cq.Edge(mp.FindKey(i)); fs = [cq.Face(x) for x in mp.FindFromIndex(i)]
            try:
                L = ed.Length()
                if L < 1e-4: continue
                mid = ed.positionAt(0.5)
                if len(fs) == 2:
                    a, b = fs[0].normalAt(mid), fs[1].normalAt(mid)
                    if fs[0].wrapped.IsSame(fs[1].wrapped): continue
                    if a.dot(b) > math.cos(math.radians(crease)): continue
                g = ed.geomType()
                m = 1 if g == 'LINE' else max(6, min(72, int(L / max(size * 0.012, 0.12))))
                ps = [ed.positionAt(j / m).toTuple() for j in range(m + 1)]
                E += [ps[j] + ps[j+1] for j in range(m)]
            except Exception: continue
    return Mesh(np.vstack(V), np.vstack(N), np.vstack(F), E)

def grid_mesh(P, close_u=False, flip=False, edges=None):
    """Smooth surface from a grid of points P[i][j]."""
    P = np.asarray(P, float); a, b = P.shape[:2]
    du = np.roll(P, -1, 0) - np.roll(P, 1, 0) if close_u else np.gradient(P, axis=0)
    dv = np.gradient(P, axis=1); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    f = []
    for i in range(a if close_u else a - 1):
        i2 = (i + 1) % a
        for j in range(b - 1):
            p, q, r, s = i*b+j, i2*b+j, i2*b+j+1, i*b+j+1
            f += [(p, q, r), (p, r, s)]
    f = np.array(f)
    if flip: f = f[:, ::-1]; n = -n
    return Mesh(P.reshape(-1, 3), n.reshape(-1, 3), f, edges)

def thread(r, pitch, z0, z1, depth=None, seg=44, inner=False, taper_lo=True, taper_hi=False, flat=0.16):
    """Real helical thread surface. r is the major radius. Right handed."""
    depth = depth or pitch * 0.6
    rows = max(8, int((z1 - z0) / pitch * 9)); P = np.zeros((seg, rows, 3)); crest = []
    for i in range(seg):
        th = 2 * PI * i / seg
        for j in range(rows):
            z = z0 + (z1 - z0) * j / (rows - 1)
            ph = ((z / pitch - th / (2 * PI)) % 1.0); d = abs(ph - 0.5) * 2          # 0 at crest, 1 at root
            h = np.clip((1 - d - flat) / (1 - 2 * flat), 0, 1); rr = r - depth * (1 - h)
            if taper_lo: rr = min(rr, r - depth * 1.15 + (z - z0) * 1.1)
            if taper_hi: rr = min(rr, r - depth * 1.15 + (z1 - z) * 1.1)
            P[i, j] = (rr * math.cos(th), rr * math.sin(th), z)
    turns = (z1 - z0) / pitch; m = int(turns * 26); last = None
    for q in range(m + 1):
        z = z0 + (z1 - z0) * q / m; th = 2 * PI * (z / pitch - 0.5)
        rr = r * 1.001 if not inner else (r - depth) 
        if (taper_lo and z - z0 < depth * 1.1) or (taper_hi and z1 - z < depth * 1.1): last = None; continue
        p = (rr * math.cos(th), rr * math.sin(th), z)
        if last and not inner: crest.append(last + p)
        last = p
    g = grid_mesh(P, True, inner, crest)
    return g

def tube_path(pts, r, seg=14, cap=True):
    """Round wire along a list of points, with proper frames."""
    pts = np.asarray(pts, float); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    u = np.cross(T[0], [0, 0, 1]);
    if np.linalg.norm(u) < 1e-3: u = np.cross(T[0], [0, 1, 0])
    u /= np.linalg.norm(u); P = np.zeros((seg, len(pts), 3))
    for j in range(len(pts)):
        u = u - T[j] * u.dot(T[j]); u /= np.linalg.norm(u); w = np.cross(T[j], u)
        for i in range(seg):
            a = 2 * PI * i / seg; P[i, j] = pts[j] + r * (math.cos(a) * u + math.sin(a) * w)
    m = grid_mesh(P, True)
    if not cap: return m
    ms = [m]
    for j, sg in ((0, -1), (len(pts) - 1, 1)):
        c = pts[j] ; ringp = P[:, j]; v = np.vstack([[c], ringp]); n = np.tile(T[j] * sg, (seg + 1, 1))
        f = [(0, i + 1, (i + 1) % seg + 1) if sg > 0 else (0, (i + 1) % seg + 1, i + 1) for i in range(seg)]
        e = [tuple(ringp[i]) + tuple(ringp[(i + 1) % seg]) for i in range(seg)]
        ms.append(Mesh(v, n, f, e))
    return join(ms)

def helix_spring(R, w, z0, z1, turns, flat_ends=1.0, per=26):
    n = int(turns * per); pts = []
    for i in range(n + 1):
        t = i / n * turns
        a, b = flat_ends, turns - flat_ends; lo, hi = z0 + w, z1 - w; coil = 2.05 * w
        if t < a: z = lo + coil * t
        elif t > b: z = hi - coil * (turns - t)
        else: z = lo + coil * a + (hi - lo - coil * 2 * a) * (t - a) / (b - a)
        pts.append((R * math.cos(2 * PI * t), R * math.sin(2 * PI * t), z))
    return tube_path(pts, w, 10)

def lathe(pts, axis='z', fillet=0):
    """Solid of revolution. pts are (radius, height)."""
    w = cq.Workplane('XZ').polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    if fillet: w = w.edges().fillet(fillet)
    if axis == 'x': w = w.rotate((0, 0, 0), (0, 1, 0), 90)
    return w

def yup(a): a = np.asarray(a, float); return np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1)
def b64(a): return base64.b64encode(a.tobytes()).decode()

class Piece:
    def __init__(s, id, label, cat, kind, name, about, camera=None):
        s.d = dict(id=id, label=label, cat=cat, kind=kind, name=name, about=about, parts=[], motions=[])
        if camera: s.d['camera'] = camera
        s.raw = []
    def part(s, group, name, shape, mat, ex=(0, 0, 0), qty=1, tol=0.03, ang=0.28, **meta):
        m = tomesh(shape, tol, ang); s.raw.append(m)
        v, e = yup(m.v), yup(m.e.reshape(-1, 3))
        lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; sc = max((hi - lo).max() / 2, 1e-6)
        q = lambda a: np.clip(np.round((a - c) / sc * 32767), -32767, 32767).astype('<i2')
        big = len(v) > 65535
        rec = dict(group=group, name=name, mat=mat, qty=qty, ex=[round(float(x), 3) for x in yup(ex)], c=[round(float(x), 5) for x in c], s=round(float(sc), 6),
                   size=[round(float(x), 2) for x in (hi - lo)], nv=len(v), nf=len(m.f), ne=len(e),
                   v=b64(q(v)), n=b64(np.clip(np.round(yup(m.n) * 127), -127, 127).astype('i1')), f=b64(m.f.astype('<u4' if big else '<u2')), e=b64(q(e)))
        rec.update({k: x for k, x in meta.items() if x is not None}); s.d['parts'].append(rec); return s
    def move(s, parts, type, axis=(0, 0, 1), pivot=(0, 0, 0), amt=0, win=(0, 1), ramp=0.35, **kw):
        s.d['motions'].append(dict(parts=parts, type=type, axis=[float(x) for x in yup(axis)], pivot=[float(x) for x in yup(pivot)], amt=amt, win=list(win), ramp=ramp, **kw)); return s
    def save(s, folder):
        allv = np.vstack([yup(m.v) for m in s.raw]); lo, hi = allv.min(0), allv.max(0)
        s.d['lo'] = [round(float(x), 3) for x in lo]; s.d['hi'] = [round(float(x), 3) for x in hi]; s.d['size'] = [round(float(x), 2) for x in hi - lo]
        p = os.path.join(folder, 'artifactium-piece-' + s.d['id'].replace('art_', '') + '-v7.json')
        json.dump(s.d, open(p, 'w'), separators=(',', ':'))
        tris = sum(x['nf'] for x in s.d['parts']); print(f"{s.d['id']:16} parts {len(s.d['parts']):2} tris {tris:6} {os.path.getsize(p)//1024:5} KB size {s.d['size']}")
        return s.d
