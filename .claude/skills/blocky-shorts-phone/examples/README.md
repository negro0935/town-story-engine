# Examples

Copy an example folder OUTSIDE the skill folder, then run the steps. Both are captions-only (no voice): `silent`
writes a silent `voice.wav` and the word timings. The storyboards refer to words by index, so keep the scripts as
they are (or re-check the indices after editing).

## template (10 s): "One wish"
```bash
cp -r <SKILL>/examples/template ./myshort
python <SKILL>/blocky.py silent myshort --duration 10
python <SKILL>/blocky.py plan myshort
python <SKILL>/blocky.py check myshort
python <SKILL>/blocky.py render myshort --workers 2        # repeat until DONE
python <SKILL>/blocky.py final myshort
```

## bricks (28 s worked example): "The Brick Backpack"
Four sets (street, room, shop, room at night), four characters, a brick backpack that grows on every lie, the
twist about three quarters in, bricks falling off, a golden ending back on the rule.
```bash
cp -r <SKILL>/examples/bricks ./bricks
python <SKILL>/blocky.py silent bricks --duration 28 --rate 2.4
python <SKILL>/blocky.py plan bricks
python <SKILL>/blocky.py check bricks
python <SKILL>/blocky.py stills bricks --draft              # look at stills/sheet.jpg
python <SKILL>/blocky.py render bricks --workers 2          # repeat until DONE
python <SKILL>/blocky.py final bricks
```
