"""blocky-shorts-phone.  python blocky.py <command> <project> [options]

  doctor  [--install]               checks skia-python, numpy, imageio-ffmpeg; says what to do if pip has no network
  silent  PROJECT [--script script.txt] [--rate 2.3] [--pause 0.35] [--duration 25]
                                    captions only: silent voice.wav + reading-pace timings -> words.json
  words   PROJECT [--from FILE] [--offline] [--force] [--model small.en]
                                    word timings for voice.wav + script.txt -> words.json (whisper if it can be
                                    downloaded, else the built-in aligner; timings you bring always win)
  plan    PROJECT                   storyboard.json + words.json -> plan.json (checks the storyboard first)
  stills  PROJECT [--at 1.0,5.2] [--draft]   PNG stills (default: one per beat) + stills/sheet.jpg
  render  PROJECT [--budget 150] [--workers 2] [--fast | --draft] [--blur 1]
                                    renders missing 1-second segments until the budget (s) is used;
                                    run it again until it prints DONE (resumable)
  final   PROJECT [--fast | --draft] segments + voice (+ music.* if present) -> final.mp4 at -14 LUFS
                                    (final: native 1080x1920; --fast: 720x1280 scaled up, ~1.6-2x quicker)
  check   PROJECT                   cuts on words, pacing, framing, captions, flicker, black frames, loudness, length
  bench   PROJECT [--frames 6]      seconds per frame in this process
  report  PROJECT                   one block of facts to paste back (machine, speed, render runs, files)
"""
import json
import os
import sys
import time


def _opt(argv, name, default=None, cast=str):
    if name in argv:
        try:
            return cast(argv[argv.index(name) + 1])
        except (IndexError, ValueError):
            raise SystemExit('%s needs a value (see python blocky.py --help)' % name)
    return default


OUTPUTS = ('plan.json', 'words.json', 'timings.json', 'voice.wav', 'script.txt', 'storyboard.json', 'render_runs.log',
           'render_info.json', 'final.mp4', 'draft.mp4', '_video.mp4', 'chunks', 'chunks_fast', 'chunks_draft',
           'stills', '.cache', '.models')


def _links_out(proj):
    real = os.path.normcase(os.path.realpath(proj))

    def outside(p):
        return os.path.islink(p) or not os.path.normcase(os.path.realpath(p)).startswith(real + os.sep)

    bad = []
    for n in OUTPUTS:
        p = os.path.join(proj, n)
        if not os.path.lexists(p):
            continue
        if outside(p):
            bad.append(n)
        elif os.path.isdir(p):
            for d, dirs, fs in os.walk(p):
                for x in dirs + fs:
                    if outside(os.path.join(d, x)):
                        bad.append(os.path.relpath(os.path.join(d, x), proj))
    return bad[:10]


def main(argv=None):
    import subprocess
    try:
        return _main(argv)
    except subprocess.CalledProcessError:
        print('ERROR: ffmpeg could not read an input file (is voice.wav a real WAV file? is music.* real audio?)')
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print('ERROR: a project file is not valid UTF-8 text / JSON (%s). Fix it, then run the command again.'
              % type(e).__name__)
    except FileNotFoundError as e:
        print('ERROR: missing file %s (run the earlier steps first: silent or words, then plan)'
              % os.path.basename(str(e.filename)))
    except MemoryError:
        print('ERROR: out of memory. Use --workers 1, or check storyboard.json for huge numbers.')
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, ZeroDivisionError, OverflowError,
            RecursionError) as e:
        print('ERROR: %s: %s. Check storyboard.json and words.json, then run plan again.'
              % (type(e).__name__, str(e)[:200]))
    return 2


def _main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == 'doctor':
        from . import doctor
        return doctor.main(argv[1:])
    if len(argv) < 2 or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    cmd, proj = argv[0], os.path.abspath(argv[1])
    if not os.path.isdir(proj):
        raise SystemExit('project folder not found: %s' % proj)
    bad = _links_out(proj)
    if bad:
        raise SystemExit('refusing to run: these project entries are links to somewhere else: %s' % ', '.join(bad))
    quality = 'draft' if '--draft' in argv else ('fast' if '--fast' in argv else 'final')
    if cmd == 'silent':
        from . import silent
        return silent.main([proj] + argv[2:])
    if cmd == 'words':
        from . import words
        return words.main([proj] + argv[2:])
    if cmd == 'plan':
        from . import director
        try:
            p = director.build(proj)
        except director.StoryError as e:
            print(e)
            print('PLAN FAILED: fix storyboard.json and run plan again')
            return 2
        nb = sum(len(s['beats']) for s in p['shots'])
        print('plan: %.2f s, %d shots, %d beats (one cut every %.2f s), %d captions, cast: %s'
              % (p['duration'], len(p['shots']), nb, p['duration'] / nb, len(p['captions']), ', '.join(p['cast'])))
        return 0
    if cmd == 'stills':
        from . import render
        at = _opt(argv, '--at')
        times = [float(x) for x in at.split(',')] if at else None
        paths = render.stills(proj, times, _opt(argv, '--out'), quality)
        sh = render.sheet(paths, os.path.join(os.path.dirname(paths[0]) if paths else proj, 'sheet.jpg'))
        print('sheet:', sh)
        return 0
    if cmd == 'render':
        from . import render
        budget = min(600.0, max(20.0, _opt(argv, '--budget', 150.0, float)))
        workers = min(8, max(1, _opt(argv, '--workers', 2, int)))
        blur = min(4, max(1, _opt(argv, '--blur', 1, int)))
        have, total = render.chunks(proj, budget=budget, workers=workers, quality=quality, blur=blur)
        return 0
    if cmd in ('final', 'join'):
        from . import render
        print(render.final(proj, quality))
        return 0
    if cmd == 'check':
        from . import qa
        return qa.run(proj)
    if cmd == 'report':
        from . import report
        return report.main(proj)
    if cmd == 'bench':
        from . import render
        rt = render.load(proj, quality)
        n = _opt(argv, '--frames', 6, int)
        nf = render.n_frames(rt.plan)
        rt.frame(0)
        t0 = time.time()
        for k in range(n):
            rt.frame(int((k + 0.5) * nf / n))
        dt = (time.time() - t0) / n
        print('%.3f s/frame (one process, %s); %d frames ~ %.1f min on one core' % (dt, quality, nf, dt * nf / 60))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main())
