"""Props (our own designs). Each function returns a list of Obj placed at (x, z) with yaw (radians), standing on y=0
unless noted. Small repeated pieces are merged into one mesh for speed. Text on props is real text on the face.

PROPS lists every prop a storyboard can place by name: {"prop": "bench", "at": [x, z], "yaw": 0.3}."""
import math

import numpy as np

from .deferred import rbox, smooth
from .mesh import Obj, Rx, Ry, Rz, T, box, cone, cylinder, hexc, merge, plane, prism, sphere


def at(x, z, yaw=0.0, y=0.0):
    return T(x, y, z) @ Ry(yaw)


def dec(x0, y0, x1, y1, col, mat='paint'):
    return (np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float), hexc(col) if isinstance(col, str) else col, True, mat)


def text(s, size, col, mat='paint', x=0.0, y=0.0):
    return ({'text': s, 'size': size, 'x': x, 'y': y}, hexc(col) if isinstance(col, str) else col, True, mat)


def dome(r, col, nu=16, nv=8):
    """Half sphere standing on y=0 (no faces below the ground)."""
    m = sphere(r, col, nu=nu, nv=nv)
    keep = [i for i, c in enumerate(m.c) if c[1] > -1e-6]
    faces = [m.f[i] for i in keep]
    from .mesh import Mesh
    ring = [j for j, v in enumerate(m.v) if abs(v[1]) < 1e-6]
    out = Mesh(m.v, faces, [col] * len(faces))
    return smooth(out, 'sph')


# ---------------------------------------------------------------------------------------------------- street
def tree(x, z, s=1.0, seed=0, col='#357a2e', yaw=0.0):
    """Stylised round tree: a trunk and a crown of smooth overlapping puffs."""
    r = np.random.RandomState(seed)
    out = [Obj(smooth(cylinder(0.22 * s, 2.3 * s, '#6b4a2e', n=12), 'cyl'), T(x, 0, z), mat='wood', contact=0.6)]
    puffs = [(0, 3.0, 0, 1.25), (-0.75, 2.6, 0.2, 0.9), (0.8, 2.7, -0.1, 0.95), (0.1, 2.5, 0.7, 0.85), (0.0, 3.7, -0.2, 0.8)]
    for i, (px, py, pz, pr) in enumerate(puffs):
        c = tuple(int(min(255, v * r.uniform(0.88, 1.12))) for v in hexc(col))
        out.append(Obj(smooth(sphere(pr * s, c, nu=16, nv=10), 'sph'), T(x + px * s, py * s, z + pz * s), mat='leaf'))
    return out


def bush(x, z, s=0.6, seed=0, yaw=0.0):
    """Round bush of three smooth puffs."""
    r = np.random.RandomState(seed)
    out = []
    for i, (px, pz, pr) in enumerate(((0, 0, 1.0), (-0.7, 0.15, 0.72), (0.65, -0.1, 0.75))):
        c = tuple(int(min(255, v * r.uniform(0.88, 1.12))) for v in hexc('#3f8530'))
        out.append(Obj(smooth(sphere(pr * s, c, nu=14, nv=8), 'sph'), T(x + px * s, pr * s * 0.75, z + pz * s), mat='leaf',
                       contact=0.3 if i == 0 else 0.0))
    return out


def fence(x0, x1, z, col='#f4f2ec'):
    objs = []
    n = int((x1 - x0) / 0.26)
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        objs.append(Obj(box(0.1, 0.95, 0.04, col, y0=True), T(x, 0, z), mat='paint'))
        objs.append(Obj(prism(0.04, 0.07, 0.1, col), T(x, 0.95, z) @ Ry(math.pi / 2), mat='paint'))
    for y in (0.3, 0.72):
        objs.append(Obj(box(x1 - x0, 0.08, 0.04, '#e9e6de', y0=True), T((x0 + x1) / 2, y, z - 0.04), mat='paint'))
    return [merge(objs, mat='paint', shadow=True)]


def flowers(x, z, n=7, seed=0, yaw=0.0, spread=0.6):
    r = np.random.RandomState(seed)
    objs = []
    for i in range(n):
        fx, fz = x + r.uniform(-spread, spread), z + r.uniform(-spread * 0.66, spread * 0.66)
        hgt = r.uniform(0.14, 0.28)
        col = ['#ff5a8a', '#ffd23a', '#ffffff', '#ff8a2a', '#b46bff'][r.randint(5)]
        objs.append(Obj(box(0.014, hgt, 0.014, '#3f8a2a', y0=True), T(fx, 0, fz), mat='leaf'))
        objs.append(Obj(box(0.08, 0.025, 0.08, col), T(fx, hgt, fz) @ Ry(r.uniform(0, 1.5)), mat='plastic'))
        objs.append(Obj(box(0.03, 0.03, 0.03, '#f6c21a'), T(fx, hgt + 0.02, fz), mat='plastic'))
    return [merge(objs, shadow=False)]


def hydrant(x, z, yaw=0.0):
    return [Obj(smooth(cylinder(0.14, 0.55, '#d62f25', n=16), 'cyl'), T(x, 0, z), mat='paint', contact=0.5),
            Obj(smooth(sphere(0.15, '#d62f25', nu=16, nv=8), 'sph'), T(x, 0.55, z), mat='paint'),
            Obj(rbox(0.38, 0.1, 0.1, '#c42a20', r=0.03, seg=1), at(x, z, yaw, 0.38), mat='paint')]


def mailbox(x, z, yaw=0.0, col='#2d5fb0'):
    return [Obj(smooth(cylinder(0.05, 1.0, '#444a55', n=12), 'cyl'), T(x, 0, z), mat='metal', contact=0.4),
            Obj(rbox(0.32, 0.36, 0.55, col, r=0.08, seg=2, y0=True), at(x, z, yaw, 1.0), mat='paint')]


def street_lamp(x, z, yaw=0.0):
    return [Obj(smooth(cylinder(0.08, 4.2, '#3a3f4a', n=12), 'cyl'), T(x, 0, z), mat='metal', contact=0.4),
            Obj(rbox(0.5, 0.25, 0.5, '#3a3f4a', r=0.06, seg=1), T(x, 4.3, z), mat='metal'),
            Obj(box(0.36, 0.1, 0.36, '#fff3c4'), T(x, 4.14, z), mat='lamp', shadow=False)]


def rock(x, z, s=0.25, seed=0, yaw=0.0, col='#8f8e88'):
    return [Obj(sphere(s, col, nu=7, nv=4, jitter=0.35, seed=seed, squash=0.7), T(x, s * 0.4, z), mat='rock', contact=0.3)]


def bench(x, z, yaw=0.0):
    M = at(x, z, yaw)
    o = [Obj(rbox(1.8, 0.08, 0.45, '#8a5a34', r=0.02, seg=1), M @ T(0, 0.45, 0), mat='wood'),
         Obj(rbox(1.8, 0.35, 0.06, '#8a5a34', r=0.02, seg=1), M @ T(0, 0.75, -0.22) @ Rx(-0.12), mat='wood')]
    for sx in (-0.75, 0.75):
        o.append(Obj(rbox(0.08, 0.45, 0.4, '#2e3036', r=0.02, seg=1, y0=True), M @ T(sx, 0, 0), mat='metal', contact=0.3))
    return o


def car(x, z, yaw=0.0, col='#c8392f'):
    M = at(x, z, yaw)
    o = [Obj(rbox(1.8, 0.6, 4.0, col, r=0.15, seg=2), M @ T(0, 0.65, 0), mat='paint', contact=0.15),
         Obj(rbox(1.55, 0.55, 2.1, col, r=0.18, seg=2), M @ T(0, 1.2, -0.3), mat='paint',
             decals={'front': [dec(-0.68, -0.22, 0.68, 0.2, '#30404e', 'glass')],
                     'back': [dec(-0.68, -0.22, 0.68, 0.2, '#30404e', 'glass')],
                     'left': [dec(-0.95, -0.2, 0.95, 0.18, '#30404e', 'glass')],
                     'right': [dec(-0.95, -0.2, 0.95, 0.18, '#30404e', 'glass')]}),
         Obj(rbox(1.7, 0.1, 0.1, '#fff2c8', r=0.03, seg=1), M @ T(0, 0.75, 2.0), mat='lamp', shadow=False)]
    for sx in (-0.85, 0.85):
        for sz in (-1.25, 1.25):
            o.append(Obj(smooth(cylinder(0.36, 0.28, '#1e1f22', n=14, y0=False), 'cyl'),
                         M @ T(sx, 0.36, sz) @ Rz(math.pi / 2), mat='matte'))
    return o


def trash_bin(x, z, yaw=0.0, col='#3c6a4a'):
    return [Obj(smooth(cylinder(0.3, 0.9, col, n=16), 'cyl'), T(x, 0, z), mat='paint', contact=0.4),
            Obj(smooth(cylinder(0.33, 0.07, '#2c4a36', n=16), 'cyl'), T(x, 0.9, z), mat='paint')]


def sign(x, z, words='SIGN', yaw=0.0, col='#f2efe6', ink='#1e2230', h=1.9):
    M = at(x, z, yaw)
    w = max(0.9, 0.3 + 0.16 * len(words))
    return [Obj(smooth(cylinder(0.05, h, '#55585f', n=10), 'cyl'), M, mat='metal', contact=0.3),
            Obj(rbox(w, 0.5, 0.06, col, r=0.03, seg=1), M @ T(0, h + 0.1, 0.05), mat='paint',
                decals={'front': [text(words, 0.22, ink)]})]


def house(x, z, kind, w=9.0, h=5.6, d=7.0, roof='#5a3a2c', door='#283f8a', lit=False):
    wall, mat = {'brick': ('#a5452f', 'brick'), 'red': ('#b8513c', 'brick'), 'blue': ('#7ea2cf', 'siding'),
                 'cream': ('#eadfb0', 'siding'), 'green': ('#9dbf86', 'siding')}[kind]
    glass, gm = ('#ffcf7a', 'glow') if lit else ('#4d6f8c', 'glass')

    def window(cx, cy, ww, wh):
        f = 0.1
        return [dec(cx - ww / 2 - f, cy - wh / 2 - f, cx + ww / 2 + f, cy + wh / 2 + f, '#f1efe8'),
                dec(cx - ww / 2, cy - wh / 2, cx + ww / 2, cy + wh / 2, glass, gm),
                dec(cx - 0.04, cy - wh / 2, cx + 0.04, cy + wh / 2, '#f1efe8'),
                dec(cx - ww / 2, cy - 0.04, cx + ww / 2, cy + 0.04, '#f1efe8'),
                dec(cx - ww / 2 - f - 0.06, cy - wh / 2 - f - 0.12, cx + ww / 2 + f + 0.06, cy - wh / 2 - f, '#d9d5cc')]
    hv = h / 2
    front = [dec(-w / 2, -hv, w / 2, -hv + 0.35, '#8b857a', 'concrete')]
    for i, (wx, wy) in enumerate(((-2.6, 1.15), (2.6, 1.15), (0.0, 1.15), (-2.6, -1.2), (2.6, -1.2))):
        front += window(wx, wy, 1.2 if wx else 1.0, 1.3)
    front += [dec(-0.64, -hv + 0.35, 0.64, -hv + 2.62, '#f1efe8'), dec(-0.5, -hv + 0.35, 0.5, -hv + 2.5, door),
              dec(0.3, -hv + 1.3, 0.38, -hv + 1.38, '#e6be3c', 'metal')]
    side = [dec(-d / 2, -hv, d / 2, -hv + 0.35, '#8b857a', 'concrete')] + window(-1.5, 1.15, 1.0, 1.2) + window(1.5, 1.15, 1.0, 1.2)
    return [Obj(box(w, h, d, wall, y0=True), T(x, 0, z), decals={'front': front, 'right': side, 'left': side}, mat=mat,
                contact=0.05),
            Obj(prism(w + 0.7, 2.6, d + 1.1, roof, cols={'endL': wall, 'endR': wall}), T(x, h, z), mat='roof'),
            Obj(box(0.8, 1.6, 0.8, '#8a4232', y0=True), T(x + w * 0.28, h + 1.3, z - 0.8), mat='brick'),
            Obj(rbox(2.2, 0.3, 0.8, '#b3aea4', r=0.04, seg=1, y0=True), T(x, 0, z + d / 2 + 0.4), mat='concrete', contact=0.2)]


# ---------------------------------------------------------------------------------------------------- shop
PRODUCT_COLS = ['#d8402f', '#f0b42a', '#3a8ad0', '#3aa55a', '#e8e4da', '#8a3ab0', '#f07a2a', '#2a3a6a']


def shelf_unit(x, z, yaw=0.0, w=2.4, h=2.1, d=0.5, seed=0, col='#d9d4ca'):
    """Shelving with two rows of products of different sizes on every shelf (back row for depth)."""
    r = np.random.RandomState(seed)
    M = at(x, z, yaw)
    parts = [Obj(box(w, h, 0.04, darker_hex(col, 0.9), y0=True), M @ T(0, 0, -d / 2), mat='paint')]
    for sx in (-w / 2, w / 2):
        parts.append(Obj(box(0.05, h, d, col, y0=True), M @ T(sx, 0, 0), mat='paint'))
    levels = [0.12, 0.62, 1.12, 1.62]
    for y in levels:
        parts.append(Obj(box(w, 0.04, d, col, y0=True), M @ T(0, y, 0), mat='paint'))
        parts.append(Obj(box(w, 0.07, 0.02, '#f6f3ec', y0=True), M @ T(0, y - 0.02, d / 2), mat='paint'))
        for row, zz in ((0, -d * 0.22), (1, d * 0.12)):
            xx = -w / 2 + 0.08
            while xx < w / 2 - 0.15:
                kind = r.randint(3)
                c = PRODUCT_COLS[r.randint(len(PRODUCT_COLS))]
                if kind == 0:     # box
                    bw, bh = r.uniform(0.14, 0.24), r.uniform(0.22, 0.36)
                    parts.append(Obj(box(bw, bh, 0.12, c, y0=True), M @ T(xx + bw / 2, y + 0.04, zz), mat='paint'))
                elif kind == 1:   # can
                    bw, bh = 0.1, 0.16
                    parts.append(Obj(cylinder(0.05, bh, c, n=8), M @ T(xx + bw / 2, y + 0.04, zz), mat='metal'))
                else:             # bottle
                    bw, bh = 0.1, 0.28
                    parts.append(Obj(cylinder(0.045, bh * 0.7, c, n=8), M @ T(xx + bw / 2, y + 0.04, zz), mat='plastic'))
                    parts.append(Obj(cylinder(0.02, bh * 0.3, c, n=6), M @ T(xx + bw / 2, y + 0.04 + bh * 0.7, zz), mat='plastic'))
                xx += bw + r.uniform(0.02, 0.05)
    return [merge(parts, mat='paint', shadow=True)]


def darker_hex(c, k):
    return tuple(int(v * k) for v in hexc(c))


def counter(x, z, yaw=0.0, w=2.2, col='#7a4a2c', top='#e8e2d6'):
    M = at(x, z, yaw)
    return [Obj(rbox(w, 1.0, 0.7, col, r=0.03, seg=1, y0=True), M, mat='wood', contact=0.1),
            Obj(rbox(w + 0.1, 0.06, 0.8, top, r=0.02, seg=1), M @ T(0, 1.03, 0), mat='tile')]


def register(x, z, yaw=0.0, y=1.06):
    M = at(x, z, yaw, y)
    return [Obj(rbox(0.45, 0.18, 0.4, '#2a2d34', r=0.03, seg=1, y0=True), M, mat='plastic'),
            Obj(rbox(0.36, 0.26, 0.05, '#2a2d34', r=0.02, seg=1), M @ T(0, 0.33, -0.1) @ Rx(-0.35), mat='plastic',
                decals={'front': [dec(-0.15, -0.1, 0.15, 0.1, '#58d0a0', 'screen')]})]


def fridge(x, z, yaw=0.0):
    M = at(x, z, yaw)
    return [Obj(rbox(1.1, 2.1, 0.7, '#e8eaee', r=0.04, seg=1, y0=True), M, mat='paint', contact=0.1,
                decals={'front': [dec(-0.5, -0.95, 0.5, 0.95, '#bfe6ff', 'glow'), dec(-0.02, -0.95, 0.02, 0.95, '#c8ccd2'),
                                  dec(-0.48, 0.3, 0.48, 0.33, '#9ab8cc', 'glow'), dec(-0.48, -0.3, 0.48, -0.27, '#9ab8cc', 'glow')]})]


def neon(x, y, z, words='OPEN', col='#ff4f9a', yaw=0.0, size=0.35):
    w = 0.3 + 0.22 * len(words) * size / 0.35
    M = at(x, z, yaw, y)
    return [Obj(rbox(w, size * 1.6, 0.04, '#1a1c22', r=0.03, seg=1), M, mat='plastic',
                decals={'front': [text(words, size, col, 'neon')]}, shadow=False)]


def price_tag(x, y, z, words='$1', yaw=0.0, col='#ffd23a'):
    return [Obj(box(0.3, 0.16, 0.02, col), at(x, z, yaw, y), mat='paint', decals={'front': [text(words, 0.09, '#1e2230')]},
                shadow=False)]


def crate(x, z, yaw=0.0, fruit='#e04a2a', seed=0):
    r = np.random.RandomState(seed)
    M = at(x, z, yaw)
    parts = [Obj(box(0.6, 0.3, 0.4, '#a7743e', y0=True), M, mat='wood')]
    for i in range(10):
        parts.append(Obj(sphere(0.06, fruit, nu=8, nv=5), M @ T(r.uniform(-0.22, 0.22), 0.32, r.uniform(-0.14, 0.14)), mat='plastic'))
    return [merge(parts, mat='wood', shadow=True)]


def ceiling_light(x, y, z, w=1.2):
    return [Obj(box(w, 0.06, 0.3, '#fffbe8'), T(x, y, z), mat='lamp', shadow=False)]


def poster(words='', col='#2a4a7a', ink='#f2efe6'):
    return [dec(-0.45, -0.6, 0.45, 0.6, col, 'matte')] + ([text(words, 0.12, ink, 'matte', y=0.35)] if words else [])


# ---------------------------------------------------------------------------------------------------- room
def bed(x, z, yaw=0.0, col='#3a6ab0'):
    M = at(x, z, yaw)
    return [Obj(rbox(1.2, 0.35, 2.1, '#8a5a34', r=0.03, seg=1, y0=True), M, mat='wood', contact=0.15),
            Obj(rbox(1.15, 0.22, 2.0, '#f2efe8', r=0.08, seg=2), M @ T(0, 0.46, 0), mat='matte'),
            Obj(rbox(1.18, 0.12, 1.4, col, r=0.05, seg=2), M @ T(0, 0.6, 0.3), mat='matte'),
            Obj(rbox(0.75, 0.16, 0.38, '#ffffff', r=0.07, seg=2), M @ T(0, 0.65, -0.75), mat='matte'),
            Obj(rbox(1.2, 0.8, 0.08, '#8a5a34', r=0.03, seg=1, y0=True), M @ T(0, 0, -1.05), mat='wood')]


def desk(x, z, yaw=0.0, screen='#6ab0ff'):
    M = at(x, z, yaw)
    o = [Obj(rbox(1.4, 0.05, 0.7, '#c9a57a', r=0.01, seg=1), M @ T(0, 0.75, 0), mat='wood')]
    for sx in (-0.65, 0.65):
        o.append(Obj(box(0.05, 0.75, 0.6, '#8a6a4a', y0=True), M @ T(sx, 0, 0), mat='wood'))
    o += [Obj(rbox(0.7, 0.42, 0.04, '#1c1e24', r=0.02, seg=1), M @ T(0, 1.05, -0.2), mat='plastic',
              decals={'front': [dec(-0.32, -0.18, 0.32, 0.18, screen, 'screen')]}),
          Obj(box(0.06, 0.2, 0.06, '#1c1e24', y0=True), M @ T(0, 0.775, -0.22), mat='plastic'),
          Obj(rbox(0.45, 0.02, 0.15, '#2a2d34', r=0.005, seg=1), M @ T(0, 0.79, 0.12), mat='plastic')]
    return o


def chair(x, z, yaw=0.0, col='#2a2d34'):
    M = at(x, z, yaw)
    return [Obj(rbox(0.5, 0.08, 0.5, col, r=0.03, seg=1), M @ T(0, 0.45, 0), mat='matte'),
            Obj(rbox(0.5, 0.55, 0.06, col, r=0.03, seg=1), M @ T(0, 0.75, -0.23), mat='matte'),
            Obj(smooth(cylinder(0.04, 0.42, '#55585f', n=8), 'cyl'), M, mat='metal', contact=0.4)]


def desk_lamp(x, y, z, yaw=0.0):
    M = at(x, z, yaw, y)
    return [Obj(smooth(cylinder(0.08, 0.03, '#2a2d34', n=12), 'cyl'), M, mat='metal'),
            Obj(box(0.03, 0.35, 0.03, '#2a2d34', y0=True), M @ Rx(0.25), mat='metal'),
            Obj(cone(0.1, 0.12, '#2a2d34', n=10), M @ T(0, 0.42, 0.1) @ Rx(math.pi), mat='metal'),
            Obj(box(0.1, 0.02, 0.1, '#fff0c0'), M @ T(0, 0.29, 0.1), mat='lamp', shadow=False)]


def bookshelf(x, z, yaw=0.0, seed=0):
    r = np.random.RandomState(seed)
    M = at(x, z, yaw)
    parts = [Obj(box(1.0, 1.8, 0.35, '#8a5a34', y0=True), M @ T(0, 0, -0.17), mat='wood')]
    for y in (0.3, 0.75, 1.2):
        xx = -0.45
        while xx < 0.42:
            bw = r.uniform(0.04, 0.08)
            bh = r.uniform(0.22, 0.34)
            parts.append(Obj(box(bw, bh, 0.22, PRODUCT_COLS[r.randint(8)], y0=True),
                             M @ T(xx + bw / 2, y, 0.03) @ Rz(r.uniform(-0.05, 0.05)), mat='matte'))
            xx += bw + 0.005
    return [merge(parts, mat='wood', shadow=True)]


def plant(x, z, yaw=0.0, s=1.0, seed=0):
    r = np.random.RandomState(seed)
    out = [Obj(smooth(cylinder(0.18 * s, 0.35 * s, '#c86a3a', n=16), 'cyl'), T(x, 0, z), mat='matte', contact=0.4)]
    for px, py, pz, pr in ((0, 0.62, 0, 0.3), (-0.18, 0.52, 0.05, 0.2), (0.17, 0.55, -0.04, 0.21), (0.02, 0.85, 0.0, 0.2)):
        c = tuple(int(min(255, v * r.uniform(0.88, 1.12))) for v in hexc('#3f8a3a'))
        out.append(Obj(smooth(sphere(pr * s, c, nu=14, nv=8), 'sph'), T(x + px * s, py * s, z + pz * s), mat='leaf'))
    return out


def rug(x, z, w=2.2, d=1.5, col='#8a3a4a'):
    return [Obj(plane([(x - w / 2, 0.006, z - d / 2), (x + w / 2, 0.006, z - d / 2), (x + w / 2, 0.006, z + d / 2),
                       (x - w / 2, 0.006, z + d / 2)], col), layer=1, mat='carpet')]


def wardrobe(x, z, yaw=0.0, col='#e8e2d6'):
    return [Obj(rbox(1.2, 2.1, 0.6, col, r=0.03, seg=1, y0=True), at(x, z, yaw), mat='paint', contact=0.1,
                decals={'front': [dec(-0.01, -1.0, 0.01, 1.0, '#a8a296'), dec(-0.12, 0.0, -0.06, 0.2, '#8a7a5a', 'metal'),
                                  dec(0.06, 0.0, 0.12, 0.2, '#8a7a5a', 'metal')]})]


# ---------------------------------------------------------------------------------------------------- space
def rocket(x, z, yaw=0.0, col='#eceef2', acc='#d8402f'):
    M = at(x, z, yaw)
    o = [Obj(smooth(cylinder(0.7, 4.2, col, n=20), 'cyl'), M @ T(0, 0.6, 0), mat='paint', contact=0.3),
         Obj(cone(0.7, 1.6, acc, n=20), M @ T(0, 4.8, 0), mat='paint'),
         Obj(smooth(cylinder(0.52, 0.6, '#55585f', n=16), 'cyl'), M, mat='metal'),
         Obj(rbox(0.5, 0.5, 0.06, '#c8ccd2', r=0.2, seg=2), M @ T(0, 3.4, 0.68), mat='metal',
             decals={'front': [(np.array([[np.cos(a) * 0.18, np.sin(a) * 0.18] for a in np.linspace(0, 6.28, 16, endpoint=False)]),
                                hexc('#7fc0ff'), True, 'glow')]})]
    for k in range(3):
        a = k * 2 * math.pi / 3
        o.append(Obj(prism(0.08, 1.1, 1.0, acc), M @ Ry(a) @ T(0, 0.6, 0.9) @ Ry(math.pi / 2), mat='paint'))
    return o


def base_dome(x, z, r=2.2, yaw=0.0):
    return [Obj(dome(r, '#e6e8ee'), T(x, 0, z), mat='paint', contact=0.08),
            Obj(rbox(1.0, 1.5, 0.6, '#c8ccd2', r=0.1, seg=1, y0=True), at(x, z + r - 0.1, yaw), mat='metal',
                decals={'front': [dec(-0.35, -0.6, 0.35, 0.5, '#2a3a4a', 'glass')]})]


def crystal(x, z, s=0.5, col='#7fe0ff', seed=0, yaw=0.0):
    r = np.random.RandomState(seed)
    o = []
    for i in range(4):
        h = s * r.uniform(0.6, 1.3)
        o.append(Obj(cone(0.12 * s, h, col, n=5), T(x + r.uniform(-0.2, 0.2) * s, 0, z + r.uniform(-0.2, 0.2) * s) @
                     Rz(r.uniform(-0.3, 0.3)) @ Rx(r.uniform(-0.3, 0.3)), mat='glow', shadow=False))
    return o


def alien_plant(x, z, s=1.0, col='#c050ff', seed=0, yaw=0.0):
    r = np.random.RandomState(seed)
    o = [Obj(smooth(cylinder(0.05 * s, 0.9 * s, '#4a2a6a', n=8), 'cyl'), T(x, 0, z) @ Rz(r.uniform(-0.15, 0.15)), mat='matte')]
    o.append(Obj(smooth(sphere(0.16 * s, col, nu=12, nv=6), 'sph'), T(x, 0.95 * s, z), mat='glow', shadow=False))
    return o


def rover(x, z, yaw=0.0):
    M = at(x, z, yaw)
    o = [Obj(rbox(1.2, 0.35, 1.8, '#d8dbe2', r=0.06, seg=1), M @ T(0, 0.55, 0), mat='paint', contact=0.2),
         Obj(rbox(0.5, 0.3, 0.4, '#3a3e48', r=0.05, seg=1), M @ T(0, 0.9, 0.5), mat='metal'),
         Obj(smooth(cylinder(0.02, 0.6, '#8a8e96', n=6), 'cyl'), M @ T(0.4, 0.72, -0.6), mat='metal'),
         Obj(smooth(sphere(0.06, '#ff5a3a', nu=8, nv=5), 'sph'), M @ T(0.4, 1.34, -0.6), mat='glow')]
    for sx in (-0.65, 0.65):
        for sz in (-0.6, 0.0, 0.6):
            o.append(Obj(smooth(cylinder(0.2, 0.16, '#2a2c30', n=12, y0=False), 'cyl'), M @ T(sx, 0.2, sz) @ Rz(math.pi / 2),
                         mat='matte'))
    return o


def crater(x, z, r=2.0, col='#5a5466'):
    pts = [(x + r * math.cos(a), 0.003, z + r * 0.8 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    ring = [Obj(plane(pts, col), layer=1, mat='dust')]
    rr = np.random.RandomState(abs(int(x * 10 + z * 100)) % 100000)
    for a in np.linspace(0, 2 * math.pi, 10, endpoint=False):
        ring += rock(x + r * 1.05 * math.cos(a), z + r * 0.85 * math.sin(a), rr.uniform(0.15, 0.3), seed=int(a * 10),
                     col='#8a8494')
    return ring


def planet(x, y, z, r, cols=('#3a7ad0', '#3aa05a'), seed=0, ring=None):
    rnd = np.random.RandomState(seed)
    m = sphere(r, '#ffffff', nu=24, nv=14)
    cl = [cols[0] if rnd.rand() > 0.35 else cols[1] for _ in m.f]
    m = sphere(r, cl, nu=24, nv=14)
    o = [Obj(smooth(m, 'sph'), T(x, y, z), mat='matte', shadow=False, layer=-1)]
    if ring:
        pts_o = [(r * 1.9 * math.cos(a), 0, r * 1.9 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
        o.append(Obj(plane(pts_o, ring), T(x, y, z) @ Rx(0.35) @ Rz(0.25), mat='matte', shadow=False, layer=-1))
    return o


# name -> (function, needs) for storyboard placement: {"prop": name, "at": [x, z], "yaw": .., other kwargs}
PROPS = {
    'tree': tree, 'bush': bush, 'flowers': flowers, 'hydrant': hydrant, 'mailbox': mailbox, 'street_lamp': street_lamp,
    'rock': rock, 'bench': bench, 'car': car, 'trash_bin': trash_bin, 'sign': sign, 'shelf': shelf_unit,
    'counter': counter, 'register': register, 'fridge': fridge, 'crate': crate, 'bed': bed, 'desk': desk,
    'chair': chair, 'bookshelf': bookshelf, 'plant': plant, 'wardrobe': wardrobe, 'rocket': rocket, 'dome': base_dome,
    'crystal': crystal, 'alien_plant': alien_plant, 'rover': rover,
}


# ---------------------------------------------------------------------------------------------------- held props
def held(name):
    """Prop for a hand: returns fn(M_world, gid) -> objs. Names: phone, cup, box, sign:TEXT, book, icecream, planet,
    wrench, letter."""
    def mk(parts):
        def fn(M, gid):
            out = []
            for mesh, off, mat, kw in parts:
                o = Obj(mesh, M @ off, group=gid, mat=mat, line=0, **kw)
                o.ybands = None
                out.append(o)
            return out
        return fn
    if name == 'phone':
        return mk([(rbox(0.08, 0.16, 0.012, '#1c1e24', r=0.01, seg=1), T(0, 0.05, 0.02), 'plastic',
                    {'decals': {'front': [dec(-0.034, -0.07, 0.034, 0.07, '#6ab0ff', 'screen')]}})])
    if name == 'cup':
        return mk([(smooth(cylinder(0.045, 0.11, '#f2efe8', n=12), 'cyl'), T(0, 0.0, 0.02), 'plastic', {})])
    if name == 'box':
        return mk([(rbox(0.3, 0.22, 0.25, '#b88a5a', r=0.01, seg=1), T(0, 0.05, 0.1), 'matte', {})])
    if name == 'book':
        return mk([(rbox(0.16, 0.22, 0.04, '#8a2a3a', r=0.005, seg=1), T(0, 0.08, 0.03), 'matte', {})])
    if name == 'icecream':
        return mk([(cone(0.04, 0.12, '#d8a050', n=10), T(0, 0.0, 0.03) @ Rx(math.pi), 'matte', {}),
                   (smooth(sphere(0.05, '#ff9ab8', nu=10, nv=6), 'sph'), T(0, 0.04, 0.03), 'plastic', {})])
    if name == 'planet':
        return mk([(smooth(sphere(0.09, '#3a7ad0', nu=14, nv=8), 'sph'), T(0, 0.1, 0.05), 'plastic', {})])
    if name == 'wrench':
        return mk([(rbox(0.03, 0.22, 0.015, '#9aa0aa', r=0.005, seg=1), T(0, 0.08, 0.02), 'metal', {})])
    if name == 'money':
        return mk([(box(0.3, 0.15, 0.006, '#5fae5a'), T(0, 0.12, 0.06) @ Rx(-0.25), 'matte',
                    {'decals': {'front': [dec(-0.12, -0.05, 0.12, 0.05, '#3f8a44', 'matte'), text('$100', 0.06, '#e8f4e0', 'matte')]}})])
    if name == 'letter':
        return mk([(box(0.2, 0.14, 0.005, '#f6f3ea'), T(0, 0.06, 0.04), 'matte', {})])
    if name.startswith('sign:'):
        words = name.split(':', 1)[1]
        w = max(0.5, 0.12 + 0.09 * len(words))
        return mk([(rbox(w, 0.34, 0.03, '#f2efe6', r=0.02, seg=1), T(0, 0.3, 0.06), 'paint',
                    {'decals': {'front': [text(words, 0.14, '#1e2230')]}}),
                   (box(0.03, 0.4, 0.03, '#8a6a4a', y0=True), T(0, -0.05, 0.06), 'wood', {})])
    return None
