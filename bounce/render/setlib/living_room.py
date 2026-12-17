"""living_room: a cosy Christmas living room (saved set; metadata in living_room.json). Presents video, 2026-12-17.

Big decorated tree on screen-left (x -8, y -8; presents at its foot), brick fireplace with stockings in the back
middle (x 3), a red couch on screen-right (x 12), snowy night windows, a garland of lights. Indoor: walls and the
ceiling are cutaways. Stand people in front (y -2..6); "under the tree" is around (-8, -4).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -18.0, 18.0, -13.0, 11.0, 12.0
    planks = _noise_mat("lr_planks", "#9a5f35", "#87512b", scale=6.0, rough=0.5, bump=0.1, detail=2)
    plane("lr_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, planks)
    wall, wain = mat("lr_wall", "#2f6b4f", 0.8), mat("lr_wain", "#f3e6cf", 0.6)
    trim = mat("trim", "#fff8ec", 0.5)
    night = emit_mat("lr_window", "#9fc3ff", 1.0)
    snow = mat("lr_snow", "#ffffff", 0.8)
    bulbs = [emit_mat("lr_bulb%d" % i, c, 6.0) for i, c in enumerate(("#ef4444", "#22c55e", "#facc15", "#3b82f6"))]

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 2.0), (size[0], size[1], 4.0), wain)
        B.box((cx, cy, 4.0 + (H - 4.0) / 2), (size[0], size[1], H - 4.0), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        for x in (-14.0, 11.0):                                   # snowy night windows
            B.box((x, Y0 + 0.3, 6.5), (5.0, 0.2, 5.0), trim)
            B.box((x, Y0 + 0.42, 6.5), (4.4, 0.1, 4.4), night)
            B.box((x, Y0 + 0.5, 6.5), (0.2, 0.1, 4.4), trim)
            B.box((x, Y0 + 0.5, 4.5), (4.4, 0.15, 0.5), snow)
        brick = mat("brick", "#b4532a", 0.8)                      # fireplace
        B.box((3.0, Y0 + 1.0, 3.2), (7.0, 2.0, 6.4), brick)
        B.box((3.0, Y0 + 2.05, 2.0), (3.6, 0.2, 3.0), mat("hearth_dark", "#1b0f0a", 0.9))
        B.box((3.0, Y0 + 2.0, 1.0), (2.4, 0.3, 0.6), emit_mat("fire", "#ff8a1f", 5.0))
        B.box((3.0, Y0 + 1.3, 6.6), (8.0, 2.8, 0.4), mat("mantel", "#5b3a1e", 0.6))
        cols = ("#dc2626", "#16a34a", "#dc2626", "#16a34a")
        for i, x in enumerate((0.4, 2.1, 3.9, 5.6)):              # stockings
            m = mat("stock%d" % i, cols[i], 0.7)
            B.box((x, Y0 + 2.75, 5.5), (0.8, 0.3, 1.6), m)
            B.box((x + 0.3, Y0 + 2.75, 4.75), (1.2, 0.3, 0.5), m)
            B.box((x, Y0 + 2.8, 6.25), (0.9, 0.32, 0.35), snow)
        for k in range(48):                                       # garland of lights along the top
            x = X0 + 1 + k * (X1 - X0 - 2) / 47
            z = 10.6 - 0.6 * abs(math.sin(k * 0.45))
            B.box((x, Y0 + 0.4, z), (0.5, 0.3, 0.5), mat("garland", "#166534", 0.8))
            B.box((x, Y0 + 0.55, z - 0.3), (0.25, 0.2, 0.3), bulbs[k % 4])

    wall_group("lr_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("lr_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("lr_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0))
    wall_group("lr_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))
    T = Batch("lr_furniture")
    red, cush = mat("couch", "#b91c1c", 0.7), mat("cushion", "#dc2626", 0.7)
    T.box((12.5, -9.5, 1.0), (8.0, 3.2, 2.0), red)                # couch
    T.box((12.5, -10.8, 2.6), (8.0, 0.8, 3.2), red)
    for x in (8.8, 16.2):
        T.box((x, -9.5, 1.6), (0.8, 3.2, 3.2), red)
    for x in (10.6, 14.4):
        T.box((x, -9.2, 2.15), (3.6, 2.6, 0.4), cush)
    T.box((-6.0, -2.0, 0.03), (12.0, 7.0, 0.06), mat("rug", "#7f1d1d", 0.9))    # rug
    T.box((-6.0, -2.0, 0.05), (11.0, 6.0, 0.06), mat("rug_in", "#b45309", 0.9))
    T.build()
    K.place("16638069675", (-8.0, -8.5, 0.0), yaw=0, scale=0.26)               # the Christmas tree
    K.place("112611696733811", (-8.0, -5.6, 0.0), yaw=0, scale=0.32)           # presents under it
    S.point((-8.0, -6.0, 6.0), "#ffd9a0", 300.0, 1.0)
    S.point((3.0, -10.0, 2.0), "#ff9a3c", 250.0, 1.0)                          # fire glow
    C = Batch("lr_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("ceiling", "#fbf6ee", 0.8))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -2.0, H - 0.4), (8.0, 8.0), 1200.0, "#ffe8cc", shadow=True, square=True)
    K.area_light((0, Y0 + 1.0, 6.0), (30.0, 5.0), 400.0, "#ffd9a0", shadow=False, rot=(math.radians(90), 0, 0))
