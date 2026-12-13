"""Moods: sun (or moon) key, sky/ground ambient, fill, rim, sky gradient, fog, grade, practical lights.
Light comes from the lens's front-left and stays constant inside a shot (shadows never swim).

day     bright game-engine afternoon, sun 33 deg, warm key, cool fill
golden  low warm sun (14 deg), long shadows, warm sky, for drama and endings
night   cool moonlight, dark blue sky with stars, warm practical lamps (lamps, windows, screens, neon) carry the scene
space   black sky with stars, hard white sun, dim ambient, a planet in the sky (set 'space')
"""
import math

import numpy as np

from .mesh import _unit, hexc, to_lin


class Mood:
    def __init__(self, name, **k):
        self.name = name
        self.sky = [hexc(c) for c in k.get('sky', ('#355fae', '#5b86cc', '#a8c0dc'))]
        self.sky_el = k.get('sky_el', (55, 18, 0))
        self.hemi_sky = to_lin(hexc(k.get('hemi_sky', '#c4d3ec')))
        self.hemi_ground = to_lin(hexc(k.get('hemi_ground', '#6d6448')))
        self.hemi = k.get('hemi', 0.36)
        self.sun_col = to_lin(hexc(k.get('sun_col', '#ffe2bd')))
        self.sun = k.get('sun', 1.65)
        self.sun_el = k.get('sun_el', 33)
        self.sun_az = k.get('sun_az', 42)
        self.fill_col = to_lin(hexc(k.get('fill_col', '#9fb6e0')))
        self.fill = k.get('fill', 0.16)
        self.rim_col = to_lin(hexc(k.get('rim_col', '#ffe6c8')))
        self.rim = k.get('rim', 1.3)
        self.exposure = k.get('exposure', 1.0)
        self.fog_start, self.fog_len = k.get('fog', (45.0, 220.0))
        self.sat = k.get('sat', 1.0)
        self.dof = k.get('dof', 0.0)            # background blur off by default
        self.stars = k.get('stars', 0.0)
        self.glow = k.get('glow', '#fff2d0')          # sun glow colour in the sky
        self.practical = k.get('practical', 0.35)     # strength of the set's practical lights (0 = off)
        self.windows_lit = k.get('windows_lit', False)
        self.clouds = k.get('clouds', 0.45)                 # cloud cover 0..1 (0 = clear)
        self.cloud_col = k.get('cloud_col', '#f4f6fb')
        self.points = []                              # filled per shot from the set: [(pos, rgb_lin, strength, radius)]

    def dirs(self, cam):
        """Key from the lens's front-left (behind-left of the camera), fill front-right, rim behind the subject."""
        back = _unit(np.array([-cam.f[0], 0, -cam.f[2]]))

        def rot(v, deg, el):
            a = math.radians(deg)
            x = v[0] * math.cos(a) - v[2] * math.sin(a)
            z = v[0] * math.sin(a) + v[2] * math.cos(a)
            e = math.radians(el)
            return _unit(np.array([x * math.cos(e), math.sin(e), z * math.cos(e)]))
        self.L = rot(back, -self.sun_az, self.sun_el)
        self.F = rot(back, 50, 20)
        self.R = rot(-back, 25, 32)


MOODS = {
    'day': dict(),
    'golden': dict(sky=('#4a62a8', '#d9987a', '#ffcf8c'), sky_el=(60, 22, 0), sun=1.65, sun_col='#ffc480', sun_el=15,
                   sun_az=50, hemi=0.4, hemi_sky='#c8bcd8', hemi_ground='#6a5034', fill=0.14, fill_col='#9fb4e8',
                   rim=1.7, rim_col='#ffcc8a', fog=(40.0, 160.0), sat=1.02, glow='#ffd49a', practical=0.5,
                   clouds=0.7, cloud_col='#ffd9b0'),
    'night': dict(sky=('#070b1c', '#132448', '#28406e'), sky_el=(60, 15, 0), sun=0.32, sun_col='#9fb8ff', sun_el=40,
                  sun_az=30, hemi=0.16, hemi_sky='#5a72b0', hemi_ground='#262230', fill=0.08, fill_col='#6d82c8',
                  rim=0.9, rim_col='#a9c4ff', fog=(18.0, 70.0), sat=0.95, stars=1.0, glow='#9fb4e8', practical=1.0,
                  windows_lit=True, clouds=0.35, cloud_col='#2a3654'),
    'space': dict(sky=('#000003', '#05060f', '#141a33'), sky_el=(60, 10, 0), sun=1.7, sun_col='#fff6ea', sun_el=28,
                  sun_az=60, hemi=0.12, hemi_sky='#7d8ab8', hemi_ground='#3a3440', fill=0.1, fill_col='#8a98d8',
                  rim=1.4, rim_col='#d8e4ff', fog=(60.0, 400.0), sat=0.95, stars=1.0, glow='#fff0dc', practical=0.8,
                  clouds=0.0),
}


def get(name):
    if name not in MOODS:
        raise ValueError('unknown mood %r (choose: %s)' % (name, ', '.join(MOODS)))
    return Mood(name, **MOODS[name])
