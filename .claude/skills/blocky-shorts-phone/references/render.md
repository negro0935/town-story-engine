# Render: speed, chunks, and what to expect

## Commands
* `python <SKILL>/blocky.py render PROJECT --workers 2 --budget 150`: renders the missing 1-second segments and prints
  `DONE` when all are there. Once it knows how long a segment takes, it never starts one that would end after the
  budget (the first segment of each worker always starts). Run it again until `DONE`.
* Quality: the default renders natively at 1080x1920 (crisp edges, faces and captions; shadow map 3072). `--fast`
  renders 720x1280 and scales up (about 2x quicker, a little softer). `--draft`: 540x960 output (360x640 render)
  for a quick review. Each has its own segment folder; use the same flag for `render` and `final`
  (`final --draft` -> draft.mp4, `final` and `final --fast` -> final.mp4).
* `--blur 2`: motion blur from 2 sub-frames (twice the time). Off by default.
* Each segment writes `chunks/seg_NNNNN.json` (frames, seconds, s/frame, workers, sizes, versions); every `render` run
  adds a line to `render_runs.log`; `final` writes `render_info.json`; `python <SKILL>/blocky.py report PROJECT` prints all
  of it as one block.
* Workers: 2 on the phone. On a PC up to 4, never more than the CPUs this process may really use (doctor prints the
  usable count where the system reports it).
* If the sandbox cuts commands off before the budget, use `--budget 90`; finished segments are kept, a cut-off
  segment starts again. If one segment takes longer than the cut-off, use `--fast` or `--draft`. If it runs out of
  memory, use `--workers 1`.

## Measured speed (never assume faster than this)
| where | setting | seconds per frame per worker | render runs (`--budget 150`) |
|---|---|---|---|
| Claude code sandbox (Linux, Python 3.13, 2 CPUs) | native 1080x1920 (default), 2 workers, 10 s template (301 frames) | 1.48 (slowest segment 48.9 s) | 2 (first stopped at 5/11 segments) |
| same | native, 2 workers, 28 s worked example (840 frames) | 1.50 (slowest segment 51.7 s) | 6 |
| same, one process | `bench --frames 4`, native | 2.05 | |
| a slower 2-CPU test machine (Windows, Python 3.12) | native, 2 workers, 10 s template | 2.83-3.27 (slowest segment 85-113 s) | 6 |
| same | native, 2 workers, 28 s worked example | 2.77 (slowest segment 95.7 s) | 14 |
| same machine, 2 other CPUs | native, 2 workers, 10 s template | 2.47 (slowest segment 77.2 s) | 6 |
| slower 2-CPU machine | `--fast`, 2 workers, 10 s template | 1.32 (slowest segment 41.8 s) | 2 |
| same | `--draft`, 2 workers, 10 s template | 0.41 | 1 |

`--fast` in the Claude sandbox has not been measured; expect about half of the native time there. No command was cut
off and no memory error happened in any of these tests.

## How many runs a Short needs
Roughly frames x seconds-per-frame-per-worker / workers / budget, rounded up, plus a loss at the end of each run: a
segment (1 s = 30 frames) only starts if it can finish inside the budget. With `--budget 150`, each worker fits 2-3
segments per run when a segment takes about 45-68 s (the Claude sandbox, native: ~50 s), and only 1 when it takes
longer (a slower machine: 75-113 s per segment, so 6 runs for 10 s and 14 for 28 s). `--fast` needs a half to a third
of the native runs. Each run is under ~2.5 min of rendering (measured), plus the chat turn around it. On the free plan this is about one Short per day (see SKILL.md).
