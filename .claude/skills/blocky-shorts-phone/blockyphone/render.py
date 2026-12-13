"""Frames, stills, resumable chunked rendering and the final join.

Frames are rendered natively at 1080x1920 (--fast: 720x1280, --draft: 360x640, both scaled by ffmpeg).
`render` renders missing 1-second segments until the time budget is used; run it again until it prints DONE.
Each segment writes chunks/seg_NNNNN.json (render_info: frames, seconds, s/frame, workers, size, versions)."""
import hashlib
import json
import math
import os
import platform
import re
import subprocess
import sys
import time

import numpy as np
import skia

from . import characters as C
from . import usable_cpus
from . import director as dr
from . import moods as M
from . import sets as S
from .deferred import Deferred, Cam
from .deferred import rbox
from .mesh import Obj, Rx, Ry, T
from .props import PROPS
from .text import Captions

SEG = 30                     # frames per segment (1 s at 30 fps)
# render size, output size. final = native 1080x1920 (crisp); fast = 720x1280 scaled up (~1.6-2x faster); draft = review
SIZES = {'final': ((1080, 1920), (1080, 1920)), 'fast': ((720, 1280), (1080, 1920)), 'draft': ((360, 640), (540, 960))}
SHADOW_RES = {'final': 3072, 'fast': 1536, 'draft': 1024}


def ffmpeg_exe():
    exe = os.environ.get('BLOCKY_FFMPEG')
    if exe and os.path.exists(exe):
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


class Runtime:
    def __init__(self, project, plan, quality='final', blur=1):
        self.project, self.plan = project, plan
        self.story = dr.Story(plan)
        (self.w, self.h), self.out_size = SIZES[quality]
        self.R = Deferred(self.w, self.h, shadow_res=SHADOW_RES[quality])
        self.cap = Captions(self.w, plan)
        self.blur = max(1, int(blur))
        self._fg = {}
        self._extra = None

    def _extra_props(self):
        if self._extra is None:
            objs = []
            for p in self.plan.get('props', []):
                fn = PROPS[p['prop']]
                kw = {k: v for k, v in p.items() if k not in ('prop', 'at', 'yaw')}
                x, z = self.story.spot(p.get('at', [0, 0]), self.plan['shots'][0]['set'])
                try:
                    objs += fn(x, z, yaw=p.get('yaw', 0.0), **kw)
                except TypeError:
                    objs += fn(x, z, **kw)
            self._extra = objs
        return self._extra

    def scene(self, t):
        sh = self.story.shot_at(t)
        mood = M.get(sh['mood'])
        st = S.build(sh['set'], mood, sh.get('set_args') or {})
        mood.points = [(p, c, s, r) for p, c, s, r in st['lights']]
        if st.get('interior'):            # indoors the key comes from high above (ceiling light): shadows stay under things
            mood.sun_el, mood.sun, mood.hemi = 66.0, mood.sun * 0.85, mood.hemi + 0.08
        return sh, mood, st

    def frame(self, f):
        fps = self.plan['fps']
        t = f / fps
        if self.blur == 1:
            img = self._render(t, t, True)
        else:
            acc = None
            for k in range(self.blur):
                tt = t + ((k + 0.5) / self.blur - 0.5) * (0.5 / fps)
                sh0, _ = self.story.beat_at(t)
                if self.story.beat_at(tt)[1] is not self.story.beat_at(t)[1]:
                    tt = t                          # never mix two shots in one frame
                im = self._render(tt, t, k == self.blur - 1).astype(np.uint16)
                acc = im if acc is None else acc + im
            img = (acc // self.blur).astype(np.uint8)
        return img

    def _render(self, t, t_cap, caption):
        sh, mood, st = self.scene(t)
        pos, tgt, fov, roll, focus = self.story.camera(t, self.w, self.h)
        cam = Cam(pos, tgt, fov, roll, self.w, self.h)
        objs = list(st['objs']) + self._extra_props()
        sh_b, beat = self.story.beat_at(t)
        key = (sh_b['t0'], beat['t'])
        if sh.get('fg', True) and st.get('fg'):
            if key not in self._fg:
                p0, t0_, *_ = self.story.camera(beat['t'], self.w, self.h)
                self._fg = {key: S.foreground(st['fg'], p0, t0_, seed=int(beat['t'] * 10))}
            objs += self._fg[key]
        for name in (sh.get('cast') or self.story.cast):
            p, expr, blink, look, talk, hold = self.story.actor(name, t, pos)
            objs += C.build(self.story.look_at_time(name, t), p, expr, blink, gid=name, look_dir=look, talk=talk,
                            hold=hold)
            for item, ip, rot, yaw in self.story.debris(name, t, (p['x'], 0, p['z'])):
                u_ = C.dims(self.story.looks[name])['u']
                objs.append(Obj(rbox(round(0.72 * u_, 4), round(0.32 * u_, 4), round(0.5 * u_, 4), '#b5482f', r=0.04 * u_,
                                     seg=1), T(*ip) @ Ry(yaw) @ Rx(rot), mat='matte', contact=0.3))
        overlay = (lambda c: self.cap.draw(c, t_cap)) if caption else None
        return self.R.render(objs, cam, mood, (), overlay=overlay, focus=focus).copy()


def load(project, quality='final', blur=1):
    _check_plan(project)
    plan = json.load(open(os.path.join(project, 'plan.json'), encoding='utf-8'))
    return Runtime(project, plan, quality, blur)


def n_frames(plan):
    return int(math.ceil(plan['duration'] * plan['fps'] - 0.05))


def save_png(img, path):
    a = np.ascontiguousarray(np.dstack([img, np.full(img.shape[:2], 255, np.uint8)]))
    skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType).save(path, skia.kPNG)


# ---------------------------------------------------------------------------------------------------- stills
def default_times(plan):
    ts = []
    for s in plan['shots']:
        bs = s['beats']
        for i, b in enumerate(bs):
            e = bs[i + 1]['t'] if i + 1 < len(bs) else s['t1']
            ts.append(round(b['t'] + min(0.6, (e - b['t']) * 0.6), 2))
    return ts


def stills(project, times=None, outdir=None, quality='final'):
    rt = load(project, quality)
    outdir = outdir or os.path.join(project, 'stills')
    os.makedirs(outdir, exist_ok=True)
    times = times or default_times(rt.plan)
    paths = []
    for t in times:
        if not (0 <= t <= rt.plan['duration']):
            continue
        t0 = time.time()
        img = rt.frame(int(round(t * rt.plan['fps'])))
        p = os.path.join(outdir, 'still_%06.2fs.png' % t)
        save_png(img, p)
        print('%s  (%.2f s)' % (p, time.time() - t0), flush=True)
        paths.append(p)
    return paths


def sheet(paths, out, cols=5, width=1800):
    """Contact sheet of stills (for review)."""
    ims = [skia.Image.open(p) for p in paths]
    if not ims:
        return None
    w = width // cols
    h = int(w * ims[0].height() / ims[0].width())
    rows = (len(ims) + cols - 1) // cols
    s = skia.Surface(cols * w, rows * h)
    c = s.getCanvas()
    c.clear(skia.ColorBLACK)
    for i, im in enumerate(ims):
        c.drawImageRect(im, skia.Rect.MakeXYWH((i % cols) * w, (i // cols) * h, w, h),
                        skia.SamplingOptions(skia.FilterMode.kLinear))
    s.makeImageSnapshot().save(out, skia.kJPEG)
    return out


# ---------------------------------------------------------------------------------------------------- chunks
def _plan_hash(project):
    return hashlib.sha256(open(os.path.join(project, 'plan.json'), 'rb').read()).hexdigest()[:16]


def _chunk_dir(project, quality):
    return os.path.join(project, {'final': 'chunks', 'fast': 'chunks_fast', 'draft': 'chunks_draft'}[quality])


def _sync(project, quality):
    d = _chunk_dir(project, quality)
    os.makedirs(d, exist_ok=True)
    tag = os.path.join(d, 'plan.sha')
    h = _plan_hash(project)
    old = open(tag).read().strip() if os.path.exists(tag) else None
    segs = [x for x in os.listdir(d) if re.fullmatch(r'seg_\d{5}\.(mp4|json)', x)]
    if old != h and segs:
        for x in segs:
            os.remove(os.path.join(d, x))
        print('plan.json changed since the last render: old segments removed')
    with open(tag, 'w') as f:
        f.write(h)
    return d


def _encode_segment(args):
    project, seg, fs, fe, quality, blur, workers = args
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    rt = load(project, quality, blur)
    d = _chunk_dir(project, quality)
    out = os.path.join(d, 'seg_%05d.mp4' % seg)
    tmp = os.path.join(d, 'seg_%05d.part.mp4' % seg)
    ow, oh = rt.out_size
    cmd = [ffmpeg_exe(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (rt.w, rt.h),
           '-r', str(rt.plan['fps']), '-i', '-'] + \
          (['-vf', 'scale=%d:%d:flags=lanczos' % (ow, oh)] if (ow, oh) != (rt.w, rt.h) else []) + ['-c:v', 'libx264',
           '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', '1', '-x264-params',
           'keyint=%d' % SEG, tmp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(fs, fe):
        proc.stdin.write(np.ascontiguousarray(rt.frame(f)).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError('ffmpeg failed on segment %d' % seg)
    for _ in range(20):                                     # Windows may hold the file a moment
        try:
            os.replace(tmp, out)
            break
        except PermissionError:
            time.sleep(0.25)
    dt = time.time() - t0
    info = dict(segment=seg, frames=fe - fs, seconds=round(dt, 2), s_per_frame=round(dt / max(1, fe - fs), 3),
                workers=workers, render_size='%dx%d' % (rt.w, rt.h), out_size='%dx%d' % rt.out_size, blur=blur,
                quality=quality, cpus=usable_cpus(), python=sys.version.split()[0], platform=platform.system(),
                skia=getattr(skia, '__version__', '?'), numpy=np.__version__, date=time.strftime('%Y-%m-%d %H:%M:%S'))
    json.dump(info, open(os.path.join(d, 'seg_%05d.json' % seg), 'w'), indent=1)
    return seg, fe - fs, dt


def _check_plan(project):
    import math
    p = os.path.join(project, 'plan.json')
    if os.path.exists(p):
        d = json.load(open(p, encoding='utf-8'))
        dur = d.get('duration') if isinstance(d, dict) else None
        if not (isinstance(dur, (int, float)) and math.isfinite(dur) and 0 < dur <= 600):
            raise SystemExit('ERROR: plan.json has a bad duration; run plan again')


def chunks(project, budget=150.0, workers=2, quality='final', blur=1, start=None, end=None):
    _check_plan(project)
    import multiprocessing as mp
    t_budget = time.time()
    workers = max(1, min(int(workers), usable_cpus()))
    d = _sync(project, quality)
    plan = json.load(open(os.path.join(project, 'plan.json'), encoding='utf-8'))
    nf = n_frames(plan)
    fps = plan['fps']
    f0 = int((start or 0) * fps)
    f1 = min(nf, int(math.ceil(end * fps)) if end else nf)
    todo = []
    for fs in range(f0, f1, SEG):
        seg = fs // SEG
        if not os.path.exists(os.path.join(d, 'seg_%05d.mp4' % seg)):
            todo.append((project, seg, fs, min(fs + SEG, f1), quality, blur, workers))
    total = len(range(f0, f1, SEG))
    if not todo:
        print('all %d segments present. DONE' % total)
        return total, total
    print('%d of %d segments to render, %d worker(s), budget %.0f s' % (len(todo), total, workers, budget), flush=True)
    done, frames, seg_times = 0, 0, []
    def report_seg(seg, n, dt):
        el = time.time() - t_budget
        seg_times.append(dt)
        print('segment %d done: %d frames in %.1f s (%.2f s/frame) | %.0f s used' % (seg, n, dt, dt / n, el), flush=True)
        return el + max(seg_times) * 1.2 < budget          # start another only if it can finish inside the budget
    pool = None
    if workers > 1:
        try:
            pool = mp.get_context('spawn').Pool(workers)
        except Exception as e:                             # some sandboxes block worker processes (no /dev/shm)
            print('worker processes unavailable here (%s): rendering in one process' % type(e).__name__)
            workers = 1
    if pool is None:
        for a in todo:
            if not report_seg(*_encode_segment(a)):
                break
    else:
        with pool:
            it = iter(todo)
            pending = []

            def submit():
                a = next(it, None)
                if a is None:
                    return False
                pending.append(pool.apply_async(_encode_segment, (a,)))
                return True
            for _ in range(workers):
                submit()
            while pending:
                if report_seg(*pending.pop(0).get()):
                    submit()
    have = len([x for x in os.listdir(d) if re.fullmatch(r'seg_\d{5}\.mp4', x)])
    print('segments: %d/%d present. %s' % (have, total, 'DONE' if have >= total else 'run render again to continue'))
    with open(os.path.join(project, 'render_runs.log'), 'a', encoding='utf-8') as f:
        f.write('%s %s %d/%d segments, %.0f s, %d worker(s)\n' % (time.strftime('%H:%M:%S'), quality, have, total,
                                                                 time.time() - t_budget, workers))
    return have, total


def final(project, quality='final', out_name=None):
    from . import audio
    plan = json.load(open(os.path.join(project, 'plan.json'), encoding='utf-8'))
    d = _chunk_dir(project, quality)
    nf = n_frames(plan)
    tag = os.path.join(d, 'plan.sha')
    if not os.path.exists(tag) or open(tag).read().strip() != _plan_hash(project):
        raise SystemExit('plan.json changed since the last render: run render again until DONE, then final')
    need = int(math.ceil(nf / SEG))
    segs = sorted(x for x in os.listdir(d) if re.fullmatch(r'seg_\d{5}\.mp4', x))
    if len(segs) < need:
        raise SystemExit('missing segments: %d/%d (run render again until it prints DONE)' % (len(segs), need))
    lst = os.path.join(d, 'list.txt')
    with open(lst, 'w', encoding='utf-8') as f:
        for s in segs[:need]:
            f.write("file '%s'\n" % s)
    video = os.path.join(project, '_video.mp4')
    # re-encode the joined segments on a fixed 30 fps clock (copying segment timestamps drifts to 29.8 fps)
    subprocess.run([ffmpeg_exe(), '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-vf',
                    'fps=%d' % plan['fps'], '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p',
                    '-t', '%.3f' % plan['duration'], video], check=True)
    mix = audio.build_mix(project, plan['duration'])
    out = os.path.join(project, out_name or ('draft.mp4' if quality == 'draft' else 'final.mp4'))
    subprocess.run([ffmpeg_exe(), '-v', 'error', '-y', '-i', video, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-t', '%.3f' % plan['duration'], '-map_metadata', '-1',
                    '-movflags', '+faststart', out], check=True)
    os.remove(video)
    infos = [json.load(open(os.path.join(d, x))) for x in sorted(os.listdir(d)) if re.fullmatch(r'seg_\d{5}\.json', x)]
    if infos:
        tot = sum(i['seconds'] for i in infos)
        fr = sum(i['frames'] for i in infos)
        summary = dict(segments=len(infos), frames=fr, render_seconds_sum=round(tot, 1),
                       s_per_frame=round(tot / max(1, fr), 3), workers=infos[-1]['workers'], cpus=infos[-1]['cpus'],
                       render_size=infos[-1]['render_size'], quality=quality)
        json.dump(summary, open(os.path.join(project, 'render_info.json'), 'w'), indent=1)
    return out
