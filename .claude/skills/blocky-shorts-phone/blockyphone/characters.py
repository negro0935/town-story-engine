"""The character family: classic blocky proportions (torso 2x2x1 U, arms and legs 1x2x1 U, rounded square head
1.25 x 1.2 x 1.2 U), smooth rounded parts, a decal face, one silhouette accessory each. Our own characters only.

Every look is a dict; storyboards pick a look by name and may override any key (e.g. "shirt": "#7a2e2e").
Keys: skin shirt pants shoes sole hair hair_style face(classic|cute|alien) scale sleeve(0..1.7 U) top(hoodie|jacket|
apron|vest|tee|suit|cardigan) acc(list) acc colours: cap beanie glasses headphones backpack scarf antennae helmet."""
import math

import numpy as np

from . import faces
from .deferred import rbox
from .mesh import Obj, Rx, Ry, Rz, T, cylinder, hexc, sphere, to_lin

U = 0.27

LOOKS = {
    'teen': dict(skin='#e2ae88', shirt='#3b4250', pants='#2c3c58', shoes='#ecebe6', sole='#3a3a3c', hair='#3a281e',
                 hair_style='swept', sleeve=1.68, top='hoodie', accent='#d8d8d4', face='classic'),
    'friend': dict(skin='#9c6544', shirt='#7a2e2e', pants='#3a3a40', shoes='#2b2b2e', sole='#e8e6e0', hair='#161210',
                   hair_style='short', sleeve=1.68, top='jacket', inner='#e8e4dc', face='classic', acc=['headphones'],
                   headphones='#20242c'),
    'girl': dict(skin='#f0c4a0', shirt='#e0606e', pants='#33405e', shoes='#f2f0ea', sole='#3f8f8a', hair='#3a2418',
                 hair_style='buns', sleeve=0.9, top='tee', face='classic', acc=['backpack'], backpack='#e0a040',
                 graphic='star', accent='#fff4d8'),
    'dad': dict(skin='#d9a27c', shirt='#2f4a7a', pants='#a08c6a', shoes='#4a3a2c', sole='#2a2420', hair='#4a3a30',
                hair_style='short', sleeve=0.8, top='tee', collar=True, face='classic', acc=['glasses'],
                glasses='#1e1e22', scale=1.06),
    'mom': dict(skin='#c98d66', shirt='#d8a03a', pants='#2e2e38', shoes='#7a2e3a', sole='#2a2020', hair='#2a1c16',
                hair_style='bob', sleeve=1.55, top='cardigan', inner='#f2efe8', face='classic'),
    'clerk': dict(skin='#e6b48e', shirt='#f2f0ea', pants='#3a3e48', shoes='#2a2a2e', sole='#2a2a2e', hair='#5a3a28',
                  hair_style='short', sleeve=0.8, top='apron', apron='#b8322c', face='classic', mustache='#5a3a28',
                  acc=['cap'], cap='#b8322c'),
    'kid': dict(skin='#f2c697', shirt='#2fa39a', pants='#4a4f5a', shoes='#f4f4f2', sole='#e07a2a', hair='#c8642a',
                hair_style='short', sleeve=0.8, top='tee', stripes='#f2efe6', face='cute', cheeks='freckles',
                acc=['cap'], cap='#3f8f4a', cap_back=True, scale=0.8),
    'grandpa': dict(skin='#e0a984', shirt='#6a5a48', pants='#5a5248', shoes='#3a2c24', sole='#2a201a', hair='#e6e2da',
                    hair_style='sides', sleeve=1.6, top='vest', inner='#dcd6c8', face='classic', acc=['glasses'],
                    glasses='#8a7a5a', scale=0.97),
    'astronaut': dict(skin='#e2ae88', shirt='#eceef2', pants='#eceef2', shoes='#9aa0aa', sole='#3a3e48', hair='#3a281e',
                      hair_style='short', sleeve=1.6, top='suit', accent='#e07a2a', face='classic',
                      acc=['helmet', 'backpack'], helmet='#f2f3f6', backpack='#d8dbe2'),
    'alien': dict(skin='#7fc85a', shirt='#5a3a8a', pants='#3a2a5a', shoes='#2a2240', sole='#7fe0d0', hair=None,
                  hair_style='none', sleeve=1.6, top='suit', accent='#7fe0d0', face='alien', acc=['antennae'],
                  antennae='#7fc85a', glow='#a0ffe0'),
}


def look_of(name_or_dict, over=None):
    if isinstance(name_or_dict, dict):
        L = dict(LOOKS.get(name_or_dict.get('base', 'teen'), {}))
        L.update(name_or_dict)
    else:
        if name_or_dict not in LOOKS:
            raise ValueError('unknown look %r (choose: %s)' % (name_or_dict, ', '.join(LOOKS)))
        L = dict(LOOKS[name_or_dict])
    if over:
        L.update(over)
    return L


def lin(c):
    return to_lin(hexc(c) if isinstance(c, str) else c).astype(np.float32)


def rgb(c):
    return hexc(c) if isinstance(c, str) else tuple(c)


def darker(c, k):
    return tuple(int(v * k) for v in rgb(c))


def rect(x0, y0, x1, y1):
    return np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float)


def dims(L):
    u = U * L.get('scale', 1.0)
    return dict(u=u, leg=2 * u, hw=1.25 * u, hh=1.2 * u, hd=1.2 * u, hr=0.22 * u, gap=0.03 * u)


def build(look, p, expr='neutral', blink=0.0, gid='hero', look_dir=(0, 0), talk=0.0, hold=None):
    """Objects for one character in pose p (see poses.pose()). hold: function(world_matrix) -> objs."""
    L = look if isinstance(look, dict) else look_of(look)
    D = dims(L)
    u = D['u']
    objs = []
    root = T(p['x'], p['lift'], p['z']) @ Ry(p['yaw'])
    hip = root @ T(0, D['leg'] + min(p['bob'], 0.0) * L.get('scale', 1.0), 0)     # bob only sinks: feet stay down
    upper = hip @ Rx(p['pitch']) @ Rz(p['sway']) @ Ry(p['twist'])
    cloth = 'matte'
    acc = L.get('acc', [])

    def add(mesh, M, mat=cloth, **k):
        bands = k.pop('ybands', None)
        o = Obj(mesh, M, group=gid, line=0, mat=mat, **k)
        o.ybands = bands
        objs.append(o)
        return o

    # ---------------------------------------------------------------- torso and top
    top = L.get('top', 'tee')
    torso = rbox(2 * u, 2 * u, 1 * u, L['shirt'], r=0.07 * u, seg=1)
    front, tb = [], []
    if top == 'hoodie':
        hc = rgb(L['shirt'])
        tb = [(-u - 0.01, -u + 0.2 * u, lin(L['shirt']) * 0.7)]
        front += [(np.array([[-0.62 * u, -0.62 * u], [0.62 * u, -0.62 * u], [0.48 * u, -0.1 * u], [-0.48 * u, -0.1 * u]]),
                   darker(hc, 0.82), True, 'matte'),
                  (faces.thick([(-0.22 * u, 0.9 * u), (-0.24 * u, 0.35 * u)], 0.035 * u), rgb(L.get('accent', '#d8d8d4')),
                   True, 'plastic'),
                  (faces.thick([(0.22 * u, 0.9 * u), (0.24 * u, 0.35 * u)], 0.035 * u), rgb(L.get('accent', '#d8d8d4')),
                   True, 'plastic'),
                  (np.array([[-0.5 * u, 0.97 * u], [0.5 * u, 0.97 * u], [0.32 * u, 0.78 * u], [-0.32 * u, 0.78 * u]]),
                   darker(hc, 0.72), True, 'matte')]
        add(rbox(1.4 * u, 0.4 * u, 0.34 * u, L['shirt'], r=0.15 * u, seg=2), upper @ T(0, 1.82 * u, -0.64 * u))
    elif top in ('jacket', 'cardigan', 'vest'):
        w = 0.36 * u if top == 'jacket' else 0.5 * u
        front += [(rect(-w / 2, -u, w / 2, u), rgb(L.get('inner', '#e8e4dc')), True, 'matte')]
        if top == 'jacket':
            front += [(faces.thick([(w / 2, u * 0.98), (w / 2, -u)], 0.03 * u), (70, 70, 74), True, 'metal'),
                      (np.array([[-w / 2, u], [-w / 2 - 0.25 * u, u], [-w / 2, 0.45 * u]]), darker(L['shirt'], 0.8), True,
                       'matte'),
                      (np.array([[w / 2, u], [w / 2 + 0.25 * u, u], [w / 2, 0.45 * u]]), darker(L['shirt'], 0.8), True,
                       'matte')]
        else:
            for k in range(4):
                front.append((ellipse_pts(-w / 2 - 0.08 * u, 0.6 * u - k * 0.45 * u, 0.04 * u), (230, 220, 200), True,
                              'plastic'))
    elif top == 'apron':
        front += [(np.array([[-0.75 * u, -u], [0.75 * u, -u], [0.75 * u, 0.25 * u], [0.45 * u, 0.6 * u],
                             [0.45 * u, u], [-0.45 * u, u], [-0.45 * u, 0.6 * u], [-0.75 * u, 0.25 * u]]),
                   rgb(L['apron']), True, 'matte'),
                  (rect(-0.4 * u, -0.6 * u, 0.4 * u, -0.25 * u), darker(L['apron'], 0.8), True, 'matte')]
    elif top == 'suit':
        front += [(rect(-0.75 * u, 0.1 * u, -0.15 * u, 0.55 * u), rgb(L.get('accent', '#e07a2a')), True, 'plastic'),
                  (rect(0.2 * u, 0.2 * u, 0.7 * u, 0.6 * u), darker(L['shirt'], 0.8), True, 'plastic'),
                  (rect(-u, -0.25 * u, u, -0.1 * u), rgb(L.get('accent', '#e07a2a')), True, 'plastic')]
        tb = [(-u - 0.01, -u + 0.25 * u, lin(L['shirt']) * 0.75)]
    else:   # tee: neckline, hem, optional printed graphic
        nk = darker(L['shirt'], 0.7)
        front += [(np.array([[-0.42 * u, u], [0.42 * u, u], [0.3 * u, 0.86 * u], [0.0, 0.8 * u], [-0.3 * u, 0.86 * u]]), nk,
                   True, 'matte')]
        tb = [(-u - 0.01, -u + 0.1 * u, lin(L['shirt']) * 0.8)]
        g = L.get('graphic')
        if g == 'star':
            ang = np.linspace(-np.pi / 2, 1.5 * np.pi, 11)[:-1]
            rad = np.where(np.arange(10) % 2 == 0, 0.42 * u, 0.18 * u)
            front.append((np.stack([np.cos(ang) * rad, -np.sin(ang) * rad + 0.05 * u], 1), rgb(L.get('accent', '#ffffff')),
                          True, 'plastic'))
        elif g == 'circle':
            front.append((faces.ellipse(0, 0.05 * u, 0.36 * u, 0.36 * u, 24), rgb(L.get('accent', '#ffffff')), True, 'plastic'))
            front.append((faces.ellipse(0, 0.05 * u, 0.22 * u, 0.22 * u, 24), rgb(L['shirt']), True, 'plastic'))
        if L.get('stripes'):
            tb = tb + [(y0 * u, y0 * u + 0.22 * u, lin(L['stripes'])) for y0 in (-0.7, -0.15, 0.4)]
            tb = [(y0 * u, y0 * u + 0.22 * u, lin(L['stripes'])) for y0 in (-0.7, -0.15, 0.4)]
        if L.get('collar'):
            front += [(np.array([[-0.45 * u, u], [0.45 * u, u], [0.0, 0.55 * u]]), darker(L['shirt'], 0.75), True,
                       'matte'),
                      (ellipse_pts(0, 0.62 * u, 0.04 * u), (230, 230, 226), True, 'plastic')]
    if L.get('print'):
        front.append(({'text': L['print'], 'size': 0.32 * u, 'x': 0.0, 'y': 0.15 * u}, rgb(L.get('accent', '#ffffff')),
                      True, 'matte'))
    add(torso, upper @ T(0, u, 0), decals={'front': front}, ybands=tb or None)
    # ---------------------------------------------------------------- head, face, hair, headwear
    hw, hh, hd = D['hw'], D['hh'], D['hd']
    head = rbox(hw, hh, hd, L['skin'], r=D['hr'], seg=3)
    hm = upper @ T(0, 2 * u + D['gap'], 0) @ Ry(p['headYaw']) @ Rx(p['headPitch']) @ Rz(p['headRoll']) @ T(0, hh / 2, 0)
    k = u / U
    fd = [(poly * k if not isinstance(poly, dict) else poly, c, lt, m) for poly, c, lt, m in
          faces.face(expr, blink, look_dir, L.get('face', 'classic'), talk, L.get('cheeks'))]
    if L.get('mustache'):
        fd.append((np.array([[-0.03, -0.03], [0.03, -0.03], [0.026, -0.042], [0.0, -0.036], [-0.026, -0.042]]) * k,
                   rgb(L['mustache']), True, 'matte'))
    add(head, hm, decals={'front': fd}, mat='skin')
    _hair(add, L, hm, u, hw, hh, hd)
    _headwear(add, L, hm, u, hw, hh, hd, acc)
    # ---------------------------------------------------------------- arms
    sk, sh_c = lin(L['skin']), lin(L['shirt'])
    sl = L.get('sleeve', 0.9) * u
    hold_m = None
    for s, a, o in ((1, p['armL'], p['outL']), (-1, p['armR'], p['outR'])):
        am = upper @ T(s * 1.5 * u, 1.5 * u, 0) @ Rz(s * o) @ Rx(-a)
        arm = rbox(1 * u, 2 * u, 1 * u, L['shirt'], r=0.08 * u, seg=1)
        bands = [(u - sl - 0.12 * u, u - sl, sh_c * 0.72), (-u - 0.01, u - sl - 0.12 * u, sk)]
        if top == 'apron':
            bands = [(-u - 0.01, u - sl, sk)]
        add(arm, am @ T(0, -0.5 * u, 0), ybands=bands)
        if s == -1:
            hold_m = am @ T(0, -1.5 * u - 0.03, 0.12 * u)
    # ---------------------------------------------------------------- legs
    shoe, sole = lin(L['shoes']), lin(L['sole'])
    for s, psi in ((1, p['legL']), (-1, p['legR'])):
        lm = hip @ T(s * 0.5 * u, 0, 0) @ Rx(-psi)
        leg = rbox(1 * u, 2 * u, 1 * u, L['pants'], r=0.07 * u, seg=1)
        add(leg, lm @ T(0, -u, 0), contact=0.35,
            ybands=[(-u - 0.01, -u + 0.09 * u, sole), (-u + 0.09 * u, -u + 0.42 * u, shoe)])
    # ---------------------------------------------------------------- back accessories
    for slot, dy in (L.get('_bricks') or []):
        sx, sy, sz, rot = brick_slot(slot, u)
        add(rbox(round(0.72 * u, 4), round(0.32 * u, 4), round(0.5 * u, 4), BRICK_COLS[slot % 3], r=0.04 * u, seg=1),
            upper @ T(sx, sy + dy, sz) @ Ry(rot), mat='matte')
    if 'backpack' in acc or L.get('_bricks') is not None:
        for sx in (-0.55, 0.55):
            add(rbox(0.18 * u, 0.1 * u, 1.04 * u, '#2a2a30', r=0.02 * u, seg=1), upper @ T(sx * u, 1.96 * u, -0.02 * u))
    if 'backpack' in acc:
        add(rbox(1.5 * u, 1.5 * u, 0.65 * u, L['backpack'], r=0.15 * u, seg=2), upper @ T(0, 1.05 * u, -0.86 * u), mat='matte')
    if hold is not None and hold_m is not None:
        pos = hold_m[:3, 3]
        objs += hold(T(*pos) @ Ry(p['yaw'] + p['twist']), gid)
    return objs


BRICK_COLS = ['#b5482f', '#a8402a', '#bf5236']


def brick_slot(slot, u):
    """Position of brick number `slot` on top of the backpack (two per row, rows upward), in the torso frame."""
    row, col = divmod(slot, 2)
    rot = ((slot * 37) % 7 - 3) * 0.03
    return (-0.37 if col == 0 else 0.37) * u, 1.8 * u + 0.17 * u + row * 0.33 * u, -1.05 * u, rot


def ellipse_pts(cx, cy, r):
    return faces.ellipse(cx, cy, r, r, 10)


def _hair(add, L, hm, u, hw, hh, hd):
    st, hc = L.get('hair_style', 'short'), L.get('hair')
    if st == 'none' or not hc:
        return
    if st == 'swept':
        add(rbox(hw + 0.1 * u, 0.34 * u, hd + 0.08 * u, hc, r=0.14 * u, seg=2), hm @ T(0, hh / 2 + 0.1 * u, -0.05 * u), bias=-0.02)
        add(rbox(hw + 0.02 * u, 0.3 * u, 0.5 * u, hc, r=0.13 * u, seg=2),
            hm @ T(0.04 * u, hh / 2 + 0.2 * u, hd / 2 - 0.18 * u) @ Rx(-0.42) @ Rz(-0.08), bias=-0.04)
        add(rbox(hw + 0.08 * u, 0.62 * u, 0.26 * u, hc, r=0.1 * u, seg=1), hm @ T(0, hh / 2 - 0.22 * u, -hd / 2 - 0.06 * u))
        for s in (-1, 1):
            add(rbox(0.12 * u, 0.42 * u, 0.82 * u, hc, r=0.05 * u, seg=1), hm @ T(s * (hw / 2 + 0.03 * u), hh / 2 - 0.1 * u, -0.14 * u),
                bias=-0.01)
    elif st == 'short':
        add(rbox(hw + 0.07 * u, 0.24 * u, hd + 0.07 * u, hc, r=0.1 * u, seg=2), hm @ T(0, hh / 2 + 0.06 * u, -0.02 * u), bias=-0.02)
        add(rbox(hw + 0.06 * u, 0.4 * u, 0.2 * u, hc, r=0.07 * u, seg=1), hm @ T(0, hh / 2 - 0.1 * u, -hd / 2 - 0.04 * u))
    elif st == 'ponytail':
        add(rbox(hw + 0.08 * u, 0.3 * u, hd + 0.08 * u, hc, r=0.13 * u, seg=2), hm @ T(0, hh / 2 + 0.07 * u, -0.02 * u), bias=-0.02)
        add(rbox(hw + 0.08 * u, 0.9 * u, 0.22 * u, hc, r=0.08 * u, seg=1), hm @ T(0, hh / 2 - 0.3 * u, -hd / 2 - 0.05 * u))
        add(rbox(0.4 * u, 1.0 * u, 0.4 * u, hc, r=0.17 * u, seg=2), hm @ T(0, hh / 2 - 0.25 * u, -hd / 2 - 0.35 * u) @ Rx(0.35))
        for s in (-1, 1):
            add(rbox(0.14 * u, 0.7 * u, 0.4 * u, hc, r=0.06 * u, seg=1), hm @ T(s * (hw / 2 + 0.04 * u), hh / 2 - 0.3 * u, 0.25 * u),
                bias=-0.01)
    elif st == 'buns':
        add(rbox(hw + 0.08 * u, 0.3 * u, hd + 0.08 * u, hc, r=0.13 * u, seg=2), hm @ T(0, hh / 2 + 0.07 * u, -0.02 * u), bias=-0.02)
        add(rbox(hw + 0.08 * u, 0.7 * u, 0.22 * u, hc, r=0.08 * u, seg=1), hm @ T(0, hh / 2 - 0.22 * u, -hd / 2 - 0.05 * u))
        for s in (-1, 1):
            add(rbox(0.55 * u, 0.55 * u, 0.55 * u, hc, r=0.24 * u, seg=2), hm @ T(s * 0.5 * u, hh / 2 + 0.3 * u, -0.1 * u),
                bias=-0.02)
    elif st == 'bob':
        add(rbox(hw + 0.12 * u, 0.32 * u, hd + 0.1 * u, hc, r=0.14 * u, seg=2), hm @ T(0, hh / 2 + 0.08 * u, -0.02 * u), bias=-0.02)
        add(rbox(hw + 0.14 * u, 1.0 * u, 0.3 * u, hc, r=0.12 * u, seg=2), hm @ T(0, hh / 2 - 0.38 * u, -hd / 2 - 0.08 * u))
        for s in (-1, 1):
            add(rbox(0.18 * u, 1.0 * u, 0.85 * u, hc, r=0.08 * u, seg=1),
                hm @ T(s * (hw / 2 + 0.07 * u), hh / 2 - 0.4 * u, -0.1 * u), bias=-0.01)
    elif st == 'sides':
        for s in (-1, 1):
            add(rbox(0.14 * u, 0.4 * u, 0.9 * u, hc, r=0.06 * u, seg=1), hm @ T(s * (hw / 2 + 0.04 * u), -0.02 * u, -0.1 * u))
        add(rbox(hw + 0.06 * u, 0.4 * u, 0.18 * u, hc, r=0.06 * u, seg=1), hm @ T(0, -0.05 * u, -hd / 2 - 0.05 * u))


def _headwear(add, L, hm, u, hw, hh, hd, acc):
    if 'cap' in acc:
        c = L.get('cap', '#b8322c')
        add(rbox(hw + 0.1 * u, 0.36 * u, hd + 0.1 * u, c, r=0.15 * u, seg=2), hm @ T(0, hh / 2 + 0.14 * u, 0), bias=-0.03)
        bz = -1 if L.get('cap_back') else 1
        add(rbox(hw * 0.85, 0.06 * u, 0.55 * u, c, r=0.03 * u, seg=1), hm @ T(0, hh / 2 + 0.0 * u, bz * (hd / 2 + 0.25 * u)),
            bias=-0.04)
    if 'beanie' in acc:
        c = L.get('beanie', '#3a5a7a')
        add(rbox(hw + 0.1 * u, 0.5 * u, hd + 0.1 * u, c, r=0.2 * u, seg=2), hm @ T(0, hh / 2 + 0.15 * u, 0), bias=-0.03)
    if 'glasses' in acc:
        c = L.get('glasses', '#1e1e22')
        for s in (-1, 1):
            add(rbox(0.38 * u, 0.26 * u, 0.05 * u, c, r=0.04 * u, seg=1), hm @ T(s * 0.21 * u, 0.06 * u, hd / 2 + 0.05 * u),
                mat='plastic', bias=-0.05)
        add(rbox(0.1 * u, 0.04 * u, 0.04 * u, c, r=0.0, seg=1), hm @ T(0, 0.1 * u, hd / 2 + 0.05 * u), mat='plastic', bias=-0.05)
    if 'headphones' in acc:
        c = L.get('headphones', '#20242c')
        add(rbox(0.18 * u, 0.15 * u, 0.3 * u, c, r=0.06 * u, seg=1), hm @ T(0, hh / 2 + 0.36 * u, 0), mat='plastic', bias=-0.05)
        for s in (-1, 1):
            add(rbox(0.12 * u, 0.85 * u, 0.15 * u, c, r=0.05 * u, seg=1), hm @ T(s * (hw / 2 + 0.07 * u), hh / 2 + 0.05 * u, 0),
                mat='plastic', bias=-0.04)
            add(rbox(0.2 * u, 0.5 * u, 0.5 * u, c, r=0.12 * u, seg=2), hm @ T(s * (hw / 2 + 0.1 * u), -0.05 * u, 0),
                mat='plastic', bias=-0.04)
    if 'helmet' in acc:
        c = L.get('helmet', '#f2f3f6')
        add(rbox(hw + 0.35 * u, 0.3 * u, hd + 0.35 * u, c, r=0.15 * u, seg=2), hm @ T(0, hh / 2 + 0.15 * u, 0), mat='plastic',
            bias=-0.03)
        add(rbox(hw + 0.35 * u, hh + 0.2 * u, 0.2 * u, c, r=0.1 * u, seg=1), hm @ T(0, 0.0, -hd / 2 - 0.12 * u), mat='plastic')
        for s in (-1, 1):
            add(rbox(0.18 * u, hh + 0.2 * u, hd + 0.3 * u, c, r=0.08 * u, seg=1), hm @ T(s * (hw / 2 + 0.1 * u), 0, 0.02 * u),
                mat='plastic', bias=-0.02)
        add(rbox(hw + 0.35 * u, 0.18 * u, hd + 0.3 * u, '#d08a2a', r=0.06 * u, seg=1), hm @ T(0, -hh / 2 - 0.08 * u, 0.02 * u),
            mat='metal')
    if 'antennae' in acc:
        c, g = L.get('antennae', '#7fc85a'), L.get('glow', '#a0ffe0')
        for s in (-1, 1):
            add(cylinder(0.03 * u, 0.7 * u, c, n=8), hm @ T(s * 0.3 * u, hh / 2, 0) @ Rz(-s * 0.25), mat='plastic')
            add(sphere(0.12 * u, g, nu=10, nv=6), hm @ T(s * (0.3 + 0.17) * u, hh / 2 + 0.68 * u, 0), mat='glow')


def head_pos(look, p):
    L = look if isinstance(look, dict) else look_of(look)
    D = dims(L)
    root = T(p['x'], p['lift'], p['z']) @ Ry(p['yaw'])
    up = root @ T(0, D['leg'] + p['bob'], 0) @ Rx(p['pitch'])
    return (up @ np.array([0, 2 * D['u'] + D['gap'] + D['hh'] / 2, 0, 1]))[:3]


def height(look):
    L = look if isinstance(look, dict) else look_of(look)
    D = dims(L)
    return D['leg'] + 2 * D['u'] + D['gap'] + D['hh']
