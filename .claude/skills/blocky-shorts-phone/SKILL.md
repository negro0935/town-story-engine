---
name: blocky-shorts-phone
description: Make vertical 1080x1920 "in this world..." Shorts (20-40 s) with blocky toy-like 3D characters (our own characters and worlds) entirely in Python on the CPU - works in the Claude phone app's code sandbox and on a PC. Smooth plastic look with real shadows, four sets (street, shop, room, space), ten characters with decal faces and accessories, a pose kit, day/golden/night moods, hard cuts on the words every ~1.4 s with push-ins, 1-2-word pop captions, -14 LUFS, resumable chunked rendering, numeric checks. Use when asked to make, plan, render or fix a blocky 3D Short from an idea, a script, or a voice-over plus script.
---

# blocky-shorts-phone

Idea or script (+ optional `voice.wav`, optional `music.*` of your own) -> `final.mp4`, 1080x1920, 30 fps.
Python only (skia-python, numpy, imageio-ffmpeg from pip). No GPU, no browser, no Node.

Run every command from your working folder: `python <SKILL>/blocky.py <command> <project>`, where `<SKILL>` is the
folder that holds this SKILL.md (for example `blocky-shorts-phone`). Project folders live in the working folder,
never inside the skill folder (an installed skill folder can be read-only).

## 0. Setup: doctor first (every new chat or machine)

```bash
python <SKILL>/blocky.py doctor            # must end with DOCTOR OK; if packages are missing: python <SKILL>/blocky.py doctor --install
```
A fresh phone sandbox has no skia-python, so the first doctor there needs `--install` (pip works once the settings
below are on); faster-whisper stays optional and is not needed for `silent` or `--from`.
If pip cannot reach the package index (connection error, 403, "no matching distribution"), stop and tell the user:
"Turn on Code execution and file creation and Use internet while making files in Settings > Capabilities on claude.ai
in your browser (not in the app), then start a NEW chat." Nothing works without the packages.
* Use `python` (or `python3` where `python` is missing; on Windows never `python3`). Needs Python 3.12 or newer. On a
  PC, a virtual environment is best: `python -m venv .venv`, then use `.venv/bin/python` (Windows:
  `.venv\Scripts\python`) in place of `python` for every command, starting with `doctor --install`.
* Never ask for an API key or a token. Never open `.env` files. Nothing is uploaded anywhere.
* **Phone sandbox:** every command below finishes in under ~3.5 minutes. `render` stops itself at `--budget` seconds
  (default 150) and resumes; run it again until it prints `DONE`. Keep running `render` yourself until `DONE`; do not
  ask the user between runs. Measured in the Claude sandbox (2 CPUs, `--workers 2`, `--budget 150`) with the default
  (native 1080x1920): a 10 s Short in 2 runs, the 28 s example in 6 runs. A slower 2-CPU machine (about 3 s per frame
  per worker, shown by `render`) fits only one 1-second segment per worker per run: 6 runs for 10 s, 14 for 28 s.
  `--fast` (720x1280 scaled up, a little softer) needs a half to a third of the runs: use it when the chat must stay
  short. Ask the user to keep the app open and in front. If the sandbox resets (files gone), ask for the zip again,
  run doctor, write the script and storyboard back from the chat, and continue. Never ask the user to start over.
* **Free plan:** one Short uses a lot of the chat's usage (several `render` runs plus the other steps). On the free
  plan expect about one Short per day. If the chat hits the usage limit partway, tell the user in plain words: "We
  hit the usage limit. Reply *continue* when it resets." Finished segments stay only as long as the sandbox
  keeps its files; if it was reset in the meantime, recover as above. On the free plan prefer `--fast` for the render (and the same flag for `final`).

## 1. Project folder (outside the skill folder)

Copy `examples/template` (10 s) or `examples/bricks` (28 s worked example) to `./myshort`, or make a new folder with
`script.txt` (one sentence per line) and, if there is a voice-over, `voice.wav` starting at 0.0 s.

## 2. Word timings (one command)

* Voice-over: `python <SKILL>/blocky.py words myshort` (keeps an existing words.json; uses timings the user brings with
  `--from FILE`; faster-whisper if it is installed and can download its model once into `myshort/.models`; else the
  built-in aligner, with a WARNING).
* Captions only: `python <SKILL>/blocky.py silent myshort --duration 25` (silent track, reading pace; prints the `end_pad`).
* Downloads: `silent` and `--from` never download anything. `words` uses faster-whisper only if it is installed;
  the first time it downloads the Whisper model `small.en` (about 490 MB) from huggingface.co into `myshort/.models`
  (set `BLOCKY_MODELS=/some/folder` to share one copy). Without network, or with `--offline`, the built-in aligner
  runs and nothing is downloaded. ffmpeg comes inside the imageio-ffmpeg package that doctor installs.
Print the words with their index: the storyboard refers to words by index.

## 3. Story and storyboard (the creative step)

Read `references/scripts.md` (story formula) and `references/storyboard.md` (the format and everything in the
library: sets, spots, moods, looks, expressions, acts, props). Write the script first: the world's rule in the first
sentence, shown in the first shot with the hero's face; a named friend at stake; the twist about two thirds to three quarters in; the ending back on
the rule. Then write `storyboard.json`: shots start on word indices; give every shot one clear action.

```bash
python <SKILL>/blocky.py plan myshort      # validates the storyboard, lists problems; fix and run again
python <SKILL>/blocky.py check myshort     # cuts on words, pacing, framing (heads inside the frame), captions
python <SKILL>/blocky.py stills myshort --draft    # one still per beat + stills/sheet.jpg
```
Look at the sheet. Fix anything that does not read muted: a face hidden, an action off frame, a shot with nothing
happening. Re-plan and re-check until `CHECK PASSED`.

## 4. Render and finish

```bash
python <SKILL>/blocky.py render myshort --workers 2    # repeat until DONE (each run stays inside --budget)
python <SKILL>/blocky.py final myshort                 # -> final.mp4 (voice + optional music bed, -14 LUFS)
python <SKILL>/blocky.py check myshort                 # format, black frames, flicker, loudness, length
```
The default renders natively at 1080x1920. `--fast` (720x1280 scaled up) is ~1.6-2x quicker; `--draft` renders
540x960 for a review (`final --draft` -> draft.mp4). Use the same flag for `render` and `final`. Speed: see `references/render.md` for
measured seconds per frame (phone and PC) and how many `render` runs a Short needs.

## Rules
* Our own characters, sets and logos only. Never imitate a game's avatars, logos, textures or names, a show, a
  channel or a brand. Never name creators.
* Music only if the user put it in the project folder. Never download music or sound.
* Explanations live inside the set (a sign, a price tag, a held sign: `"hold": "sign:TEXT"`), never as extra captions.
* Captions are automatic (1-2 lowercase words at 68 % height). Do not add text overlays.

## Files
`blocky.py` launcher. `blockyphone/`: `deferred.py` renderer, `mesh.py` shapes, `characters.py` + `faces.py` +
`poses.py` characters, `sets.py` + `props.py` worlds, `moods.py` light, `director.py` storyboard -> shots,
`render.py` chunks and final, `qa.py` checks, `words.py`/`silent.py`/`audio.py` sound. `references/`: storyboard,
scripts, style, pitfalls, render.
