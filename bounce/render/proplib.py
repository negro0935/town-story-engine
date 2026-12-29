"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)



def cake(k):
    """Birthday cake on a plate, held flat like a tray (2026-12-05)."""
    k.cyl(0.95, 0.08, (0, 0, 0.04), "#f8fafc", sides=28, bevel=0.02)                 # plate
    k.cyl(0.75, 0.55, (0, 0, 0.36), "#f9a8d4", sides=28, bevel=0.06)                 # pink layer
    k.cyl(0.78, 0.1, (0, 0, 0.66), "#fdf2f8", sides=28, bevel=0.04)                  # icing
    for i, c in enumerate(("#ef4444", "#facc15", "#22c55e", "#3b82f6", "#a855f7")):
        a = 2 * math.pi * i / 5
        k.cyl(0.05, 0.4, (0.4 * math.cos(a), 0.4 * math.sin(a), 0.9), c, sides=8, bevel=0.0)       # candles
        k.sphere(0.07, (0.4 * math.cos(a), 0.4 * math.sin(a), 1.16), "#fbbf24", scale=(1, 1, 1.6), emit=3.0)
    for i in range(10):                                                                # sprinkles
        a = 2 * math.pi * i / 10 + 0.3
        k.box((0.1, 0.04, 0.04), (0.62 * math.cos(a), 0.62 * math.sin(a), 0.72),
              ("#ef4444", "#22c55e", "#3b82f6")[i % 3], rot=(0, 0, i * 37), bevel=0.0)


def balloons(k):
    """A bunch of party balloons on strings, tied to a small weight (placed; 2026-12-05)."""
    k.box((0.5, 0.5, 0.35), (0, 0, 0.18), "#6b7280", bevel=0.06)
    cols = ("#ef4444", "#3b82f6", "#facc15", "#22c55e", "#a855f7", "#f472b6")
    tops = ((-0.9, 0.1, 6.0), (0.0, -0.2, 6.6), (0.9, 0.2, 6.1), (-0.45, 0.4, 5.2), (0.5, -0.4, 5.3), (0.05, 0.5, 7.2))
    for (x, y, z), c in zip(tops, cols):
        L = math.sqrt(x * x + y * y + (z - 0.4) ** 2)
        tilt = math.degrees(math.atan2(math.hypot(x, y), z - 0.4))
        yaw = math.degrees(math.atan2(y, x))
        k.cyl(0.025, L, (x / 2, y / 2, 0.4 + (z - 0.4) / 2), "#e5e7eb", rot=(0, tilt, yaw), sides=6, bevel=0.0)
        k.sphere(0.55, (x, y, z + 0.55), c, scale=(1, 1, 1.2), rough=0.25)


# ------------------------------------------------------------------ candy rain (2026-12-08)
_CANDY = ("#ef4444", "#f472b6", "#facc15", "#22c55e", "#3b82f6", "#a855f7", "#fb923c")


def _candy_bits(k, rng, n, place):
    """n small sweets at the points place(i) -> (x, y, z): wrapped candies, gumdrops and lollipop discs."""
    for i in range(n):
        x, y, z = place(i)
        c = _CANDY[rng.randrange(len(_CANDY))]
        kind = i % 3
        if kind == 0:
            k.sphere(0.3, (x, y, z), c, scale=(1.3, 0.85, 0.8), rough=0.2, emit=0.15)
            for sx in (-1, 1):
                k.cyl(0.2, 0.28, (x + sx * 0.48, y, z), c, rot=(0, sx * 90, 0), r2=0.04, sides=8, rough=0.2, emit=0.15)
        elif kind == 1:
            k.cyl(0.3, 0.36, (x, y, z), c, r2=0.15, sides=12, rough=0.15, emit=0.2)
        else:
            k.cyl(0.38, 0.14, (x, y, z + 0.05), c, rot=(rng.uniform(-40, 40), rng.uniform(-40, 40), 0), sides=16,
                  rough=0.2, emit=0.15)
            k.cyl(0.2, 0.16, (x, y, z + 0.05), "#ffffff", rot=(0, 0, 0), sides=12, rough=0.2, emit=0.2)


def candy_pile(k):
    """A dome of candy (base radius 2.4, 1.5 tall). Stand someone in the middle and it buries them to the knees;
    "scale": 2.6 reaches a kid's chin."""
    rng = random.Random(7)
    k.sphere(2.4, (0, 0, 0), "#f9a8d4", scale=(1, 1, 0.6), rough=0.4)
    def on_dome(i):
        a = i * 2.39996
        rr = 2.3 * math.sqrt((i + 0.5) / 70.0)
        z = 1.44 * math.sqrt(max(0.0, 1 - (rr / 2.4) ** 2))
        return rr * math.cos(a), rr * math.sin(a), z
    _candy_bits(k, rng, 70, on_dome)


def candy_mound(k):
    """A steep candy mountain (radius 2.6, 3.1 tall): a kid standing in the middle shows only the head."""
    rng = random.Random(8)
    k.sphere(2.6, (0, 0, 0), "#f9a8d4", scale=(1, 1, 1.1), rough=0.4)
    def on_dome(i):
        a = i * 2.39996
        rr = 2.45 * math.sqrt((i + 0.5) / 90.0)
        z = 2.86 * math.sqrt(max(0.0, 1 - (rr / 2.6) ** 2))
        return rr * math.cos(a), rr * math.sin(a), z
    _candy_bits(k, rng, 90, on_dome)


def candy_scatter(k):
    """Candy spread on the floor around the stage (8 x 6 studs)."""
    rng = random.Random(11)
    _candy_bits(k, rng, 45, lambda i: (rng.uniform(-4, 4), rng.uniform(-3, 3), 0.22))


def candy_bag(k):
    """A big white sack stuffed with candy (placed, 2.8 tall)."""
    rng = random.Random(5)
    k.sphere(1.3, (0, 0, 1.2), "#f5f0e6", scale=(1, 0.9, 0.95), rough=0.9)
    k.cyl(1.05, 0.5, (0, 0, 2.2), "#ece5d6", r2=1.2, sides=20, rough=0.9)
    _candy_bits(k, rng, 16, lambda i: (rng.uniform(-0.8, 0.8), rng.uniform(-0.7, 0.7), 2.5 + rng.uniform(0, 0.25)))
    k.box((1.0, 0.05, 0.55), (0, -1.15, 1.25), "#facc15", rough=0.5, bevel=0.0)       # yellow label
    k.box((0.55, 0.06, 0.12), (0, -1.18, 1.25), "#b45309", rough=0.5, bevel=0.0)


def broccoli_pile(k):
    """A heap of broccoli (radius 2.2, about 1.8 tall)."""
    rng = random.Random(9)
    k.sphere(2.1, (0, 0, 0), "#3f8f3a", scale=(1, 1, 0.55), rough=0.9)
    for i in range(34):
        a = i * 2.39996
        rr = 2.0 * math.sqrt((i + 0.5) / 34.0)
        z = 1.15 * math.sqrt(max(0.0, 1 - (rr / 2.1) ** 2))
        x, y = rr * math.cos(a), rr * math.sin(a)
        k.cyl(0.14, 0.5, (x, y, z), "#86c06c", rot=(rng.uniform(-50, 50), rng.uniform(-50, 50), 0), sides=8, bevel=0.0)
        for (dx, dy, dz, r) in ((0, 0, 0.35, 0.3), (0.22, 0.05, 0.25, 0.22), (-0.2, -0.05, 0.25, 0.22)):
            k.sphere(r, (x + dx, y + dy, z + dz), "#2f7a2b", rough=0.9)


def lollipop(k):
    """A big swirl lollipop, held up by its stick."""
    k.cyl(0.06, 1.0, (0, 0, 0.5), "#f8fafc", sides=8, bevel=0.0)
    k.cyl(0.55, 0.18, (0, 0, 1.45), "#ef4444", rot=(90, 0, 0), sides=24, rough=0.2, emit=0.2)
    k.torus(0.32, 0.07, (0, -0.1, 1.45), "#ffffff", rot=(90, 0, 0), seg=20, ring=8, rough=0.2)
    k.cyl(0.12, 0.2, (0, 0, 1.45), "#f472b6", rot=(90, 0, 0), sides=12, rough=0.2, emit=0.2)


def crayon_broken(k):
    """A fat blue crayon snapped in two (held)."""
    for sx, tip in ((-1, False), (1, True)):
        k.cyl(0.16, 0.7, (sx * 0.42, 0, 0.2), "#2563eb", rot=(0, 90, sx * 12), sides=10, rough=0.5)
        k.cyl(0.17, 0.3, (sx * 0.42, 0, 0.2), "#f8fafc", rot=(0, 90, sx * 12), sides=10, rough=0.6)
        if tip:
            k.cyl(0.16, 0.25, (0.88, 0.1, 0.2), "#2563eb", rot=(0, 90, 12), r2=0.03, sides=10, rough=0.5)

# ------------------------------------------------------------------ burp swap (2026-12-09)

def pudding(k):
    """A pudding cup with a spoon (held)."""
    k.cyl(0.34, 0.6, (0, 0, 0.3), "#f8fafc", r2=0.4, sides=20)
    k.cyl(0.36, 0.08, (0, 0, 0.58), "#7c4a24", bevel=0.0)                        # chocolate
    k.box((0.07, 0.07, 0.8), (0.12, 0.05, 0.75), "#d1d5db", rot=(0, 18, 0), bevel=0.02)


def pudding_cups(k):
    """Six empty pudding cups, scraped clean, tipped over in a heap (on a table)."""
    rng = random.Random(6)
    for i in range(6):
        a = i * 1.05
        x, y = math.cos(a) * 0.75 * (i % 3 + 1) / 2, math.sin(a) * 0.6 * (i % 3 + 1) / 2
        tip = 90 if i % 2 else 0
        z = 0.34 if not tip else 0.36
        k.cyl(0.34, 0.6, (x, y, z), "#f8fafc", r2=0.4, sides=18, rot=(tip, 0, rng.uniform(0, 360)))
        k.cyl(0.3, 0.05, (x, y, 0.66 if not tip else 0.36), "#7c4a24", rot=(tip, 0, 0), bevel=0.0)
    k.box((0.07, 0.9, 0.07), (0.4, -0.5, 0.06), "#d1d5db", rot=(0, 0, 35), bevel=0.02)


def school_desk(k):
    """A student desk (top 2.5 studs high) with papers and a pencil on it."""
    k.box((2.6, 1.9, 0.22), (0, 0, 2.5), "#d6a76a", bevel=0.05)
    for dx in (-1.1, 1.1):
        for dy in (-0.75, 0.75):
            k.box((0.16, 0.16, 2.4), (dx, dy, 1.2), "#64748b", bevel=0.02)
    for i, (dx, dy, r) in enumerate(((-0.3, 0.05, 0), (-0.1, 0.1, 10), (0.4, -0.05, -8))):
        k.box((1.1, 1.4, 0.03), (dx, dy, 2.63 + i * 0.03), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.8, 0.3, 2.7), "#facc15", rot=(0, 0, 30), bevel=0.02)


def homework_stack(k):
    """A teetering tower of papers and notebooks, taller than a kid."""
    rng = random.Random(4)
    z = 0.0
    cols = ("#f8fafc", "#f1f5f9", "#2563eb", "#f8fafc", "#ef4444", "#f8fafc", "#22c55e", "#facc15")
    for i in range(22):
        h = 0.26 if i % 3 else 0.2
        c = cols[i % len(cols)]
        k.box((1.5, 1.9, h), (rng.uniform(-.12, .12) + 0.04 * math.sin(i * 0.6), rng.uniform(-.1, .1), z + h / 2), c,
              rot=(0, 0, rng.uniform(-10, 10)), bevel=0.02)
        z += h


def school_bell(k):
    """A round red school bell on a wall bracket (place it high on a wall: pos z ~ 8)."""
    k.box((1.0, 0.25, 1.0), (0, -0.12, 0), "#9ca3af", bevel=0.05)               # wall plate
    k.cyl(0.85, 0.5, (0, 0.35, 0), "#dc2626", rot=(90, 0, 0), r2=0.7, sides=32, rough=0.25)
    k.sphere(0.18, (0, 0.65, 0), "#e5e7eb")                                       # clapper
    k.cyl(0.08, 0.3, (0, 0.6, -0.2), "#374151", rot=(90, 0, 0))


def car_keys(k):
    """Mom's car keys lying in the grass: a ring, two shiny keys and a red fob (scale 1 = big enough to read)."""
    k.torus(0.32, 0.05, (0, 0, 0.06), "#d1d5db", rough=0.15)
    k.box((0.16, 0.75, 0.05), (0.32, -0.55, 0.05), "#fbbf24", rot=(0, 0, 20), rough=0.15, emit=0.25, bevel=0.02)
    k.box((0.28, 0.28, 0.06), (0.47, -0.05, 0.05), "#fbbf24", rough=0.15, emit=0.25, bevel=0.03)
    k.box((0.16, 0.7, 0.05), (-0.35, -0.5, 0.05), "#e5e7eb", rot=(0, 0, -25), rough=0.15, emit=0.2, bevel=0.02)
    k.box((0.45, 0.7, 0.2), (-0.05, 0.55, 0.1), "#dc2626", rough=0.3, bevel=0.08)
    k.cyl(0.09, 0.04, (-0.05, 0.62, 0.21), "#f8fafc")


def alarm_clock(k):
    """A digital alarm clock (on a table or nightstand); the time goes on a sign above it."""
    k.box((1.2, 0.55, 0.7), (0, 0, 0.35), "#1f2937", bevel=0.12)
    k.box((0.95, 0.04, 0.42), (0, 0.28, 0.38), "#ef4444", emit=1.6, bevel=0.0)
    k.box((0.2, 0.2, 0.08), (0, 0, 0.74), "#9ca3af", bevel=0.03)


def umbrella(k):
    """Open umbrella held up by its handle (flame video): long pole so the canopy clears a head flame."""
    k.cyl(0.06, 5.2, (0, 0, 2.6), "#374151", sides=8, bevel=0.0)                      # pole
    k.torus(0.18, 0.06, (0.18, 0, 0.0), "#7c2d12", rot=(90, 0, 0), seg=16, ring=6)     # J handle
    cols = ("#dc2626", "#f8fafc")
    for i in range(8):                                                                  # 8 striped panels
        a = 2 * math.pi * i / 8
        k.box((1.55, 0.06, 0.62), (1.05 * math.cos(a + 0.39), 1.05 * math.sin(a + 0.39), 4.95),
              cols[i % 2], rot=(0, 18, math.degrees(a + 0.39)), bevel=0.0)
    k.cyl(2.0, 0.9, (0, 0, 5.0), "#dc2626", r2=0.15, sides=16, bevel=0.0)               # canopy dome
    k.sphere(0.12, (0, 0, 5.5), "#374151")


def gingerbread(k):
    """A burnt gingerbread man, held up (flame video)."""
    burnt, icing = "#5a2e12", "#f8fafc"
    k.cyl(0.32, 0.14, (0, 0, 1.0), burnt, rot=(90, 0, 0), sides=18)                    # head
    k.box((0.6, 0.14, 0.62), (0, 0, 0.5), burnt, bevel=0.12)                           # body
    for sx in (-1, 1):
        k.box((0.4, 0.14, 0.2), (sx * 0.45, 0, 0.66), burnt, rot=(0, sx * -20, 0), bevel=0.08)   # arms
        k.box((0.22, 0.14, 0.45), (sx * 0.17, 0, 0.12), burnt, rot=(0, sx * -12, 0), bevel=0.08)  # legs
        k.sphere(0.05, (sx * 0.11, 0.08, 1.05), icing)                                  # eyes
    k.box((0.3, 0.03, 0.05), (0, 0.08, 0.9), icing, bevel=0.0)                         # smile
    for z in (0.65, 0.45):
        k.sphere(0.05, (0, 0.08, z), "#ef4444")                                         # buttons
    k.box((0.25, 0.16, 0.2), (0.22, 0.0, 1.12), "#1c0f08", bevel=0.05)                 # extra-burnt corner


def tv_news(k):
    """A TV on a stand showing the news: anchor desk + a snowflake + a red ticker (flame video)."""
    k.box((3.4, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)
    k.box((3.4, 0.25, 2.1), (0, -0.2, 2.3), "#111318", rough=0.3, bevel=0.06)
    k.box((3.1, 0.05, 1.8), (0, -0.06, 2.3), "#1e3a8a", emit=1.2, bevel=0.0)          # blue news screen
    k.box((3.1, 0.06, 0.35), (0, -0.04, 1.55), "#dc2626", emit=1.6, bevel=0.0)        # red ticker
    k.box((1.6, 0.07, 0.12), (-0.5, -0.03, 1.55), "#ffffff", emit=1.6, bevel=0.0)
    k.box((1.3, 0.06, 0.35), (-0.6, -0.04, 1.95), "#e5e7eb", emit=1.0, bevel=0.0)     # anchor desk
    k.sphere(0.22, (-0.6, -0.03, 2.45), "#f5c89a", scale=(1, 0.3, 1), emit=0.8)        # anchor head
    for i in range(3):                                                                  # snowflake
        k.box((0.9, 0.06, 0.08), (0.8, -0.03, 2.4), "#ffffff", rot=(0, i * 60, 0), emit=2.5, bevel=0.0)


def xmas_lights(k):
    """Two thousand Christmas lights on the driveway house (place at [0, -26, 0]): the garage gable edges, the eave,
    the wing's front eave, glowing bulbs in four colours."""
    cols = ("#ef4444", "#22c55e", "#facc15", "#3b82f6")
    rise = 10.5 * math.tan(math.radians(32))
    pts = []
    for side in (-1, 1):                                                                # gable edges
        n = 22
        for i in range(n + 1):
            u = i / n
            pts.append((side * 10.7 * (1 - u), 0.5, 11.15 + rise * u))
    for i in range(23):                                                                 # garage eave
        pts.append((-10.6 + 21.2 * i / 22, 0.55, 10.9))
    for i in range(30):                                                                 # wing eave
        pts.append((10.8 + 29.5 * i / 29, -2.4, 9.9))
    wire = "#14532d"
    for j, (x, y, z) in enumerate(pts):
        k.sphere(0.2, (x, y, z - 0.18), cols[j % 4], scale=(1, 1, 1.35), emit=6.0)
        k.box((0.12, 0.12, 0.12), (x, y, z), wire, bevel=0.0)


def _wrapped(k, w, d, h, paper, stripe, ribbon, z0=0.0, stripes=True, hole=False, tag=True):
    """A wrapped present w x d x h (base at z0): striped paper, a ribbon cross, a bow on top, a gift tag."""
    k.box((w, d, h), (0, 0, z0 + h / 2), paper, rough=0.35, bevel=0.04)
    if stripes:                                                                      # diagonal-look stripes
        n = max(3, int(w / 0.45))
        for i in range(n):
            x = -w / 2 + (i + 0.5) * w / n
            if abs(x) < 0.18 * w:
                continue
            k.box((w / n * 0.35, d + 0.03, h + 0.02), (x, 0, z0 + h / 2), stripe, rough=0.3, bevel=0.0)
    rw = max(0.12, 0.12 * w)
    k.box((rw, d + 0.06, h + 0.06), (0, 0, z0 + h / 2), ribbon, rough=0.3, emit=0.15, bevel=0.0)
    k.box((w + 0.06, rw, h + 0.06), (0, 0, z0 + h / 2), ribbon, rough=0.3, emit=0.15, bevel=0.0)
    bs = 0.13 * min(w, d) + 0.04
    for sx in (-1, 1):                                                               # bow loops
        k.sphere(bs, (sx * bs * 1.1, 0, z0 + h + bs * 0.55), ribbon, scale=(1.3, 0.6, 0.8), rough=0.3, emit=0.15)
    k.sphere(bs * 0.5, (0, 0, z0 + h + bs * 0.4), ribbon, rough=0.3, emit=0.15)
    if tag:                                                                          # the gift tag (front)
        k.box((0.42 * min(1.0, w / 1.2) + 0.1, 0.04, 0.3), (w * 0.28, d / 2 + 0.05, z0 + h * 0.72), "#fff8e1",
              rot=(0, 12, 0), bevel=0.02)
        k.box((0.06, 0.05, 0.06), (w * 0.2, d / 2 + 0.06, z0 + h * 0.8), ribbon, bevel=0.0)
    if hole:                                                                         # a torn hole in the side (+x)
        k.box((0.05, d * 0.42, h * 0.36), (w / 2 + 0.01, -d * 0.12, z0 + h * 0.45), "#111111", rough=0.9, bevel=0.0)
        for j, (dy, dz) in enumerate(((-0.25, 0.22), (0.22, -0.2), (0.25, 0.18), (-0.2, -0.22))):
            k.box((0.06, 0.25, 0.18), (w / 2 + 0.04, -d * 0.12 + dy * d * 0.8, z0 + h * 0.45 + dz * h * 0.8), paper,
                  rot=(j * 35, 0, 0), bevel=0.0)


def present(k):
    """A wrapped Christmas present, held (in hand, ~1 stud) or placed under the tree."""
    _wrapped(k, 1.1, 1.0, 0.95, "#dc2626", "#fef2f2", "#facc15")


def present_green(k):
    _wrapped(k, 1.3, 1.1, 0.8, "#16a34a", "#dcfce7", "#ef4444")


def present_blue(k):
    _wrapped(k, 0.9, 0.9, 1.2, "#2563eb", "#dbeafe", "#f8fafc")


def present_big(k):
    """Mom's huge present with Andy's name tag and a hole torn in its side (+x side). Held in front with both arms
    ('hand'), or placed on the floor."""
    _wrapped(k, 2.6, 2.2, 2.2, "#7c3aed", "#facc15", "#ef4444", hole=True)


def present_pile(k):
    """Presents piled under the tree (place at the tree's foot)."""
    for (x, y, w, d, h, c, st, rb) in ((-1.6, 0.6, 1.2, 1.0, 0.9, "#dc2626", "#fef2f2", "#facc15"),
                                       (0.0, 1.0, 1.5, 1.2, 1.1, "#2563eb", "#dbeafe", "#f8fafc"),
                                       (1.6, 0.5, 1.0, 1.0, 0.8, "#16a34a", "#dcfce7", "#ef4444"),
                                       (-0.6, -0.6, 1.0, 0.9, 0.7, "#f59e0b", "#fff7ed", "#7c3aed"),
                                       (0.9, -0.5, 0.9, 0.8, 1.0, "#db2777", "#fce7f3", "#facc15")):
        _wrapped_at(k, x, y, w, d, h, c, st, rb)


def _wrapped_at(k, x, y, w, d, h, paper, stripe, ribbon):
    k.box((w, d, h), (x, y, h / 2), paper, rough=0.35, bevel=0.04)
    rw = 0.14
    k.box((rw, d + 0.06, h + 0.06), (x, y, h / 2), ribbon, emit=0.15, bevel=0.0)
    k.box((w + 0.06, rw, h + 0.06), (x, y, h / 2), ribbon, emit=0.15, bevel=0.0)
    for i in (-1, 1):
        k.box((w * 0.12, d + 0.03, h + 0.02), (x + i * w * 0.3, y, h / 2), stripe, bevel=0.0)
    for sx in (-1, 1):
        k.sphere(0.14, (x + sx * 0.16, y, h + 0.08), ribbon, scale=(1.25, 0.6, 0.8), emit=0.15)



# ------------------------------------------------------------------ snow globes

def _glass(alpha=0.14):
    key = ("__glass", alpha)
    if key not in _MATS:
        m = S.mat("prop_globe_glass", "#e8f7ff", 0.03, 0.0, 0.9)
        m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(m, attr, val)
            except Exception:
                pass
        _MATS[key] = m
    return _MATS[key]


def _tiny_kid(k, x, y, z, h, shirt, hair, wave=True):
    """A tiny blocky person (h = total height) standing at (x, y, z), facing +y, one arm waving."""
    u = h / 5.0
    k.box((1.6 * u, 0.8 * u, 2.0 * u), (x, y, z + 2.0 * u), "#1e3a8a", bevel=0.0)            # legs
    k.box((2.0 * u, 1.0 * u, 2.0 * u), (x, y, z + 3.4 * u), shirt, bevel=0.0)                # torso
    k.box((1.1 * u, 1.1 * u, 1.1 * u), (x, y, z + 4.5 * u), "#f5c89a", bevel=0.0)            # head
    k.box((1.25 * u, 1.2 * u, 0.4 * u), (x, y - 0.05 * u, z + 5.1 * u), hair, bevel=0.0)      # hair
    k.box((0.6 * u, 0.7 * u, 1.9 * u), (x - 1.3 * u, y, z + 3.3 * u), shirt, bevel=0.0)       # arm down
    if wave:
        k.box((0.6 * u, 0.7 * u, 1.9 * u), (x + 1.45 * u, y, z + 4.6 * u), shirt, rot=(0, -25, 0), bevel=0.0)
    for ex in (-0.25, 0.25):                                                                  # eyes
        k.box((0.16 * u, 0.05 * u, 0.22 * u), (x + ex * u, y + 0.56 * u, z + 4.6 * u), "#111111", bevel=0.0)


def _globe(k, R, inside="tree", flakes=18, seed=5, base="#7c2d12", trim="#facc15"):
    """Snow globe of glass radius R standing on its base (bottom at z 0)."""
    r = random.Random(seed)
    bh = 0.62 * R
    k.cyl(0.92 * R, bh, (0, 0, bh / 2), base, r2=0.78 * R, rough=0.5, bevel=0.04 * R)
    k.torus(0.86 * R, 0.07 * R, (0, 0, 0.22 * R), trim, rough=0.3)
    cz = bh + 0.72 * R
    k.cyl(0.74 * R, 0.08 * R, (0, 0, bh + 0.04 * R), "#ffffff", rough=0.9, bevel=0.0)       # snow floor
    for _ in range(4):
        k.sphere(0.22 * R, (r.uniform(-0.45, 0.45) * R, r.uniform(-0.45, 0.45) * R, bh + 0.08 * R), "#f8fafc",
                 scale=(1, 1, 0.35), rough=0.9)
    fz = bh + 0.08 * R
    if inside in ("tree", "girl"):
        tx = -0.32 * R if inside == "girl" else 0.0
        k.cyl(0.07 * R, 0.25 * R, (tx, -0.15 * R, fz + 0.12 * R), "#78350f", sides=8)
        for i, (rr, zz) in enumerate(((0.36, 0.38), (0.27, 0.66), (0.17, 0.9))):
            k.cyl(rr * R, 0.4 * R, (tx, -0.15 * R, fz + zz * R), "#15803d", r2=0.02 * R, sides=12, bevel=0.0)
        k.sphere(0.06 * R, (tx, -0.15 * R, fz + 1.12 * R), "#facc15", emit=1.5)
    if inside == "tree":
        k.sphere(0.2 * R, (0.42 * R, 0.2 * R, fz + 0.18 * R), "#ffffff", rough=0.9)          # tiny snowman
        k.sphere(0.14 * R, (0.42 * R, 0.2 * R, fz + 0.48 * R), "#ffffff", rough=0.9)
        k.box((0.04 * R, 0.12 * R, 0.04 * R), (0.42 * R, 0.33 * R, fz + 0.5 * R), "#f97316", bevel=0.0)
    if inside == "girl":
        _tiny_kid(k, 0.22 * R, 0.1 * R, fz, 1.05 * R, "#ec4899", "#7c2d12")
    for _ in range(flakes):                                                                   # snow in the water
        a, e, d = r.uniform(0, 6.283), r.uniform(-0.2, 1.2), r.uniform(0.15, 0.9) * R
        z = cz + (e - 0.45) * 0.95 * R
        rad = math.sqrt(max(0.0, R * R * 0.8 - (z - cz) ** 2))
        d = min(d, rad)
        if z < fz + 0.1 * R:
            continue
        k.sphere(0.035 * R, (d * math.cos(a), d * math.sin(a), z), "#ffffff", emit=0.6)
    g = k.sphere(R, (0, 0, cz), "#e8f7ff", rough=0.03)
    g.data.materials[0] = _glass()
    return g


def snow_globe(k):
    """Snow globe held in hand (~1.1 wide): a tiny tree and snowman, snow settled."""
    _globe(k, 0.55, "tree", flakes=10)


def snow_globe_shaken(k):
    """The same snow globe just after a shake: a blizzard inside."""
    _globe(k, 0.55, "tree", flakes=70, seed=8)


def snow_globe_cousin(k):
    """A snow globe with a tiny waving girl inside (the cousin), sits on a shelf."""
    _globe(k, 0.55, "girl", flakes=14, seed=3, base="#1e3a8a", trim="#e5e7eb")


def snow_globe_giant(k):
    """Life-size snow globe around a standing person (put the actor at its center). Glass radius 5.6."""
    R = 5.6
    k.cyl(5.7, 0.9, (0, 0, 0.45), "#7c2d12", rough=0.5, bevel=0.1)                         # base ring (low)
    k.torus(5.75, 0.22, (0, 0, 0.6), "#facc15", rough=0.3)
    k.cyl(5.2, 0.14, (0, 0, 0.07), "#ffffff", rough=0.9, bevel=0.0)                         # snow floor
    r = random.Random(4)
    for i in range(3):                                                                       # tiny pines inside
        a = math.radians(205 + i * 22)
        x, y = 3.6 * math.cos(a), 3.6 * math.sin(a)
        for rr, zz in ((1.0, 1.0), (0.75, 1.8), (0.45, 2.5)):
            k.cyl(rr, 1.1, (x, y, zz), "#15803d", r2=0.05, sides=12, bevel=0.0)
    for _ in range(60):
        a, d, z = r.uniform(0, 6.283), r.uniform(1.0, 4.6), r.uniform(1.0, 8.5)
        k.sphere(0.09, (d * math.cos(a), d * math.sin(a), z), "#ffffff", emit=0.6)
    g = k.sphere(R, (0, 0, 2.2), "#e8f7ff", rough=0.03)
    g.data.materials[0] = _glass(0.1)


def wall_shelf(k):
    """A wooden wall shelf (6 wide); place its pos z at the board height, against a back wall."""
    k.box((6.0, 1.4, 0.22), (0, 0, 0), "#7c4a22", bevel=0.05)
    for x in (-2.4, 2.4):
        k.box((0.25, 1.0, 0.9), (x, -0.2, -0.55), "#5b3a1e", bevel=0.05)


def side_table(k):
    """Small round side table (top at z 2.6)."""
    k.cyl(1.4, 0.2, (0, 0, 2.5), "#92400e", sides=28, bevel=0.05)
    k.cyl(0.18, 2.4, (0, 0, 1.2), "#78350f", sides=12)
    k.cyl(0.8, 0.15, (0, 0, 0.08), "#78350f", sides=20)



def _elf(k, suit="#dc2626", hat="#dc2626", hair="#3b2416", freckles=False, bear=False, look=0.08, sit=True):
    """Elf on the Shelf doll (about 2.1 tall), sitting with its legs over the front edge (+y), sneaky side-eye.
    Origin = the seat (put pos z at the shelf board top, y a little behind the board's front edge)."""
    skin, white = "#f7d2b0", "#f8fafc"
    # legs: thighs forward, shins hanging down over the edge, little pointed shoes
    for sx in (-0.17, 0.17):
        if sit:
            k.box((0.2, 0.62, 0.2), (sx, 0.32, 0.12), suit, bevel=0.03)
            k.box((0.2, 0.2, 0.6), (sx, 0.6, -0.2), suit, bevel=0.03)
            k.box((0.22, 0.36, 0.16), (sx, 0.72, -0.52), "#111827", bevel=0.03)
        else:
            k.box((0.2, 0.2, 0.62), (sx, 0, -0.3), suit, bevel=0.03)
            k.box((0.22, 0.36, 0.16), (sx, 0.08, -0.62), "#111827", bevel=0.03)
    k.box((0.78, 0.5, 0.72), (0, 0, 0.42), suit, bevel=0.06)                                   # body
    k.box((0.8, 0.52, 0.08), (0, 0, 0.12), white, bevel=0.02)                                  # white belt trim
    k.cyl(0.46, 0.1, (0, 0, 0.8), white, sides=8, bevel=0.02)                                  # pointy collar
    for sx in (-1, 1):                                                                          # arms + mittens
        k.box((0.18, 0.2, 0.6), (sx * 0.5, 0.05, 0.42), suit, bevel=0.03)
        k.box((0.2, 0.22, 0.18), (sx * 0.5, 0.07, 0.06), white, bevel=0.04)
    k.box((0.72, 0.64, 0.66), (0, 0, 1.18), skin, bevel=0.08)                                  # head
    for sx in (-1, 1):
        k.box((0.12, 0.14, 0.3), (sx * 0.42, 0, 1.3), skin, rot=(0, sx * 30, 0), bevel=0.02)    # pointy ears
        k.box((0.13, 0.03, 0.13), (sx * 0.17, 0.33, 1.27), white, bevel=0.0)                   # eye whites
        k.box((0.07, 0.03, 0.08), (sx * 0.17 + look, 0.345, 1.26), "#111111", bevel=0.0)        # pupils, side-eye
        k.box((0.16, 0.03, 0.035), (sx * 0.17, 0.34, 1.37), "#3b2416", rot=(0, sx * -10, 0), bevel=0.0)  # brows
        k.box((0.12, 0.03, 0.07), (sx * 0.24, 0.335, 1.12), "#fb7185", bevel=0.0)              # rosy cheeks
    k.box((0.2, 0.03, 0.04), (0.04, 0.34, 1.04), "#7f1d1d", rot=(0, -12, 0), bevel=0.0)        # smirk
    if freckles:
        for fx, fz in ((-0.24, 1.18), (-0.19, 1.15), (0.2, 1.18), (0.25, 1.15)):
            k.box((0.03, 0.03, 0.03), (fx, 0.35, fz), "#b45309", bevel=0.0)
    k.box((0.76, 0.66, 0.14), (0, -0.02, 1.47), hair, bevel=0.03)                              # hair fringe
    k.cyl(0.42, 0.14, (0, -0.02, 1.58), white, sides=16, bevel=0.03)                           # hat band
    k.cyl(0.38, 0.9, (0.06, -0.08, 2.08), hat, r2=0.03, sides=14, rot=(-12, 14, 0), bevel=0.0)  # cone hat
    k.sphere(0.12, (0.2, -0.2, 2.5), white)                                                    # pompom
    if bear:                                                                                    # Andy's bear ears
        for sx in (-1, 1):
            k.sphere(0.13, (sx * 0.33, -0.02, 1.68), hat)


def elf_doll(k):
    """The Elf on the Shelf: red suit and hat, sitting, side-eye (hand-holdable too)."""
    _elf(k)


def elf_doll_jake(k):
    """Cousin Jake turned into an elf: green suit and hat, orange hair, freckles."""
    _elf(k, suit="#16a34a", hat="#15803d", hair="#c2410c", freckles=True, look=-0.08)


def elf_doll_andy(k):
    """Andy turned into an elf: red suit, red hat with bear ears, brown hair."""
    _elf(k, suit="#b91c1c", hat="#dc2626", hair="#5b3a1e", bear=True, look=0.0)


def elf_doll_falling(k):
    """The elf mid-fall: legs straight (use a moving-prop path with pitch to tumble)."""
    _elf(k, sit=False)



# ------------------------------------------------------------------ santa's job props (2026-12-19)

def _plate(k):
    k.cyl(0.8, 0.07, (0, 0, 0.035), "#f8fafc", r2=0.62, sides=28, rough=0.3, bevel=0.02)
    k.torus(0.7, 0.04, (0, 0, 0.07), "#3b82f6", rough=0.3)


def _choc_cookie(k, x, y, z, r=0.3, tilt=(0, 0, 0), seed=1):
    k.cyl(r, 0.1, (x, y, z), "#c98a4b", rot=tilt, sides=20, bevel=0.03)
    rng = random.Random(seed)
    for _ in range(6):
        k.box((0.07, 0.07, 0.05), (x + rng.uniform(-0.6, 0.6) * r, y + rng.uniform(-0.6, 0.6) * r, z + 0.06),
              "#3b2314", bevel=0.01)


def _milk(k, x, y, full=True):
    g = k.cyl(0.22, 0.75, (x, y, 0.375), "#e8f7ff", sides=18, rough=0.05, bevel=0.01)
    g.data.materials[0] = _glass(0.25)
    if full:
        k.cyl(0.2, 0.6, (x, y, 0.31), "#fbfbf7", sides=18, rough=0.4, bevel=0.0)


def cookie_plate(k):
    """Santa's plate: a stack of chocolate chip cookies and a glass of milk (put it on a side_table)."""
    _plate(k)
    for i, (x, y) in enumerate(((-0.25, 0.1), (0.2, -0.15), (0.15, 0.25), (-0.15, -0.25))):
        _choc_cookie(k, x, y, 0.12, seed=i + 2)
    _choc_cookie(k, 0.0, 0.0, 0.24, r=0.32, seed=9)
    _milk(k, 1.05, 0.0)


def cookie_plate_empty(k):
    """The same plate, every cookie gone: just crumbs and an empty glass."""
    _plate(k)
    rng = random.Random(11)
    for _ in range(14):
        k.box((0.07, 0.07, 0.05), (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0.1), "#c98a4b", bevel=0.01)
    _milk(k, 1.05, 0.0, full=False)


def crumbs_floor(k):
    """Cookie crumbs all over the floor (about 7 x 6), with two bitten cookie halves."""
    rng = random.Random(21)
    for _ in range(90):
        sz = rng.uniform(0.08, 0.2)
        k.box((sz, sz, sz * 0.6), (rng.uniform(-3.4, 3.4), rng.uniform(-3.0, 3.0), sz * 0.3),
              rng.choice(("#c98a4b", "#b77a3f", "#3b2314")), rot=(0, 0, rng.uniform(0, 90)), bevel=0.01)
    _choc_cookie(k, -1.2, 0.8, 0.05, r=0.3, seed=4)
    _choc_cookie(k, 1.5, -0.6, 0.05, r=0.3, seed=5)


def chimney(k):
    """A rooftop chimney with snow (open top, walls 3.3 high): stand a person at its centre so only their head
    and shoulders poke out. A slab of dark shingle roof slopes away behind it."""
    brick, cap, snow = "#b4532a", "#9ca3af", "#ffffff"
    k.box((14.0, 9.0, 0.6), (0, -2.0, 0.6), "#374151", rot=(-14, 0, 0), rough=0.8, bevel=0.05)    # roof slab
    k.box((14.2, 9.1, 0.12), (0, -2.0, 0.98), snow, rot=(-14, 0, 0), rough=0.9, bevel=0.03)
    O, T, H = 3.4, 0.45, 2.3
    for sx in (-1, 1):
        k.box((T, O, H), (sx * (O - T) / 2, 0, H / 2), brick, rough=0.85, bevel=0.03)
        k.box((O, T, H), (0, sx * (O - T) / 2, H / 2), brick, rough=0.85, bevel=0.03)
    for z in (0.75, 1.5):                                                                          # mortar lines
        k.box((O + 0.02, 0.06, 0.06), (0, O / 2, z), "#e7c7b2", rough=0.9, bevel=0.0)
    for sx in (-1, 1):                                                                             # cap rim
        k.box((0.6, O + 0.5, 0.3), (sx * (O + 0.5 - 0.6) / 2, 0, H + 0.15), cap, bevel=0.03)
        k.box((O + 0.5, 0.6, 0.3), (0, sx * (O + 0.5 - 0.6) / 2, H + 0.15), cap, bevel=0.03)
        k.box((O + 0.6, 0.7, 0.14), (0, sx * (O + 0.5 - 0.6) / 2, H + 0.36), snow, rough=0.9, bevel=0.04)


# ------------------------------------------------------------------ lunch lady props (2026-12-21)

def fries_mountain(k):
    """A TON of fries: a huge golden heap (about 9 wide, 6 tall) with a kid's hand poking out of the top, waving."""
    rng = random.Random(31)
    cols = ("#fbbf24", "#f59e0b", "#fcd34d", "#eab308")
    for _ in range(900):
        r = rng.random() ** 0.6 * 4.4
        a = rng.uniform(0, 6.283)
        x, y = r * math.cos(a), r * math.sin(a) * 0.8
        zmax = 6.0 * (1 - (r / 4.6) ** 1.6)
        z = rng.uniform(0.15, max(0.3, zmax))
        k.box((0.22, 0.22, 1.5), (x, y, z), rng.choice(cols),
              rot=(rng.uniform(-80, 80), rng.uniform(-80, 80), rng.uniform(0, 180)), rough=0.6, bevel=0.03)
    k.sphere(3.0, (0, 0, 0.6), "#eab308", scale=(1.15, 0.95, 1.2), rough=0.8)                    # dense core
    for i, (x, y) in enumerate(((-3.2, 2.2), (3.4, 1.8))):                                        # spilled fry boxes
        k.box((0.9, 0.7, 1.0), (x, y, 0.5), "#dc2626", rot=(0, 0, 15 * (i * 2 - 1)), bevel=0.05)
    k.box((0.5, 0.5, 1.4), (0.6, 0.3, 6.1), "#2563eb", rot=(0, -15, 0), bevel=0.05)               # sleeve
    k.box((0.5, 0.5, 0.55), (0.8, 0.3, 7.0), "#f5c89a", rot=(0, -15, 0), bevel=0.08)              # hand


def pizza_plate(k):
    """A paper plate with one big slice of pepperoni pizza (hand-holdable)."""
    k.cyl(0.7, 0.06, (0, 0, 0.03), "#f8fafc", r2=0.55, sides=24, rough=0.6, bevel=0.02)
    me_pts = ((-0.45, 0.5), (0.45, 0.5), (0.0, -0.55))
    k.box((0.95, 0.2, 0.12), (0, 0.48, 0.12), "#d97706", bevel=0.05)                             # crust
    for i in range(5):
        w = 0.85 * (1 - i / 5.2)
        k.box((w, 0.2, 0.06), (0, 0.33 - i * 0.2, 0.09), "#fcd34d", bevel=0.01)                  # cheese wedge
    for x, y in ((-0.18, 0.25), (0.17, 0.18), (0.0, -0.1), (-0.05, 0.35)):
        k.cyl(0.08, 0.03, (x, y, 0.13), "#b91c1c", sides=12, bevel=0.0)

def _switch(k, on):
    """Wall light switch, bigger than life, facing +y (put it against a back wall; z = its centre)."""
    k.box((1.1, 0.12, 1.6), (0, 0, 0), "#f8fafc", bevel=0.06)
    k.box((0.36, 0.1, 0.66), (0, 0.06, 0), "#cbd5e1", bevel=0.02)
    k.box((0.24, 0.42, 0.3), (0, 0.2, 0.16 if on else -0.16), "#facc15" if on else "#94a3b8",
          rot=(28 if on else -28, 0, 0), bevel=0.03)
    for z in (-0.6, 0.6):
        k.cyl(0.06, 0.04, (0, 0.07, z), "#94a3b8", rot=(90, 0, 0), sides=10, bevel=0.0)


def light_switch(k):
    """A light switch, ON (toggle up)."""
    _switch(k, True)


def light_switch_off(k):
    """The same light switch, OFF (toggle down)."""
    _switch(k, False)


def shadow_pool(k):
    """A kid-shaped shadow lying flat on the floor: feet at the origin, head toward the camera (+y), about 4 long."""
    c = "#0c0918"
    for sx in (-1, 1):
        k.box((0.72, 1.5, 0.03), (sx * 0.4, 0.7, 0.03), c, bevel=0.0)
        k.box((0.55, 1.5, 0.03), (sx * 1.1, 2.1, 0.03), c, bevel=0.0)
    k.box((1.6, 1.7, 0.03), (0, 2.1, 0.03), c, bevel=0.0)
    k.cyl(0.72, 0.03, (0, 3.5, 0.03), c, sides=28, bevel=0.0)


def window_sun(k):
    """A smiling-bright morning sun disc for a window (faces +y)."""
    k.cyl(1.0, 0.06, (0, 0, 0), "#fde047", rot=(90, 0, 0), sides=32, emit=2.2, bevel=0.0)
    for i in range(10):
        a = math.radians(i * 36)
        k.box((0.5, 0.05, 0.16), (1.4 * math.cos(a), 0, 1.4 * math.sin(a)), "#fbbf24", rot=(0, -i * 36, 0), emit=2.0, bevel=0.0)


def _apple(k, skin="#dc2626", r=0.5, emit=0.0):
    """Apple standing on z = 0, facing +y."""
    k.sphere(r, (0, 0, r * 0.95), skin, scale=(1.05, 1.05, 0.95), rough=0.25, emit=emit)
    for sx in (-1, 1):
        k.sphere(r * 0.62, (sx * r * 0.4, 0, r * 1.32), skin, rough=0.25, emit=emit)                # shoulders
    k.cyl(0.05 * r * 2, 0.5 * r * 1.3, (0, 0, r * 2.05), "#6b3f1d", rot=(0, 12, 0), sides=10, bevel=0.0)   # stem
    k.sphere(r * 0.34, (r * 0.36, 0, r * 2.15), "#4ade80", scale=(1.2, 0.5, 0.35))                  # leaf


def apple(k):
    """One completely normal red apple (hand-holdable)."""
    _apple(k)


def apple_bitten(k):
    """The same apple with one bite out of the front."""
    _apple(k)
    for x, z, r in ((0.0, 0.52, 0.25), (-0.19, 0.6, 0.18), (0.19, 0.6, 0.18), (0.0, 0.7, 0.18)):
        k.sphere(r, (x, 0.42, z), "#fff3c4", scale=(1, 0.62, 1), rough=0.6)
    for sx in (-1, 1):
        k.sphere(0.045, (sx * 0.06, 0.6, 0.55), "#5b3417", scale=(0.7, 0.5, 1.2))


def apple_alive(k):
    """An apple that is very much alive: big eyes, huge grin, little arms and legs."""
    _apple(k, r=1.0)
    for sx in (-1, 1):
        k.sphere(0.3, (sx * 0.36, 0.92, 1.3), "#ffffff", scale=(1, 0.5, 1.15), rough=0.2)
        k.sphere(0.13, (sx * 0.3, 1.08, 1.3), "#0b0b12", scale=(1, 0.5, 1))
        k.box((0.55, 0.1, 0.12), (sx * 0.38, 1.02, 1.72), "#3b0a0a", rot=(0, sx * 18, 0), bevel=0.02)
        k.cyl(0.09, 1.0, (sx * 1.35, 0.1, 1.35), "#3b2314", rot=(0, sx * 50, 0), sides=10)           # arms up
        k.sphere(0.2, (sx * 1.75, 0.1, 1.68), "#ffffff")
    k.box((0.95, 0.12, 0.34), (0, 1.0, 0.72), "#2a0505", bevel=0.1)
    for i in range(5):
        k.box((0.14, 0.1, 0.14), (-0.32 + i * 0.16, 1.06, 0.82), "#ffffff", bevel=0.02)


def apple_cursed(k):
    """A cursed apple: glowing purple skin, evil green slit eyes, floating skull-black thorns."""
    _apple(k, skin="#7c3aed", r=1.0, emit=0.7)
    for sx in (-1, 1):
        k.box((0.5, 0.12, 0.2), (sx * 0.36, 1.03, 1.25), "#4ade80", rot=(0, -sx * 24, 0), emit=1.1, bevel=0.04)
    for i in range(6):
        k.box((0.07, 0.1, 0.27), (-0.4 + i * 0.16, 1.02, 0.72), "#4ade80", rot=(0, 38 if i % 2 else -38, 0), emit=1.1, bevel=0.0)
    for i in range(9):
        a = math.radians(i * 40)
        k.cyl(0.13, 0.5, (1.35 * math.cos(a), 0, 1.0 + 1.35 * math.sin(a)), "#1e1033", rot=(0, 90 - i * 40, 0), r2=0.0, sides=8, bevel=0.0)


def _sheet(k, x, z, rot, n, y=0.0):
    k.box((1.35, 0.04, 1.9), (x, y, z), "#fffdf5", rot=(0, rot, 0), rough=0.85, bevel=0.0)
    for side in (1, -1):
        for i in range(7):
            w = 1.0 if i % 3 else 0.7
            k.box((w, 0.02, 0.07), (x + math.sin(math.radians(rot)) * (0.62 - i * 0.2), y + side * 0.03, z + 0.62 - i * 0.2),
                  "#1d4ed8" if i else "#dc2626", rot=(0, rot, 0), bevel=0.0)


def order_pages(k):
    """Three fanned sheets of handwriting, held up in the fist (reads from both sides)."""
    for i, (x, r) in enumerate(((-0.45, -14), (0.45, 14), (0, 0))):
        _sheet(k, x, 1.0, r, i, y=0.05 * i)


def order_three(k):
    """The whole order: three big sheets side by side with red page marks, facing +y (z = the bottom edge)."""
    for i in range(3):
        _sheet(k, (1 - i) * 1.6, 1.0, (4, -3, 5)[i], i)


def cookie_giant(k):
    """A cookie taller than a kid, standing on its edge and facing +y."""
    k.cyl(3.4, 0.8, (0, 0, 3.4), "#c98a4b", rot=(90, 0, 0), sides=36, bevel=0.2)
    rng = random.Random(5)
    for i in range(17):
        a, d = i * 2.4, 3.0 * math.sqrt((i + 0.5) / 17)
        k.sphere(rng.uniform(0.28, 0.42), (d * math.cos(a), 0.42, 3.4 + d * math.sin(a)), "#3b2314", scale=(1, 0.5, 1))


def hairnet(k):
    """An empty hairnet, held up by its elastic band (hand-holdable)."""
    c = "#eaf2ff"
    k.torus(0.85, 0.07, (0, 0, 0.25), c)
    for i in range(1, 4):
        a = math.radians(i * 22)
        k.torus(0.85 * math.cos(a), 0.022, (0, 0, 0.25 + 0.8 * math.sin(a)), c, ring=6)
    for i in range(9):
        a = math.pi * i / 9
        for j in range(12):
            e0, e1 = math.pi * j / 12, math.pi * (j + 1) / 12
            p0 = (0.85 * math.cos(e0), 0.25 + 0.8 * math.sin(e0))
            p1 = (0.85 * math.cos(e1), 0.25 + 0.8 * math.sin(e1))
            mx, mz = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            tilt = math.degrees(math.atan2(p1[0] - p0[0], p1[1] - p0[1]))
            k.cyl(0.022, L * 1.05, (mx * math.cos(a), mx * math.sin(a), mz), c, rot=(0, tilt, math.degrees(a)), sides=6, bevel=0.0)


# ------------------------------------------------------------------ lunch lady 3 props (2026-12-28)

def tray_plain(k):
    """An empty orange lunch tray."""
    k.box((3.0, 1.7, 0.12), (0, 0, 0.06), "#ff7a59", bevel=0.05)
    for sy in (-1, 1):
        k.box((3.0, 0.1, 0.24), (0, sy * 0.82, 0.14), "#e8663f", bevel=0.03)
    for sx in (-1, 1):
        k.box((0.1, 1.7, 0.24), (sx * 1.46, 0, 0.14), "#e8663f", bevel=0.03)


def hot_pup(k):
    """A real, very hot dog: a sweaty dachshund in a bun, tongue out, on a lunch tray. Faces +y, body along x."""
    tray_plain(k)
    fur, dark = "#9a4f22", "#5b2c12"
    for y, z, r in ((-0.42, 0.52, 0), (0.42, 0.42, 0)):                                       # bun halves
        k.cyl(0.36, 2.0, (0.25, y, z), "#e9b872", rot=(0, 90, 0), sides=20, bevel=0.0)
        for sx in (-1, 1):
            k.sphere(0.36, (0.25 + sx, y, z), "#e9b872")
    k.cyl(0.42, 2.0, (0.25, 0, 0.82), fur, rot=(0, 90, 0), sides=20, bevel=0.0)                # long body
    k.sphere(0.42, (1.25, 0, 0.82), fur)
    k.cyl(0.08, 0.7, (1.75, 0, 1.15), fur, rot=(0, 40, 0), r2=0.03, sides=10, bevel=0.0)       # tail
    for i in range(9):                                                                           # mustard squiggle
        k.box((0.3, 0.1, 0.08), (-0.55 + i * 0.2, 0.12, 1.22), "#facc15", rot=(0, 0, 45 if i % 2 else -45), bevel=0.02)
    hx = -0.95
    k.sphere(0.56, (hx, 0.15, 1.35), fur)                                                        # head, looks at us
    k.sphere(0.34, (hx, 0.66, 1.2), "#c98a5a", scale=(1, 1.1, 0.75))                             # snout
    k.sphere(0.13, (hx, 1.02, 1.32), "#0b0b12")
    for sx in (-1, 1):
        k.sphere(0.3, (hx + sx * 0.56, 0.1, 1.15), dark, scale=(0.5, 0.8, 1.5))                  # floppy ears
        k.sphere(0.17, (hx + sx * 0.23, 0.6, 1.56), "#ffffff", scale=(1, 0.6, 1.1), rough=0.2)
        k.sphere(0.08, (hx + sx * 0.21, 0.7, 1.55), "#0b0b12")
        k.box((0.24, 0.08, 0.06), (hx + sx * 0.24, 0.62, 1.8), dark, rot=(0, sx * 20, 0), bevel=0.01)
    k.box((0.24, 0.12, 0.46), (hx, 0.92, 0.88), "#fb7185", rot=(-12, 0, 0), bevel=0.05)          # tongue
    for x, y, z in ((-1.5, 0.4, 1.75), (-0.42, 0.55, 1.72), (-1.36, 0.6, 1.32), (-0.55, 0.62, 1.2), (0.3, 0.42, 1.1), (0.9, 0.42, 1.0)):
        k.sphere(0.1, (x, y, z), "#7dd3fc", scale=(0.8, 0.8, 1.35), rough=0.1, emit=0.4)         # sweat drops


def fan_desk(k):
    """A chunky desk fan, facing +y."""
    k.cyl(0.6, 0.16, (0, 0, 0.08), "#1d4ed8")
    k.cyl(0.1, 1.0, (0, -0.1, 0.6), "#94a3b8")
    k.cyl(0.24, 0.5, (0, -0.15, 1.6), "#1d4ed8", rot=(90, 0, 0))
    for i in range(4):
        k.box((0.36, 0.05, 0.8), (0.42 * math.sin(math.radians(i * 90)), 0.12, 1.6 + 0.42 * math.cos(math.radians(i * 90))),
              "#7dd3fc", rot=(0, i * 90, 12), bevel=0.02)
    k.cyl(0.16, 0.14, (0, 0.18, 1.6), "#facc15", rot=(90, 0, 0))
    for r in (0.95, 0.6):
        k.torus(r, 0.05, (0, 0.24, 1.6), "#e2e8f0", rot=(90, 0, 0))


def heap_fries(k):
    """Bury layer 1: a knee-high heap of fries (kid stands in the middle)."""
    rng = random.Random(41)
    cols = ("#fbbf24", "#f59e0b", "#fcd34d", "#eab308")
    k.sphere(3.3, (0, 0, 0), "#eab308", scale=(1.15, 0.8, 0.5), rough=0.8)
    for _ in range(420):
        a, r = rng.uniform(0, 6.283), rng.random() ** 0.5
        k.box((0.22, 0.22, 1.4), (3.8 * r * math.cos(a), 2.7 * r * math.sin(a), max(0.15, 1.75 * (1 - r ** 2.2)) + rng.uniform(-0.1, 0.15)),
              rng.choice(cols), rot=(rng.uniform(-80, 80), rng.uniform(-80, 80), rng.uniform(0, 180)), rough=0.6, bevel=0.03)


def heap_pizza(k):
    """Bury layer 2: whole pizzas piled up to the chest."""
    rng = random.Random(42)
    for i in range(22):
        lv = i // 8
        a = i * 0.785 + lv * 0.4
        R = (2.0, 1.75, 1.5)[lv]
        x, y, z = R * 1.15 * math.cos(a), R * 0.8 * math.sin(a), 1.65 + lv * 0.52 + rng.uniform(-0.08, 0.08)
        tx, ty = (28 * math.sin(a) * -1) + rng.uniform(-8, 8), 28 * math.cos(a) + rng.uniform(-8, 8)
        rt = bpy.data.objects.new("pz", None); bpy.context.scene.collection.objects.link(rt)
        rt.parent = k.root; rt.location = (x, y, z); rt.rotation_euler = (math.radians(tx), math.radians(ty), a)
        parts = [k.cyl(0.95, 0.16, (0, 0, 0), "#d97706", sides=24, bevel=0.04), k.cyl(0.8, 0.05, (0, 0, 0.1), "#fcd34d", sides=24, bevel=0.0)]
        parts += [k.cyl(0.16, 0.04, (0.5 * math.cos(q * 1.257), 0.5 * math.sin(q * 1.257), 0.14), "#b91c1c", sides=12, bevel=0.0) for q in range(5)]
        for o in parts:
            o.parent = rt


def heap_trays(k):
    """Bury layer 3: dirty lunch trays stacked up to the chin."""
    rng = random.Random(43)
    for i in range(13):
        a = i * 2.4
        rt = bpy.data.objects.new("tr", None); bpy.context.scene.collection.objects.link(rt)
        rt.parent = k.root
        rt.location = (1.5 * math.cos(a) * 1.1, 1.35 * math.sin(a), 3.15 + (i // 5) * 0.3)
        rt.rotation_euler = (math.radians(-30 * math.sin(a) + rng.uniform(-8, 8)), math.radians(30 * math.cos(a) + rng.uniform(-8, 8)), a + 1.57)
        ps = [k.box((1.9, 1.3, 0.1), (0, 0, 0), ("#ff7a59", "#4f9ddb", "#e8663f")[i % 3], bevel=0.05)]
        for c in ("#7c5a2b", "#84a83a", "#b91c1c", "#7c5a2b"):
            ps.append(k.sphere(rng.uniform(0.16, 0.3), (rng.uniform(-0.7, 0.7), rng.uniform(-0.4, 0.4), 0.06), c, scale=(1.3, 1, 0.3)))
        for o in ps:
            o.parent = rt


def floor_slab(k):
    """The last square of school floor, floating in white space (top at z = 0)."""
    for i in range(4):
        for j in range(3):
            k.box((2.0, 2.0, 0.5), (-3 + i * 2, -2 + j * 2, -0.25), "#f6efe2" if (i + j) % 2 else "#f2b880", bevel=0.03)


# ---- called_it props: kids turned into what they were called (2026-12-28). Real hair/hats + real faces on props.
def _worn(k, avatar, at, scale, rot=(0, 0, 0), zmin=-9.0, only=None):
    """Put an avatar's real hat / hair on a prop: `at` = where the head's centre would be (a head is 1.2 wide)."""
    import json
    import os
    import rbx_import as RI
    d = os.path.join(S.ROOT, "assets", "avatars_classic", avatar)
    for a in json.load(open(os.path.join(d, "avatar.json")))["accessories"]:
        if a["part"] != "Head" or (only and only not in a["name"]):
            continue
        g = dict(a, faces=[f for f in a["faces"] if min(a["verts"][i][1] for i in f) >= zmin])
        ob = RI.make_mesh("worn_" + avatar, g, RI.accessory_material("worn_" + avatar, os.path.join(d, a["texture"]), a["tint"]),
                          bpy.context.scene.collection)
        ob.parent = k.root
        ob.location = at
        ob.scale = scale if isinstance(scale, tuple) else (scale,) * 3
        ob.rotation_euler = tuple(math.radians(v) for v in rot)


def _decal(k, face, c, r, w, flat=False, dz=0.0, turn=0.0):
    """A character face (assets/generated/faces) wrapped onto the +y side of an ellipsoid (centre c, radii r)."""
    import os
    n, vs, fs = 14, [], []
    ct, st = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    for i in range(n + 1):
        for j in range(n + 1):
            x, z = w * (i / n - 0.5), w * (j / n - 0.5) + dz
            u = min(0.93, (x / r[0]) ** 2 + (z / r[2]) ** 2)
            y = r[1] + 0.03 if flat else r[1] * math.sqrt(1 - u) + 0.05
            vs.append((c[0] + x * ct - y * st, c[1] + x * st + y * ct, c[2] + z))
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            fs.append((a, a + n + 1, a + n + 2, a + 1))
    me = bpy.data.meshes.new("decal")
    me.from_pydata(vs, [], fs)
    uv = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        i, j = divmod(lp.vertex_index, n + 1)
        uv.data[lp.index].uv = (1 - i / n, j / n)
    for p in me.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new("decal_" + face)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.6
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(S.ROOT, "assets", "generated", "faces", face + ".png"), check_existing=True)
    t.extension = "CLIP"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    for attr, val in (("surface_render_method", "DITHERED"), ("blend_method", "HASHED")):
        try:
            setattr(m, attr, val)
        except Exception:
            pass
    me.materials.append(m)
    ob = bpy.data.objects.new("decal", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.visible_shadow = False


def _cookie_kid(k, face):
    k.cyl(1.5, 0.5, (0, 0, 1.5), "#c98a4b", rot=(90, 0, 0), sides=36, bevel=0.14)
    rng = random.Random(8)
    for i in range(15):
        a = i * 2.4
        k.sphere(rng.uniform(0.13, 0.2), (1.3 * math.cos(a), 0.26, 1.5 + 1.3 * math.sin(a)), "#3b2314", scale=(1, 0.5, 1))
    _decal(k, face, (0, 0, 1.45), (1.5, 0.26, 1.5), 1.9, flat=True)
    for sx in (-1, 1):
        k.torus(0.4, 0.045, (sx * 0.31, 0.42, 1.52), "#1d4ed8", rot=(90, 0, 0))                    # smart glasses
    k.cyl(0.62, 0.3, (0, 0, 3.05), "#1f2937", sides=20)                                            # graduation cap
    k.box((1.9, 1.9, 0.1), (0, 0, 3.25), "#1f2937", rot=(14, 0, 20))
    k.box((0.07, 0.07, 0.8), (0.95, 0.5, 2.95), "#facc15", bevel=0.0)


def _potato_kid(k, face):
    k.sphere(1.0, (0, 0, 1.45), "#c79a5b", scale=(1.22, 0.95, 1.4), rough=0.85)
    k.sphere(0.8, (0.35, 0, 0.95), "#c79a5b", scale=(1.25, 0.95, 1.1), rough=0.85)
    for x, z in ((-0.85, 0.75), (0.9, 0.55), (0.2, 0.4), (-0.4, 0.5), (1.05, 1.3)):
        k.sphere(0.1, (x, 0.95 * math.sqrt(max(0.05, 1 - (x / 1.25) ** 2 - ((z - 1.45) / 1.45) ** 2)), z), "#8a6231", scale=(1.3, 0.6, 0.8))
    _decal(k, face, (0, 0, 1.45), (1.22, 0.97, 1.4), 1.75, dz=0.2)
    _worn(k, "theo", (0, 0, 2.05), (1.45, 1.3, 1.2), zmin=-0.25, only="hair")
    for sx in (-1, 1):
        k.box((0.28, 0.45, 0.35), (sx * 0.5, 0.35, 0.12), "#a87a41", bevel=0.08)


def _gourd(k, face, turn=0.0, c=1.6):
    """Mia as a pumpkin: ribs, stem, her hair and face. Centre at z = c."""
    for i in range(12):
        a = math.radians(i * 30 + 15)
        k.sphere(1.0, (0.62 * math.cos(a), 0.62 * math.sin(a), c), "#f97316" if i % 2 else "#fb8424", scale=(0.95, 0.95, 1.52), rough=0.45)
    k.cyl(0.24, 0.8, (0, -0.05, c + 1.75), "#4d7c0f", r2=0.16, rot=(8, 10, 0), sides=10)
    k.sphere(0.4, (0.5, 0.1, c + 1.55), "#65a30d", scale=(1.3, 0.8, 0.2))
    _decal(k, face, (0, 0, c), (1.56, 1.56, 1.52), 2.0, turn=turn)
    _worn(k, "mia", (0, 0, c + 0.55), (2.3, 2.3, 1.5), rot=(0, 0, turn), zmin=-0.75)


def _pumpkin_kid(k, face):
    _gourd(k, face)


def _wheel_kid(k, face):
    """The same pumpkin, centre at the origin and face on +x: with yaw 90, `pitch` rolls it sideways like a wheel."""
    _gourd(k, face, turn=-90.0, c=0.0)


def _chicken_kid(k, face):
    w = "#f8fafc"
    k.sphere(1.05, (0, -0.15, 1.35), w, scale=(1, 1.15, 0.9))
    k.sphere(0.8, (0, 0.35, 2.55), w, scale=(1, 0.95, 1))
    for i in range(3):
        k.sphere(0.34, (0, -1.25 - 0.1 * i, 1.75 + 0.28 * i), w, scale=(0.5, 0.7, 1.4))
    for sx in (-1, 1):
        k.sphere(0.6, (sx * 1.0, -0.1, 1.45), "#e2e8f0", scale=(0.35, 1.1, 0.8))
        k.cyl(0.09, 0.6, (sx * 0.42, 0.05, 0.3), "#f59e0b", sides=10)
        k.box((0.5, 0.65, 0.1), (sx * 0.42, 0.25, 0.05), "#f59e0b")
    _decal(k, face, (0, 0.35, 2.55), (0.8, 0.78, 0.8), 1.15, dz=0.02)
    k.cyl(0.2, 0.5, (0, 1.32, 2.42), "#f59e0b", rot=(-90, 0, 0), r2=0.02, sides=12, bevel=0.0)       # beak
    k.sphere(0.17, (0, 1.12, 2.1), "#dc2626", scale=(0.8, 0.7, 1.3))
    _worn(k, "ben", (0, 0.35, 2.6), 1.3, zmin=-0.28)
    for i, y in enumerate((0.75, 0.4, 0.05)):
        k.sphere(0.26, (0, y, 3.75 + (0.1 if i == 1 else 0)), "#dc2626", scale=(0.5, 0.8, 1.2))      # comb


def _shrimp_kid(k, face):
    """Andy as a shrimp: big face, beanie, curled pink body."""
    cols = ("#fb8a72", "#ffb09c")
    for i in range(8):
        a = math.radians(70 - i * 34)
        r = 0.62 - i * 0.05
        k.sphere(r, (0.62 + 0.78 * math.cos(a) - 0.1, -0.1, 1.0 + 0.8 * math.sin(a)), cols[i % 2], scale=(1, 0.9, 1), rough=0.35)
    for sx in (-1, 0, 1):
        k.box((0.24, 0.14, 0.62), (-0.42 + sx * 0.2, -0.1, 0.62 - abs(sx) * 0.08), "#f43f5e", rot=(0, 180 + sx * 32, 0), bevel=0.04)
    k.sphere(0.85, (0, 0.1, 1.95), cols[0], scale=(1, 0.95, 0.95), rough=0.35)
    _decal(k, face, (0, 0.1, 1.95), (0.85, 0.82, 0.82), 1.25, dz=-0.04)
    _worn(k, "red", (0, 0.1, 2.0), 1.32, zmin=-0.2)
    for sx in (-1, 1):
        k.cyl(0.035, 1.3, (sx * 1.05, 0.5, 2.3), "#e11d48", rot=(-15, sx * 55, 0), sides=6, bevel=0.0)  # feelers
        k.cyl(0.07, 0.5, (sx * 0.85, 0.35, 1.25), "#fb8a72", rot=(0, sx * 120, 0), sides=8, bevel=0.0)  # tiny arms


def _world_kid(k, face):
    """Andy as the whole world: a globe with his face and beanie."""
    R, c = 1.7, 1.7
    k.sphere(R, (0, 0, c), "#2f8fe6", rough=0.35)
    rng = random.Random(12)
    for az, el, r in ((52, 30, 0.75), (66, -8, 0.62), (48, -36, 0.7), (-54, 22, 0.7), (-64, -14, 0.75), (-45, -42, 0.6), (0, -52, 0.62),
                      (110, 10, 0.9), (-115, 5, 0.95), (170, 20, 1.0), (180, -30, 0.8)):
        for _ in range(4):
            a, e = math.radians(az + rng.uniform(-11, 11)), math.radians(el + rng.uniform(-11, 11))
            n = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
            q = r * rng.uniform(0.55, 0.8)
            k.sphere(q, tuple(v * (R + 0.045 - q * 0.985) + (c if i == 2 else 0) for i, v in enumerate(n)), "#46b34a", rough=0.7)
    _decal(k, face, (0, 0, c), (R + 0.03, R + 0.03, R + 0.03), 2.1, dz=0.05)
    _worn(k, "red", (0, 0, c + 0.55), (2.5, 2.35, 1.75), zmin=0.0)


KIDS = {"kid_%s_%s" % (n, f): (lambda k, fn=fn, f=f: fn(k, f)) for n, fn, fs in (
    ("cookie", _cookie_kid, "shock"), ("potato", _potato_kid, "shock"), ("pumpkin", _pumpkin_kid, "shock joy"), ("wheel", _wheel_kid, "dizzy joy"),
    ("chicken", _chicken_kid, "shock"), ("shrimp", _shrimp_kid, "shock scream sad grin"), ("world", _world_kid, "shock furious talk"))
    for f in fs.split()}


def _egg_big(k):
    """A fresh egg."""
    k.sphere(0.5, (0, 0, 0.62), "#fff4df", scale=(1, 1, 1.28), rough=0.3)


def _fishbowl(k):
    """A round goldfish bowl with water, gravel and a little castle (see-through)."""
    k.cyl(1.0, 0.14, (0, 0, 0.07), "#94a3b8")
    gl = k.sphere(1.62, (0, 0, 1.4), "#e8f7ff", scale=(1, 1, 0.86))
    gl.data.materials[0] = _glass(0.1)
    wt = k.sphere(1.52, (0, 0, 1.36), "#38bdf8", scale=(1, 1, 0.8))
    m = S.mat("prop_bowl_water", "#38bdf8", 0.05, 0.0, 0.8)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.2
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try:
            setattr(m, attr, val)
        except Exception:
            pass
    wt.data.materials[0] = m
    k.torus(1.0, 0.08, (0, 0, 2.55), "#dff3ff")
    rng = random.Random(4)
    for _ in range(40):
        a, r = rng.uniform(0, 6.283), rng.random() ** 0.5
        k.sphere(0.12, (1.0 * r * math.cos(a), 1.0 * r * math.sin(a), 0.3), rng.choice(("#f472b6", "#facc15", "#a78bfa")))


def _splash_drops(k):
    """A crown of water flying up."""
    rng = random.Random(6)
    for i in range(34):
        a, h = rng.uniform(0, 6.283), rng.uniform(0.2, 3.2)
        r = 0.9 + 0.45 * h + rng.uniform(-0.2, 0.2)
        k.sphere(rng.uniform(0.1, 0.24), (r * math.cos(a), r * math.sin(a) * 0.7, h), "#7dd3fc", scale=(0.85, 0.85, 1.4), rough=0.1, emit=0.35)


def _headphones(k):
    """Big blue headphones (hand-holdable)."""
    for i in range(16):
        a0, a1 = math.pi * i / 16, math.pi * (i + 1) / 16
        am = (a0 + a1) / 2
        k.cyl(0.09, 0.21, (0.85 * math.cos(am), 0, 0.5 + 1.1 * math.sin(am)), "#0ea5e9", rot=(0, -math.degrees(am), 0), sides=10, bevel=0.0)
    for sx in (-1, 1):
        k.sphere(0.4, (sx * 0.82, 0, 0.45), "#0ea5e9", scale=(0.55, 1, 1))
        k.sphere(0.22, (sx * 1.02, 0, 0.45), "#ffffff", scale=(0.5, 1, 1))


def _star_field(k):
    """A wall of stars (put it far behind)."""
    rng = random.Random(9)
    for _ in range(150):
        k.sphere(rng.choice((0.1, 0.14, 0.24)), (rng.uniform(-30, 30), rng.uniform(-1, 1), rng.uniform(-30, 30)), "#fef9c3", emit=2.5)


KIDS.update(egg_big=_egg_big, fishbowl=_fishbowl, splash_drops=_splash_drops, headphones=_headphones, star_field=_star_field)


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "school_desk controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "cake balloons candy_pile candy_mound candy_scatter candy_bag broccoli_pile lollipop crayon_broken swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "pudding pudding_cups homework_stack school_bell statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon car_keys alarm_clock umbrella gingerbread tv_news xmas_lights present present_green present_blue present_big present_pile snow_globe snow_globe_shaken snow_globe_cousin snow_globe_giant wall_shelf side_table elf_doll elf_doll_jake elf_doll_andy elf_doll_falling cookie_plate cookie_plate_empty crumbs_floor chimney fries_mountain pizza_plate light_switch light_switch_off shadow_pool window_sun apple apple_bitten apple_alive apple_cursed order_pages order_three cookie_giant hairnet tray_plain hot_pup fan_desk heap_fries heap_pizza heap_trays floor_slab").split()}

BUILDERS.update(KIDS)


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
