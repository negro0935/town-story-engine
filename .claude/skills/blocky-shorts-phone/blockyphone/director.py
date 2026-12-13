"""storyboard.json + words.json -> plan.json, and the runtime state of actors and camera at any time.

Storyboard (Claude writes it; see references/storyboard.md):
{
  "set": "street", "mood": "day", "set_args": {"sign": "LOST DOG"},
  "cast": {"max": {"look": "teen", "at": "center", "face": "cam"},
           "mia": {"look": "girl", "at": [1.4, 0.2], "face": "max", "over": {"shirt": "#3f8f8a"}}},
  "shots": [
    {"w": 0, "frame": "wide", "on": "max", "angle": 25, "height": "eye",
     "do": [{"w": 0, "who": "max", "act": "walk", "to": "right"}, {"w": 3, "who": "max", "act": "wave"},
            {"w": 3, "who": "max", "expr": "grin"}, {"w": 4, "who": "mia", "look": "max"},
            {"w": 5, "who": "max", "say": [5, 9]}, {"w": 6, "who": "max", "hold": "phone"}]},
    {"w": 7, "frame": "close", "on": "mia", "angle": -20, "mood": "golden"}
  ],
  "end_pad": 0.6
}
Shots start on the onset of word "w". Long shots are split into beats (~1.4 s, on word onsets) with a new angle and
framing; the camera pushes in inside every beat and never rests."""
import json
import math
import os

import numpy as np

from . import characters as C
from . import poses as Q
from . import sets as S
from .moods import MOODS
from .props import held

FPS = 30
FRAMES = {   # visible height (m) at the subject, where the subject's head sits (fraction from the top)
    # close: head ~40 % of the frame width (style rule 25-45 %); face: extreme close-up, use sparingly
    'wide': (3.8, None), 'full': (2.35, None), 'medium': (1.9, 0.3), 'close': (1.45, 0.36), 'face': (1.0, 0.42),
    'two': (2.3, None), 'ots': (1.8, 0.35), 'insert': (0.8, None),
}
HEIGHTS = {'eye': 4.0, 'low': -13.0, 'high': 26.0, 'top': 55.0}
BEAT = (1.25, 1.6)          # target beat length range (s)
PUSH = 0.09                 # push-in per second (fraction of the lens distance)
TIGHTER = {'wide': 'full', 'full': 'medium', 'medium': 'close', 'close': 'face', 'face': 'close', 'two': 'medium',
           'ots': 'ots', 'insert': 'close'}


class StoryError(Exception):
    pass


# ---------------------------------------------------------------------------------------------------- checks
MAX_SECONDS = 600.0           # longest video
MAX_WORDS = 3000
MAX_BRICKS = 40
MAX_TEXT = 60                 # characters on a sign / held sign / neon
MAX_LIST = dict(cast=12, shots=200, props=60, do=40)
PROP_NUM = {'n': (0, 40), 'w': (0.1, 12), 'h': (0.1, 8), 'd': (0.1, 10), 's': (0.05, 4), 'size': (0.05, 2),
            'spread': (0, 4), 'seed': (0, 2 ** 31 - 1), 'yaw': (-7, 7), 'y': (-1, 6)}


def _num(v, lo, hi):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and lo <= v <= hi


def _limits(sb, words):
    """Types and number ranges, so a broken or hostile storyboard fails with one line instead of a hang."""
    if not isinstance(sb, dict):
        return ['storyboard.json must be one JSON object {...}']
    if not isinstance(words, list) or not words or len(words) > MAX_WORDS:
        return ['words.json must hold 1-%d words' % MAX_WORDS]
    prev = 0.0
    for i, w in enumerate(words):
        if not (isinstance(w, dict) and isinstance(w.get('w'), str) and _num(w.get('s'), 0, MAX_SECONDS)
                and _num(w.get('e'), 0, MAX_SECONDS) and prev - 1e-6 <= w['s'] <= w['e'] + 1e-6):
            return ['words.json word %d must be {"w": text, "s": start, "e": end} in seconds 0-600, in order' % i]
        prev = w['s']
    for key, typ in (('cast', dict), ('shots', list), ('props', list)):
        if key in sb and not isinstance(sb[key], typ):
            return ['storyboard "%s" must be a %s' % (key, 'list [...]' if typ is list else 'object {...}')]
        if len(sb.get(key, ())) > MAX_LIST[key]:
            return ['storyboard "%s" has %d entries; the limit is %d' % (key, len(sb[key]), MAX_LIST[key])]
    for sh in sb.get('shots', []):
        if isinstance(sh, dict) and isinstance(sh.get('do', []), list) and len(sh.get('do', [])) > MAX_LIST['do']:
            return ['a shot has %d "do" entries; the limit is %d' % (len(sh['do']), MAX_LIST['do'])]
    sa = sb.get('set_args', {})
    if not isinstance(sa, dict):
        return ['storyboard "set_args" must be an object {...}']
    if len(str(sb.get('title', ''))) > 200:
        return ['the title is longer than 200 characters']
    texts = [v for k, v in sb.items() if isinstance(v, str) and k != 'title']
    texts += [v for v in sa.values() if isinstance(v, str)]
    texts += [str(c.get('hold', '')) for c in sb.get('cast', {}).values() if isinstance(c, dict)]
    if any(len(t) > MAX_TEXT + 5 for t in texts):
        return ['a text in storyboard.json is longer than %d characters' % MAX_TEXT]
    errs = []
    if not _num(sb.get('end_pad', 0.6), 0, 10):
        errs.append('end_pad must be a number of seconds 0-10')
    for name, c in sb.get('cast', {}).items():
        if not isinstance(c, dict):
            errs.append('cast %r must be an object {...}' % name)
            continue
        over = c.get('over') or {}
        if not isinstance(over, dict) or not _num(over.get('bricks', 0), 0, MAX_BRICKS) \
                or not _num(over.get('scale', 1), 0.4, 2):
            errs.append('cast %r: "over" needs bricks 0-%d and scale 0.4-2' % (name, MAX_BRICKS))
        if not _num(c.get('scale', 1), 0.4, 2):
            errs.append('cast %r: scale must be 0.4-2' % name)
    for i, sh in enumerate(sb.get('shots', [])):
        if not isinstance(sh, dict) or not isinstance(sh.get('do', []), list) or not isinstance(sh.get('cast', []), list):
            errs.append('shot %d must be an object with "do" and "cast" as lists' % i)
            continue
        if not (_num(sh.get('fov', 50), 10, 120) and _num(sh.get('dist', 1.0), 0.3, 4) and _num(sh.get('angle', 0), -720, 720)):
            errs.append('shot %d: fov 10-120, dist 0.3-4, angle -720..720' % i)
        for j, d in enumerate(sh.get('do', [])):
            wear = d.get('wear', {}) if isinstance(d, dict) else None
            if not isinstance(d, dict) or not isinstance(wear, dict) or not _num(wear.get('bricks', 0), 0, MAX_BRICKS) \
                    or not _num(d.get('n', 8), 0, MAX_BRICKS) or len(str(d.get('hold', ''))) > MAX_TEXT + 5:
                errs.append('shot %d do %d: an object; wear.bricks and n 0-%d; hold text up to %d characters'
                            % (i, j, MAX_BRICKS, MAX_TEXT))
    for k, p in enumerate(sb.get('props', [])):
        if not isinstance(p, dict):
            errs.append('props %d must be an object {...}' % k)
            continue
        at = p.get('at', [0, 0])
        if not (isinstance(at, str) or (isinstance(at, list) and len(at) == 2 and all(_num(v, -100, 100) for v in at))):
            errs.append('props %d: "at" must be a spot name or [x, z] within 100 m' % k)
        for a, v in p.items():
            if a in PROP_NUM and not _num(v, *PROP_NUM[a]):
                errs.append('props %d: %s must be a number %s-%s' % ((k, a) + PROP_NUM[a]))
            if isinstance(v, str) and len(v) > MAX_TEXT:
                errs.append('props %d: %s text is longer than %d characters' % (k, a, MAX_TEXT))
    return errs


def validate(sb, words):
    errs = _limits(sb, words)
    if errs:
        return errs
    nw = len(words)
    if sb.get('set', 'street') not in S.SETS:
        errs.append('unknown set %r (choose: %s)' % (sb.get('set'), ', '.join(S.SETS)))
    if sb.get('mood', 'day') not in MOODS:
        errs.append('unknown mood %r (choose: %s)' % (sb.get('mood'), ', '.join(MOODS)))
    cast = sb.get('cast', {})
    if not cast:
        errs.append('cast is empty')
    for name, c in cast.items():
        lk = c.get('look', 'teen')
        if isinstance(lk, str) and lk not in C.LOOKS:
            errs.append('cast %s: unknown look %r (choose: %s)' % (name, lk, ', '.join(C.LOOKS)))
    shots = sb.get('shots', [])
    if not shots:
        errs.append('no shots')
    last = -1
    for i, sh in enumerate(shots):
        w = sh.get('w')
        if not isinstance(w, int) or not 0 <= w < nw:
            errs.append('shot %d: word index w=%r out of range 0..%d' % (i, w, nw - 1))
        elif w <= last:
            errs.append('shot %d: w=%d must be after the previous shot (w=%d)' % (i, w, last))
        else:
            last = w
        if sh.get('frame', 'medium') not in FRAMES:
            errs.append('shot %d: unknown frame %r (choose: %s)' % (i, sh.get('frame'), ', '.join(FRAMES)))
        for nm in sh.get('cast', []):
            if nm not in cast:
                errs.append('shot %d: cast member %r is not in the cast' % (i, nm))
        on = sh.get('on')
        for nm in (on if isinstance(on, list) else [on] if on is not None else []):
            if nm not in cast:
                errs.append('shot %d: "on" %r is not in the cast' % (i, nm))
        if sh.get('height', 'eye') not in HEIGHTS:
            errs.append('shot %d: unknown height %r (choose: %s)' % (i, sh.get('height'), ', '.join(HEIGHTS)))
        if 'mood' in sh and sh['mood'] not in MOODS:
            errs.append('shot %d: unknown mood %r' % (i, sh['mood']))
        if 'set' in sh and sh['set'] not in S.SETS:
            errs.append('shot %d: unknown set %r' % (i, sh['set']))
        for j, d in enumerate(sh.get('do', [])):
            tag = 'shot %d do %d' % (i, j)
            if d.get('who') not in cast:
                errs.append('%s: who=%r is not in the cast' % (tag, d.get('who')))
            dw = d.get('w', w)
            if not isinstance(dw, int) or not 0 <= dw < nw:
                errs.append('%s: word index w=%r out of range' % (tag, dw))
            act = d.get('act')
            if act and act not in Q.ACTS:
                errs.append('%s: unknown act %r (choose: %s)' % (tag, act, ', '.join(Q.ACTS)))
            if 'expr' in d and d['expr'] not in C.faces.EXPR:
                errs.append('%s: unknown expr %r (choose: %s)' % (tag, d['expr'], ', '.join(C.faces.NAMES)))
            if 'hold' in d and d['hold'] and held(d['hold']) is None:
                errs.append('%s: unknown held prop %r' % (tag, d['hold']))
            if 'say' in d:
                s = d['say']
                if not (isinstance(s, list) and len(s) == 2 and all(isinstance(v, int) and 0 <= v < nw for v in s)):
                    errs.append('%s: say needs [first_word, last_word] indices' % tag)
    spots = S.SPOTS.get(sb.get('set', 'street'), {})
    for name, c in cast.items():
        a = c.get('at', 'center')
        if isinstance(a, str) and a not in spots:
            errs.append('cast %s: unknown spot %r (spots of this set: %s)' % (name, a, ', '.join(spots)))
    for k, p in enumerate(sb.get('props', [])):
        from .props import PROPS
        if p.get('prop') not in PROPS:
            errs.append('props %d: unknown prop %r (choose: %s)' % (k, p.get('prop'), ', '.join(sorted(PROPS))))
    return errs


# ---------------------------------------------------------------------------------------------------- plan
def build(project):
    sb = json.load(open(os.path.join(project, 'storyboard.json'), encoding='utf-8'))
    wd = json.load(open(os.path.join(project, 'words.json'), encoding='utf-8'))
    words = wd['words'] if isinstance(wd, dict) else wd
    errs = validate(sb, words)
    if errs:
        raise StoryError('storyboard problems:\n  - ' + '\n  - '.join(errs))
    onset = [w['s'] for w in words]
    dur = words[-1]['e'] + float(sb.get('end_pad', 0.6))
    if not _num(dur, 0.5, MAX_SECONDS):
        raise StoryError('video length %.1f s: it must be 0.5-600 s (check end_pad and words.json)' % dur)
    dur = round(dur * FPS) / FPS          # whole frames: no 1-frame tail segment
    shots = sb['shots']
    out_shots = []
    for i, sh in enumerate(shots):
        t0 = 0.0 if i == 0 else onset[sh['w']]
        t1 = onset[shots[i + 1]['w']] if i + 1 < len(shots) else dur
        beats = _beats(sh, t0, t1, onset, i)
        out_shots.append(dict(t0=t0, t1=t1, w=sh['w'], frame=sh.get('frame', 'medium'), on=sh.get('on'),
                              angle=sh.get('angle', 20 if i % 2 == 0 else -20), height=sh.get('height', 'eye'),
                              fov=sh.get('fov', 50), dist=sh.get('dist', 1.0), at=sh.get('at'),
                              set=sh.get('set'), set_args=sh.get('set_args'), mood=sh.get('mood'), beats=beats,
                              fg=sh.get('fg', True), cast=sh.get('cast'), world_angle=sh.get('world_angle', False),
                              lock=sh.get('lock', False)))
    # scenes: carry set and mood forward
    cur_set, cur_mood, cur_args = sb.get('set', 'street'), sb.get('mood', S.DEFAULT_MOOD.get(sb.get('set', 'street'), 'day')), sb.get('set_args', {})
    cur_cast = list(sb['cast'])
    for s in out_shots:
        if s['cast']:
            cur_cast = list(s['cast'])
        s['cast'] = cur_cast
        if s['set']:
            cur_set = s['set']
            cur_args = s['set_args'] or {}
            if not s['mood']:
                cur_mood = S.DEFAULT_MOOD.get(cur_set, cur_mood)
        if s['mood']:
            cur_mood = s['mood']
        s['set'], s['mood'], s['set_args'] = cur_set, cur_mood, cur_args
    events = []
    for i, sh in enumerate(shots):
        for d in sh.get('do', []):
            e = dict(d)
            e['t'] = onset[d.get('w', sh['w'])]
            events.append(e)
    events.sort(key=lambda e: e['t'])
    caps = captions(words, dur) if sb.get('captions', True) else []
    plan = dict(fps=FPS, duration=round(dur, 3), words=words, shots=out_shots, cast=sb['cast'], events=events,
                captions=caps, props=sb.get('props', []), lowercase=sb.get('lowercase', True))
    json.dump(plan, open(os.path.join(project, 'plan.json'), 'w', encoding='utf-8'), indent=1)
    return plan


def _beats(sh, t0, t1, onset, si):
    """Split a shot into beats on word onsets, ~1.25-1.6 s each; each new beat gets a new angle and a tighter frame."""
    cuts = [t0]
    t = t0
    while t1 - t > BEAT[1] + 0.5:
        cands = [o for o in onset if t + BEAT[0] <= o <= t + BEAT[1] + 0.25 and o < t1 - 0.6]
        if not cands:
            cands = [o for o in onset if t + 0.9 <= o < t1 - 0.6]
            if not cands:
                break
        nxt = min(cands, key=lambda o: abs(o - (t + 1.4)))
        cuts.append(nxt)
        t = nxt
    beats = []
    fr = sh.get('frame', 'medium')
    ang = sh.get('angle', 20 if si % 2 == 0 else -20)
    for k, c in enumerate(cuts):
        if k == 0 or sh.get('lock'):
            beats.append(dict(t=round(c, 3), frame=fr, angle=ang))
        else:
            f2 = TIGHTER[fr] if k % 2 == 1 else fr
            a2 = ang + (-22 if (k % 2 == 1) == (ang >= 0) else 18)
            beats.append(dict(t=round(c, 3), frame=f2, angle=a2))
    return beats


def captions(words, dur):
    """1-2 lowercase words per caption, switched on the word onset (2 frames early)."""
    out, i = [], 0
    while i < len(words):
        w = words[i]
        grp = [w]
        if i + 1 < len(words):
            n = words[i + 1]
            short = len(w['w'].strip('.,!?')) <= 4 and len(n['w'].strip('.,!?')) <= 6
            if short and n['s'] - w['e'] < 0.12 and not w['w'].endswith(('.', '!', '?', ',')):
                grp.append(n)
        out.append(dict(s=round(max(0.0, grp[0]['s'] - 2 / FPS), 3), words=[g['w'] for g in grp]))
        i += len(grp)
    for a, b in zip(out, out[1:]):
        a['e'] = b['s']
    if out:
        out[-1]['e'] = round(dur, 3)
    return out


# ---------------------------------------------------------------------------------------------------- runtime
class Story:
    """Actor states and camera for any time t, from plan.json."""

    def __init__(self, plan):
        self.plan = plan
        self.words = plan['words']
        self.cast = plan['cast']
        self.looks = {n: C.look_of(c.get('look', 'teen'), c.get('over')) for n, c in self.cast.items()}
        self.events = plan['events']
        self.shots = plan['shots']
        self._timeline = {n: self._compile(n) for n in self.cast}

    # -------------------------------------------------------------- spots / sets
    def spot(self, v, setname):
        if isinstance(v, (list, tuple)):
            return float(v[0]), float(v[1])
        return tuple(S.SPOTS.get(setname, {}).get(v, (0.0, 0.0)))

    def shot_at(self, t):
        for s in reversed(self.shots):
            if t >= s['t0']:
                return s
        return self.shots[0]

    def beat_at(self, t):
        s = self.shot_at(t)
        b = s['beats'][0]
        for bb in s['beats']:
            if t >= bb['t']:
                b = bb
        return s, b

    # -------------------------------------------------------------- actor timeline
    def _compile(self, name):
        c = self.cast[name]
        setname = self.shots[0]['set']
        x, z = self.spot(c.get('at', 'center'), setname)
        segs = []                    # walking segments: (t0, t1, x0, z0, x1, z1, run)
        gest = []                    # (name, t0, dur, args)
        exprs = [(0.0, c.get('expr', 'neutral'))]
        looks = [(0.0, c.get('look_at'))]
        faces = [(0.0, c.get('face', 'cam'))]
        holds = [(0.0, c.get('hold'))]
        wears = []
        drops = []
        bricks = [(0.0, max(0, min(MAX_BRICKS, int((c.get('over') or {}).get('bricks', 0)))))]
        says = []
        tx, tz = x, z
        for e in self.events:
            if e.get('who') != name:
                continue
            t = e['t']
            sh = self.shot_at(t)
            act = e.get('act')
            if act in ('walk', 'run') and 'to' in e:
                if 'from' in e:
                    tx, tz = self.spot(e['from'], sh['set'])
                nx, nz = self.spot(e['to'], sh['set'])
                dist = math.hypot(nx - tx, nz - tz)
                sp = 3.0 if act == 'run' else 1.25
                segs.append((t, t + max(0.4, dist / sp + 0.25), tx, tz, nx, nz, act == 'run'))
                tx, tz = nx, nz
            elif act in ('idle', 'stand'):
                gest.append(('stop', t, 0, {}))
            elif act == 'turn':
                faces.append((t, e.get('face', 'cam')))
            elif act == 'look':
                looks.append((t, e.get('at')))
            elif act in Q.GESTURES:
                fn, d = Q.GESTURES[act]
                gest.append((act, t, e.get('dur', d), {k: v for k, v in e.items() if k not in ('w', 't', 'who', 'act')}))
            elif act == 'teleport' and 'to' in e:
                gest.append(('stop', t, 0, {}))              # a new place ends sitting, talking, dancing
                tx, tz = self.spot(e['to'], sh['set'])
                segs.append((t, t, tx, tz, tx, tz, False))
            if 'expr' in e:
                exprs.append((t, e['expr']))
            if 'look' in e:
                looks.append((t, e['look']))
            if 'face' in e and act != 'turn':
                faces.append((t, e['face']))
            if 'hold' in e:
                holds.append((t, e['hold']))
            if 'wear' in e:
                wears.append((t, {k: v for k, v in e['wear'].items() if k != 'bricks'}))
                if 'bricks' in e['wear']:
                    bricks.append((t, max(0, min(MAX_BRICKS, int(e['wear']['bricks'])))))
            if act == 'drop':
                drops.append((t, max(0, min(MAX_BRICKS, int(e.get('n', 8)))), e.get('item', 'brick')))
            if 'say' in e:
                a, b = e['say']
                says.append((self.words[a]['s'], self.words[b]['e'], a, b, e.get('hands', True)))
        return dict(x=x, z=z, segs=segs, gest=gest, exprs=exprs, looks=looks, faces=faces, holds=holds, says=says,
                    wears=wears, drops=drops, bricks=bricks)

    def brick_state(self, name, t):
        """Bricks on the backpack at t: [(slot, drop-in offset m)], jolt (0..1), departed [(slot, t_left)]."""
        tl = self._timeline[name]
        if len(tl['bricks']) == 1 and tl['bricks'][0][1] == 0 and not any(True for _ in tl['drops']):
            if 'bricks' not in (self.cast[name].get('over') or {}):
                return None, 0.0, []
        arrive = {}
        cur = tl['bricks'][0][1]
        for i in range(cur):
            arrive[i] = -1.0
        for te, n2 in tl['bricks'][1:]:
            if n2 > cur:
                for i in range(cur, n2):
                    arrive[i] = te + (i - cur) * 0.2
            elif n2 < cur:
                for i in range(n2, cur):
                    arrive.pop(i, None)
            cur = n2
        departed = []
        for td, n, item in tl['drops']:
            live = sorted([s for s, ta in arrive.items() if ta <= td], reverse=True)
            for k, s in enumerate(live[:n] if n else live):
                departed.append((s, td + k * 0.38))         # one by one
        gone = {s for s, tleft in departed if t >= tleft}
        out, jolt = [], 0.0
        for s, ta in sorted(arrive.items()):
            if s in gone or t < ta:
                continue
            u = (t - ta) / 0.24
            dy = 0.55 * (1 - u) ** 2 if u < 1 else 0.0
            if 1 <= u < 2.2:
                jolt = max(jolt, math.exp(-3 * (u - 1)) * math.cos(4 * (u - 1)))
            out.append((s, dy))
        return out, jolt, departed

    def look_at_time(self, name, t):
        """The look with 'wear' changes applied; numbers ease to their new value with a pop (overshoot)."""
        tl = self._timeline[name]
        L = dict(self.looks[name])
        br, _, _ = self.brick_state(name, t)
        L['_bricks'] = br
        for tw, d in tl['wears']:
            if t < tw:
                break
            u = (t - tw) / 0.35
            for k, v in d.items():
                old = L.get(k, 0.0 if isinstance(v, (int, float)) else None)
                if isinstance(v, (int, float)) and isinstance(old, (int, float)) and u < 1:
                    L[k] = old + (v - old) * Q.back_out(u)
                else:
                    L[k] = v
        return L

    def debris(self, name, t, base_pos):
        """Items that fall off a character (act 'drop'): fly out, fall with gravity, bounce, rest on the ground."""
        out = []
        _, _, departed = self.brick_state(name, t)
        yaw = getattr(self, '_last_yaw', {}).get(name, 0.0)
        u_ = C.dims(self.looks[name])['u']
        for slot, ts in departed:
            if self.shot_at(t)['set'] != self.shot_at(ts)['set'] or t < ts:
                continue
            if True:
                i = slot
                r = np.random.RandomState(int(ts * 100) + i)
                sx, sy, sz, _ = C.brick_slot(slot, u_)
                lx, lz = sx * math.cos(yaw) + sz * math.sin(yaw), -sx * math.sin(yaw) + sz * math.cos(yaw)
                side = 1 if sx > 0 else -1
                v0 = np.array([side * r.uniform(0.4, 1.0), r.uniform(0.6, 1.4), r.uniform(-1.0, -0.3)])
                v0[0], v0[2] = v0[0] * math.cos(yaw) + v0[2] * math.sin(yaw), -v0[0] * math.sin(yaw) + v0[2] * math.cos(yaw)
                p0 = np.array(base_pos, float) + np.array([lx, C.dims(self.looks[name])['leg'] + sy, lz])
                u = t - ts
                g = 9.8
                tf = (v0[1] + math.sqrt(v0[1] ** 2 + 2 * g * (p0[1] - 0.05))) / g
                if u < tf:
                    p = p0 + v0 * u + np.array([0, -0.5 * g * u * u, 0])
                    rot = u * r.uniform(4, 9)
                else:
                    pe = p0 + v0 * tf + np.array([0, -0.5 * g * tf * tf, 0])
                    k = u - tf
                    hop = max(0.0, 0.6 * v0[1] * 0.25 * k - 0.5 * g * k * k) if k < 0.12 else 0.0
                    p = pe + np.array([v0[0] * 0.15 * min(k, 0.2), hop, v0[2] * 0.15 * min(k, 0.2)])
                    p[1] = 0.05 + hop
                    rot = tf * r.uniform(4, 9)
                out.append(('brick', p, rot, r.uniform(0, 6.28)))
        return out

    def pos(self, name, t):
        tl = self._timeline[name]
        x, z = tl['x'], tl['z']
        moving = None
        for (t0, t1, x0, z0, x1, z1, run) in tl['segs']:
            if t < t0:
                break
            if t >= t1:
                x, z = x1, z1
                continue
            u = (t - t0) / max(1e-6, t1 - t0)
            e = _travel(u)
            x, z = x0 + (x1 - x0) * e, z0 + (z1 - z0) * e
            L = math.hypot(x1 - x0, z1 - z0)
            speed = L * _travel_d(u) / max(1e-6, t1 - t0)
            moving = dict(dist=L * e, speed=speed, head=math.atan2(x1 - x0, z1 - z0) if L > 1e-3 else None, run=run)
        return x, z, moving

    def _latest(self, lst, t):
        v = lst[0][1]
        tv = lst[0][0]
        for tt, vv in lst:
            if t >= tt:
                v, tv = vv, tt
        return v, tv

    def target_point(self, ref, t, cam_pos=None, setname='street'):
        if ref is None:
            return None
        if ref == 'cam':
            return None if cam_pos is None else tuple(cam_pos)
        if isinstance(ref, str) and ref in self.cast:
            x, z, _ = self.pos(ref, t)
            return (x, C.height(self.looks[ref]) * 0.88, z)
        if isinstance(ref, (list, tuple)):
            if len(ref) == 3:
                return tuple(ref)
            return (ref[0], 1.2, ref[1])
        if isinstance(ref, str):
            x, z = self.spot(ref, setname)
            return (x, 1.0, z)
        return None

    def actor(self, name, t, cam_pos):
        """pose, expr, blink, look_dir, talk, hold-function for one actor at time t."""
        tl = self._timeline[name]
        L = self.looks[name]
        sh = self.shot_at(t)
        x, z, mv = self.pos(name, t)
        p = Q.pose(x=x, z=z)
        # body facing: walking direction, else the face target (eased turn)
        fref, ft = self._latest(tl['faces'], t)
        tgt = None if fref == 'cam' else self.target_point(fref, t, cam_pos, sh['set'])
        if fref == 'cam':
            want = 0.0                     # 'cam' = the audience side (+z), fixed, so shots from behind show the back
        elif isinstance(fref, (int, float)):
            want = math.radians(fref)
        elif tgt is not None:
            want = math.atan2(tgt[0] - x, tgt[2] - z)
        else:
            want = 0.0
        last_head = None
        for (t0, t1, x0, z0, x1, z1, run) in tl['segs']:
            if t0 <= t and t1 > t0 and math.hypot(x1 - x0, z1 - z0) > 1e-3:
                last_head = (math.atan2(x1 - x0, z1 - z0), t1)
        if mv and mv['head'] is not None:
            p['yaw'] = mv['head']
        elif last_head is not None and t - last_head[1] < 0.5:
            a = Q.smooth((t - last_head[1]) / 0.5)
            p['yaw'] = _angle_lerp(last_head[0], want, a)
        else:
            p['yaw'] = want
        if mv:
            p = Q.walk(p, mv['dist'], mv['speed'], run=mv['run'])
        # gestures
        stop_t = -1
        for g, t0, dur, args in tl['gest']:
            if g == 'stop' and t >= t0:
                stop_t = t0
        for g, t0, dur, args in tl['gest']:
            if g == 'stop' or t < t0 or t0 < stop_t:
                continue
            fn, _ = Q.GESTURES[g]
            u = t - t0
            # a later gesture of the same kind or a persistent one replaces it
            w = Q.env(u, dur)
            if w <= 0.001:
                continue
            p = fn(p, u, w, args)
        # speaking: mouth and (optional) talking hands
        talk = 0.0
        for s0, s1, a, b, hands in tl['says']:
            if s0 - 0.05 <= t <= s1 + 0.1:
                for wi in range(a, b + 1):
                    w = self.words[wi]
                    if w['s'] <= t <= w['e']:
                        u = (t - w['s']) / max(0.06, w['e'] - w['s'])
                        talk = max(talk, math.sin(math.pi * min(1, u * 1.2)) * (0.6 + 0.4 * ((wi * 7) % 3) / 2))
                if hands and not mv:
                    p = Q.g_talk(p, t - s0, Q.env(t - s0, s1 - s0, 0.2, 0.3), {})
        p = Q.alive(p, t, seed=(sum(map(ord, name)) % 7) * 0.9, amt=0.0 if mv else 1.0)
        lref, lt = self._latest(tl['looks'], t)
        lp = self.target_point(lref, t, cam_pos, sh['set'])
        look_dir = (0, 0)
        if lp is not None:
            p = Q.look_at(p, lp, amount=Q.smooth((t - lt) / 0.25), eye_h=C.height(L) * 0.88)
            rel = math.atan2(lp[0] - x, lp[2] - z) - p['yaw'] - p['headYaw']
            rel = (rel + math.pi) % (2 * math.pi) - math.pi
            look_dir = (max(-1, min(1, rel * 2)), 0)
        expr, et = self._latest(tl['exprs'], t)
        if talk > 0 and expr in ('neutral', 'smile'):
            expr = 'talk'
        seed = sum(map(ord, name))
        ph = (t + seed * 0.37) % 3.4
        blink = 1.0 if ph < 0.09 else 0.0
        hold, _ = self._latest(tl['holds'], t)
        hf = held(hold) if hold else None
        if hf and not any(g in ('wave', 'cheer', 'point_fwd') for g, t0, d, a in tl['gest'] if t0 <= t < t0 + (d or 99)):
            p['armR'] += 0.9
        br, jolt, _ = self.brick_state(name, t)
        if br is not None:
            p['pitch'] += min(0.22, 0.025 * len(br))
            p['bob'] -= min(0.05, 0.004 * len(br)) + 0.035 * max(0.0, jolt)
            p['headPitch'] += 0.05 * max(0.0, jolt)
        self.__dict__.setdefault('_last_yaw', {})[name] = p['yaw']
        return p, expr, blink, look_dir, talk, hf

    # -------------------------------------------------------------- camera
    def subject(self, sh, t):
        on = sh.get('on')
        if isinstance(on, list):
            pts = [self.pos(n, t)[:2] for n in on]
            x = sum(q[0] for q in pts) / len(pts)
            z = sum(q[1] for q in pts) / len(pts)
            span = max(math.hypot(a[0] - b[0], a[1] - b[1]) for a in pts for b in pts)
            return x, z, max(C.height(self.looks[n]) for n in on), span, on[0]
        if on is None:
            on = next(iter(self.cast))
        x, z, _ = self.pos(on, t)
        return x, z, C.height(self.looks[on]), 0.0, on

    def beat_angle(self, sh, b, t_end):
        """The beat's angle, turned in 20-degree steps if another cast member stands between the lens and the subject."""
        key = (sh['t0'], b['t'])
        cache = self.__dict__.setdefault('_angles', {})
        if key in cache:
            return cache[key]
        on = sh.get('on')
        subj = on if isinstance(on, list) else [on or next(iter(self.cast))]
        others = [n for n in (sh.get('cast') or self.cast) if n not in subj]
        base = b['angle']
        walking = False
        if len(subj) == 1:
            x0, z0, _ = self.pos(subj[0], b['t'] + 0.01)
            x1, z1, _ = self.pos(subj[0], t_end)
            walking = math.hypot(x1 - x0, z1 - z0) > 0.3       # a walk: angle around the stage, not the walker
        if len(subj) == 1 and not sh.get('world_angle') and not walking:
            base += math.degrees(self.actor(subj[0], t_end, None)[0]['yaw'])     # relative to where they face
        best = base
        best_score = -1.0
        if others or len(subj) > 1:
            tx, tz, hgt, _, _ = self.subject(sh, t_end)
            dist = FRAMES[b['frame']][0] / 2 / math.tan(math.radians(sh['fov']) / 2) + 0.3
            for off in (0, 20, -20, 40, -40, 60, -60, 80, -80):
                a = math.radians(base + off)
                cx, cz = tx + dist * math.sin(a), tz + dist * math.cos(a)
                clear = True
                score = 9.0
                for n in others:
                    ox, oz, _ = self.pos(n, t_end)
                    dx, dz = tx - cx, tz - cz
                    L2 = dx * dx + dz * dz
                    kr = ((ox - cx) * dx + (oz - cz) * dz) / max(L2, 1e-6)
                    k = max(0.0, min(1.0, kr))
                    dlens = math.hypot(ox - cx, oz - cz)
                    dline = math.hypot(cx + dx * k - ox, cz + dz * k - oz) if -0.1 < kr < 0.97 else 9.0
                    score = min(score, dlens - 0.2, dline)
                    if dlens < 1.0 or dline < 0.8:
                        clear = False
                if clear and len(subj) > 1:      # members of a group must not overlap on screen
                    right = (math.cos(a), -math.sin(a))
                    prj = sorted(self.pos(n, t_end)[0] * right[0] + self.pos(n, t_end)[1] * right[1] for n in subj)
                    sep = min(b_ - a_ for a_, b_ in zip(prj, prj[1:]))
                    score = min(score, sep + 0.2)
                    if sep < 0.6:
                        clear = False
                if clear:
                    best = base + off
                    break
                if score > best_score:
                    best_score, best = score, base + off
        cache[key] = best
        return best

    def camera(self, t, w, h):
        """(pos, target, fov, roll, focus_point) for time t. Framing is fixed from where the beat's action lands."""
        sh, b = self.beat_at(t)
        nxt = [bb['t'] for bb in sh['beats'] if bb['t'] > b['t']] + [sh['t1']]
        t_end = min(nxt) - 0.02
        u = t - b['t']
        fr = b['frame']
        x, z, hgt, span, who = self.subject(sh, t_end)
        xs, zs, _, _, _ = self.subject(sh, b['t'] + 0.01)
        travel = math.hypot(x - xs, z - zs)
        if travel > 0.1:                 # a walk inside the beat: frame the whole path
            x, z = (x + xs) / 2, (z + zs) / 2
            span = max(span, travel)
        if fr == 'insert' and sh.get('at'):
            a = sh['at']
            tgt = np.array([a[0], a[1] if len(a) == 3 else 0.6, a[-1]], float)
            vis = FRAMES['insert'][0]
        else:
            vis, head_frac = FRAMES[fr]
            ang = self.beat_angle(sh, b, t_end)
            yaw0 = math.radians(ang + 2.5 * u)
            right = np.array([math.cos(yaw0), -math.sin(yaw0)])
            on = sh.get('on')
            names = on if isinstance(on, list) else [who]
            pts = [np.array(self.pos(n, t_end)[:2]) for n in names]
            if len(names) > 1:          # include where each member starts the beat (someone walking in)
                pts += [np.array(self.pos(n, b['t'] + 0.15)[:2]) for n in names]
            if travel > 0.1:
                pts += [np.array([xs, zs])]
            if len(pts) > 1:
                prj = [float(q @ right) for q in pts]
                sspan = max(prj) - min(prj)
                c0 = (max(prj) + min(prj)) / 2 - float(np.array([x, z]) @ right)
                x, z = x + right[0] * c0, z + right[1] * c0          # centre the group on screen
                aspect = w / float(h)
                vis = max(vis, (sspan + 1.0) / aspect)
                if fr == 'two':
                    head_frac = 0.3
            head_y = hgt * 0.887
            if head_frac is None:
                cy = min(hgt * 0.5 + 0.1, vis * 0.5) if fr != 'wide' else hgt * 0.6
            else:
                cy = head_y - (0.5 - head_frac) * vis
            tgt = np.array([x, cy, z], float)
        fov = sh['fov']
        dist = (vis / 2) / math.tan(math.radians(fov) / 2) * sh.get('dist', 1.0) + 0.15
        dist *= (1 - PUSH * u)
        yaw = math.radians(self.beat_angle(sh, b, t_end) + 2.5 * u)
        pitch = math.radians(HEIGHTS[sh['height']])
        if fr == 'ots' and isinstance(sh.get('on'), list) and len(sh['on']) == 2:
            a, bb = sh['on']
            ax, az, _ = self.pos(a, t_end)
            bx, bz, _ = self.pos(bb, t_end)
            d = np.array([bx - ax, bz - az])
            d /= np.linalg.norm(d) + 1e-6
            back = np.array([ax, 0, az]) - np.array([d[0], 0, d[1]]) * 1.5
            side = np.array([d[1], 0, -d[0]]) * 0.75
            pos = back + side + np.array([0, C.height(self.looks[a]) * 0.95, 0])
            tgt = np.array([bx, C.height(self.looks[bb]) * 0.85, bz])
            pos += (tgt - pos) * PUSH * u
            return pos, tgt, fov, 0.0, (bx, 0.0, bz)
        pos = tgt + dist * np.array([math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch)])
        pos[1] = max(pos[1], 0.25)
        bnd = S.BOUNDS.get(sh['set'])
        if bnd:                           # indoors: never behind a wall or above the ceiling
            pos[0] = min(max(pos[0], bnd[0]), bnd[1])
            pos[2] = min(max(pos[2], bnd[2]), bnd[3])
            pos[1] = min(pos[1], bnd[4])
        roll = math.radians(1.0 * math.sin(1.3 * t))
        return pos, tgt, fov, roll, (x, 0.0, z)


def _travel(u):
    """Start and stop smoothly, cruise in between (ease-in-out with a linear middle)."""
    a = 0.22
    if u < a:
        return (u * u) / (2 * a * (1 - a))
    if u > 1 - a:
        v = 1 - u
        return 1 - (v * v) / (2 * a * (1 - a))
    return (u - a / 2) / (1 - a)


def _travel_d(u):
    a = 0.22
    if u < a:
        return u / (a * (1 - a))
    if u > 1 - a:
        return (1 - u) / (a * (1 - a))
    return 1 / (1 - a)


def _angle_lerp(a, b, k):
    d = (b - a + math.pi) % (2 * math.pi) - math.pi
    return a + d * k
