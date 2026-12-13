"""Meshes for the blocky renderer: faceted convex primitives, transforms, colour helpers, objects.
World: metres, y up; characters face +z."""
import math

import numpy as np

NEAR = 0.05


# ------------------------------------------------------------------------------------------------------------ colour
def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def to_lin(c):
    if isinstance(c, str):
        c = hexc(c)
    c = np.asarray(c, np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055) * 255.0


def tonemap(x):
    """Linear up to 0.8, then a soft shoulder to 1 (keeps colours, never clips hard)."""
    x = np.maximum(x, 0)
    return np.where(x < 0.8, x, 0.8 + 0.2 * (1 - np.exp(-(x - 0.8) / 0.2)))


# ------------------------------------------------------------------------------------------------------------ matrices
def T(x=0., y=0., z=0.):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def Rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.]])


def Ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.]])


def Rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])


# ------------------------------------------------------------------------------------------------------------ meshes
class Mesh:
    """Convex (or nearly) faceted mesh. faces: index lists, wound outward. frames: name -> (centre, u, v, n, hu, hv)
    in local space, for decals."""

    def __init__(self, verts, faces, cols, names=None, frames=None, skip=(), fix=True, lin=None):
        self.v = np.asarray(verts, np.float64)
        ctr = self.v.mean(0)
        keep, kcols, knames, remap = [], [], {}, {}
        names = names or {}
        inv = {i: n for n, i in names.items()}
        for i, f in enumerate(faces):
            if inv.get(i) in skip:
                continue
            if fix:
                p = self.v[list(f)]
                if np.dot(_newell(p), p.mean(0) - ctr) < 0:
                    f = list(f)[::-1]
            if i in inv:
                knames[inv[i]] = len(keep)
            keep.append(list(f))
            kcols.append(cols[i] if isinstance(cols, list) else cols)
        self.f = keep
        self.col = np.asarray(lin, float) if lin is not None else np.array([to_lin(c) for c in kcols])
        self.names = knames
        self.frames = frames or {}
        self.n = np.array([_unit(_newell(self.v[f])) for f in self.f])
        self.c = np.array([self.v[f].mean(0) for f in self.f])
        self.nv = np.array([len(f) for f in self.f])
        self.fi = np.array([j for f in self.f for j in f], int)
        self.fo = np.concatenate([[0], np.cumsum(self.nv)[:-1]]).astype(int)
        self.face_name = {i: n for n, i in self.names.items()}

    def recolor(self, name, col):
        self.col[self.names[name]] = to_lin(col)


def _newell(p):
    n = np.zeros(3)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        n += ((a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1]))
    return n


def _unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 0 else v


AX_NAME = {(0, 1): 'right', (0, -1): 'left', (1, 1): 'top', (1, -1): 'bottom', (2, 1): 'front', (2, -1): 'back'}
AX_UV = {'front': ((1, 0, 0), (0, 1, 0)), 'back': ((-1, 0, 0), (0, 1, 0)), 'right': ((0, 0, -1), (0, 1, 0)),
         'left': ((0, 0, 1), (0, 1, 0)), 'top': ((1, 0, 0), (0, 0, -1)), 'bottom': ((1, 0, 0), (0, 0, 1))}


def box(w, h, d, col, r=0.0, cols=None, skip=(), y0=False):
    """Box centred at the origin (or standing on y=0 with y0=True), optional chamfer r. cols: {face name: colour}."""
    a = np.array([w / 2, h / 2, d / 2])
    r = min(r, a.min() * 0.9)
    verts, idx, faces, names, colors, frames = [], {}, [], {}, [], {}

    def P(s, k):
        if (s, k) not in idx:
            p = [s[j] * (a[j] - r) for j in range(3)]
            p[k] = s[k] * a[k]
            idx[(s, k)] = len(verts)
            verts.append(p)
        return idx[(s, k)]
    for k in range(3):
        j, m = [i for i in range(3) if i != k]
        for sk in (-1, 1):
            pts = []
            for sj, sm in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                s = [0, 0, 0]
                s[k], s[j], s[m] = sk, sj, sm
                pts.append(P(tuple(s), k))
            nm = AX_NAME[(k, sk)]
            names[nm] = len(faces)
            faces.append(pts)
            colors.append((cols or {}).get(nm, col))
            u, v = AX_UV[nm]
            c = [0., 0., 0.]
            c[k] = sk * a[k]
            hu = abs(np.dot(u, a)) - r
            hv = abs(np.dot(v, a)) - r
            frames[nm] = (np.array(c), np.array(u, float), np.array(v, float), np.array(c) / a[k] * sk * sk, hu, hv)
    if r > 0:
        for k in range(3):
            for j in range(k + 1, 3):
                m = 3 - k - j
                for sk in (-1, 1):
                    for sj in (-1, 1):
                        pts = []
                        for ax, sm in ((k, -1), (k, 1), (j, 1), (j, -1)):
                            s = [0, 0, 0]
                            s[k], s[j], s[m] = sk, sj, sm
                            pts.append(P(tuple(s), ax))
                        faces.append(pts)
                        colors.append(col)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    s = (sx, sy, sz)
                    faces.append([P(s, 0), P(s, 1), P(s, 2)])
                    colors.append(col)
    verts = np.array(verts, float)
    if y0:
        verts[:, 1] += h / 2
        frames = {k: (c + (0, h / 2, 0), u, v, n, hu, hv) for k, (c, u, v, n, hu, hv) in frames.items()}
    for nm in frames:
        c, u, v, n, hu, hv = frames[nm]
        frames[nm] = (c, u, v, np.array(_unit(np.cross(u, v))), hu, hv)
    return Mesh(verts, faces, colors, names, frames, skip)


def cylinder(r, h, col, n=12, cap=None, y0=True):
    t = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    yb, yt = (0, h) if y0 else (-h / 2, h / 2)
    v = [(r * math.cos(a), yb, r * math.sin(a)) for a in t] + [(r * math.cos(a), yt, r * math.sin(a)) for a in t]
    faces = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    cols = [col] * n
    names = {'bottom': len(faces), 'top': len(faces) + 1}
    faces += [list(range(n)), list(range(n, 2 * n))]
    cols += [col, cap or col]
    return Mesh(v, faces, cols, names)


def cone(r, h, col, n=10):
    t = [2 * math.pi * (i + 0.5) / n for i in range(n)]
    v = [(r * math.cos(a), 0, r * math.sin(a)) for a in t] + [(0, h, 0)]
    faces = [[i, (i + 1) % n, n] for i in range(n)] + [list(range(n))]
    return Mesh(v, faces, [col] * (n + 1))


def sphere(r, col, nu=10, nv=6, jitter=0.0, seed=0, squash=1.0):
    rnd = np.random.RandomState(seed)
    v = [(0, -r * squash, 0)]
    for j in range(1, nv):
        ph = math.pi * j / nv - math.pi / 2
        for i in range(nu):
            th = 2 * math.pi * (i + 0.5 * (j % 2)) / nu
            k = 1 + jitter * (rnd.rand() - 0.5)
            v.append((r * k * math.cos(ph) * math.cos(th), r * squash * k * math.sin(ph), r * k * math.cos(ph) * math.sin(th)))
    v.append((0, r * squash, 0))
    top = len(v) - 1
    faces = []
    for i in range(nu):
        faces.append([0, 1 + (i + 1) % nu, 1 + i])
    for j in range(nv - 2):
        a, b = 1 + j * nu, 1 + (j + 1) * nu
        for i in range(nu):
            faces.append([a + i, a + (i + 1) % nu, b + (i + 1) % nu, b + i])
    for i in range(nu):
        a = 1 + (nv - 2) * nu
        faces.append([a + i, a + (i + 1) % nu, top])
    # quads on a jittered sphere are not planar: split them into triangles (faceted, low-poly look)
    tri = []
    for f in faces:
        if len(f) == 4:
            tri += [[f[0], f[1], f[2]], [f[0], f[2], f[3]]]
        else:
            tri.append(f)
    cols = col if isinstance(col, list) else [col] * len(tri)
    return Mesh(v, tri, cols)


def prism(w, h, d, col, cols=None, over=0.0):
    """Roof: triangle (base d deep, height h) in the z-y plane, extruded along x (w)."""
    x = w / 2
    v = [(-x, 0, -d / 2), (-x, 0, d / 2), (-x, h, 0), (x, 0, -d / 2), (x, 0, d / 2), (x, h, 0)]
    faces = [[1, 4, 5, 2], [0, 2, 5, 3], [0, 3, 4, 1], [0, 1, 2], [3, 5, 4]]
    names = {'slopeF': 0, 'slopeB': 1, 'bottom': 2, 'endL': 3, 'endR': 4}
    cl = [col] * 5
    for k, c in (cols or {}).items():
        cl[names[k]] = c
    return Mesh(v, faces, cl, names)


def plane(pts, col):
    """Flat polygon on the ground (y given per point), facing up. pts: [(x, y, z), ...]."""
    pts = np.asarray(pts, float)
    if _newell(pts)[1] < 0:
        pts = pts[::-1]
    return Mesh(pts, [list(range(len(pts)))], [col], {'top': 0})


class Obj:
    def __init__(self, mesh, M=None, layer=2, group=None, line=1.0, shadow=True, contact=0.0, decals=None,
                 bias=0.0, bands=True, emit=0.0, mat='paint'):
        self.mesh, self.M = mesh, (np.eye(4) if M is None else M)
        self.mat = mat
        self.layer, self.group, self.line, self.shadow, self.contact = layer, group, line, shadow, contact
        self.decals = decals or {}            # face name -> list of (uv polygon (k,2), rgb, lit)
        self.bias, self.bands, self.emit = bias, bands, emit


def clip_near(pc):
    """Sutherland-Hodgman against z = NEAR. pc: (k,3) camera-space polygon."""
    out = []
    k = len(pc)
    for i in range(k):
        a, b = pc[i], pc[(i + 1) % k]
        ia, ib = a[2] >= NEAR, b[2] >= NEAR
        if ia:
            out.append(a)
        if ia != ib:
            t = (NEAR - a[2]) / (b[2] - a[2])
            out.append(a + (b - a) * t)
    return np.array(out) if len(out) >= 3 else None


def hull2(p):
    p = sorted(set(map(tuple, np.round(p, 4))))
    if len(p) < 3:
        return p

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up) >= 2 and cross(up[-2], up[-1], q) <= 0:
            up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


def merge(objs, **kw):
    """Bake several static objects (no decals) into one: faces keep their order, colours and outward winding."""
    V, F, C, off = [], [], [], 0
    for o in objs:
        R, t = o.M[:3, :3], o.M[:3, 3]
        V.append(o.mesh.v @ R.T + t)
        F += [[i + off for i in f] for f in o.mesh.f]
        C.append(o.mesh.col)
        off += len(o.mesh.v)
    m = Mesh(np.concatenate(V), F, None, fix=False, lin=np.concatenate(C))
    m.fmat = [o.mat for o in objs for _ in o.mesh.f]
    base = dict(layer=objs[0].layer, line=objs[0].line, shadow=False, contact=0.0, bands=False, mat=objs[0].mat)
    base.update(kw)
    return Obj(m, **base)
