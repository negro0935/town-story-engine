"""Sets: street, shop, room, space. Each is built around a stage at the origin with the open side toward +z (the
camera side). A set returns its objects, named spots, practical lights and a foreground kit.

Spots are [x, z] positions a storyboard can use instead of numbers ("at": "counter")."""
import math

import numpy as np

from . import props as P
from .deferred import rbox
from .mesh import Obj, T, box, hexc, merge, plane, sphere, to_lin

WARM = to_lin(hexc('#ffc27a'))
COOL = to_lin(hexc('#9fd0ff'))
PINK = to_lin(hexc('#ff5aa0'))


def _ground(col, mat, size=150, z0=80, z1=-200):
    return Obj(plane([(-size, 0, z0), (size, 0, z0), (size, 0, z1), (-size, 0, z1)], col), layer=0, mat=mat)


def _strip(z0, z1, col, mat, x0=-150, x1=150, y=0.004):
    return Obj(plane([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], col), layer=1, mat=mat)


# ---------------------------------------------------------------------------------------------------- street
def street(mood, args):
    night = mood.windows_lit
    rnd = np.random.RandomState(11)
    objs = [_ground('#4f8f2c', 'grass')]
    flat = [_strip(-4.2, -2.0, '#b8b3a8', 'concrete'), _strip(-13.2, -11.0, '#b8b3a8', 'concrete'),
            _strip(-11.0, -4.2, '#33353b', 'asphalt', y=0.003)]
    for xx in np.arange(-80, 80, 4.0):
        flat.append(_strip(-7.68, -7.52, '#f1c232', 'paint', xx, xx + 1.8, 0.006))
    objs.append(merge(flat, layer=1))
    curbs = []
    for zc in (-4.2, -11.0):
        for xx in np.arange(-48, 48, 4.0):
            curbs.append(Obj(box(4.0, 0.14, 0.26, '#d2cec4', y0=True), T(xx + 2, 0, zc), mat='concrete'))
    objs.append(merge(curbs, mat='concrete'))
    kinds = ['blue', 'brick', 'cream', 'green', 'red', 'brick', 'blue']
    roofs = ['#4a4f5c', '#5a3a2c', '#6b3a2c', '#4a4f5c', '#5a3a2c', '#3f4452', '#6b3a2c']
    for i, hx in enumerate(range(-33, 34, 11)):
        objs += P.house(hx, -22.5, kinds[i % 7], roof=roofs[i], door=['#283f8a', '#8a2830', '#2f6b4a'][i % 3],
                        lit=night and i % 2 == 0)
        objs += P.fence(hx - 4.6, hx + 4.6, -13.8)
        objs += P.tree(hx + 5.4, -16.5, s=rnd.uniform(0.9, 1.2), seed=20 + i)
        objs += P.bush(hx - 3.2, -18.5, 0.7, seed=40 + i)
        objs += P.bush(hx + 2.6, -18.6, 0.6, seed=60 + i)
    for i, hx in enumerate(range(-40, 41, 13)):
        objs += P.house(hx + 4, -42, kinds[(i + 3) % 7], roof=roofs[(i + 2) % 7], lit=night and i % 3 == 1)
        objs += P.tree(hx - 1.5, -34, 1.3, seed=120 + i)
    for i, hx in enumerate((-90, -35, 25, 80)):
        objs.append(Obj(sphere(38, '#5f9a48', nu=12, nv=6, jitter=0.12, seed=200 + i, squash=0.35), T(hx, -6, -120),
                        mat='grass', shadow=False, layer=-1))
    objs += P.hydrant(2.6, -2.6) + P.mailbox(-3.4, -2.4) + P.street_lamp(-6.5, -3.0) + P.street_lamp(7.5, -3.0)
    objs += P.bench(4.2, -1.3, 0.0) + P.car(-1.5, -9.2, math.pi / 2, '#c8392f') + P.trash_bin(5.8, -2.6)
    for i, (rx, rz, rs) in enumerate(((0.9, 0.3, 0.2), (-1.6, 1.1, 0.14), (3.8, 2.0, 0.24), (-4.2, 3.0, 0.3))):
        objs += P.rock(rx, rz, rs, seed=300 + i)
    for i, (fx, fz) in enumerate(((-2.2, 1.2), (1.8, 2.6), (-1.0, 4.0), (3.4, 0.4), (-3.6, 0.0), (0.4, 5.5))):
        objs += P.flowers(fx, fz, 7, seed=400 + i)
    if args.get('sign'):
        objs += P.sign(-1.8, -2.9, args['sign'])
    lights = [((-6.5, 4.05, -3.0), WARM, 2.2, 9.0), ((7.5, 4.05, -3.0), WARM, 2.2, 9.0)]
    if night:
        lights += [((-33 + 22 * k, 2.5, -18.5), WARM, 1.2, 6.0) for k in range(4)]
    return dict(objs=objs, spots=SPOTS['street'], lights=lights, interior=False, fg='garden')


# ---------------------------------------------------------------------------------------------------- shop
def shop(mood, args):
    wall = args.get('wall', '#e8d8c0')
    objs = [_ground('#d8d2c6', 'tile', size=40, z0=20, z1=-40)]
    W, D, Hh = 7.0, 5.5, 3.6        # half width, back wall z, ceiling height
    objs += [Obj(box(2 * W, Hh, 0.3, wall, y0=True), T(0, 0, -D - 0.15), mat='wall', shadow=False,
                 decals={'front': [P.dec(-W, -Hh / 2, W, -Hh / 2 + 0.25, '#8a6a4a', 'wood')]}),
             Obj(box(0.3, Hh, 2 * D + 6, wall, y0=True), T(-W - 0.15, 0, 0), mat='wall', shadow=False),
             Obj(box(0.3, Hh, 2 * D + 6, wall, y0=True), T(W + 0.15, 0, 0), mat='wall', shadow=False),
             Obj(box(2 * W + 0.6, 0.3, 2 * D + 6, '#e8e4dc', y0=True), T(0, Hh, 0), mat='unlit', shadow=False)]
    for i, x in enumerate((-4.6, -1.6, 1.4)):
        objs += P.shelf_unit(x, -D + 0.3, 0.0, w=2.6, seed=i)
    objs += P.shelf_unit(-W + 0.3, -1.8, math.pi / 2, w=3.0, seed=7)
    objs += P.shelf_unit(-1.6, -1.6, 0.0, w=2.2, h=1.4, seed=9) + P.shelf_unit(-1.6, -2.2, math.pi, w=2.2, h=1.4, seed=10)
    objs += P.counter(3.6, -1.4, 0.0) + P.register(3.3, -1.4, 0.0)
    objs += P.fridge(W - 0.4, -3.2, -math.pi / 2) + P.fridge(W - 0.4, -2.0, -math.pi / 2)
    objs += P.crate(1.0, 0.4, 0.2, '#e04a2a', 1) + P.crate(1.7, 0.5, -0.1, '#f0b42a', 2) + P.crate(-3.4, 0.6, 0.1, '#3aa55a', 3)
    sign_w = args.get('sign', 'OPEN 24/7')
    objs += P.neon(2.8, 2.6, -D + 0.02, sign_w, col='#ff4f9a', size=0.32)
    objs += P.price_tag(-4.6, 1.2, -D + 0.6, args.get('tag', '$2.99')) + P.price_tag(1.4, 0.7, -D + 0.6, '$1')
    for x in (-4.0, 0.0, 4.0):
        for z in (-3.5, -0.5):
            objs += P.ceiling_light(x, Hh - 0.05, z)
    objs += P.plant(-W + 0.6, 1.6, seed=3)
    lights = [((x, Hh - 0.4, z), to_lin(hexc('#fff1d6')), 1.1, 6.0) for x in (-4.0, 0.0, 4.0) for z in (-3.0,)]
    lights += [((2.8, 2.6, -D + 0.6), PINK, 1.0, 3.5), ((W - 1.0, 1.2, -2.6), COOL, 0.9, 3.0)]
    return dict(objs=objs, spots=SPOTS['shop'], lights=lights, interior=True, fg='shop')


# ---------------------------------------------------------------------------------------------------- room
def room(mood, args):
    wall = args.get('wall', '#9fb4c8')
    night = mood.name == 'night'
    objs = [_ground('#b08a62', 'planks', size=30, z0=15, z1=-30)]
    W, D, Hh = 4.2, 3.2, 3.0
    win_col, win_mat = ('#20305a', 'glass') if night else ('#9fc8f0', 'glow')
    back = [P.dec(-1.0, -0.2, 1.0, 1.0, '#f1efe8'), P.dec(-0.9, -0.1, 0.9, 0.9, win_col, win_mat),
            P.dec(-0.03, -0.1, 0.03, 0.9, '#f1efe8'), P.dec(-0.9, 0.37, 0.9, 0.43, '#f1efe8'),
            P.dec(-W, -Hh / 2, W, -Hh / 2 + 0.15, '#f2efe8')]
    back = [(p[0] + np.array([0.6, 0.2]) if not isinstance(p[0], dict) else p[0], p[1], p[2], p[3]) for p in back]
    poster = [(pp[0] + np.array([-2.3, 0.3]) if not isinstance(pp[0], dict) else dict(pp[0], x=-2.3, y=0.65), pp[1], pp[2],
               pp[3]) for pp in P.poster(args.get('poster', 'SPACE'), '#2a3a6a')]
    objs += [Obj(box(2 * W, Hh, 0.3, wall, y0=True), T(0, 0, -D - 0.15), mat='wall', shadow=False,
                 decals={'front': back + poster}),
             Obj(box(0.3, Hh, 2 * D + 4, wall, y0=True), T(-W - 0.15, 0, 0), mat='wall', shadow=False),
             Obj(box(0.3, Hh, 2 * D + 4, wall, y0=True), T(W + 0.15, 0, 0), mat='wall', shadow=False),
             Obj(box(2 * W + 0.6, 0.3, 2 * D + 4, '#5a6070' if night else '#d8d4cc', y0=True), T(0, Hh, 0), mat='unlit',
                 shadow=False)]
    objs += P.bed(-2.6, -1.9, 0.0, args.get('blanket', '#3a6ab0'))
    objs += P.desk(2.4, -D + 0.45, 0.0) + P.chair(2.4, -2.0, math.pi) + P.desk_lamp(3.0, 0.775, -D + 0.4)
    objs += P.bookshelf(W - 0.25, -0.6, -math.pi / 2, seed=4) + P.plant(-W + 0.45, 0.8, seed=5, s=1.2)
    objs += P.rug(0.0, -0.2, 2.6, 1.8, '#8a3a4a') + P.wardrobe(-W + 0.35, -0.6, math.pi / 2)
    lights = [((3.0, 1.15, -D + 0.5), WARM, 1.4, 3.5), ((2.4, 1.05, -D + 0.6), COOL, 0.8, 2.6),
              ((0.0, Hh - 0.2, 0.0), to_lin(hexc('#ffe8c8')), 0.6 if night else 0.3, 7.0)]
    return dict(objs=objs, spots=SPOTS['room'], lights=lights, interior=True, fg='room')


# ---------------------------------------------------------------------------------------------------- space
def space(mood, args):
    objs = [_ground('#6e6878', 'dust')]
    objs += P.crater(-3.5, -4.0, 2.2) + P.crater(4.5, -9.0, 3.0) + P.crater(-8.0, -14.0, 2.6) + P.crater(2.2, 3.5, 1.2)
    rnd = np.random.RandomState(5)
    for i in range(18):
        x, z = rnd.uniform(-14, 14), rnd.uniform(-25, 6)
        if abs(x) < 1.5 and abs(z) < 1.5:
            continue
        objs += P.rock(x, z, rnd.uniform(0.12, 0.5), seed=500 + i, col='#7a7486')
    objs += P.rocket(-4.2, -5.5, 0.4) + P.base_dome(5.0, -7.5, 2.4, -0.5) + P.rover(2.6, -2.6, -0.6)
    for i, (x, z) in enumerate(((-1.8, -1.6), (1.6, 1.4), (-5.5, -1.0), (3.6, -4.4))):
        objs += P.crystal(x, z, 0.5, ['#7fe0ff', '#c050ff', '#7fffb0', '#7fe0ff'][i], seed=600 + i)
    objs += P.alien_plant(-2.6, 0.8, 1.1, '#c050ff', 1) + P.alien_plant(2.8, -0.6, 0.9, '#50ffb0', 2)
    for i, hx in enumerate((-70, -20, 30, 85)):
        objs.append(Obj(sphere(30, '#6a6478', nu=12, nv=6, jitter=0.18, seed=700 + i, squash=0.3), T(hx, -5, -110),
                        mat='dust', shadow=False, layer=-1))
    objs += P.planet(-60, 70, -260, 40, ('#3a7ad0', '#3aa05a'), seed=1)
    objs += P.planet(90, 55, -300, 26, ('#d8a26a', '#b87a4a'), seed=2, ring='#c8b090')
    lights = [((-1.8, 0.4, -1.6), to_lin(hexc('#7fe0ff')), 0.9, 3.0), ((1.6, 0.4, 1.4), to_lin(hexc('#c050ff')), 0.8, 3.0),
              ((-2.6, 1.0, 0.8), to_lin(hexc('#c050ff')), 0.7, 2.5), ((5.0, 1.2, -5.0), WARM, 1.0, 4.0)]
    return dict(objs=objs, spots=SPOTS['space'], lights=lights, interior=False, fg='space')


SPOTS = {
    'street': {'center': (0, 0), 'left': (-1.8, 0.4), 'right': (1.8, 0.4), 'bench': (4.2, -1.0), 'sidewalk': (0, -3.1), 'road': (0, -7.0), 'hydrant': (2.0, -2.2), 'mailbox': (-2.9, -2.0), 'far': (0, -12.2)},
    'shop': {'center': (0, 0), 'counter': (3.6, -0.6), 'behind_counter': (3.6, -2.3), 'aisle': (-1.6, -0.6), 'left': (-2.4, 0.3), 'right': (2.0, 0.6), 'fridge': (5.7, -2.6), 'door': (-5.5, 1.5)},
    'room': {'center': (0, 0), 'bed': (-2.2, -0.6), 'desk': (2.4, -1.6), 'window': (0.6, -2.4), 'door': (3.5, 1.2), 'left': (-1.4, 0.3), 'right': (1.4, 0.3)},
    'space': {'center': (0, 0), 'rocket': (-3.2, -3.6), 'dome': (5.0, -4.8), 'rover': (2.2, -1.4), 'crater': (-3.5, -1.4), 'left': (-1.8, 0.4), 'right': (1.8, 0.4)},
}


BOUNDS = {'shop': (-6.6, 6.6, -5.0, 9.0, 3.3), 'room': (-3.9, 3.9, -2.9, 6.5, 2.75)}   # x0 x1 z0 z1 ymax

SETS = {'street': street, 'shop': shop, 'room': room, 'space': space}
DEFAULT_MOOD = {'street': 'day', 'shop': 'day', 'room': 'day', 'space': 'space'}
_CACHE = {}


def build(name, mood, args=None):
    args = args or {}
    if name not in SETS:
        raise ValueError('unknown set %r (choose: %s)' % (name, ', '.join(SETS)))
    key = (name, mood.name, tuple(sorted(args.items())))
    if key not in _CACHE:
        _CACHE.clear()                         # one set in memory at a time
        _CACHE[key] = SETS[name](mood, args)
    return _CACHE[key]


# ---------------------------------------------------------------------------------------------------- foreground
def foreground(kind, cam_pos, target, seed=0):
    """Objects close to the lens, off to one side and low, so every shot has fore-, middle- and background."""
    d = np.asarray(target, float) - np.asarray(cam_pos, float)
    d[1] = 0
    n = np.linalg.norm(d)
    if n < 1e-3:
        return []
    d /= n
    side = np.array([d[2], 0, -d[0]]) * (1 if seed % 2 == 0 else -1)
    dist = max(1.1, min(1.8, n * 0.4))
    p = np.asarray(cam_pos, float) + d * dist + side * dist * 0.24      # at the edge of the frame, never across the subject
    x, z = float(p[0]), float(p[2])
    if kind == 'garden':
        return P.flowers(x, z, 6, seed=900 + seed, spread=0.14) + P.bush(x + side[0] * 0.45, z + side[2] * 0.45, 0.4, seed=950 + seed)
    if kind == 'shop':
        return P.crate(x, z, 0.3, ['#e04a2a', '#f0b42a', '#3aa55a'][seed % 3], seed)
    if kind == 'room':
        return P.plant(x, z, s=0.8, seed=seed)
    if kind == 'space':
        return P.rock(x, z, 0.2, seed=980 + seed, col='#7a7486') + P.crystal(x + side[0] * 0.3, z + side[2] * 0.3, 0.35,
                                                                                '#7fe0ff', seed=990 + seed)
    return []
