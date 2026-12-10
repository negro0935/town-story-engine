"""Dinosaur check (dino facts, 2026-12-10): python bounce/run.py bounce/scenes/dinotest.py --fps 24 --sheet-only
-> one still per dinosaur, a kid beside it for size, from a 3/4 front angle: trex, trex:open, stego, longneck.
SC=2.5 sets the dinosaur scale, SET=baseplate by default.
"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C  # noqa

SC = float(os.environ.get("SC", 2.5))
DINOS = os.environ.get("ONLY", "trex,trex:open,stego,longneck").split(",")


def build():
    n = len(DINOS)
    S = anim.Scene("dinotest", duration=n / 24, set_name=os.environ.get("SET", "baseplate"))
    kid = S.actor("red", avatar="red", x=-7.0, y=6.0, yaw=0)
    for k, style in enumerate(DINOS):
        t0, t1 = k / 24, (k + 1) / 24 - 1e-3
        vis = [[0.0, k == 0]] + ([[t0, True]] if k else []) + [[t1 + 1e-4, False]]
        keys = [(0.0, 3.0, 0.0, 25.0, 0.0, 0.0), (S.duration + 0.1, 3.0, 0.0, 25.0, 0.0, 0.0)]
        S.props.append(dict(kind="turkey", pos=(3.0, 0.0, 0.0), yaw=25.0, scale=SC, path=keys, style=style, vis=vis))
        h = 10.5 if style == "longneck" else 7.0
        box = dict(pos=(-1.0, 1.0, 0.0), size=(16.0 + 2 * SC, 6.0 * SC, h * SC))
        C.shot(S, t0, box, size="wide", height="chest", az=15, move="hold")
    return S
