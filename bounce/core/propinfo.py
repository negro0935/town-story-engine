"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    "cake":         dict(size=(1.9, 1.9, 1.3), hand=True),               # birthday cake, held flat (2026-12-05)
    "balloons":     dict(size=(2.6, 1.6, 8.4)),                          # party balloons on strings
    # candy rain (2026-12-08)
    "candy_pile":   dict(size=(4.8, 4.8, 1.6)),                          # dome; scale 2.6 buries a kid to the chin
    "candy_mound":  dict(size=(5.2, 5.2, 3.2)),                          # steep; buries a kid to the chin
    "candy_scatter": dict(size=(8.0, 6.0, 0.4)),
    "candy_bag":    dict(size=(2.6, 2.4, 2.8)),
    "broccoli_pile": dict(size=(4.4, 4.4, 1.9)),
    "lollipop":     dict(size=(1.1, 0.2, 1.9), hand=True),
    "crayon_broken": dict(size=(1.9, 0.4, 0.4), hand=True),
    # burp swap (2026-12-09)
    "pudding":      dict(size=(0.8, 0.8, 1.1), hand=True),
    "pudding_cups": dict(size=(2.2, 2.0, 0.75)),
    "homework_stack": dict(size=(1.8, 2.1, 5.3)),
    "school_desk":  dict(size=(2.6, 1.9, 2.75)),
    # flame video (2026-12-12)
    "umbrella":     dict(size=(4.0, 4.0, 5.6), hand=True, grip=(0.0, -0.4, -1.7)),
    "gingerbread":  dict(size=(1.3, 0.15, 1.35), hand=True),
    "tv_news":      dict(size=(3.4, 1.6, 3.4)),
    "xmas_lights":  dict(size=(41.0, 4.0, 18.0)),
    "present":      dict(size=(1.1, 1.0, 1.4), hand=True),
    "present_green": dict(size=(1.3, 1.1, 1.2)),
    "present_blue": dict(size=(0.9, 0.9, 1.6)),
    "present_big":  dict(size=(2.6, 2.2, 2.9), hand=True),
    "present_pile": dict(size=(4.4, 3.0, 1.6)),
    "snow_globe":   dict(size=(1.1, 1.1, 1.5), hand=True),
    "snow_globe_shaken": dict(size=(1.1, 1.1, 1.5), hand=True),
    "snow_globe_cousin": dict(size=(1.1, 1.1, 1.5), hand=True),
    "snow_globe_giant": dict(size=(11.4, 11.4, 7.8), clear=True),        # see-through glass: never blocks a shot
    "elf_doll":     dict(size=(1.1, 1.2, 2.6), hand=True),
    "elf_doll_jake": dict(size=(1.1, 1.2, 2.6)),
    "elf_doll_andy": dict(size=(1.1, 1.2, 2.6)),
    "elf_doll_falling": dict(size=(1.1, 0.6, 3.2)),
    "cookie_plate": dict(size=(2.4, 1.7, 0.8)),
    "cookie_plate_empty": dict(size=(2.4, 1.7, 0.8)),
    "crumbs_floor": dict(size=(7.0, 6.0, 0.2), clear=True),
    "chimney":      dict(size=(3.9, 3.9, 2.8), clear=True),
    "fries_mountain": dict(size=(9.0, 7.5, 6.5), clear=True),
    "pizza_plate":  dict(size=(1.4, 1.4, 0.2), hand=True),
    "light_switch": dict(size=(1.1, 0.5, 1.6)),
    "light_switch_off": dict(size=(1.1, 0.5, 1.6)),
    "shadow_pool":  dict(size=(2.6, 4.2, 0.06), clear=True),
    "window_sun":   dict(size=(3.2, 0.2, 3.2), clear=True),
    "apple":        dict(size=(1.1, 1.1, 1.2), hand=True),
    "apple_bitten": dict(size=(1.1, 1.1, 1.2), hand=True),
    "apple_alive":  dict(size=(3.6, 2.2, 2.4)),
    "apple_cursed": dict(size=(3.2, 2.2, 2.6)),
    "order_pages":  dict(size=(2.4, 0.2, 2.1), hand=True),
    "order_three":  dict(size=(4.8, 0.3, 2.1), clear=True),
    "cookie_giant": dict(size=(6.8, 1.2, 6.8), clear=True),
    "hairnet":      dict(size=(1.8, 1.8, 1.1), hand=True),
    "tray_plain":   dict(size=(3.0, 1.7, 0.26), clear=True),
    "hot_pup":      dict(size=(3.4, 1.9, 2.0), clear=True),
    "fan_desk":     dict(size=(2.0, 1.2, 2.6), clear=True),
    "heap_fries":   dict(size=(7.6, 5.4, 1.9), clear=True),
    "heap_pizza":   dict(size=(6.0, 4.2, 3.0), clear=True),
    "heap_trays":   dict(size=(4.6, 3.8, 4.0), clear=True),
    "floor_slab":   dict(size=(8.0, 6.0, 0.02), clear=True),
    # called_it (2026-12-28): kids turned into what they were called
    "kid_cookie_shock": dict(size=(3.2, 0.8, 3.6), clear=True),
    "kid_potato_shock": dict(size=(2.8, 2.0, 2.9), clear=True),
    "kid_pumpkin_shock": dict(size=(3.4, 3.2, 3.7), clear=True),
    "kid_pumpkin_joy": dict(size=(3.4, 3.2, 3.7), clear=True),
    "kid_wheel_dizzy": dict(size=(3.3, 3.3, 3.3), clear=True),
    "kid_wheel_joy": dict(size=(3.3, 3.3, 3.3), clear=True),
    "kid_chicken_shock": dict(size=(2.6, 2.6, 3.6), clear=True),
    "kid_shrimp_shock": dict(size=(2.6, 1.6, 3.0), clear=True),
    "kid_shrimp_scream": dict(size=(2.6, 1.6, 3.0), clear=True),
    "kid_shrimp_sad": dict(size=(2.6, 1.6, 3.0), clear=True),
    "kid_shrimp_grin": dict(size=(2.6, 1.6, 3.0), clear=True),
    "kid_world_shock": dict(size=(3.6, 3.4, 4.0), clear=True),
    "kid_world_furious": dict(size=(3.6, 3.4, 4.0), clear=True),
    "kid_world_talk": dict(size=(3.6, 3.4, 4.0), clear=True),
    "egg_big":      dict(size=(1.0, 1.0, 1.3), clear=True),
    "fishbowl":     dict(size=(3.4, 3.4, 2.8), clear=True),
    "splash_drops": dict(size=(5.0, 3.0, 4.0), clear=True),
    "headphones":   dict(size=(1.9, 0.6, 1.9), hand=True),
    "star_field":   dict(size=(60.0, 2.0, 60.0), clear=True),
    "wall_shelf":   dict(size=(6.0, 1.4, 1.1)),
    "side_table":   dict(size=(2.8, 2.8, 2.6)),
    "school_bell":  dict(size=(1.8, 1.0, 1.8)),
    "car_keys":     dict(size=(1.2, 1.6, 0.3), hand=True),
    "alarm_clock":  dict(size=(1.2, 0.6, 0.8)),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
}
HAND = {k for k, v in PROPS.items() if v.get("hand")}
CLEAR = {k for k, v in PROPS.items() if v.get("clear")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
    "driveway": {"step": (0.0, 0.0, 0.0, 1.0)},     # add the step block: {"pos": [0, -0.3, 0], "size": [3.2, 1.6, 1.0]}
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
