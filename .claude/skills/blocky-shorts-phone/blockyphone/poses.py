"""Pose kit for rigid blocky characters. A pose is a dict of joint angles (radians) and offsets (metres).
Gestures have anticipation -> move with overshoot -> settle, and can be layered. Walks are driven by distance
travelled, so feet never slide.

Gestures (act names): wave point cheer shrug recoil sit talk nod shake think facepalm jump clap pop cry dance
look idle. Each takes the time since it started (u, seconds) and optional args."""
import math

import numpy as np


def pose(**k):
    p = dict(x=0.0, z=0.0, yaw=0.0, pitch=0.0, sway=0.0, twist=0.0, bob=0.0, lift=0.0, legL=0.0, legR=0.0,
             armL=0.0, armR=0.0, outL=0.07, outR=0.07, headPitch=0.0, headYaw=0.0, headRoll=0.0)
    p.update(k)
    return p


# ---------------------------------------------------------------------------------------------------- easing
def clamp01(u):
    return 0.0 if u < 0 else 1.0 if u > 1 else u


def smooth(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


def ease_in(u):
    u = clamp01(u)
    return u * u * u


def ease_out(u):
    u = clamp01(u)
    return 1 - (1 - u) ** 3


def back_out(u, s=2.2):
    u = clamp01(u)
    v = u - 1
    return 1 + v * v * ((s + 1) * v + s)


def settle(u, amp=1.0, freq=2.2, damp=5.0):
    if u <= 0:
        return 0.0
    return amp * math.exp(-damp * u) * math.sin(2 * math.pi * freq * u)


EASE = {'s': smooth, 'in': ease_in, 'out': ease_out, 'back': back_out, 'lin': clamp01}


def keys(t, ks):
    """[(time, value), (time, value, ease), ...]: the ease of a key shapes the segment that ends at it."""
    if t <= ks[0][0]:
        return ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            e = EASE[b[2] if len(b) > 2 else 's']
            return a[1] + (b[1] - a[1]) * e((t - a[0]) / max(1e-6, b[0] - a[0]))
    return ks[-1][1]


def env(u, dur, fade_in=0.12, fade_out=0.25):
    """Weight of a gesture: 0 before, eases in, holds, eases out after dur (dur None = holds forever)."""
    if u < 0:
        return 0.0
    w = smooth(u / fade_in)
    if dur is not None:
        w *= 1 - smooth((u - dur) / fade_out)
    return w


# ---------------------------------------------------------------------------------------------------- layers
def alive(p, t, seed=0.0, amt=1.0):
    """Idle: breathing, small sway, head drift, arms drift. Nobody ever stands still."""
    q = dict(p)
    q['bob'] += amt * (-0.006 - 0.006 * math.sin(2 * math.pi * 0.42 * t + seed))          # breathing (sinks only)
    shift = math.sin(2 * math.pi * 0.17 * t + seed * 1.7)                                # weight from leg to leg
    q['sway'] += amt * (0.045 * shift + 0.012 * math.sin(2 * math.pi * 0.5 * t + seed))
    q['twist'] += amt * 0.05 * math.sin(2 * math.pi * 0.13 * t + seed * 2.3)
    q['legL'] += amt * 0.05 * max(0.0, shift)
    q['legR'] += amt * 0.05 * max(0.0, -shift)
    # glances: the head settles on a new direction every ~2.5 s (eased), plus a small drift
    g = (t * 0.4 + seed * 0.37)
    k0, f = int(math.floor(g)), g - math.floor(g)
    def gl(k):
        return ((k * 7919 + int(seed * 100)) % 9 - 4) * 0.06
    q['headYaw'] += amt * (gl(k0) + (gl(k0 + 1) - gl(k0)) * smooth((f - 0.75) / 0.25) + 0.03 * math.sin(2 * math.pi * 0.23 * t))
    q['headPitch'] += amt * 0.03 * math.sin(2 * math.pi * 0.37 * t + seed)
    # relaxed arms: slightly forward and apart, out of step with each other
    q['armL'] += amt * (0.1 + 0.05 * math.sin(2 * math.pi * 0.29 * t + seed + 1))
    q['armR'] += amt * (0.08 + 0.05 * math.sin(2 * math.pi * 0.31 * t + seed + 2))
    q['outL'] += amt * (0.04 + 0.03 * math.sin(2 * math.pi * 0.42 * t + seed + 1))
    q['outR'] += amt * (0.04 + 0.03 * math.sin(2 * math.pi * 0.38 * t + seed + 2))
    return q


def walk(p, dist, speed, stride=0.52, run=False):
    q = dict(p)
    w = clamp01(speed / (2.2 if run else 1.0))
    ph = math.pi * dist / (stride * (1.5 if run else 1.0))
    A = math.radians(42 if run else 30) * w
    s = math.sin(ph)
    lag = math.sin(ph - 0.35)
    q['legL'] += A * s
    q['legR'] -= A * s
    q['armL'] -= 0.85 * A * lag
    q['armR'] += 0.85 * A * lag
    q['outL'] += 0.06 * w
    q['outR'] += 0.06 * w
    q['bob'] += (-0.028 * s * s + 0.012) * w * (1.6 if run else 1)
    q['sway'] += 0.05 * s * w
    q['twist'] += 0.11 * s * w
    q['pitch'] += (0.16 if run else 0.07) * w
    q['headYaw'] -= 0.08 * s * w
    q['headPitch'] += 0.03 * math.cos(2 * ph) * w - (0.08 if run else 0) * w
    return q


def look_at(p, target, amount=1.0, limit=(1.1, 0.5), eye_h=1.25):
    q = dict(p)
    dx, dz = target[0] - p['x'], target[2] - p['z']
    yaw = math.atan2(dx, dz) - p['yaw'] - p.get('twist', 0)
    yaw = (yaw + math.pi) % (2 * math.pi) - math.pi
    pitch = -math.atan2(target[1] - eye_h, math.hypot(dx, dz) + 1e-6)
    q['headYaw'] += max(-limit[0], min(limit[0], yaw)) * amount
    q['headPitch'] += max(-limit[1], min(limit[1], pitch)) * amount
    return q


# ---------------------------------------------------------------------------------------------------- gestures
# each: f(p, u, w, args) -> p ; u = seconds since start, w = envelope weight 0..1

def g_wave(p, u, w, a):
    side = a.get('side', 'R')
    o, arm = ('outR', 'armR') if side == 'R' else ('outL', 'armL')
    r = keys(u, [(0.0, 0.0), (0.1, -0.15, 'out'), (0.48, 2.55, 'back')])          # <= ~6 rad/s: no ghosting
    p[o] += w * max(0.0, r)
    p[arm] += w * keys(u, [(0.0, 0.0), (0.1, -0.3), (0.32, 0.25)])
    if u > 0.3:
        s = math.sin(2 * math.pi * 2.6 * (u - 0.3))
        p[o] += w * 0.28 * s
        p['headRoll'] += w * (0.035 * s + 0.06) * (1 if side == 'R' else -1)
    p['sway'] += w * -0.04 * (1 if side == 'R' else -1)
    return p


def g_point(p, u, w, a):
    """Points to the side of the frame with the arm away from the body; 'side' L or R (the character's)."""
    side = a.get('side', 'L')
    o, arm = ('outL', 'armL') if side == 'L' else ('outR', 'armR')
    k = keys(u, [(0.0, 0.0), (0.1, -0.3, 'out'), (0.33, 1.0, 'back')])
    p[o] += w * 1.45 * max(k, 0)
    p[arm] += w * 0.35 * k
    p['twist'] += w * 0.25 * max(k, 0) * (1 if side == 'L' else -1)
    p['sway'] += w * 0.06 * max(k, 0) * (1 if side == 'L' else -1)
    p['headYaw'] += w * 0.7 * smooth(u / 0.18) * (1 if side == 'L' else -1)
    if u > 0.35:
        p[o] += w * 0.05 * math.sin(2 * math.pi * 1.5 * (u - 0.35))
    return p


def g_point_fwd(p, u, w, a):
    side = a.get('side', 'R')
    arm = 'armR' if side == 'R' else 'armL'
    k = keys(u, [(0.0, 0.0), (0.1, -0.3, 'out'), (0.3, 1.0, 'back')])
    p[arm] += w * 1.5 * k
    p['pitch'] += w * 0.06 * max(k, 0)
    return p


def g_cheer(p, u, w, a):
    dip = keys(u, [(0.0, 0.0), (0.16, 1.0, 'out'), (0.24, 0.0, 'in')])
    p['bob'] += w * -0.07 * dip
    p['pitch'] += w * 0.18 * dip
    p['armL'] += w * -0.5 * dip
    p['armR'] += w * -0.5 * dip
    up = keys(u, [(0.18, 0.0), (0.55, 1.0, 'back')])
    p['outL'] += w * 2.6 * up
    p['outR'] += w * 2.6 * up
    if a.get('jump', True):
        air = clamp01((u - 0.22) / 0.42)
        hop = math.sin(math.pi * air) if 0.22 < u < 0.64 else 0.0
        p['lift'] += w * 0.3 * hop
        p['legL'] += w * 0.35 * hop
        p['legR'] -= w * 0.25 * hop
        land = u - 0.64
        if 0 < land < 0.6:
            p['bob'] += w * -0.06 * math.exp(-8 * land) * math.cos(10 * land)
    if u > 0.74:
        s = math.sin(2 * math.pi * 2.2 * (u - 0.74))
        p['outL'] += w * 0.25 * s
        p['outR'] -= w * 0.25 * s
    return p


def g_shrug(p, u, w, a):
    k = keys(u, [(0.0, 0.0), (0.22, 1.0, 'back'), (0.7, 1.0), (1.0, 0.6)])
    p['outL'] += w * 0.75 * k
    p['outR'] += w * 0.75 * k
    p['armL'] += w * 0.6 * k
    p['armR'] += w * 0.6 * k
    p['headRoll'] += w * 0.16 * k
    p['bob'] += w * 0.015 * k
    p['headPitch'] += w * -0.05 * k
    return p


def g_recoil(p, u, w, a):
    r = keys(u, [(0.0, 0.0), (0.06, -0.06, 'in'), (0.2, 1.0, 'back'), (0.7, 0.75), (1.2, 0.65)])
    p['pitch'] += w * -0.2 * r
    p['headPitch'] += w * -0.16 * r
    for k in ('outL', 'outR'):
        p[k] += w * 0.55 * r
    for k in ('armL', 'armR'):
        p[k] += w * 0.55 * r
    p['bob'] += w * -0.025 * r
    return p


def g_sit(p, u, w, a):
    """Sits on a seat of height a['h'] (default 0.45 m)."""
    k = keys(u, [(0.0, 0.0), (0.35, 1.0, 'out')])
    h = a.get('h', 0.45)
    p['legL'] += w * k * 1.45
    p['legR'] += w * k * 1.45
    p['bob'] += w * k * (h - 0.54 + 0.02)
    p['pitch'] += w * k * -0.05
    p['armL'] += w * k * 0.35
    p['armR'] += w * k * 0.35
    return p


def g_talk(p, u, w, a):
    """Talking hands: alternating small beats on the stressed words (driven by time)."""
    side = math.sin(2 * math.pi * 0.9 * u)
    beat = abs(math.sin(2 * math.pi * 1.8 * u))
    p['armR'] += w * (0.45 + 0.25 * beat * (side > 0))
    p['armL'] += w * (0.35 + 0.25 * beat * (side <= 0))
    p['outR'] += w * 0.12
    p['outL'] += w * 0.12
    p['headPitch'] += w * 0.05 * math.sin(2 * math.pi * 2.0 * u)
    p['headRoll'] += w * 0.04 * math.sin(2 * math.pi * 0.7 * u)
    return p


def g_nod(p, u, w, a):
    p['headPitch'] += w * 0.22 * math.sin(2 * math.pi * 2.2 * u) * math.exp(-1.2 * u) * (u < 1.4)
    return p


def g_shake(p, u, w, a):
    p['headYaw'] += w * 0.35 * math.sin(2 * math.pi * 2.4 * u) * math.exp(-0.9 * u) * (u < 1.6)
    return p


def g_think(p, u, w, a):
    k = keys(u, [(0.0, 0.0), (0.3, 1.0, 'back')])
    p['armR'] += w * 1.55 * k
    p['outR'] += w * -0.35 * k
    p['headRoll'] += w * 0.12 * k
    p['headPitch'] += w * -0.1 * k
    p['headYaw'] += w * 0.15 * k
    return p


def g_facepalm(p, u, w, a):
    k = keys(u, [(0.0, 0.0), (0.1, -0.2), (0.3, 1.0, 'back')])
    p['armR'] += w * 2.35 * max(k, 0)
    p['outR'] += w * -0.32 * max(k, 0)
    p['headPitch'] += w * 0.3 * max(k, 0)
    p['pitch'] += w * 0.08 * max(k, 0)
    return p


def g_jump(p, u, w, a):
    dip = keys(u, [(0.0, 0.0), (0.15, 1.0, 'out'), (0.22, 0.0, 'in')])
    p['bob'] += w * -0.06 * dip
    air = clamp01((u - 0.2) / 0.45)
    hop = math.sin(math.pi * air) if 0.2 < u < 0.65 else 0.0
    p['lift'] += w * a.get('h', 0.35) * hop
    p['legL'] += w * 0.3 * hop
    p['legR'] -= w * 0.3 * hop
    p['outL'] += w * 0.6 * hop
    p['outR'] += w * 0.6 * hop
    return p


def g_clap(p, u, w, a):
    k = keys(u, [(0.0, 0.0), (0.2, 1.0, 'back')])
    c = 0.5 + 0.5 * math.sin(2 * math.pi * 3.0 * u)
    p['armL'] += w * 1.25 * k
    p['armR'] += w * 1.25 * k
    p['outL'] += w * (-0.12 - 0.12 * c) * k
    p['outR'] += w * (-0.12 - 0.12 * c) * k
    return p


def g_pop(p, u, w, a):
    """Quick squash-free 'pop' on the spot: dip, rise past, settle (for reveals)."""
    p['bob'] += w * (-0.05 * keys(u, [(0.0, 0.0), (0.1, 1.0), (0.22, 0.0)]) + 0.03 * settle(u - 0.22, 1.0, 2.5, 5.0))
    p['outL'] += w * 0.35 * keys(u, [(0.1, 0.0), (0.25, 1.0, 'back')])
    p['outR'] += w * 0.35 * keys(u, [(0.1, 0.0), (0.25, 1.0, 'back')])
    return p


def g_cry(p, u, w, a):
    k = keys(u, [(0.0, 0.0), (0.4, 1.0)])
    p['armL'] += w * 2.1 * k
    p['armR'] += w * 2.1 * k
    p['outL'] += w * -0.25 * k
    p['outR'] += w * -0.25 * k
    p['headPitch'] += w * 0.25 * k
    p['bob'] += w * 0.012 * math.sin(2 * math.pi * 3 * u) * k
    return p


def g_dance(p, u, w, a):
    b = math.sin(2 * math.pi * 1.9 * u)
    p['bob'] += w * -0.03 * abs(b)
    p['sway'] += w * 0.12 * b
    p['outL'] += w * (0.8 + 0.5 * b)
    p['outR'] += w * (0.8 - 0.5 * b)
    p['headRoll'] += w * 0.1 * b
    p['legL'] += w * 0.2 * max(0, b)
    p['legR'] += w * 0.2 * max(0, -b)
    return p


def g_confess(p, u, w, a):
    """Hand on the chest ('it was me'), head down, then opens the hand toward the listener."""
    k = keys(u, [(0.0, 0.0), (0.12, -0.15), (0.35, 1.0, 'back')])
    o = keys(u, [(0.6, 0.0), (0.9, 1.0, 'back')])
    p['armR'] += w * (1.05 * max(k, 0) - 0.2 * o)
    p['outR'] += w * (-0.5 * max(k, 0) + 0.75 * o)
    p['armL'] += w * 0.45 * o
    p['outL'] += w * 0.35 * o
    p['headPitch'] += w * (0.16 * max(k, 0) - 0.16 * o)
    p['pitch'] += w * 0.05 * max(k, 0)
    return p


def g_stagger(p, u, w, a):
    """Struggles under a weight: wobble, sink, catch the balance."""
    s = math.sin(2 * math.pi * 1.6 * u)
    p['sway'] += w * 0.08 * s
    p['bob'] += w * (-0.04 - 0.02 * abs(s))
    p['pitch'] += w * 0.15
    p['outL'] += w * (0.35 + 0.2 * s)
    p['outR'] += w * (0.35 - 0.2 * s)
    p['legL'] += w * 0.12 * s
    p['legR'] -= w * 0.12 * s
    return p


GESTURES = {'wave': (g_wave, 1.6), 'point': (g_point, 1.4), 'point_fwd': (g_point_fwd, 1.2), 'cheer': (g_cheer, 1.6),
            'shrug': (g_shrug, 1.2), 'recoil': (g_recoil, 1.4), 'sit': (g_sit, None), 'talk': (g_talk, None),
            'nod': (g_nod, 1.2), 'shake': (g_shake, 1.4), 'think': (g_think, 1.6), 'facepalm': (g_facepalm, 1.4),
            'jump': (g_jump, 0.9), 'clap': (g_clap, 1.4), 'pop': (g_pop, 0.8), 'cry': (g_cry, 1.8),
            'dance': (g_dance, None), 'confess': (g_confess, 1.6), 'stagger': (g_stagger, 1.4)}
ACTS = sorted(GESTURES) + ['walk', 'run', 'idle', 'turn', 'look', 'stand', 'drop', 'teleport']
