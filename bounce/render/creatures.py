"""Bug creatures for the cooties story (2026-11-19): chunky Roblox-style bugs built from bevelled parts.

Styles (all face +y at yaw 0, base at z = 0, kid-sized so `scale` sets the size the same way turkeys do):
  beetle      a kid turned into a beetle: green shell, big cartoon eyes      ("beetle:#ef4444" adds a cap in that colour)
  ladybug     red shell with black dots                                       ("ladybug:sash" adds the mayor's sash)
  firefly     dark body, glowing yellow tail, flapping wings (fly it with "z"); "firefly:beanie|cap|hair:#hex" adds a hat
  cootie      the small cootie bug that spreads it (green, big eyes); scale 0.3-0.5 for swarms
  queen       the Cootie Queen: crowned, angry face, purple-spotted, big wings; use scale 3.5-4.5
  dog         a friendly brown dog with floppy ears and a red collar (scale 0.8)
  gatekeeper  the maze's stone giant ("gatekeeper[:reach|:wide][:red]"); use scale 3.5-4.5
  backpack    a hungry monster school backpack with a toothy mouth (homework video). "backpack:sleep" = calm,
              eyes and mouth shut; "backpack:#hex" sets the colour. Scale 1 is kid-sized, 0.45 a normal backpack
  pigeon_kid  a chunky cartoon pigeon (a kid turned into one; plain "pigeon" is the older turkey-shaped one), kid-sized
              at scale 1 (use 0.45-0.6): grey, shiny green/purple neck, big eyes. "pigeon_kid:flap" flaps its wings;
              "pigeon_kid:bow:#f472b6" a bow, ":beanie:#dc2626" a beanie, ":cap:#1e3a8a" a cap (they combine)
  cat         a sneaky orange tabby with pointy ears, stripes and a tall tail (scale 0.8); "cat:crouch" = low, ready
              to pounce; "cat:#hex" sets the coat
  snowman     a kid-sized snowman (flame video): coal eyes, carrot nose, stick arms. "snowman:scarf:#dc2626" adds a
              scarf, ":drip" makes it melt (drips + puddle, slumped), ":hat" a top hat (they combine)
  ghost       a kid turned into a glowing white sheet ghost (ghost video), kid-sized at scale 1, floats (use "hover").
              "ghost:sad" = sad mouth, "ghost:cap:#hex" / "ghost:bow:#hex" / "ghost:beanie:#hex" a hat so you can
              tell who it is (they combine)
  gift_kid    a kid wrapped up as a present (presents video), kid-sized at scale 1: striped paper, ribbon, bow, worried
              eyes in front. "gift_kid:#paper:#ribbon[:#hair]"
  bow_kid     a kid turned into a giant striped bow with a face. "bow_kid:#ribbon[:#cap]"
  cookie_kid  a kid turned into a giant snickerdoodle cookie with a face. "cookie_kid:cap:#hex" adds a cap
  roof_snow   a snow blanket for the driveway garage roof (place at [0, -26, 0], yaw 0); hide it to "melt" it
  pixel       a kid turned into a glitchy low-res video-game sprite of big cubes (cheat video).
              "pixel:#shirt:#pants:#skin[:#hair]" sets the colours (default red shirt, dark jeans). Scale 1 is kid-sized

Wing pivots are empties named "bugwing_L/R"; sets.prop() keyframes their flap along the prop's path.
Used through the turkey/creature system: plan beat "turkeys": [{"id": "q", "style": "queen", "scale": 4, ...}].
"""
import math

import proplib

STYLES = ("beetle", "ladybug", "firefly", "cootie", "queen", "dog", "gatekeeper", "backpack", "pixel", "pigeon_kid", "cat", "snowman", "roof_snow", "ghost", "gift_kid", "bow_kid", "cookie_kid")


def _eyes(k, x0, y, z, r=0.32, angry=False):
    for sx in (-1, 1):
        k.sphere(r, (sx * x0, y, z), "#ffffff", scale=(1, 0.55, 1.15), rough=0.3)
        k.sphere(r * 0.48, (sx * x0 * 0.92, y + r * 0.42, z - r * 0.15), "#111111", scale=(1, 0.5, 1), rough=0.2)
        k.sphere(r * 0.14, (sx * x0 * 0.86, y + r * 0.62, z), "#ffffff", rough=0.2)           # catch-light
        if angry:
            k.box((r * 2.2, 0.18, 0.2), (sx * x0, y + 0.05, z + r * 1.25), "#111111", rot=(0, sx * 22, 0), bevel=0.05)


def _legs(k, color, n=3, half_w=1.1, ys=(0.9, 0.0, -0.9), z=0.75, thick=0.22, reach=0.9):
    for sx in (-1, 1):
        for y in ys[:n]:
            k.box((reach, thick, thick), (sx * (half_w + reach / 2 - 0.1), y, z), color, rot=(0, sx * -20, 0), bevel=0.06)
            k.box((thick, thick, z + 0.1), (sx * (half_w + reach - 0.15), y, (z + 0.1) / 2), color, bevel=0.06)


def _antennae(k, x0, y, z, color, tip, length=1.1):
    for sx in (-1, 1):
        k.box((0.1, 0.1, length), (sx * x0, y + 0.25, z + length / 2), color, rot=(-25, sx * 20, 0), bevel=0.03)
        k.sphere(0.16, (sx * (x0 + 0.2), y + 0.55, z + length * 0.95), tip)


def _wings(k, x0, y, z, L, W, color="#dff6ff", emit=0.35, tilt=20):
    """Two wing pivots (bugwing_L / bugwing_R) at the back; each holds a translucent-looking pane + a vein."""
    import bpy
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new("bugwing_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * x0, y, z)
        piv["side"] = sx
        w = k.sphere(1.0, (0, 0, 0), color, scale=(L / 2, W / 2, 0.05), emit=emit, rough=0.2)   # oval wing
        v = k.box((L * 0.85, 0.08, 0.07), (0, 0, 0), "#7dd3fc", bevel=0.02)                     # vein
        for o in (w, v):
            o.parent = piv
            o.location = (sx * L / 2, -W * 0.3, 0.0 if o is w else 0.05)
            o.rotation_euler = (0, 0, math.radians(sx * -tilt))


def beetle(k, cap=None, shell="#2fa84f", dots=None):
    dark = "#14532d" if not dots else "#111111"
    k.box((2.3, 3.0, 0.6), (0, -0.1, 0.75), "#1f2937", bevel=0.2)                          # belly
    k.sphere(1.45, (0, -0.25, 1.35), shell, scale=(0.95, 1.2, 0.62), rough=0.25)           # shell
    k.box((0.09, 3.2, 0.12), (0, -0.25, 2.25), dark, rot=(0, 0, 0), bevel=0.02)             # wing-case split
    if dots:
        for (x, y) in ((-0.7, 0.4), (0.7, 0.4), (-0.85, -0.7), (0.85, -0.7), (-0.4, -1.5), (0.4, -1.5), (0, 0.9)):
            k.sphere(0.28, (x, y - 0.25, 2.0 - 0.15 * abs(x)), "#111111", scale=(1, 1, 0.45), rough=0.3)
    k.box((1.5, 1.2, 1.15), (0, 1.7, 1.3), "#1f2937", bevel=0.3)                            # head
    _eyes(k, 0.42, 2.25, 1.55, r=0.3)
    k.box((0.5, 0.1, 0.12), (0, 2.32, 0.95), "#111111", bevel=0.03)                         # mouth
    _antennae(k, 0.35, 1.9, 1.85, "#111111", "#111111")
    _legs(k, "#111111", half_w=1.0, ys=(0.8, -0.1, -1.0), z=0.7)
    if cap:                                                                                 # the kid's cap
        k.box((1.3, 1.2, 0.45), (0, 1.65, 2.05), cap, bevel=0.15)
        k.box((1.2, 0.8, 0.12), (0, 2.4, 1.86), cap, bevel=0.04)


def ladybug(k, sash=False):
    beetle(k, shell="#e11d2e", dots=True)
    if sash:
        k.box((0.35, 0.12, 2.6), (0, 0.5, 1.75), "#facc15", rot=(55, 0, 90), bevel=0.04)


def firefly(k, hat=None, color=None):
    """hat: None (red head shield), "beanie" (a cap in `color` with two bear ears), "cap" (peaked cap in `color`),
    "hair" (a mop of hair in `color` hanging down the sides)."""
    k.box((1.3, 1.4, 1.1), (0, 0.4, 1.5), "#3f2a1d", bevel=0.3)                             # thorax
    k.box((1.15, 1.8, 1.0), (0, -1.1, 1.35), "#fde047", emit=3.0, bevel=0.35)               # glowing tail
    k.box((1.1, 1.0, 1.0), (0, 1.5, 1.6), "#1f2937", bevel=0.3)                             # head
    c = color or "#dc2626"
    if hat == "beanie":
        k.box((1.3, 1.15, 0.55), (0, 1.45, 2.2), c, bevel=0.2)
        for sx in (-1, 1):
            k.sphere(0.24, (sx * 0.45, 1.35, 2.55), c, scale=(1, 0.6, 1))
            k.sphere(0.13, (sx * 0.45, 1.48, 2.55), "#fca5a5", scale=(1, 0.4, 1))
    elif hat == "cap":
        k.box((1.25, 1.1, 0.45), (0, 1.45, 2.2), c, bevel=0.15)
        k.box((1.15, 0.7, 0.1), (0, 2.1, 2.02), "#111827", bevel=0.03)
        k.box((0.35, 0.06, 0.25), (0, 2.02, 2.25), "#facc15", bevel=0.02)
    elif hat == "hair":
        k.box((1.35, 1.2, 0.45), (0, 1.4, 2.2), c, bevel=0.2)
        for sx in (-1, 1):
            k.box((0.3, 0.9, 1.0), (sx * 0.65, 1.25, 1.75), c, bevel=0.12)
    else:
        k.box((1.25, 0.5, 0.25), (0, 1.3, 2.15), "#ef4444", bevel=0.08)                     # red head shield
    _eyes(k, 0.32, 2.0, 1.65, r=0.26)
    _antennae(k, 0.25, 1.6, 2.0, "#111111", "#111111", length=1.0)
    _legs(k, "#111111", half_w=0.6, ys=(0.7, 0.2, -0.3), z=0.85, thick=0.16, reach=0.6)
    _wings(k, 0.35, 0.2, 2.1, 2.3, 1.3)


def cootie(k):
    k.sphere(1.0, (0, -0.1, 1.15), "#5fd13f", scale=(1.0, 1.2, 0.85), rough=0.4)            # round body
    for (x, y, z) in ((-0.55, -0.6, 1.7), (0.6, -0.2, 1.8), (0.0, -1.1, 1.3), (0.7, -0.9, 1.1)):
        k.sphere(0.22, (x, y, z), "#3c9a2a", scale=(1, 1, 0.5), rough=0.4)
    k.sphere(0.75, (0, 1.05, 1.4), "#7ee05a", rough=0.4)                                     # head
    _eyes(k, 0.3, 1.62, 1.55, r=0.3)
    k.box((0.45, 0.1, 0.1), (0, 1.78, 1.05), "#14532d", bevel=0.03)
    _antennae(k, 0.3, 1.05, 2.0, "#14532d", "#a3e635", length=0.9)
    _legs(k, "#14532d", half_w=0.85, ys=(0.6, -0.1, -0.8), z=0.6, thick=0.17, reach=0.7)


def queen(k):
    body, spot, dark = "#4fbf35", "#7c3aed", "#14532d"
    k.sphere(1.3, (0, -1.4, 1.5), body, scale=(1.0, 1.35, 0.8), rough=0.35)                 # abdomen
    k.box((2.1, 1.6, 1.6), (0, 0.4, 1.7), body, bevel=0.4)                                   # thorax
    for (x, y, z) in ((-0.7, -1.2, 2.3), (0.75, -1.8, 2.1), (0.1, -2.5, 1.8), (-0.9, -2.2, 1.3), (0.9, -0.7, 2.2)):
        k.sphere(0.3, (x, y, z), spot, scale=(1, 1, 0.5), rough=0.3)
    k.box((2.0, 1.7, 1.7), (0, 1.75, 2.35), "#5fd13f", bevel=0.45)                           # big head
    _eyes(k, 0.48, 2.6, 2.55, r=0.38, angry=True)
    k.box((1.0, 0.12, 0.2), (0, 2.66, 1.85), "#111111", bevel=0.04)                          # frown
    for sx in (-1, 1):                                                                       # mandibles
        k.box((0.25, 0.8, 0.25), (sx * 0.45, 2.75, 1.55), dark, rot=(0, 0, sx * 25), bevel=0.08)
    gold = "#facc15"
    k.box((1.5, 1.2, 0.3), (0, 1.75, 3.35), gold, bevel=0.08)                                # crown band
    for i, x in enumerate((-0.55, 0.0, 0.55)):
        k.cyl(0.22, 0.6, (x, 1.75 + (0.35 if i == 1 else 0.0), 3.75), gold, r2=0.02, sides=4, bevel=0.0)
        k.sphere(0.1, (x, 2.3, 3.4), ("#ef4444", "#3b82f6", "#ef4444")[i])
    _antennae(k, 0.55, 1.75, 3.3, dark, "#a3e635", length=1.3)
    _legs(k, dark, half_w=1.0, ys=(0.9, 0.0, -0.9), z=1.0, thick=0.3, reach=1.2)
    _wings(k, 0.6, -0.2, 2.6, 3.2, 1.8, color="#e9d5ff", emit=0.4, tilt=25)


def dog(k, coat="#c58a50"):
    k.box((1.3, 2.6, 1.2), (0, 0, 1.55), coat, bevel=0.3)                                  # body
    k.box((1.15, 1.1, 1.05), (0, 1.55, 2.35), coat, bevel=0.3)                             # head
    k.box((0.7, 0.7, 0.5), (0, 2.25, 2.15), "#e8c79c", bevel=0.18)                         # snout
    k.sphere(0.16, (0, 2.62, 2.3), "#111111", rough=0.3)                                   # nose
    k.box((0.4, 0.04, 0.12), (0, 2.6, 1.98), "#7f1d1d", bevel=0.03)                        # mouth
    k.box((0.3, 0.15, 0.32), (0, 2.5, 1.8), "#f472b6", bevel=0.08)                         # tongue
    for sx in (-1, 1):
        k.sphere(0.13, (sx * 0.3, 2.1, 2.6), "#111111", rough=0.2)                         # eyes
        k.sphere(0.04, (sx * 0.27, 2.21, 2.65), "#ffffff", rough=0.2)
        k.box((0.3, 0.45, 0.7), (sx * 0.62, 1.4, 2.5), "#7c4a24", rot=(0, sx * -15, 0), bevel=0.1)   # floppy ears
        for y in (0.9, -0.9):
            k.box((0.38, 0.38, 1.0), (sx * 0.4, y, 0.5), coat, bevel=0.1)                  # legs
            k.box((0.42, 0.5, 0.18), (sx * 0.4, y + 0.08, 0.09), "#e8c79c", bevel=0.06)    # paws
    k.box((0.22, 0.9, 0.22), (0, -1.6, 2.2), coat, rot=(-40, 0, 0), bevel=0.08)            # tail
    k.box((1.2, 0.2, 0.25), (0, 1.0, 2.0), "#ef4444", bevel=0.06)                          # collar


def gatekeeper(k, pose="down", red=False):
    """The maze's Gatekeeper (2026-11-20): a hunched stone giant, mossy, heavy brow, glowing eyes (cyan, or red when
    it hunts), a big nose (it sniffs) and arms so long the fists hang by its ankles. Kid-sized like the other
    creatures: about 7.3 tall at scale 1, so scale 3.5-4.5 makes it 26-33 studs (the maze walls are 36).
    pose: "down" (arms hanging), "reach" (both arms straight forward, hands open), "wide" (arms out to the sides,
    wall to wall). Build variants and swap them with show/hide to change pose or eye colour."""
    import bpy
    st, st2, moss = "#a2a6aa", "#b3b6b8", "#4f9a3f"
    eye = "#ff2a2a" if red else "#5ef2ff"
    dark = eye                                                         # cracks glow with the eyes (reads at night)
    for sx in (-1, 1):                                                                    # legs + feet
        k.box((1.2, 1.3, 2.4), (sx * 0.8, -0.1, 1.3), st, rough=0.9, bevel=0.12)
        k.box((1.5, 1.9, 0.6), (sx * 0.8, 0.15, 0.3), st2, rough=0.9, bevel=0.12)
        k.box((0.7, 0.12, 0.07), (sx * 0.8, 0.56, 1.6), dark, emit=2.5, rough=0.9, bevel=0.0)       # knee crack
    k.box((2.9, 1.5, 0.9), (0, -0.1, 2.9), st2, rough=0.9, bevel=0.15)                   # hips
    k.box((3.8, 2.1, 2.9), (0, 0.1, 4.7), st, rot=(10, 0, 0), rough=0.9, bevel=0.2)       # hunched torso
    k.box((1.6, 0.12, 0.08), (0.6, 1.2, 4.2), dark, rot=(10, 0, 20), emit=2.5, rough=0.9, bevel=0.0)    # cracks
    k.box((0.08, 0.12, 1.0), (-0.9, 1.2, 5.2), dark, rot=(10, 12, 0), emit=2.5, rough=0.9, bevel=0.0)
    for sx in (-1, 1):                                                                    # mossy shoulders
        k.box((1.5, 1.9, 0.5), (sx * 1.6, 0.0, 6.25), moss, rough=0.95, bevel=0.15)
    k.box((2.2, 2.0, 1.8), (0, 0.75, 6.8), st2, rough=0.9, bevel=0.2)                     # head
    k.box((2.4, 0.7, 0.55), (0, 1.75, 7.35), st, rough=0.9, bevel=0.12)                   # heavy brow
    for sx in (-1, 1):
        k.box((0.6, 0.12, 0.3), (sx * 0.5, 1.78, 6.95), eye, emit=9.0, rough=0.4, bevel=0.03)   # glowing eyes
    k.box((0.55, 0.7, 0.75), (0, 1.95, 6.55), st, rough=0.9, bevel=0.12)                  # big nose
    k.box((1.3, 0.12, 0.14), (0, 1.77, 6.0), "#2b2f36", rough=0.9, bevel=0.0)                  # stone mouth slit
    k.box((1.2, 1.4, 0.4), (0.2, 0.6, 7.85), moss, rough=0.95, bevel=0.12)                # moss on its head
    for sx, nm in ((-1, "L"), (1, "R")):                                                  # long arms on pivots
        piv = bpy.data.objects.new("gk_arm_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * 2.35, 0.2, 6.0)
        parts = [k.box((1.1, 1.1, 2.8), (0, 0, -1.4), st, rough=0.9, bevel=0.12),        # upper arm
                 k.box((1.2, 1.2, 2.6), (0, 0.05, -4.0), st2, rough=0.9, bevel=0.12),     # forearm
                 k.box((1.6, 1.4, 1.3), (0, 0.1, -5.9), st, rough=0.9, bevel=0.15),       # big hand
                 k.box((0.35, 0.4, 0.8), (-0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),  # fingers
                 k.box((0.35, 0.4, 0.8), (0.0, 0.6, -6.75), st2, rough=0.9, bevel=0.06),
                 k.box((0.35, 0.4, 0.8), (0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),
                 k.box((0.6, 0.12, 0.07), (0.1, 0.6, -2.6), dark, emit=2.5, rough=0.9, bevel=0.0)]    # elbow crack
        for o in parts:
            loc = o.location.copy()
            o.parent = piv
            o.location = loc
        if pose == "reach":
            piv.rotation_euler = (math.radians(95), 0, math.radians(sx * 6))
        elif pose == "wide":
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 95), 0)
        else:
            piv.rotation_euler = (math.radians(6), math.radians(sx * 6), 0)


def backpack(k, color="#2563eb", sleep=False):
    """A school backpack that eats kids who skip homework (2026-12-06). Faces +y; ~4.2 tall at scale 1."""
    dark = "#1e3a8a" if color == "#2563eb" else "#1f2937"
    k.box((2.6, 1.6, 3.4), (0, 0, 2.15), color, bevel=0.45)                                # main bag
    k.box((2.2, 0.5, 1.2), (0, 0.85, 1.25), dark, bevel=0.25)                              # front pocket
    k.box((2.0, 0.08, 0.1), (0, 1.12, 1.75), "#facc15", bevel=0.02)                        # pocket zip
    k.box((0.25, 0.25, 0.35), (0.7, 1.15, 1.6), "#facc15", bevel=0.05)                     # zip pull
    k.box((1.0, 0.35, 0.3), (0, 0, 4.0), dark, bevel=0.12)                                 # top handle
    for sx in (-1, 1):
        k.box((0.35, 0.25, 3.0), (sx * 0.75, -0.85, 2.2), dark, bevel=0.08)                # shoulder straps
        k.box((0.6, 0.7, 0.55), (sx * 0.7, 0.1, 0.27), dark, bevel=0.15)                   # stubby feet
    if sleep:
        for sx in (-1, 1):
            k.box((0.55, 0.1, 0.1), (sx * 0.6, 0.82, 3.15), "#111111", bevel=0.03)          # shut eyes
        k.box((1.0, 0.1, 0.1), (0, 0.82, 2.35), "#111111", bevel=0.03)                      # shut mouth
        return
    _eyes(k, 0.6, 0.78, 3.2, r=0.36, angry=True)
    k.box((1.9, 0.2, 0.85), (0, 0.76, 2.35), "#3b0a0a", bevel=0.15)                         # open mouth
    k.box((1.2, 0.12, 0.3), (0, 0.84, 2.05), "#f472b6", bevel=0.08)                         # tongue
    for i in range(6):                                                                     # teeth
        x = -0.75 + i * 0.3
        k.box((0.18, 0.1, 0.26), (x, 0.88, 2.66), "#ffffff", bevel=0.02)
        k.box((0.18, 0.1, 0.22), (x + 0.15, 0.88, 2.04), "#ffffff", bevel=0.02)


def _shade(hexc, f):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * f))) for c in (r, g, b))


def pixel(k, shirt="#dc2626", pants="#1f2a44", skin="#f5c89a", hair=None, seed=7):
    """A kid made of 0.5-stud cubes, each a slightly different shade, with a few cubes floating off (2026-12-07).
    Faces +y; ~5.5 tall at scale 1."""
    import random
    rnd = random.Random(seed)
    v = 0.5
    cells = []                                                   # (col, row, colour): col 0 = x 0..0.5
    for r in range(4):                                           # legs
        for c in (-2, -1, 0, 1):
            cells.append((c, r, pants))
    for r in range(4, 8):                                        # torso + arms
        for c in (-2, -1, 0, 1):
            cells.append((c, r, shirt))
        for c in (-4, -3, 2, 3):
            cells.append((c, r, skin if r == 4 else shirt))
    for r in range(8, 11):                                       # head (top row = hair when given)
        for c in (-2, -1, 0, 1):
            cells.append((c, r, hair if (hair and r == 10) else skin))
    if hair:                                                     # a blocky hair / hat cap on top
        for c in (-2, -1, 0, 1):
            cells.append((c, 11, hair))
    for c, r, col in cells:
        for d in (-1, 0):
            if rnd.random() < 0.04 and r < 8:
                continue                                         # a missing cube here and there (glitch)
            jy = rnd.choice((0, 0, 0, 0.08, -0.06))
            k.box((v * 0.98, v * 0.98, v * 0.98), ((c + 0.5) * v, (d + 0.5) * v + jy, (r + 0.5) * v),
                  _shade(col, rnd.choice((0.82, 0.92, 1.0, 1.1))), bevel=0.02)
    fy = 0.5 + 0.03                                              # face on the front of the head
    for x in (-0.5, 0.5):
        k.box((0.4, 0.06, 0.45), (x, fy, 4.85), "#111111", bevel=0.01)     # square pixel eyes
        k.box((0.14, 0.07, 0.14), (x + 0.08, fy + 0.01, 4.95), "#ffffff", bevel=0.0)
    k.box((1.0, 0.06, 0.2), (0, fy, 4.25), "#111111", bevel=0.01)          # flat pixel mouth
    for _ in range(7):                                           # loose cubes drifting off
        x = rnd.choice((-1, 1)) * rnd.uniform(1.4, 2.6)
        z = rnd.uniform(1.0, 5.8)
        s_ = rnd.uniform(0.25, 0.42)
        col = rnd.choice((shirt, shirt, skin, pants, "#22d3ee", "#a855f7"))
        k.box((s_, s_, s_), (x, rnd.uniform(-0.4, 0.4), z), col, emit=0.25 if col in ("#22d3ee", "#a855f7") else 0.0,
              bevel=0.02)


def pigeon(k, flap=False, hat=None, color=None):
    """Chunky cartoon pigeon, ~4 studs tall at scale 1, faces +y."""
    import bpy
    grey, dark, light = "#9aa3b2", "#5f6878", "#c9d0db"
    k.sphere(1.0, (0, -0.1, 1.75), grey, scale=(1.05, 1.3, 1.0), rough=0.6)                   # round body
    k.sphere(0.75, (0, 0.55, 1.6), light, scale=(0.9, 0.7, 0.95), rough=0.6)                  # pale chest
    k.box((1.1, 1.0, 0.9), (0, 0.75, 2.75), "#4f8a6e", bevel=0.35, rough=0.25)               # shiny green neck
    k.box((1.12, 0.6, 0.35), (0, 0.9, 2.5), "#7c5ca8", bevel=0.15, rough=0.25)               # purple band
    k.box((1.05, 1.05, 1.0), (0, 0.95, 3.55), dark, bevel=0.4, rough=0.55)                    # head
    k.box((0.32, 0.55, 0.26), (0, 1.65, 3.4), "#f59e0b", bevel=0.1)                          # beak
    k.box((0.3, 0.2, 0.14), (0, 1.38, 3.62), "#f1f5f9", bevel=0.05)                          # nose bump
    _eyes(k, 0.3, 1.42, 3.72, r=0.24)
    k.box((1.1, 0.6, 0.25), (0, -1.45, 1.55), dark, rot=(20, 0, 0), bevel=0.1)                # tail fan
    for sx in (-1, 1):
        k.box((0.18, 0.18, 0.75), (sx * 0.38, 0.15, 0.45), "#f472b6", bevel=0.05)             # pink legs
        k.box((0.45, 0.6, 0.12), (sx * 0.38, 0.35, 0.07), "#f472b6", bevel=0.04)              # feet
        if not flap:                                                                          # folded wings
            k.box((0.3, 1.5, 0.95), (sx * 1.0, -0.25, 1.85), dark, rot=(-12, 0, 0), bevel=0.12)
    if flap:                                       # wing pivots: sets.prop() beats them (named bugwing_*)
        for sx, nm in ((-1, "L"), (1, "R")):
            piv = bpy.data.objects.new("bugwing_" + nm, None)
            bpy.context.scene.collection.objects.link(piv)
            piv.parent = k.root
            piv.location = (sx * 0.85, -0.1, 2.1)
            piv["side"] = sx
            for j, (L, c) in enumerate(((1.6, dark), (1.2, grey))):
                w = k.box((L, 1.2 - 0.25 * j, 0.14), (0, 0, 0), c, bevel=0.06)
                w.parent = piv
                w.location = (sx * L / 2, -0.1 * j, 0.05 * j)
    c = color or "#f472b6"
    if hat == "bow":
        for sx in (-1, 1):
            k.box((0.5, 0.2, 0.42), (sx * 0.3, 0.8, 4.12), c, rot=(0, sx * 20, 0), bevel=0.1)
        k.sphere(0.15, (0, 0.8, 4.12), c)
    elif hat == "beanie":
        k.box((1.15, 1.15, 0.5), (0, 0.95, 4.1), c, bevel=0.22)
        for sx in (-1, 1):
            k.sphere(0.2, (sx * 0.4, 0.95, 4.4), c)
    elif hat == "cap":
        k.box((1.12, 1.12, 0.38), (0, 0.9, 4.1), c, bevel=0.15)
        k.box((0.9, 0.7, 0.08), (0, 1.6, 3.98), c, bevel=0.03)


def cat(k, coat="#f59e0b", crouch=False):
    """Sneaky orange tabby, faces +y. crouch=True: low body, raised rump, ready to pounce."""
    st, belly = "#b45309", "#fde68a"
    lift = 0.0 if not crouch else -0.45
    k.box((1.2, 2.5, 1.1), (0, 0, 1.45 + lift), coat, rot=((-8 if crouch else 0), 0, 0), bevel=0.35)     # body
    for y in (-0.7, 0.0, 0.7):
        k.box((1.24, 0.22, 0.6), (0, y, 1.85 + lift), st, bevel=0.08)                         # stripes
    hz = 2.3 + (lift * 0.9)
    k.box((1.25, 1.1, 1.05), (0, 1.5, hz), coat, bevel=0.35)                                  # head
    k.box((0.65, 0.35, 0.4), (0, 2.05, hz - 0.25), belly, bevel=0.15)                          # muzzle
    k.sphere(0.1, (0, 2.22, hz - 0.1), "#f472b6")                                              # nose
    for sx in (-1, 1):
        k.box((0.42, 0.25, 0.55), (sx * 0.4, 1.4, hz + 0.68), coat, rot=(0, sx * 18, 0), bevel=0.06)   # ears
        k.box((0.22, 0.1, 0.3), (sx * 0.4, 1.52, hz + 0.62), "#f9a8d4", rot=(0, sx * 18, 0), bevel=0.03)
        k.sphere(0.2, (sx * 0.3, 2.03, hz + 0.12), "#84cc16", scale=(1, 0.5, 1.2), rough=0.2)        # green eyes
        k.box((0.07, 0.04, 0.3), (sx * 0.3, 2.13, hz + 0.12), "#111111", bevel=0.01)                  # slit pupils
        k.box((0.6, 0.03, 0.03), (sx * 0.55, 2.2, hz - 0.22), "#ffffff", rot=(0, sx * 10, 0), bevel=0.0)  # whiskers
        for y in (0.85, -0.85):
            k.box((0.35, 0.35, 0.95 + lift), (sx * 0.38, y, (0.95 + lift) / 2), coat, bevel=0.1)       # legs
            k.box((0.4, 0.45, 0.16), (sx * 0.38, y + 0.08, 0.08), belly, bevel=0.06)                   # paws
    k.box((0.24, 0.24, 1.6), (0, -1.4, 2.4 + lift), coat, rot=(-15, 0, 0), bevel=0.1)        # tall tail
    k.box((0.26, 0.26, 0.35), (0, -1.6, 3.15 + lift), st, rot=(-15, 0, 0), bevel=0.1)


def snowman(k, scarf=None, drip=False, hat=False):
    """Three snowballs, faces +y, ~4.6 studs tall."""
    snow, coal = "#f4f8ff", "#1f2328"
    sq = 0.88 if drip else 1.0
    z1, z2, z3 = 1.05 * sq, 2.65 * sq, 3.9 * sq
    k.sphere(1.15, (0, 0, z1), snow, scale=(1, 1, 0.92 * sq), rough=0.85)
    k.sphere(0.85, (0, 0, z2), snow, scale=(1, 1, 0.95 * sq), rough=0.85)
    k.sphere(0.62, (0, 0, z3), snow, scale=(1, 1, sq), rough=0.85)
    for sx in (-1, 1):
        k.sphere(0.09, (sx * 0.22, 0.55, z3 + 0.15), coal, rough=0.3)                         # coal eyes
        k.cyl(0.04, 1.5, (sx * 1.25, 0.0, z2 + 0.25), "#6b4423", rot=(0, sx * 62, 0), sides=6)  # stick arms
        k.cyl(0.03, 0.4, (sx * 1.8, 0.0, z2 + 0.75), "#6b4423", rot=(0, sx * 20, 0), sides=6)
    k.cyl(0.11, 0.7, (0, 0.85, z3), "#f97316", rot=(-90, 0, 0), r2=0.01, sides=10)            # carrot nose
    for i in range(5):                                                                     # coal smile
        a = math.radians(-40 + 20 * i)
        k.sphere(0.05, (0.3 * math.sin(a), 0.56, z3 - 0.25 + 0.08 * abs(math.sin(a)) * 2), coal)
    for z in (z2 + 0.35, z2 - 0.05, z1 + 0.35):
        k.sphere(0.09, (0, 0.84 if z > z1 + 0.5 else 1.08, z), coal)                       # buttons
    if scarf:
        k.torus(0.62, 0.17, (0, 0, z3 - 0.55), scarf, rot=(0, 0, 0))
        k.box((0.32, 0.12, 1.0), (0.35, 0.62, z3 - 1.05), scarf, rot=(8, 0, -10), bevel=0.04)
        for j in range(3):
            k.box((0.34, 0.13, 0.08), (0.35, 0.63, z3 - 0.75 - 0.25 * j), "#fde68a", rot=(8, 0, -10), bevel=0.0)
    if hat:
        k.cyl(0.62, 0.08, (0, 0, z3 + 0.5), coal, sides=20)
        k.cyl(0.4, 0.75, (0, 0, z3 + 0.9), coal, sides=20)
    if drip:
        for (x, y, z, r) in ((0.5, 0.75, z2 - 0.4, 0.09), (-0.35, 0.8, z2 - 0.1, 0.07), (0.15, 0.55, z3 - 0.45, 0.07),
                             (-0.7, 0.75, z1 + 0.1, 0.1), (0.8, 0.55, z1 - 0.2, 0.09)):
            k.sphere(r, (x, y, z), "#93c5fd", scale=(1, 1, 1.7), rough=0.05)
        k.cyl(1.9, 0.04, (0, 0.2, 0.03), "#bfdbfe", sides=28, rough=0.05)                     # puddle


def roof_snow(k):
    """Snow on the driveway garage roof (gw 21, depth 26, eave 11, pitch 32) plus the wing roof."""
    pitch = 32
    rise = 10.5 * math.tan(math.radians(pitch))
    slab = 10.5 / math.cos(math.radians(pitch)) + 1.0
    for side in (-1, 1):
        k.box((slab, 27.2, 0.45), (side * (21 / 4 + 0.35), -13.0, 11 + rise / 2 + 0.95), "#f8fbff",
              rot=(0, side * pitch, 0), rough=0.9, bevel=0.2)
    wrise = 11 * math.tan(math.radians(26))
    wslab = 11 / math.cos(math.radians(26)) + 1.0
    for side in (-1, 1):
        k.box((31.0, wslab, 0.45), (26.0, -3 - 11 + side * (11 / 2 + 0.2), 10 + wrise / 2 + 0.9), "#f8fbff",
              rot=(-side * 26, 0, 0), rough=0.9, bevel=0.2)


def ghost(k, hat=None, color=None, sad=False):
    """A sheet ghost, faces +y, ~4.6 studs tall, bottom edge at z 0.5 (floats)."""
    w, glow = "#f8fafc", 0.6
    k.sphere(1.25, (0, 0, 3.1), w, scale=(1, 0.95, 1.05), rough=0.6, emit=glow)          # dome head
    k.cyl(1.25, 2.1, (0, 0, 2.05), w, r2=1.32, sides=28, rough=0.6, emit=glow)            # body
    for i in range(8):                                                                    # wavy hem
        a = math.radians(i * 45 + 22)
        k.sphere(0.42, (1.18 * math.sin(a), 1.18 * math.cos(a), 1.0), w, scale=(1, 1, 1.25), rough=0.6, emit=glow)
    for sx in (-1, 1):                                                                    # stubby arms
        k.sphere(0.42, (sx * 1.45, 0.25, 2.35), w, scale=(1.1, 0.8, 0.7), rough=0.6, emit=glow)
        k.sphere(0.26, (sx * 0.45, 1.13, 3.25), "#111111", scale=(0.8, 0.5, 1.3), rough=0.2)   # eyes
        k.sphere(0.07, (sx * 0.4, 1.27, 3.4), "#ffffff", rough=0.2)
    if sad:
        k.torus(0.22, 0.06, (0, 1.2, 2.45), "#111111", rot=(90, 0, 0))
        k.box((0.6, 0.3, 0.3), (0, 1.25, 2.3), w, emit=glow, bevel=0.02)                  # hide lower half: frown
    else:
        k.sphere(0.2, (0, 1.2, 2.55), "#111111", scale=(0.9, 0.4, 1.2), rough=0.2)        # "O" mouth
    c = color or "#dc2626"
    if hat == "cap":
        k.cyl(0.95, 0.5, (0, 0, 4.2), c, sides=24)
        k.box((1.3, 0.9, 0.1), (0, 0.95, 4.0), c, rot=(-8, 0, 0), bevel=0.03)
    elif hat == "beanie":
        k.sphere(1.0, (0, 0, 4.05), c, scale=(1, 1, 0.6))
        for sx in (-1, 1):
            k.sphere(0.25, (sx * 0.6, 0, 4.55), c)
    elif hat == "bow":
        k.sphere(0.35, (-0.45, 0.2, 4.25), c, scale=(1.2, 0.5, 0.8))
        k.sphere(0.35, (0.45, 0.2, 4.25), c, scale=(1.2, 0.5, 0.8))
        k.sphere(0.16, (0, 0.25, 4.25), c)


def gift_kid(k, paper="#dc2626", ribbon="#facc15", stripe="#fef2f2", hair=None):
    """A kid wrapped up as a present (presents video): a kid-tall box in striped paper with a ribbon cross and a big
    bow on top, worried cartoon eyes peeking out of the front. ~4.8 studs tall, faces +y."""
    w, d, h = 2.4, 1.8, 4.0
    k.box((w, d, h), (0, 0, h / 2), paper, rough=0.3, bevel=0.06)
    for i in range(6):                                                               # candy stripes
        z = 0.35 + i * 0.68
        k.box((w + 0.03, d + 0.03, 0.22), (0, 0, z), stripe, rot=(0, 18, 0), rough=0.3, bevel=0.0)
    k.box((0.32, d + 0.08, h + 0.08), (0, 0, h / 2), ribbon, rough=0.25, emit=0.2, bevel=0.0)
    k.box((w + 0.08, 0.32, h + 0.08), (0, 0, h / 2), ribbon, rough=0.25, emit=0.2, bevel=0.0)
    for sx in (-1, 1):
        k.sphere(0.62, (sx * 0.62, 0, h + 0.32), ribbon, scale=(1.3, 0.55, 0.8), rough=0.25, emit=0.2)
        k.box((0.3, 0.1, 0.9), (sx * 0.35, 0.15, h - 0.2), ribbon, rot=(0, sx * 25, 0), emit=0.2, bevel=0.0)
    k.sphere(0.3, (0, 0, h + 0.3), ribbon, rough=0.25, emit=0.2)
    if hair:                                                                         # a tuft of the kid's hair
        k.sphere(0.4, (0.75, -0.1, h + 0.15), hair, scale=(1.2, 1, 0.6))
    fz = h * 0.72                                                                    # face in a paper "window"
    k.box((1.6, 0.06, 0.95), (-0.62, d / 2 + 0.02, fz), "#f5c89a", rot=(0, 0, 0), bevel=0.03)
    for sx in (-1, 1):
        x = -0.62 + sx * 0.38
        k.sphere(0.27, (x, d / 2 + 0.08, fz + 0.05), "#ffffff", scale=(1, 0.4, 1.1), rough=0.2)
        k.sphere(0.13, (x + 0.03, d / 2 + 0.17, fz + 0.02), "#111111", scale=(1, 0.4, 1.1), rough=0.2)
        k.sphere(0.04, (x + 0.07, d / 2 + 0.22, fz + 0.09), "#ffffff", rough=0.2)
        k.box((0.36, 0.05, 0.07), (x, d / 2 + 0.08, fz + 0.4), "#3b2414", rot=(0, sx * -14, 0), bevel=0.0)  # worried brows
    k.box((0.3, 0.05, 0.08), (-0.62, d / 2 + 0.08, fz - 0.33), "#7f1d1d", bevel=0.02)  # small "o" mouth
    k.box((0.7, 0.05, 0.5), (0.65, d / 2 + 0.06, h * 0.62), "#fff8e1", rot=(0, 10, 0), bevel=0.02)  # gift tag


def bow_kid(k, ribbon="#dc2626", stripe="#f8fafc", hat=None):
    """A kid turned into a giant striped bow (presents video): two big loops, two tails, a knot with a face.
    Kid-sized at scale 1 (~4 studs tall), faces +y, stands on its tails."""
    zc = 2.8
    for sx in (-1, 1):
        k.sphere(1.0, (sx * 1.15, 0, zc + 0.25), ribbon, scale=(1.25, 0.45, 0.85), rough=0.25, emit=0.15)
        for j in range(3):                                                           # stripes on the loops
            k.box((0.16, 0.92, 1.4), (sx * (0.55 + j * 0.55), 0, zc + 0.25), stripe, rot=(0, sx * 18, 0), rough=0.25,
                  bevel=0.0)
        k.box((0.55, 0.3, 2.3), (sx * 0.6, 0, zc - 1.45), ribbon, rot=(0, sx * -18, 0), rough=0.25, emit=0.15)  # tails
        k.box((0.16, 0.33, 2.2), (sx * 0.6, 0, zc - 1.45), stripe, rot=(0, sx * -18, 0), rough=0.25, bevel=0.0)
        k.box((0.6, 0.32, 0.35), (sx * 0.98, 0, 0.18), ribbon, rot=(0, sx * -18, 0), rough=0.25)   # notched feet
    k.sphere(0.72, (0, 0.05, zc), ribbon, scale=(1, 0.7, 1.05), rough=0.25, emit=0.15)                    # knot
    for sx in (-1, 1):
        k.sphere(0.2, (sx * 0.24, 0.5, zc + 0.12), "#ffffff", scale=(1, 0.4, 1.15), rough=0.2)
        k.sphere(0.1, (sx * 0.24 + 0.02, 0.57, zc + 0.1), "#111111", scale=(1, 0.4, 1.1), rough=0.2)
    k.sphere(0.11, (0, 0.53, zc - 0.25), "#111111", scale=(1.2, 0.4, 0.8), rough=0.2)                     # "o" mouth
    if hat:
        k.cyl(0.55, 0.35, (0, 0, zc + 0.85), hat, sides=20)
        k.box((0.8, 0.55, 0.08), (0, 0.5, zc + 0.72), hat, rot=(-8, 0, 0), bevel=0.03)


def cookie_kid(k, hat=None, color=None):
    """A kid turned into a giant snickerdoodle cookie (Santa video): a thick round cookie standing on edge, cinnamon
    specks, big worried cartoon eyes, stubby arms and legs. Kid-sized at scale 1 (~4.4 studs), faces +y."""
    dough, edge = "#e8c48a", "#c9954f"
    k.cyl(1.9, 0.9, (0, 0, 2.3), dough, rot=(90, 0, 0), sides=36, rough=0.8)                # the cookie (on edge)
    k.torus(1.86, 0.22, (0, 0, 2.3), edge, rot=(90, 0, 0), seg=36)                          # baked rim
    import random as _r
    rng = _r.Random(5)
    for i in range(26):                                                                      # cinnamon sugar specks
        a, r = rng.uniform(0, 6.283), 1.6 * math.sqrt(rng.random())
        x, z = r * math.cos(a), 2.3 + r * math.sin(a)
        if abs(x) < 1.0 and 2.1 < z < 3.2:
            continue
        k.box((0.14, 0.05, 0.1), (x, 0.47, z), ("#8b4513", "#a0522d", "#6b3410")[i % 3], rot=(0, rng.uniform(0, 90), 0),
              bevel=0.0)
    for sx in (-1, 1):
        k.sphere(0.3, (sx * 0.5, 0.48, 2.75), "#ffffff", scale=(1, 0.35, 1.15), rough=0.2)
        k.sphere(0.15, (sx * 0.5 + 0.03, 0.56, 2.72), "#111111", scale=(1, 0.4, 1.1), rough=0.2)
        k.sphere(0.05, (sx * 0.5 + 0.08, 0.62, 2.82), "#ffffff", rough=0.2)
        k.box((0.4, 0.05, 0.08), (sx * 0.5, 0.5, 3.2), "#5b3410", rot=(0, sx * -15, 0), bevel=0.0)   # worried brows
        k.sphere(0.24, (sx * 2.05, 0, 2.1), edge, scale=(1.2, 0.9, 0.8))                   # stubby arms
        k.cyl(0.22, 0.55, (sx * 0.6, 0, 0.3), edge, sides=12)                              # legs
        k.box((0.5, 0.7, 0.2), (sx * 0.6, 0.12, 0.1), "#7c2d12", bevel=0.05)              # shoes
    k.sphere(0.13, (0, 0.5, 2.25), "#7f1d1d", scale=(1.3, 0.4, 0.9), rough=0.2)           # small "o" mouth
    c = color or "#2563eb"
    if hat == "cap":
        k.cyl(0.8, 0.45, (0, 0, 4.25), c, sides=24)
        k.box((1.1, 0.8, 0.1), (0, 0.75, 4.05), c, rot=(-8, 0, 0), bevel=0.03)


def build(style_spec, loc=(0, 0, 0), yaw=0.0, scale=1.0):
    style, _, arg = str(style_spec).partition(":")
    k = proplib.Kit("bug_" + style)
    if style == "beetle":
        beetle(k, cap=arg or None)
    elif style == "ladybug":
        ladybug(k, sash=(arg == "sash"))
    elif style == "firefly":                       # "firefly", "firefly:beanie:#dc2626", "firefly:cap:#1e3a8a", "firefly:hair:#6b3f1f"
        opts = arg.split(":") if arg else []
        firefly(k, hat=next((o for o in opts if o in ("beanie", "cap", "hair")), None),
                color=next((o for o in opts if o.startswith("#")), None))
    elif style == "cootie":
        cootie(k)
    elif style == "queen":
        queen(k)
    elif style == "dog":
        dog(k)
    elif style == "pigeon_kid":                      # "pigeon_kid", "pigeon_kid:flap", "pigeon_kid:bow:#f472b6", "pigeon_kid:flap:cap:#hex"
        opts = arg.split(":") if arg else []
        pigeon(k, flap="flap" in opts, hat=next((o for o in opts if o in ("bow", "beanie", "cap")), None),
               color=next((o for o in opts if o.startswith("#")), None))
    elif style == "cat":                             # "cat", "cat:crouch", "cat:#9ca3af"
        opts = arg.split(":") if arg else []
        cat(k, coat=next((o for o in opts if o.startswith("#")), "#f59e0b"), crouch="crouch" in opts)
    elif style == "snowman":                         # "snowman", "snowman:scarf:#dc2626", "snowman:drip:scarf:#dc2626"
        opts = arg.split(":") if arg else []
        sc_ = next((o for o in opts if o.startswith("#")), "#dc2626") if "scarf" in opts else None
        snowman(k, scarf=sc_, drip="drip" in opts, hat="hat" in opts)
    elif style == "roof_snow":
        roof_snow(k)
    elif style == "ghost":                           # "ghost", "ghost:sad", "ghost:cap:#1e3a8a", "ghost:sad:bow:#f472b6"
        opts = arg.split(":") if arg else []
        ghost(k, hat=next((o for o in opts if o in ("cap", "beanie", "bow")), None),
              color=next((o for o in opts if o.startswith("#")), None), sad="sad" in opts)
    elif style == "backpack":                        # "backpack", "backpack:sleep", "backpack:#16a34a"
        opts = arg.split(":") if arg else []
        backpack(k, color=next((o for o in opts if o.startswith("#")), "#2563eb"), sleep="sleep" in opts)
    elif style == "pixel":                           # "pixel", "pixel:#shirt:#pants:#skin"
        cols = [o for o in (arg.split(":") if arg else []) if o.startswith("#")]
        dflt = ["#dc2626", "#1f2a44", "#f5c89a"]
        pixel(k, *(cols + dflt[len(cols):])[:3], hair=cols[3] if len(cols) > 3 else None)
    elif style == "gift_kid":                        # "gift_kid", "gift_kid:#paper:#ribbon[:#hair]"
        cols = [o for o in (arg.split(":") if arg else []) if o.startswith("#")]
        gift_kid(k, paper=cols[0] if cols else "#dc2626", ribbon=cols[1] if len(cols) > 1 else "#facc15",
                 hair=cols[2] if len(cols) > 2 else None)
    elif style == "bow_kid":                         # "bow_kid", "bow_kid:#ribbon[:#cap]"
        cols = [o for o in (arg.split(":") if arg else []) if o.startswith("#")]
        bow_kid(k, ribbon=cols[0] if cols else "#dc2626", hat=cols[1] if len(cols) > 1 else None)
    elif style == "cookie_kid":                      # "cookie_kid", "cookie_kid:cap:#2563eb"
        opts = arg.split(":") if arg else []
        cookie_kid(k, hat="cap" if "cap" in opts else None, color=next((o for o in opts if o.startswith("#")), None))
    elif style == "gatekeeper":                      # "gatekeeper", "gatekeeper:reach", "gatekeeper:wide:red"
        opts = arg.split(":") if arg else []
        gatekeeper(k, pose=next((o for o in opts if o in ("down", "reach", "wide")), "down"), red="red" in opts)
    else:
        raise ValueError("unknown creature style %r" % style_spec)
    k.root.location = loc
    k.root.rotation_euler = (0, 0, math.radians(yaw))
    k.root.scale = (scale, scale, scale)
    return k.root


def is_bug(style_spec):
    return str(style_spec).partition(":")[0] in STYLES
