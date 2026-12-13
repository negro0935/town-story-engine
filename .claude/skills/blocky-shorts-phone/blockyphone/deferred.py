"""Deferred renderer: skia draws an ID buffer (opaque fills, fast), numpy lights every pixel.
Per pixel: depth from the visible face's plane, world position, smooth normals on rounded parts, sun with a shadow map,
sky/ground ambient, fill, rim, plastic highlights, procedural textures, glass reflection, AO, contact AO, fog, bloom,
grade, vignette, edge anti-aliasing. World: metres, y up."""
import math

import numpy as np
import skia

import os

from .mesh import Mesh, Obj, _unit, box, clip_near, hexc, hull2, to_lin

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Poppins-ExtraBold.ttf')

# ------------------------------------------------------------------------------------------------------ materials
# name: (specular strength, shininess, texture, unlit)
MATS = {
    'sky': (0, 1, 0, 1), 'plastic': (0.55, 70, 0, 0), 'paint': (0.30, 40, 0, 0), 'matte': (0.04, 8, 0, 0),
    'grass': (0.02, 8, 1, 0), 'asphalt': (0.10, 24, 2, 0), 'concrete': (0.05, 12, 3, 0), 'brick': (0.04, 10, 4, 0),
    'siding': (0.14, 30, 5, 0), 'roof': (0.06, 12, 6, 0), 'wood': (0.05, 10, 7, 0), 'leaf': (0.06, 14, 8, 0),
    'glass': (1.0, 180, 9, 0), 'eye': (0.9, 140, 0, 0), 'unlit': (0, 1, 0, 1), 'lamp': (0, 1, 0, 1),
    'metal': (0.7, 60, 0, 0), 'rock': (0.05, 10, 10, 0), 'screen': (0, 1, 0, 1), 'neon': (0, 1, 0, 1),
    'skin': (0.35, 50, 0, 0), 'dust': (0.03, 8, 11, 0), 'tile': (0.35, 60, 12, 0), 'planks': (0.18, 30, 13, 0),
    'wall': (0.04, 8, 14, 0), 'carpet': (0.01, 4, 15, 0), 'glow': (0, 1, 0, 1),
}
MAT_ID = {k: i for i, k in enumerate(MATS)}
KS = np.array([v[0] for v in MATS.values()], np.float32)
SHIN = np.array([v[1] for v in MATS.values()], np.float32)
TEX = np.array([v[2] for v in MATS.values()], np.int32)
UNLIT = np.array([v[3] for v in MATS.values()], np.int32)


# ------------------------------------------------------------------------------------------------------ meshes
_RB = {}


def rbox(w, h, d, col, r=0.0, seg=2, cols=None, y0=False):
    """Rounded box (exact rounded-box surface sampled on a grid), with analytic smooth normals at render time.
    Meshes are cached: the same arguments return the same (shared, read-only) mesh."""
    key = (w, h, d, str(col), r, seg, tuple(sorted((cols or {}).items())), y0)
    if key not in _RB:
        _RB[key] = _rbox(w, h, d, col, r, seg, cols, y0)
    return _RB[key]


def _rbox(w, h, d, col, r, seg, cols, y0):
    a = np.array([w / 2, h / 2, d / 2], float)
    r = min(r, a.min() * 0.95)
    if r < 1e-5:
        m = box(w, h, d, col, cols=cols, y0=y0)
        m.shape = None
        return m
    band = [(ai - r) + r * math.sin(math.pi / 2 * k / seg) for ai in a for k in range(1, seg + 1)]
    co = []
    for ax in range(3):
        b = band[ax * seg:(ax + 1) * seg]
        co.append([-x for x in b[::-1]] + [-(a[ax] - r), a[ax] - r] + b)
    core = a - r
    verts, faces, colors, names, frames = [], [], [], {}, {}
    AXN = {(0, 1): 'right', (0, -1): 'left', (1, 1): 'top', (1, -1): 'bottom', (2, 1): 'front', (2, -1): 'back'}
    UV = {'front': ((1, 0, 0), (0, 1, 0)), 'back': ((-1, 0, 0), (0, 1, 0)), 'right': ((0, 0, -1), (0, 1, 0)),
          'left': ((0, 0, 1), (0, 1, 0)), 'top': ((1, 0, 0), (0, 0, -1)), 'bottom': ((1, 0, 0), (0, 0, 1))}
    for k in range(3):
        j, m = [i for i in range(3) if i != k]
        for sk in (-1, 1):
            base = len(verts)
            n = len(co[j])
            for cj in co[j]:
                for cm in co[m]:
                    p = np.zeros(3)
                    p[k], p[j], p[m] = sk * a[k], cj, cm
                    c = np.clip(p, -core, core)
                    dv = p - c
                    verts.append(c + r * dv / np.linalg.norm(dv))
            nm = AXN[(k, sk)]
            for ij in range(n - 1):
                for im in range(n - 1):
                    if ij == seg and im == seg:
                        names[nm] = len(faces)
                    faces.append([base + ij * n + im, base + (ij + 1) * n + im, base + (ij + 1) * n + im + 1,
                                  base + ij * n + im + 1])
                    colors.append((cols or {}).get(nm, col))
            u, v = UV[nm]
            ctr = np.zeros(3)
            ctr[k] = sk * a[k]
            frames[nm] = (ctr, np.array(u, float), np.array(v, float), np.array(np.cross(u, v), float),
                          abs(np.dot(u, a)) - r, abs(np.dot(v, a)) - r)
    verts = np.array(verts)
    if y0:
        verts[:, 1] += a[1]
        frames = {k: (c + (0, a[1], 0), u, v, nn, hu, hv) for k, (c, u, v, nn, hu, hv) in frames.items()}
    mesh = Mesh(verts, faces, colors, names, frames)
    mesh.shape = ('rbox', a, r, (0, a[1], 0) if y0 else (0, 0, 0))
    mesh.fsmooth = np.ones(len(mesh.f), bool)
    mesh.fsmooth[list(mesh.names.values())] = False
    return mesh


def smooth(mesh, kind, **k):
    """Mark a mesh for smooth per-pixel normals: 'cyl' (axis y through the origin) or 'sph' (centre at origin)."""
    mesh.shape = (kind, k)
    mesh.fsmooth = (np.abs(mesh.n[:, 1]) < 0.5) if kind == 'cyl' else np.ones(len(mesh.f), bool)
    return mesh


# ------------------------------------------------------------------------------------------------------ helpers
def blur(a, r, n=2):
    for _ in range(n):
        for ax in (0, 1):
            pad = [(0, 0)] * a.ndim
            pad[ax] = (r + 1, r)
            cs = np.cumsum(np.pad(a, pad, mode='edge'), axis=ax, dtype=np.float32)
            if ax == 0:
                a = (cs[2 * r + 1:] - cs[:-2 * r - 1]) / (2 * r + 1)
            else:
                a = (cs[:, 2 * r + 1:] - cs[:, :-2 * r - 1]) / (2 * r + 1)
    return a


def down(a, q):
    h, w = a.shape[0] // q, a.shape[1] // q
    return a[:h * q, :w * q].reshape(h, q, w, q, *a.shape[2:]).mean((1, 3))


_UP = {}


def up(a, q, shape):
    """Bilinear upsampling by q to shape (smooth, no 4x4 blocks)."""
    H, W = shape
    h, w = a.shape[:2]
    key = (q, H, W, h, w)
    if key not in _UP:
        def ix(n_out, n_in):
            x = (np.arange(n_out) + 0.5) / q - 0.5
            x0 = np.clip(np.floor(x).astype(np.int64), 0, n_in - 1)
            return x0, np.clip(x0 + 1, 0, n_in - 1), np.clip(x - x0, 0, 1).astype(np.float32)
        _UP[key] = (ix(H, h), ix(W, w))
    (y0, y1, fy), (x0, x1, fx) = _UP[key]
    ex = (slice(None),) + (None,) * (a.ndim - 1)
    r = a[y0] * (1 - fy)[ex] + a[y1] * fy[ex]
    ex2 = (None, slice(None)) + (None,) * (a.ndim - 2)
    return r[:, x0] * (1 - fx)[ex2] + r[:, x1] * fx[ex2]


def _noise_tex(n=256, seed=5):
    r = np.random.RandomState(seed)
    out = np.zeros((n, n), np.float32)
    for s, amp in ((8, 1.0), (16, 0.6), (32, 0.4), (64, 0.25)):
        g = r.rand(s, s).astype(np.float32)
        g = np.repeat(np.repeat(g, n // s, 0), n // s, 1)
        g = blur(np.pad(g, n // s, mode='wrap'), n // s // 2 + 1)[n // s:-n // s, n // s:-n // s]
        out += (g - g.mean()) * amp
    return (out / np.abs(out).max()).astype(np.float32)


NOISE = _noise_tex()


def noise(x, y):
    return NOISE[(np.floor(y).astype(np.int64)) & 255, (np.floor(x).astype(np.int64)) & 255]


def noise_bl(x, y):
    """Bilinear sample of the tileable noise (smooth, for clouds)."""
    x0, y0 = np.floor(x), np.floor(y)
    fx, fy = (x - x0).astype(np.float32), (y - y0).astype(np.float32)
    xi, yi = x0.astype(np.int64) & 255, y0.astype(np.int64) & 255
    x1, y1 = (xi + 1) & 255, (yi + 1) & 255
    a = NOISE[yi, xi] * (1 - fx) + NOISE[yi, x1] * fx
    b = NOISE[y1, xi] * (1 - fx) + NOISE[y1, x1] * fx
    return a * (1 - fy) + b * fy


def hash2(a, b):
    h = (a.astype(np.int64) * 73856093) ^ (b.astype(np.int64) * 19349663)
    return ((h & 1023) / 1023.0).astype(np.float32)


class Cam:
    def __init__(self, pos, target, fov, roll, w, h):
        self.pos = np.asarray(pos, float)
        f = _unit(np.asarray(target, float) - self.pos)
        r = _unit(np.cross(f, (0, 1, 0)))
        u = np.cross(r, f)
        cr, sr = math.cos(roll), math.sin(roll)
        self.r, self.u, self.f = r * cr + u * sr, u * cr - r * sr, f
        self.w, self.h, self.fov = w, h, fov
        self.focal = (h / 2) / math.tan(math.radians(fov) / 2)
        self.B = np.stack([self.r, self.u, self.f])        # world -> camera rows

    def cam(self, p):
        return (np.asarray(p, float) - self.pos) @ self.B.T

    def proj(self, c):
        z = np.maximum(c[..., 2], 1e-6)
        return np.stack([self.w / 2 + self.focal * c[..., 0] / z, self.h / 2 - self.focal * c[..., 1] / z], -1)


NEAR = 0.05


# ------------------------------------------------------------------------------------------------------ renderer
class Deferred:
    def __init__(self, w=720, h=1280, shadow_res=1536):
        self.w, self.h = w, h
        self.info = skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
        self.surf = skia.Surface.MakeRaster(self.info)
        self.buf = np.empty((h, w, 4), np.uint8)
        self.sres = shadow_res
        self.sinfo = skia.ImageInfo.Make(shadow_res, shadow_res, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
        self.ssurf = skia.Surface.MakeRaster(self.sinfo)
        self.sbuf = np.empty((shadow_res, shadow_res, 4), np.uint8)
        self.q = 4
        self.qinfo = skia.ImageInfo.Make(w // 4, h // 4, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
        self.qsurf = skia.Surface.MakeRaster(self.qinfo)
        self.qbuf = np.empty((h // 4, w // 4, 4), np.uint8)
        self.paint = skia.Paint(AntiAlias=False)
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
        self.xs, self.ys = xs + 0.5, ys + 0.5
        vx = (self.xs / w - 0.5) * 1.0
        vy = (self.ys / h - 0.5) * 1.0
        self.vig = (1 - 0.35 * (vx * vx + vy * vy) ** 1.2 * 2.2).clip(0.6, 1).astype(np.float32)[..., None]
        self.vig2 = (self.vig ** 2.2).astype(np.float32)
        x = np.arange(8192, dtype=np.float64) / 2048
        x = np.where(x < 0.8, x, 0.8 + 0.2 * (1 - np.exp(-(x - 0.8) / 0.2)))
        sr = np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)
        sr = 0.5 + (sr - 0.5) * 1.03
        sr = np.clip(sr, 0, 1)
        sr = sr * 0.72 + (sr * sr * (3 - 2 * sr)) * 0.28           # gentle filmic S-curve
        self.lut = (np.clip(sr, 0, 1) * 255 + 0.5).astype(np.uint8)
        self.stats = {}

    # ------------------------------------------------------------------------------ per object
    def prep(self, o, cam):
        m, M = o.mesh, o.M
        R, t = M[:3, :3], M[:3, 3]
        vw = m.v @ R.T + t
        cw = m.c @ R.T + t
        nw = m.n @ R.T
        vc = cam.cam(vw)
        zv = vc[m.fi, 2]
        if zv.max() < NEAR:
            return None
        sc = cam.proj(vc)
        sx, sy = sc[m.fi, 0], sc[m.fi, 1]
        zmin = np.minimum.reduceat(zv, m.fo)
        zmax = np.maximum.reduceat(zv, m.fo)
        W, H = cam.w, cam.h
        off = (np.maximum.reduceat(sx, m.fo) < -2) | (np.minimum.reduceat(sx, m.fo) > W + 2) | \
              (np.maximum.reduceat(sy, m.fo) < -2) | (np.minimum.reduceat(sy, m.fo) > H + 2)
        vis = (zmax > NEAR) & ((zmin < NEAR) | ~off)
        if o.layer >= 2 or o.layer < 0:
            vis &= np.einsum('ij,ij->i', nw, cw - cam.pos) < 0
        if not vis.any():
            return None
        idx = np.nonzero(vis)[0]
        nC = nw[idx] @ cam.B.T
        cC = cam.cam(cw[idx])
        dC = np.einsum('ij,ij->i', nC, cC)
        depth = cC[:, 2] + o.bias
        return dict(o=o, vw=vw, vc=vc, scl=sc.tolist(), idx=idx.tolist(), nW=nw[idx], nC=nC, dC=dC,
                    alb=m.col[idx], depth=depth, zmin=zmin[idx].tolist(), R=R, t=t)

    def decal_rows(self, P, cam):
        """For visible faces that carry decals: rows (same plane as the face) and screen polygons."""
        o = P['o']
        out = {}
        if not o.decals:
            return out, []
        rows = []
        R, t = P['R'], P['t']
        for k, i in enumerate(P['idx']):
            name = o.mesh.face_name.get(i)
            if name not in o.decals or P['zmin'][k] < NEAR:
                continue
            ctr, u, v, n, hu, hv = o.mesh.frames[name]
            cw, uw, vw, nw = R @ ctr + t, R @ u, R @ v, R @ n
            lst = []
            for it in o.decals[name]:
                poly, rgb = it[0], it[1]
                mat = it[3] if len(it) > 3 else ('unlit' if it[2] == 'unlit' else o.mat)
                if isinstance(poly, dict):                      # text: {'text', 'size', 'x', 'y'}
                    tp = self._text_path(poly, cw, uw, vw, nw, cam)
                    if tp is not None:
                        lst.append((len(rows), tp))
                        rows.append((k, to_lin(rgb), MAT_ID[mat]))
                    continue
                pw = cw[None] + poly[:, :1] * uw[None] + poly[:, 1:2] * vw[None] + nw[None] * 0.002
                pc = cam.cam(pw)
                if (pc[:, 2] < NEAR).any():
                    continue
                lst.append((len(rows), [tuple(p) for p in cam.proj(pc).tolist()]))
                rows.append((k, to_lin(rgb), MAT_ID[mat]))
            out[k] = lst
        return out, rows

    # ------------------------------------------------------------------------------ frame
    def render(self, objs, cam, mood, clouds=(), overlay=None, focus=None):
        W, H = self.w, self.h
        mood.dirs(cam)
        self.objs_all = objs
        self._zf = float(cam.cam(np.asarray(focus, float) + (0, 1.0, 0))[2]) if focus is not None else None
        preps = [p for p in (self.prep(o, cam) for o in objs) if p is not None]
        # ---- face table: row 0 sky, then clouds, then every visible face and decal
        obj_list = []
        cols = []      # per block arrays
        row = 1 + len(clouds) * 2
        cloud_rows = []
        for i, (az, el, size, seed) in enumerate(clouds):
            cloud_rows.append(i)
        for oi, P in enumerate(preps):
            o = P['o']
            dmap, drows = self.decal_rows(P, cam)
            n = len(P['idx'])
            P['row0'] = row
            P['dmap'] = dmap
            P['drow0'] = row + n
            obj_list.append(P)
            nW, nC, dC, alb = P['nW'], P['nC'], P['dC'], P['alb']
            fm = getattr(o.mesh, 'fmat_id', None)
            if fm is None and getattr(o.mesh, 'fmat', None) is not None:
                fm = o.mesh.fmat_id = np.array([MAT_ID[x] for x in o.mesh.fmat], np.float32)
            mat = fm[P['idx']] if fm is not None else np.full(n, MAT_ID[o.mat], np.float32)
            dec = np.zeros(n, np.float32)
            fs = getattr(o.mesh, 'fsmooth', None)
            smo = fs[P['idx']].astype(np.float32) if fs is not None else np.zeros(n, np.float32)
            if drows:
                dec = np.concatenate([dec, np.ones(len(drows), np.float32)])
                ks = [r[0] for r in drows]
                smo = np.concatenate([smo, smo[ks]])
                nW = np.concatenate([nW, nW[ks]])
                nC = np.concatenate([nC, nC[ks]])
                dC = np.concatenate([dC, dC[ks]])
                alb = np.concatenate([alb, np.array([r[1] for r in drows])])
                mat = np.concatenate([mat, np.array([r[2] for r in drows], np.float32)])
            k = len(dC)
            blk = np.empty((k, 15), np.float32)
            blk[:, 0:3], blk[:, 3:6], blk[:, 6], blk[:, 7:10] = nW, nC, dC, alb
            blk[:, 10], blk[:, 11], blk[:, 12], blk[:, 13], blk[:, 14] = mat, oi, o.layer, dec, smo
            cols.append(blk)
            row += k
        TB = np.zeros((row, 15), np.float32)
        TB[0, 10] = MAT_ID['sky']
        TB[:, 11] = -1
        for i in range(len(clouds)):
            TB[1 + 2 * i, 7:10] = to_lin((198, 212, 236))
            TB[2 + 2 * i, 7:10] = to_lin((252, 253, 255))
            TB[1 + 2 * i:3 + 2 * i, 10] = MAT_ID['unlit']
            TB[1 + 2 * i:3 + 2 * i, 6] = 1e5
            TB[1 + 2 * i:3 + 2 * i, 5] = 1.0
        if cols:
            TB[1 + 2 * len(clouds):] = np.concatenate(cols)
            al = TB[:, 7:10]
            lum = al @ np.array([0.2126, 0.7152, 0.0722], np.float32)
            TB[:, 7:10] = np.clip(lum[:, None] + (al - lum[:, None]) * getattr(mood, 'sat', 1.15), 0, 1)
        # ---- ID pass
        c = self.surf.getCanvas()
        c.clear(skia.ColorSetARGB(255, 0, 0, 0))
        paint = self.paint

        def fill(pts, rid):
            paint.setColor(skia.ColorSetARGB(255, (rid >> 16) & 255, (rid >> 8) & 255, rid & 255))
            c.drawPath(skia.Path.Polygon(pts, True), paint)
        self._clouds(fill, cam, clouds)

        def draw(P, k):
            i = P['idx'][k]
            f = P['o'].mesh.f[i]
            if P['zmin'][k] < NEAR:
                pc = clip_near(P['vc'][f])
                if pc is None:
                    return
                pts = [tuple(p) for p in cam.proj(pc).tolist()]
            else:
                scl = P['scl']
                pts = [tuple(scl[j]) for j in f]
            fill(pts, P['row0'] + k)
            for dr, dpts in P['dmap'].get(k, ()):
                if isinstance(dpts, skia.Path):
                    rid = P['drow0'] + dr
                    paint.setColor(skia.ColorSetARGB(255, (rid >> 16) & 255, (rid >> 8) & 255, rid & 255))
                    c.drawPath(dpts, paint)
                else:
                    fill(dpts, P['drow0'] + dr)
        for layer in (-1, 0, 1):
            for P in preps:
                if P['o'].layer == layer:
                    for k in range(len(P['idx'])):
                        draw(P, k)
        groups = {}
        for P in preps:
            if P['o'].layer >= 2:
                groups.setdefault(P['o'].group if P['o'].group is not None else id(P['o']), []).append(P)
        order = sorted(groups.values(), key=lambda ps: -min(float(np.median(p['depth'])) for p in ps))
        nf = 0
        for ps in order:
            faces = [(d, j, k) for j, P in enumerate(ps) for k, d in enumerate(P['depth'].tolist())]
            faces.sort(key=lambda x: -x[0])
            for d, j, k in faces:
                draw(ps[j], k)
            nf += len(faces)
        c.readPixels(self.info, self.buf, W * 4, 0, 0)
        b = self.buf
        ids = (b[..., 0].astype(np.int32) << 16) | (b[..., 1].astype(np.int32) << 8) | b[..., 2]
        self.stats = {'faces': nf, 'rows': row}
        img = self.shade(ids, TB, preps, cam, mood, focus)
        # ---- overlay (captions) in skia
        if overlay:
            self.buf[..., :3] = img
            self.buf[..., 3] = 255
            c.writePixels(self.info, self.buf, W * 4, 0, 0)
            overlay(c)
            c.readPixels(self.info, self.buf, W * 4, 0, 0)
            img = self.buf[..., :3]
        return img

    def _clouds(self, fill, cam, clouds):
        for i, (az, el, size, seed) in enumerate(clouds):
            d = np.array([math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)),
                          math.cos(math.radians(az)) * math.cos(math.radians(el))])
            cc = cam.cam(cam.pos + d * 1000)
            if cc[2] < 1:
                continue
            x, y = cam.proj(cc)
            s = size * cam.focal / cc[2]
            rnd = np.random.RandomState(seed)
            blobs = [(rnd.uniform(-1.6, 1.6) * s, rnd.uniform(-0.35, 0.2) * s, rnd.uniform(0.45, 0.8) * s) for _ in range(7)]
            for rid, dy, sh in ((1 + 2 * i, s * 0.1, 1.0), (2 + 2 * i, 0.0, 0.9)):
                for bx, by, br in blobs:
                    t = np.linspace(0, 2 * math.pi, 20, endpoint=False)
                    pts = [(x + bx + br * sh * math.cos(a), y + by + dy + br * 0.5 * math.sin(a)) for a in t]
                    fill(pts, rid)

    # ------------------------------------------------------------------------------ shadow map
    def shadow_pass(self, preps, objs_all, mood, center, half):
        L = mood.L
        lz = -L
        lx = _unit(np.cross(lz, (0, 1, 0)))
        ly = np.cross(lx, lz)
        B = np.stack([lx, ly, lz])
        S = self.sres
        c = self.ssurf.getCanvas()
        c.clear(skia.ColorSetARGB(255, 0, 0, 0))
        faces = []
        rows = [np.zeros(5, np.float32)]
        objmap = {}
        for o in objs_all:
            if o.layer < 2 or not o.shadow:
                continue
            m, M = o.mesh, o.M
            R, t = M[:3, :3], M[:3, 3]
            ctr = t
            if np.abs(ctr - center).max() > half * 1.6 + 25:
                continue
            vl = (m.v @ R.T + t - center) @ B.T
            nw = m.n @ R.T
            lit = nw @ L > 0.02
            if not lit.any():
                continue
            mx = (vl[:, 0] / half * 0.5 + 0.5) * S
            my = (0.5 - vl[:, 1] / half * 0.5) * S
            if mx.max() < 0 or mx.min() > S or my.max() < 0 or my.min() > S:
                continue
            oid = objmap.setdefault(id(o), len(objmap) + 1)
            nl = nw @ B.T
            cl = (m.c @ R.T + t - center) @ B.T
            for i in np.nonzero(lit)[0]:
                f = m.f[i]
                rid = len(rows)
                rows.append(np.array([nl[i, 0], nl[i, 1], nl[i, 2], nl[i] @ cl[i], oid], np.float32))
                faces.append((cl[i, 2], rid, [(float(mx[j]), float(my[j])) for j in f]))
        faces.sort(key=lambda x: -x[0])
        p = self.paint
        for _, rid, pts in faces:
            p.setColor(skia.ColorSetARGB(255, (rid >> 16) & 255, (rid >> 8) & 255, rid & 255))
            c.drawPath(skia.Path.Polygon(pts, True), p)
        c.readPixels(self.sinfo, self.sbuf, S * 4, 0, 0)
        sb = self.sbuf
        sid = (sb[..., 0].astype(np.int32) << 16) | (sb[..., 1].astype(np.int32) << 8) | sb[..., 2]
        return dict(B=B, center=center, half=half, sid=sid, rows=np.array(rows), objmap=objmap)

    # ------------------------------------------------------------------------------ shading
    def shade(self, ids, TB, preps, cam, mood, focus):
        W, H = self.w, self.h
        f32 = np.float32
        G = TB[ids]                                         # (H, W, 15)
        geo = ids > 0
        mat = G[..., 10].astype(np.int32)
        unlit = UNLIT[mat] == 1
        solid = geo & ~unlit
        # depth along the view axis, world position
        rx = (self.xs - W / 2) * f32(1 / cam.focal)
        ry = (H / 2 - self.ys) * f32(1 / cam.focal)
        den = G[..., 3] * rx + G[..., 4] * ry + G[..., 5]
        den[np.abs(den) < 1e-4] = -1e-4
        z = G[..., 6] / den
        np.clip(z, NEAR, 4000, out=z)
        z[~solid] = 4000
        r, u, f = cam.r.astype(f32), cam.u.astype(f32), cam.f.astype(f32)
        P = np.empty((H, W, 3), f32)
        for k in range(3):
            P[..., k] = (rx * r[k] + ry * u[k] + f[k]) * z + f32(cam.pos[k])
        N = G[..., 0:3].copy()
        alb = G[..., 7:10].copy()
        self._smooth(N, P, G, preps, solid, alb)
        self._textures(alb, N, P, mat, z, solid)
        # light
        Lv, Fv, Rv = mood.L.astype(f32), mood.F.astype(f32), mood.R.astype(f32)
        NL = N @ Lv
        sh = self._shadows(P, G, preps, mood, cam, solid, NL, focus)
        ao = self._ao(z, solid) * self._contact(preps, cam, G, solid)
        hs, hg = (mood.hemi_sky * mood.hemi).astype(f32), (mood.hemi_ground * mood.hemi).astype(f32)
        upv = N[..., 1] * f32(0.5) + f32(0.5)
        sunc = (mood.sun_col * mood.sun).astype(f32)
        fillc = (mood.fill_col * mood.fill).astype(f32)
        rimc = (mood.rim_col * mood.rim).astype(f32)
        d_sun = np.maximum(NL, 0) * sh
        d_fill = np.maximum(N @ Fv, 0) * ao
        rr = np.maximum(N @ Rv, 0)
        rr = rr * rr * rr * 1.6
        ao = ao * self._contact_lines(G, z, solid)
        # surfaces get darker toward the ground (sky occluded by the ground itself): grounds legs, walls, props
        vert = solid & (np.abs(N[..., 1]) < 0.6) & (G[..., 12] >= 2)
        if vert.any():
            gy = np.clip(0.7 + 0.3 * P[..., 1] / 0.7, 0.7, 1.0).astype(f32)
            ao = np.where(vert, ao * gy, ao)
        light = np.empty((H, W, 3), f32)
        for k in range(3):
            light[..., k] = (hg[k] + (hs[k] - hg[k]) * upv) * ao + d_sun * sunc[k] + d_fill * fillc[k] + rr * (rimc[k] * 0.7)
        self._points(light, N, P, solid, mood, cam)
        col = alb * light
        # sky sheen: a soft reflection of the sky at grazing angles (plastic and paint more, cloth a little)
        ndv = np.abs(N @ (-cam.f).astype(f32))
        fr = (1 - ndv) ** 4 * (0.06 + 0.5 * KS[mat]) * solid * ao
        skyl = to_lin(mood.sky[1]).astype(f32) * 0.5 + mood.hemi_sky.astype(f32) * 0.5
        col += fr[..., None] * skyl * f32(0.6)
        # plastic highlights (only where they can show)
        Hh = _unit(mood.L + (-cam.f)).astype(f32)
        nh = N @ Hh
        hi = solid & (nh > 0.75) & (sh > 0.05)
        if hi.any():
            m_h = mat[hi]
            ks, shin = KS[m_h], SHIN[m_h]
            spec = ks * np.exp(shin * np.log(np.clip(nh[hi], 1e-4, 1))) * (shin + 8) / 64 * sh[hi] * 0.6
            col[hi] += spec[:, None] * sunc
        # glass: sky reflection
        gl = mat == MAT_ID['glass']
        if gl.any():
            fres = 0.25 + 0.75 * (1 - np.abs(N[gl] @ (-cam.f).astype(f32))) ** 3
            skyc = to_lin(mood.sky[1]).astype(f32)
            col[gl] = col[gl] * 0.45 + skyc * fres[:, None] * 0.7
        # fog (only past the fog start)
        fz = solid & (z > mood.fog_start)
        if fz.any():
            k = (1 - np.exp(-(z[fz] - mood.fog_start) / mood.fog_len))[:, None]
            col[fz] = col[fz] * (1 - k) + to_lin(mood.sky[2]).astype(f32) * k
        # unlit (clouds, lamps) and sky
        if unlit.any():
            mu = mat[unlit]
            boost = np.where(mu == MAT_ID['lamp'], 2.2, np.where(mu == MAT_ID['neon'], 2.6,
                             np.where(mu == MAT_ID['screen'], 1.25, np.where(mu == MAT_ID['glow'], 1.8, 1.0))))
            col[unlit] = alb[unlit] * boost.astype(np.float32)[:, None]
        sky = self._sky(cam, mood, (rx, ry), geo)
        col[~geo] = sky[~geo]
        # background blur (depth of field) behind the focus distance
        dof = getattr(mood, 'dof', 0.0)
        if dof > 0 and self._zf:
            zf = self._zf
            coc = np.clip((z - zf * 1.3) / (zf * 2.0 + 1.5), 0, 1) * dof
            if coc.max() > 0.02:
                bl = up(blur(down(col, 4), 2, 2), 4, (H, W))
                col += (bl - col) * coc[..., None]
        # bloom from the brightest parts, at quarter resolution
        q = self.q
        br = down(col, q) - 0.97
        np.maximum(br, 0, out=br)
        if br.max() > 0:
            col += up(blur(br, 3, 2), q, (H, W)) * f32(0.6)
        # grade: saturation, vignette, then one lookup for shoulder + sRGB + contrast
        # grade: warm highlights, cool shadows (gentle split toning), then vignette
        lum = col @ np.array([0.2126, 0.7152, 0.0722], f32)
        tl = np.clip(lum * 1.8, 0, 1)[..., None]
        col *= (f32(1) + tl * np.array([0.035, 0.0, -0.045], f32) + (1 - tl) * np.array([-0.03, 0.0, 0.04], f32))
        col *= self.vig2
        idx = (np.clip(col, 0, 3.999) * f32(2048)).astype(np.int16)
        out = self.lut[idx]
        # mild sharpening (crisper than the 720 -> 1080 upscale alone; counters soft grass)
        o16 = out.astype(np.int16)
        m = o16.copy()
        m[1:-1, 1:-1] = (o16[:-2, 1:-1] + o16[2:, 1:-1] + o16[1:-1, :-2] + o16[1:-1, 2:]) >> 2
        out = np.clip(o16 + ((o16 - m) * 3 >> 3), 0, 255).astype(np.uint8)
        # edge anti-aliasing: average across face-ID edges
        e = np.zeros((H, W), bool)
        e[:, :-1] |= ids[:, :-1] != ids[:, 1:]
        e[:-1, :] |= ids[:-1, :] != ids[1:, :]
        e[:, 1:] |= e[:, :-1].copy()
        e[1:, :] |= e[:-1, :].copy()
        e[0, :] = e[-1, :] = False
        e[:, 0] = e[:, -1] = False
        ys, xs = np.nonzero(e)
        if len(ys):
            o16 = out.astype(np.uint16)
            avg = (o16[ys, xs] * 2 + o16[ys - 1, xs] + o16[ys + 1, xs] + o16[ys, xs - 1] + o16[ys, xs + 1]) // 6
            out[ys, xs] = avg.astype(np.uint8)
        return out

    def _sky(self, cam, mood, dw=None, geo=None):
        H, W = self.h, self.w
        rows = np.arange(H, dtype=np.float64) + 0.5
        pitch = math.degrees(math.asin(np.clip(cam.f[1], -1, 1)))
        el = pitch + np.degrees(np.arctan((H / 2 - rows) / cam.focal))
        cols = np.array([to_lin(c) for c in mood.sky])
        e = np.array(mood.sky_el, float)
        out = np.empty((H, 3))
        for ch in range(3):
            out[:, ch] = np.interp(el, e[::-1], cols[::-1, ch])
        sky = np.broadcast_to(out.astype(np.float32)[:, None, :], (H, W, 3)).copy()
        # sun glow when the sun is in view
        sc = cam.cam(cam.pos + mood.L * 1000)
        if sc[2] > 0:
            sx, sy = cam.proj(sc)
            d = np.hypot(self.xs - sx, self.ys - sy) / (cam.focal * 0.6)
            g = np.exp(-d * d * 3)[..., None]
            sky += to_lin(hexc(mood.glow)).astype(np.float32) * g * (0.7 if mood.stars == 0 else 0.35)
        if getattr(mood, 'clouds', 0) and dw is not None:
            m = ~geo
            rxm, rym = dw[0][m], dw[1][m]
            d = rxm[:, None] * cam.r.astype(np.float32) + rym[:, None] * cam.u.astype(np.float32) + cam.f.astype(np.float32)
            up_ = d[:, 1] / np.sqrt((d * d).sum(1))
            ok = up_ > 0.02
            if ok.any():
                dd = d[ok]
                pu, pv = dd[:, 0] / dd[:, 1], dd[:, 2] / dd[:, 1]           # project onto a cloud layer
                n1 = noise_bl(pu * 30 + 40, pv * 30 + 13)
                n2 = noise_bl(pu * 75 + 7, pv * 75 + 91)
                c = n1 * 0.8 + n2 * 0.3
                thr = 0.55 - 0.45 * mood.clouds
                dens = np.clip((c - thr) / 0.09, 0, 1)                          # puffy shapes with blue gaps
                Ls = mood.L
                sh = noise_bl((pu + Ls[0] * 0.03) * 30 + 40, (pv + Ls[2] * 0.03) * 30 + 13) * 0.8 + n2 * 0.3
                lit = np.clip(0.82 + (c - sh) * 4.0 + (c - thr) * 0.6, 0.55, 1.12)  # sunlit tops, grey bases
                fade = np.clip((up_[ok] - 0.02) / 0.12, 0, 1)
                white = (to_lin(hexc(mood.cloud_col)) if hasattr(mood, 'cloud_col') else np.array([0.95, 0.96, 1.0])).astype(np.float32)
                ccol = white[None] * lit[:, None]
                a = (dens * fade * 0.92)[:, None]
                sm = sky[m]
                sm[ok] = sm[ok] * (1 - a) + ccol * a
                sky[m] = sm
        if mood.stars and dw is not None:
            m = ~geo
            rxm, rym = dw[0][m][:, None], dw[1][m][:, None]
            d = rxm * cam.r.astype(np.float32) + rym * cam.u.astype(np.float32) + cam.f.astype(np.float32)
            ln = np.sqrt((d * d).sum(1))
            az = np.arctan2(d[:, 0], d[:, 2])
            el = np.arcsin(np.clip(d[:, 1] / ln, -1, 1))
            ca, ce = np.floor(az * 260), np.floor(el * 260)
            h = hash2(ca, ce)
            star = np.clip((h - 0.985) / 0.015, 0, 1) ** 2 * (el > 0.03)
            tint = 0.75 + 0.5 * hash2(ce + 7, ca + 3)
            rgb = np.stack([tint, np.ones_like(tint), 2 - tint], 1).astype(np.float32)
            sky[m] += (star * mood.stars * 1.6)[:, None] * rgb
        return sky

    def _text_path(self, spec, cw, uw, vw, nw, cam):
        """Glyph outlines of a text decal mapped onto the face with a perspective matrix."""
        cache = self.__dict__.setdefault('_glyphs', {})
        key = spec['text']
        if key not in cache:
            font = skia.Font(skia.Typeface.MakeFromFile(FONT), 100)
            gl = font.textToGlyphs(spec['text'])
            pos = font.getXPos(gl)
            path = skia.Path()
            for g, x in zip(gl, pos):
                gp = font.getPath(g)
                if gp is not None:
                    path.addPath(gp, x, 0)
            cache[key] = (path, path.computeTightBounds())
        path, b = cache[key]
        if b.width() <= 0:
            return None
        sc = spec['size'] / max(1e-6, b.height())        # 'size' = height of the text box in metres
        w = b.width() * sc
        x0 = spec.get('x', 0.0) - (w / 2 if spec.get('align', 'c') == 'c' else 0.0)
        y0 = spec.get('y', 0.0) - spec['size'] / 2
        uvs = [(x0, y0 + spec['size']), (x0 + w, y0 + spec['size']), (x0 + w, y0), (x0, y0)]
        pw = np.array([cw + u_ * uw + v_ * vw + nw * 0.003 for u_, v_ in uvs])
        pc = cam.cam(pw)
        if (pc[:, 2] < NEAR).any():
            return None
        dst = [skia.Point(*p) for p in cam.proj(pc).tolist()]
        src = [skia.Point(b.left(), b.top()), skia.Point(b.right(), b.top()), skia.Point(b.right(), b.bottom()),
               skia.Point(b.left(), b.bottom())]
        m = skia.Matrix()
        if not m.setPolyToPoly(src, dst):
            return None
        out = skia.Path(path)
        out.transform(m)
        return out

    def _points(self, light, N, P, solid, mood, cam):
        """Practical lights (lamps, windows, screens, neon): soft falloff, wrap lighting, inside their screen box."""
        if not mood.points:
            return
        H, W = self.h, self.w
        pts = sorted(mood.points, key=lambda q: np.linalg.norm(np.asarray(q[0]) - cam.pos))[:4]
        for pos, c, st, rad in pts:
            pos = np.asarray(pos, np.float32)
            pc = cam.cam(pos)
            y0, y1, x0, x1 = 0, H, 0, W
            if np.linalg.norm(pos - cam.pos) > rad:
                if pc[2] < -rad:
                    continue
                if pc[2] > 0.05:
                    sx, sy = cam.proj(pc)
                    rr = cam.focal * rad / max(pc[2] - rad * 0.7, 0.3)
                    x0, x1 = int(max(0, sx - rr)), int(min(W, sx + rr))
                    y0, y1 = int(max(0, sy - rr)), int(min(H, sy + rr))
                    if x0 >= x1 or y0 >= y1:
                        continue
            Pc, Nc = P[y0:y1, x0:x1], N[y0:y1, x0:x1]
            dx, dy, dz = pos[0] - Pc[..., 0], pos[1] - Pc[..., 1], pos[2] - Pc[..., 2]
            d2 = dx * dx + dy * dy + dz * dz + np.float32(1e-3)
            inv = 1 / np.sqrt(d2)
            ndl = np.maximum((Nc[..., 0] * dx + Nc[..., 1] * dy + Nc[..., 2] * dz) * inv, 0) * 0.8 + 0.2
            r2 = np.float32(rad * rad)
            att = np.float32(st * mood.practical) / (1 + d2 * (16 / r2)) * np.clip(1 - d2 / r2, 0, 1) ** 2
            att = att * ndl * solid[y0:y1, x0:x1]
            light[y0:y1, x0:x1] += att[..., None] * np.asarray(c, np.float32)

    def _smooth(self, N, P, G, preps, solid, alb):
        """Analytic smooth normals on rounded faces, and colour bands (sleeves, shoes, belt) along local y."""
        oi = G[..., 11].astype(np.int32)
        band = np.zeros(len(preps) + 1, bool)
        for i, Pp in enumerate(preps):
            band[i] = bool(getattr(Pp['o'], 'ybands', None)) or Pp['o'].group is not None
        sel = solid & ((G[..., 14] > 0.5) | band[oi])
        fi = np.flatnonzero(sel)
        if not fi.size:
            return
        Nf, Pf, Af, Gf = N.reshape(-1, 3), P.reshape(-1, 3), alb.reshape(-1, 3), G.reshape(-1, G.shape[-1])
        o_s = oi.reshape(-1)[fi]
        order = np.argsort(o_s, kind='stable')
        fi, o_s = fi[order], o_s[order]
        uniq, start, cnt = np.unique(o_s, return_index=True, return_counts=True)
        for i, s0, c in zip(uniq.tolist(), start.tolist(), cnt.tolist()):
            idx = fi[s0:s0 + c]
            Pp = preps[i]
            R, t = Pp['R'].astype(np.float32), Pp['t'].astype(np.float32)
            g = Gf[idx]
            pl = (Pf[idx] - t) @ R
            if Pp['o'].group is not None and Pp['o'].mat in ('matte', 'skin', 'plastic'):
                gr = noise(pl[:, 0] * 1500 + pl[:, 2] * 1100 + 17, pl[:, 1] * 1500 + 5)
                amp = 0.05 if Pp['o'].mat == 'matte' else 0.015
                shp = getattr(Pp['o'].mesh, 'shape', None)
                hh = float(shp[1][1]) if shp and shp[0] == 'rbox' else 0.3
                grad = 0.9 + 0.1 * np.clip(pl[:, 1] / max(hh, 1e-3) * 0.5 + 0.5, 0, 1)   # lighter at the top
                Af[idx] = Af[idx] * ((1 + amp * gr) * grad)[:, None]
            yb = getattr(Pp['o'], 'ybands', None)
            if yb:
                a = Af[idx]
                ly = pl[:, 1]
                nd = g[:, 13] < 0.5
                for y0, y1, cl in yb:
                    a[(ly >= y0) & (ly < y1) & nd] = cl
                Af[idx] = a
            sh = getattr(Pp['o'].mesh, 'shape', None)
            sm = g[:, 14] > 0.5
            if not sh or not sm.any():
                continue
            pl, ids = pl[sm], idx[sm]
            if sh[0] == 'rbox':
                a3, r, off = sh[1].astype(np.float32), sh[2], np.array(sh[3], np.float32)
                pl = pl - off
                core = a3 - r
                d = pl - np.clip(pl, -core, core)
                ln = np.sqrt((d * d).sum(1, keepdims=True))
                nl = np.where(ln > 1e-5, d / np.maximum(ln, 1e-6), Nf[ids] @ R)
            elif sh[0] == 'cyl':
                d = pl.copy()
                d[:, 1] = 0
                nl = d / (np.sqrt((d * d).sum(1, keepdims=True)) + 1e-6)
            else:
                nl = pl / (np.sqrt((pl * pl).sum(1, keepdims=True)) + 1e-6)
            Nf[ids] = nl @ R.T

    def _textures(self, alb, N, P, mat, z, solid):
        fade = np.clip(1.4 - z / 22, 0, 1)
        tex = TEX[mat] * solid
        for tid in np.unique(tex):
            if tid == 0:
                continue
            m = tex == tid
            px, py, pz = P[..., 0][m], P[..., 1][m], P[..., 2][m]
            f = fade[m]
            a = alb[m]
            if tid == 1:      # grass: big patches, mid clumps, fine blades near the lens, hue shift
                zz = z[m]
                n1 = noise(px * 7, pz * 7)
                n2 = noise(px * 48 + 31, pz * 48 + 17)
                n3 = noise(px * 420 + 5, pz * 420 + 9)
                f2 = np.clip(1.3 - zz / 7, 0, 1)
                sp = hash2(np.floor(px * 90), np.floor(pz * 90)) - 0.5        # crisp blade specks near the lens
                f3 = np.clip(1.2 - zz / 6, 0, 1)
                k = 1 + 0.22 * n1 + 0.16 * n2 * f + 0.18 * n3 * f2 + 0.22 * sp * f3
                stripe = np.sin(pz * (np.pi / 1.4))                           # mowing stripes across the lawn
                k = k * (1 + 0.07 * np.clip(stripe * 3, -1, 1) * (np.abs(py) < 0.05))
                a = a * k[:, None]
                a[:, 0] *= 1 + 0.35 * n1
                a[:, 2] *= 1 - 0.2 * n1
            elif tid == 2:    # asphalt
                a = a * (1 + 0.10 * noise(px * 30, pz * 30) * f + 0.05 * noise(px * 4, pz * 4))[:, None]
            elif tid == 3:    # sidewalk slabs
                jx = np.mod(px, 1.6) < 0.025
                jz = np.mod(pz, 2.2) < 0.025
                k = 1 + 0.06 * noise(px * 25, pz * 25) * f + 0.04 * noise(px * 3, pz * 3)
                k = np.where(jx | jz, k * 0.72, k)
                a = a * k[:, None]
            elif tid in (4, 5, 6):
                nx, nz = N[..., 0][m], N[..., 2][m]
                u = np.where(np.abs(nz) >= np.abs(nx), px, pz)
                if tid == 4:  # brick
                    row = np.floor(py / 0.22)
                    uu = u + np.mod(row, 2) * 0.21
                    col_ = np.floor(uu / 0.42)
                    mort = (np.mod(py, 0.22) < 0.025) | (np.mod(uu, 0.42) < 0.03)
                    var = 0.85 + 0.3 * hash2(row, col_)
                    k = np.where(mort, 0.0, var * (1 + 0.06 * noise(u * 40, py * 40) * f))
                    mc = np.array([0.55, 0.52, 0.47], np.float32)
                    a = np.where(mort[:, None], mc, a * k[:, None])
                elif tid == 5:  # siding boards: lighter top edge, shadowed lap at the bottom
                    fr = np.mod(py, 0.3) / 0.3
                    k = 0.78 + 0.27 * np.clip(fr * 1.4, 0, 1) - 0.08 * (fr > 0.92)
                    a = a * k[:, None]
                else:           # roof shingles
                    fr = np.mod(py, 0.2) / 0.2
                    tab = np.floor(u / 0.33 + np.floor(py / 0.2) * 0.5)
                    k = (0.8 + 0.25 * fr) * (0.9 + 0.2 * hash2(np.floor(py / 0.2), tab))
                    a = a * k[:, None]
            elif tid == 7:    # wood / bark
                a = a * (1 + 0.15 * noise(px * 8, py * 60))[:, None]
            elif tid == 8:    # leaves
                a = a * (1 + 0.12 * noise(px * 20 + pz * 7, py * 20))[:, None]
            elif tid == 10:   # rock
                a = a * (1 + 0.18 * noise(px * 30 + pz * 11, py * 30))[:, None]
            elif tid == 11:   # moon dust: soft patches + fine grain
                a = a * (1 + 0.2 * noise(px * 5, pz * 5) + 0.12 * noise(px * 60, pz * 60) * f)[:, None]
            elif tid == 12:   # floor tiles 0.6 m with grout
                g = (np.mod(px, 0.6) < 0.02) | (np.mod(pz, 0.6) < 0.02)
                chk = (np.floor(px / 0.6) + np.floor(pz / 0.6)) % 2
                k = np.where(g, 0.7, 0.96 + 0.06 * chk) * (1 + 0.03 * noise(px * 20, pz * 20))
                a = a * k[:, None]
            elif tid == 13:   # wood planks along x
                row = np.floor(pz / 0.18)
                seam = np.mod(pz, 0.18) < 0.008
                k = (0.86 + 0.24 * hash2(row, np.floor(px / 1.4 + row * 0.37))) * (1 + 0.1 * noise(px * 12, pz * 70))
                a = a * np.where(seam, 0.6, k)[:, None]
            elif tid == 14:   # painted wall
                a = a * (1 + 0.025 * noise(px * 10 + pz * 10, py * 10))[:, None]
            elif tid == 15:   # carpet
                a = a * (1 + 0.08 * noise(px * 90, pz * 90) * f + 0.04 * noise(px * 8, pz * 8))[:, None]
            alb[m] = a

    def _shadows(self, P, G, preps, mood, cam, solid, NL, focus):
        H, W = self.h, self.w
        sh = np.ones((H, W), np.float32)
        center = np.asarray(focus if focus is not None else cam.pos + cam.f * 6, float)
        center = np.array([center[0], 0.0, center[2]])
        # the shadow map covers more ground in wide shots and less in close-ups (finer shadow edges up close)
        half = float(np.clip(np.linalg.norm(cam.pos - center) * 3.0, 6.0, 14.0))
        smap = self.shadow_pass(preps, self.objs_all, mood, center, half)
        # look up at half resolution (it is blurred afterwards anyway)
        P, G, solid, NL = P[::2, ::2], G[::2, ::2], solid[::2, ::2], NL[::2, ::2]
        sh = np.ones(solid.shape, np.float32)
        m = solid & (NL > 0)
        ys, xs = np.nonzero(m)
        if len(ys) == 0:
            return np.ones((H, W), np.float32)
        Ps = P[ys, xs] - center.astype(np.float32)
        lc = Ps @ smap['B'].T.astype(np.float32)
        S = self.sres
        mx = ((lc[:, 0] / half * 0.5 + 0.5) * S).astype(np.int32)
        my = ((0.5 - lc[:, 1] / half * 0.5) * S).astype(np.int32)
        inb = (mx >= 0) & (mx < S) & (my >= 0) & (my < S)
        sid = np.zeros(len(mx), np.int32)
        sid[inb] = smap['sid'][my[inb], mx[inb]]
        rows = smap['rows'][sid]
        nz = np.where(np.abs(rows[:, 2]) < 1e-4, -1e-4, rows[:, 2])
        occ = (rows[:, 3] - rows[:, 0] * lc[:, 0] - rows[:, 1] * lc[:, 1]) / nz
        # pixel's own object id in shadow-map numbering
        oi = G[ys, xs, 11].astype(np.int32)
        own = np.array([smap['objmap'].get(id(Pp['o']), -7) for Pp in preps] + [-7], np.float32)
        mine = own[oi]
        bias = 0.03 + 0.002 * np.abs(lc[:, 2])
        dark = (sid > 0) & (rows[:, 4] != mine) & (lc[:, 2] > occ + bias)
        sh[ys, xs] = np.where(dark, 0.0, 1.0)
        # soften: quarter-res blur, keep hard shadow inside, soft edge outside
        soft = up(blur(down(sh, 2), 1, 2), 4, (H, W))
        return soft

    def _contact_lines(self, G, z, solid):
        """Darken a thin band where a different object sits just in front (arm on torso, head on neck, feet on
        ground): crisp definition like a game engine's contact shadows, without halos on far backgrounds."""
        oi = G[..., 11]
        H, W = oi.shape
        dark = np.zeros((H, W), np.float32)
        for dy, dx in ((0, 2), (0, -2), (2, 0), (-2, 0), (0, 4), (0, -4), (4, 0), (-4, 0)):
            ys0, ys1 = max(0, dy), H + min(0, dy)
            xs0, xs1 = max(0, dx), W + min(0, dx)
            a_o, b_o = oi[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx], oi[ys0:ys1, xs0:xs1]
            a_z, b_z = z[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx], z[ys0:ys1, xs0:xs1]
            gap = b_z - a_z                                  # > 0: the neighbour is in front of this pixel
            hit = (a_o != b_o) & (gap > 0.004) & (gap < 0.25 + 0.01 * b_z)
            w = 0.5 if abs(dx) + abs(dy) == 2 else 0.3
            dark[ys0:ys1, xs0:xs1] = np.maximum(dark[ys0:ys1, xs0:xs1], hit * w)
        dark = blur(dark, 1, 1)
        return (1 - 0.55 * dark * solid).astype(np.float32)

    def _ao(self, z, solid):
        q = self.q
        zq = down(np.where(solid, z, 200.0), q)
        zb = blur(zq, 3, 2)
        d = zq - zb
        # only small depth gaps (corners, creases, contact); a gap across a silhouette is not occlusion (no halos)
        lim = 0.12 + 0.015 * zq
        k = np.clip(d / (0.03 * zq + 0.04), 0, 1) * (d < lim) * np.clip((lim - d) / (0.5 * lim), 0, 1)
        ao = 1 - 0.4 * k
        return up(blur(ao, 1, 1), q, z.shape).astype(np.float32)

    def _contact(self, preps, cam, G, solid):
        H, W = self.h, self.w
        q = self.q
        c = self.qsurf.getCanvas()
        c.clear(skia.ColorBLACK)
        white = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
        anyc = False
        for Pp in preps:
            o = Pp['o']
            if o.layer < 2 or not o.contact:
                continue
            vw = Pp['vw']
            if vw[:, 1].min() > 0.08:
                continue
            low = vw[vw[:, 1] < vw[:, 1].min() + 0.1]
            ctr = low.mean(0)
            hp = hull2(((low - ctr) * (1 + o.contact) + ctr)[:, [0, 2]])
            if len(hp) < 3:
                continue
            pc = clip_near(cam.cam(np.array([(x, 0.0, zz) for x, zz in hp])))
            if pc is None:
                continue
            c.drawPath(skia.Path.Polygon([tuple(p) for p in (cam.proj(pc) / q).tolist()], True), white)
            anyc = True
        if not anyc:
            return np.ones((H, W), np.float32)
        c.readPixels(self.qinfo, self.qbuf, (W // q) * 4, 0, 0)
        m = blur(self.qbuf[..., 0].astype(np.float32) / 255, 3, 2)
        m = up(m, q, (H, W))
        ground = G[..., 12] < 2
        return np.where(ground, 1 - 0.5 * m, 1.0).astype(np.float32)
