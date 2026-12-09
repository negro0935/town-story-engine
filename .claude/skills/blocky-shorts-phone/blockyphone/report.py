"""python blocky.py report PROJECT: one block of facts to paste back (machine, speed, render runs, check result).
Prints no paths outside the project, no environment values, no secrets."""
import glob
import json
import os
import platform
import re
import sys

from . import usable_cpus


def main(project):
    out = {'python': sys.version.split()[0], 'platform': platform.system(), 'machine': platform.machine(),
           'cpus': usable_cpus()}
    try:
        import skia
        import numpy
        out['skia'] = getattr(skia, '__version__', '?')
        out['numpy'] = numpy.__version__
    except Exception:
        pass
    plan_p = os.path.join(project, 'plan.json')
    if os.path.exists(plan_p):
        plan = json.load(open(plan_p, encoding='utf-8'))
        out['video_seconds'] = plan['duration']
        out['frames'] = int(round(plan['duration'] * plan['fps']))
        out['shots'] = len(plan['shots'])
    for q, d in (('final', 'chunks'), ('draft', 'chunks_draft')):
        segs = sorted(glob.glob(os.path.join(project, d, 'seg_*.json')))
        if not segs:
            continue
        infos = [json.load(open(s)) for s in segs]
        sec = [i['seconds'] for i in infos]
        fr = sum(i['frames'] for i in infos)
        out[q] = {'segments': len(infos), 'frames': fr, 'workers': infos[-1]['workers'],
                  'render_size': infos[-1]['render_size'], 's_per_frame_per_worker': round(sum(sec) / max(1, fr), 3),
                  'slowest_segment_s': round(max(sec), 1), 'render_seconds_sum': round(sum(sec), 1)}
    log = os.path.join(project, 'render_runs.log')
    if os.path.exists(log):
        out['render_runs'] = sum(1 for _ in open(log, encoding='utf-8'))
    for name in ('final.mp4', 'draft.mp4'):
        p = os.path.join(project, name)
        if os.path.exists(p):
            out[name] = '%.1f MB' % (os.path.getsize(p) / 1e6)
    print('=== BLOCKY REPORT START ===')
    print(json.dumps(out, separators=(',', ':')))
    print('=== BLOCKY REPORT END ===')
    return 0
