"""classroom: a bright school classroom (saved set; metadata in classroom.json).

Green chalkboard on the back wall (y -11) with sums and an alphabet strip above it, a clock, the teacher's desk
(screen-right, behind the stage) with an apple and books, rows of student desks with chairs along both sides
(x +-9.5..13, out of the stage), windows on the left wall, posters and cubbies on the right. Indoor: every wall and
the ceiling are cutaways. Built for "Never LIE in This Town" (2026-12-05).
"""
import math
import random

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat

X0, X1, Y0, Y1, H = -16.0, 16.0, -11.0, 11.0, 11.5


def _student_desk(B, x, y, top, metal, seat):
    """Desk facing the board (-y), chair on its +y side."""
    B.box((x, y, 2.5), (2.6, 1.9, 0.22), top)
    for dx in (-1.1, 1.1):
        for dy in (-0.75, 0.75):
            B.box((x + dx, y + dy, 1.2), (0.16, 0.16, 2.4), metal)
    B.box((x, y + 1.9, 1.5), (1.7, 1.5, 0.2), seat)
    B.box((x, y + 2.6, 2.5), (1.7, 0.18, 1.8), seat)
    for dx in (-0.7, 0.7):
        for dy in (1.3, 2.5):
            B.box((x + dx, y + dy, 0.7), (0.14, 0.14, 1.4), metal)


def build(rng, lk):
    rng = random.Random(41)
    try:
        floor = _noise_mat("cl_floor", "#c9a27a", "#b8916a", scale=7.0, rough=0.45, bump=0.06)
    except Exception:
        floor = mat("cl_floor", "#c9a27a", 0.45)
    plane("cl_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    wall, low = mat("cl_wall", "#fff3d6", 0.8), mat("cl_low", "#3fa7d6", 0.6)
    trim = mat("cl_trim", "#ffffff", 0.5)
    sky = emit_mat("cl_window", "#cfeaff", 1.6)
    pcols = [mat("cl_poster%d" % i, c, 0.6) for i, c in enumerate(
        ("#ff5d5d", "#ffd23c", "#4fc3ff", "#7ee081", "#b48cff", "#ff9a3c"))]

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.6), (size[0], size[1], 3.2), low)
        B.box((cx, cy, 3.2 + (H - 3.2) / 2), (size[0], size[1], H - 3.2), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        wood = mat("cl_frame", "#8a5a33", 0.6)
        B.box((0.0, Y0 + 0.3, 6.4), (17.0, 0.3, 5.6), wood)                       # chalkboard frame
        B.box((0.0, Y0 + 0.45, 6.4), (16.2, 0.2, 4.9), mat("cl_board", "#1f5135", 0.85))
        B.box((0.0, Y0 + 0.7, 3.75), (16.4, 0.6, 0.18), wood)                      # chalk tray
        for i, c in enumerate(pcols):                                               # alphabet strip
            B.box((-7.5 + i * 3.0, Y0 + 0.3, 9.9), (2.6, 0.12, 1.1), c)
        B.box((11.5, Y0 + 0.35, 9.0), (1.7, 0.12, 1.7), mat("cl_clock", "#ffffff", 0.4))
        B.box((11.5, Y0 + 0.45, 9.25), (0.12, 0.05, 0.7), mat("cl_hand", "#111827", 0.5))
        B.box((11.75, Y0 + 0.45, 9.0), (0.5, 0.05, 0.12), mat("cl_hand", "#111827", 0.5))
        K.posters(B, rng, -15.0, -9.2, Y0 + 0.15, 4.5, 9.5, 1, pcols, every=(3.5, 4.5))

    def left(B):                                                                   # windows on x = X0
        for k in range(3):
            yy = -6.5 + k * 6.5
            B.box((X0 + 0.2, yy, 6.4), (0.15, 4.8, 4.6), trim)
            B.box((X0 + 0.3, yy, 6.4), (0.1, 4.2, 4.0), sky)
            B.box((X0 + 0.35, yy, 6.4), (0.1, 0.2, 4.0), trim)

    def right(B):                                                                  # cubbies + posters on x = X1
        cub = mat("cl_cubby", "#e0a458", 0.6)
        for k in range(5):
            B.box((X1 - 0.9, -6.0 + k * 3.0, 1.6), (1.6, 2.8, 3.0), cub)
            B.box((X1 - 1.6, -6.0 + k * 3.0, 1.6), (0.1, 2.2, 2.4), rng.choice(pcols))

    def right_posters(B):
        y = -8.0
        while y < 9.0:
            c = rng.choice(pcols)
            B.box((X1 - 0.1, y, rng.uniform(6.0, 8.0)), (0.08, rng.uniform(2.0, 2.8), rng.uniform(2.2, 3.0)), c)
            y += rng.uniform(4.0, 5.0)

    def front(B):
        K.posters(B, rng, X0 + 2, X1 - 2, Y1 - 0.15, 5.0, 9.5, -1, pcols, every=(5, 7))

    wall_group("cl_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("cl_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0), front)
    wall_group("cl_left", (X0 - 0.25, 0), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)
    wall_group("cl_right", (X1 + 0.25, 0), (0.5, Y1 - Y0), (X1 - 1.8, 0, 0), (-1, 0, 0),
               lambda B: (right(B), right_posters(B)))
    # chalk writing (text objects on the board, facing +y)
    for body, loc, size in (("2 + 2 = 4", (-4.0, Y0 + 0.6, 7.4), 1.0), ("ABC", (4.5, Y0 + 0.6, 7.4), 1.1),
                            ("NO LYING!", (0.0, Y0 + 0.6, 5.3), 1.0)):
        ob = K.text(body, loc, size, "#f8fafc", extrude=0.02)
        cutaway([ob], (0, Y0, 0), (0, 1, 0))
    # teacher's desk (screen-right, behind the stage) with an apple and books
    D = Batch("cl_tdesk")
    wood, dark = mat("cl_tdesk", "#9b6a3c", 0.6), mat("cl_tdesk_dark", "#6b4423", 0.6)
    D.box((9.5, -7.6, 3.0), (6.0, 2.8, 0.3), wood)
    D.box((9.5, -6.25, 1.5), (5.8, 0.2, 2.8), dark)
    for x in (6.7, 12.3):
        D.box((x, -7.6, 1.45), (0.4, 2.6, 2.9), dark)
    D.box((8.0, -7.4, 3.5), (0.7, 0.7, 0.7), mat("cl_apple", "#dc2626", 0.4))
    D.box((8.0, -7.4, 3.95), (0.1, 0.1, 0.3), mat("cl_stem", "#3f2a14", 0.6))
    for i, c in enumerate(("#2563eb", "#16a34a", "#f59e0b")):
        D.box((10.8, -7.6, 3.3 + i * 0.32), (1.8 - i * 0.15, 1.3, 0.3), mat("cl_book%d" % i, c, 0.6))
    D.build()
    # student desks along both sides, out of the stage
    B = Batch("cl_desks")
    top, metal = mat("cl_dtop", "#d9b382", 0.5), mat("cl_metal", "#94a3b8", 0.3)
    seats = [mat("cl_seat%d" % i, c, 0.5) for i, c in enumerate(("#3b82f6", "#ef4444", "#22c55e", "#f59e0b"))]
    k = 0
    for x in (-13.0, -9.8, 9.8, 13.0):
        for y in (-3.5, 1.5, 6.5):
            _student_desk(B, x, y, top, metal, seats[k % 4])
            k += 1
    for x in (-7.0, -3.5):
        _student_desk(B, x, -8.0, top, metal, seats[k % 4])
        k += 1
    B.build()
    C = Batch("cl_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("cl_ceiling", "#f3f4f6", 0.8))
    for x in (-7.0, 0.0, 7.0):
        C.box((x, -2.0, H - 0.15), (4.0, 1.6, 0.2), emit_mat("cl_panel", "#fffaf0", 1.8))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -1.0, H - 0.4), (14.0, 10.0), 900.0, "#fff6ea", shadow=True, square=True)
    S.point((0, 5.0, 7.0), "#ffffff", 140.0, 1.0)
