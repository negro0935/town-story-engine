"""python blocky.py check PROJECT: numeric checks on plan.json and final.mp4.

Plan: cuts on word onsets, cut pace, push-ins, framing (heads inside the frame, close-up head size), captions (1-2
words, inside the safe width, on the 68 % line), length. Video: 1080x1920, 30 fps, black frames, flicker inside shots,
loudness -14 LUFS / true peak, duration."""
import json
import math
import os
import re
import subprocess

import numpy as np

from . import characters as C
from . import director as dr
from .render import ffmpeg_exe, n_frames
from .text import MAX_W, SIZE, width_of


def _probe(path):
    r = subprocess.run([ffmpeg_exe(), '-hide_banner', '-i', path], stderr=subprocess.PIPE, text=True, encoding='utf-8',
                       errors='replace')
    s = r.stderr
    m = re.search(r'Video:.*?(\d{3,4})x(\d{3,4})', s)
    fps = re.search(r'([\d.]+) fps', s)
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', s)
    dur = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3)) if d else 0
    return (int(m.group(1)), int(m.group(2))) if m else None, float(fps.group(1)) if fps else None, dur


def _lumas(path, w=54, h=96):
    raw = subprocess.run([ffmpeg_exe(), '-v', 'error', '-i', path, '-vf', 'scale=%d:%d' % (w, h), '-f', 'rawvideo',
                          '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE, check=True).stdout
    a = np.frombuffer(raw, np.uint8)
    return a.reshape(-1, h, w).astype(np.float32)


def project_head(st, t, w=720, h=1280):
    """Screen positions (0..1) and head size (fraction of the frame width) of every cast head at t."""
    from .deferred import Cam
    pos, tgt, fov, roll, foc = st.camera(t, w, h)
    cam = Cam(pos, tgt, fov, roll, w, h)
    out = {}
    for name in (st.shot_at(t).get('cast') or st.cast):
        p, *_ = st.actor(name, t, pos)
        hp = C.head_pos(st.looks[name], p)
        c = cam.cam(hp)
        if c[2] <= 0.1:
            continue
        sx, sy = cam.proj(c)
        hw = C.dims(st.looks[name])['hw']
        out[name] = (sx / w, sy / h, cam.focal * hw / c[2] / w)
    return out


def run(project):
    fails, warns = [], []

    def ok(c, msg, hard=True):
        if not c:
            (fails if hard else warns).append(msg)
    plan = json.load(open(os.path.join(project, 'plan.json'), encoding='utf-8'))
    words, dur = plan['words'], plan['duration']
    onsets = [w['s'] for w in words]
    cuts = [b['t'] for s in plan['shots'] for b in s['beats']][1:]
    lens = np.diff([0.0] + cuts + [dur])
    print('duration %.2f s | %d shots | %d cuts | median shot %.2f s | %d captions'
          % (dur, len(plan['shots']), len(cuts), float(np.median(lens)), len(plan['captions'])))
    # cuts on words
    off = [c for c in cuts if min(abs(c - o) for o in onsets) > 1.0 / 30 + 1e-6]
    ok(not off, 'cuts not on a word onset at %s' % ', '.join('%.2f' % c for c in off))
    ok(1.1 <= float(np.median(lens)) <= 1.7, 'median shot %.2f s (target ~1.25-1.6)' % float(np.median(lens)), hard=False)
    ok(lens.max() <= 3.0, 'a shot lasts %.1f s (keep under ~2.5 s; the camera must keep moving)' % lens.max(), hard=False)
    ok(20 <= dur <= 40 or dur <= 12, 'length %.1f s (target 20-40 s; templates ~10 s)' % dur, hard=False)
    # framing: sample 4 times per beat
    st = dr.Story(plan)
    bad_frames = 0
    small = []
    for s in plan['shots']:
        for i, b in enumerate(s['beats']):
            e = s['beats'][i + 1]['t'] if i + 1 < len(s['beats']) else s['t1']
            for k in range(4):
                t = b['t'] + (e - b['t']) * (k + 0.5) / 4
                heads = project_head(st, t)
                on = s['on'] if isinstance(s['on'], list) else [s['on'] or next(iter(st.cast))]
                if b['frame'] == 'ots':
                    on = on[1:]                        # over the shoulder: the near person is meant to be cut
                for name in on:
                    if name not in heads:
                        bad_frames += 1
                        fails.append('%.2f s: %s is behind the camera' % (t, name))
                        continue
                    x, y, hw = heads[name]
                    if not (0.04 <= x <= 0.96 and 0.05 <= y <= 0.9):
                        bad_frames += 1
                        if bad_frames <= 6:
                            fails.append('%.2f s: head of %s at (%.2f, %.2f) of the frame - outside the margins' % (t, name, x, y))
                    if b['frame'] in ('close',) and not 0.25 <= hw <= 0.6:
                        small.append('%.2f s: close-up head width %.0f %% of the frame (25-45 %%)' % (t, hw * 100))
    for m in small[:4]:
        warns.append(m)
    print('framing: %d sample(s) with a head outside the margins' % bad_frames)
    # captions
    for c in plan['captions']:
        txt = ' '.join(c['words'])
        ok(len(c['words']) <= 2, 'caption with %d words: %s' % (len(c['words']), txt))
        if width_of(txt.lower(), SIZE) > 1080 * MAX_W:
            warns.append('caption "%s" is wider than the safe width: it is shrunk to fit' % txt)
    # video
    final = os.path.join(project, 'final.mp4')
    if os.path.exists(final):
        size, fps, vdur = _probe(final)
        print('final.mp4: %s @ %s fps, %.2f s' % (size, fps, vdur))
        ok(size == (1080, 1920), 'resolution %s (need 1080x1920)' % (size,))
        ok(fps is not None and abs(fps - 30) < 0.01, 'fps %s (need 30)' % fps)
        ok(abs(vdur - dur) < 0.15, 'video %.2f s but plan %.2f s' % (vdur, dur))
        L = _lumas(final)
        means = L.mean((1, 2))
        black = np.nonzero(means < 8)[0]
        ok(len(black) == 0, '%d black frame(s), first at %.2f s' % (len(black), black[0] / 30 if len(black) else 0))
        cut_frames = set()
        for c in cuts:
            f = int(round(c * 30))
            cut_frames.update((f - 1, f, f + 1))
        diffs = np.abs(np.diff(L, axis=0)).mean((1, 2))
        # flicker = a frame that pops away from both neighbours and comes back (motion keeps going one way)
        flick = []
        for k in range(1, len(L) - 1):
            if k in cut_frames or (k + 1) in cut_frames or (k - 1) in cut_frames:
                continue
            spike = float(np.abs(L[k] - (L[k - 1] + L[k + 1]) / 2).mean())
            through = float(np.abs(L[k + 1] - L[k - 1]).mean())
            if spike > 10 and through < spike * 0.8:
                flick.append(k)
        ok(len(flick) == 0, 'flicker: %d sudden frame change(s) inside shots, first at %.2f s'
           % (len(flick), flick[0] / 30 if flick else 0))
        print('frames: %d, black %d, flicker %d (mean change inside shots %.1f)' % (len(L), len(black), len(flick),
              float(np.median(diffs))))
        from .audio import is_silent, measure_lufs
        if is_silent(final):
            print('loudness: silent track (captions-only Short), loudness not applicable')
        else:
            lufs, tp = measure_lufs(final)
            print('loudness: %.1f LUFS, true peak %.1f dBTP' % (lufs, tp))
            ok(abs(lufs + 14) <= 1.0, 'loudness %.1f LUFS (target -14)' % lufs)
            ok(tp <= -0.9, 'true peak %.1f dBTP (target -1, max -0.9)' % tp)
    else:
        warns.append('final.mp4 not made yet (render until DONE, then final)')
    for w in warns:
        print('WARN', w)
    for f in fails:
        print('FAIL', f)
    print('CHECK %s' % ('FAILED' if fails else 'PASSED'))
    return 1 if fails else 0
