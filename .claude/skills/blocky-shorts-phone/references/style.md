# Style: the look, as rules and numbers (built into the renderer)

These are the look rules of this skill. They are defaults in the code, so a storyboard gets them for free; change
them only on purpose. Our characters, props and sets are original: never import a game's avatars, logos, textures or
meshes.

## 1. Characters (one family)
| rule | value | where |
|---|---|---|
| unit | U = 0.27 m; everything is a multiple of U | `characters.py` |
| torso | 2 U wide x 2 U tall x 1 U deep, slightly rounded | |
| arms, legs | 1 x 2 x 1 U, one rounded block each; sleeves, cuffs, shoes and soles are colour bands (no seams) | |
| head | rounded square 1.25 x 1.2 x 1.2 U, small neck gap; ~5 heads tall overall | |
| limbs | rigid: no elbows or knees; arms pivot 0.5 U below the shoulder top, legs at the hip | |
| face | a decal on the head front: small black oval eyes with one highlight (classic), thin brows, small mouth; `cute` (bigger eyes) for children, `alien` for aliens | `faces.py` |
| emotion | brow angle + mouth shape + eye size; extremes (shock, cry) only in close-ups | 14 expressions |
| clothes | matte fabric, one simple graphic or print; every character carries one clear colour | `LOOKS` |
| silhouette | one accessory each (cap, glasses, headphones, ponytail, helmet, antennae, brick bag) | |
| default look | grown-up and plain (hoodie, jeans, sneakers); bright toy colours are a look, not the default | |

## 2. Light (game-engine afternoon by default)
- **Key = the sun** from the lens's front-left, 33 deg high (golden 14 deg), constant inside a shot.
- Sky/ground ambient ~0.42, a small cool fill, a warm rim from behind the subject (outlines the silhouette).
- Real shadows from a sun shadow map (on characters, walls and the ground), soft-edged; contact shadows under feet,
  props and house bases; screen-space ambient occlusion in corners.
- No outlines. Plastic highlights on skin and plastic; matte cloth. Mild bloom only on lamps, neon, screens, glow.
- No background blur (the whole frame stays sharp; `dof` in a mood turns it on only on purpose), puffy clouds in the
  sky, a light vignette, a gentle filmic contrast curve, warm highlights and cool shadows, saturation 0.92-0.98.
- Night: cool moonlight + warm practicals (street lamps, desk lamp, neon, screens, lit windows) and stars.

## 3. Colour and tone (targets)
| measure | target |
|---|---|
| mean L* | 46-52 (day exteriors may sit a little higher) |
| chroma (mean) | 24-32 |
| grass | #4f8f2c with noise at three scales, never neon |
| sky | #355fae -> #5b86cc -> #a8c0dc (day) |
- Never a grey world: if a scene is grey, keep one clear colour on every character.

## 4. Camera and pace
| rule | value |
|---|---|
| frame | 1080 x 1920, 30 fps, rendered natively (`--fast`: 720 x 1280 scaled by ffmpeg; drafts 540 x 960) |
| cuts | hard cuts on word onsets, one every ~1.25-1.6 s (the director splits long shots into beats) |
| push-in | 9 % of the lens distance per second inside every beat; the camera never rests |
| roll | 1 deg drift |
| shot mix | ~50 % close/medium, ~25 % full, ~25 % wide or two-shot |
| close-up | head 25-45 % of the frame width, head 36-42 % from the top |
| margins | every head stays >= 4 % inside the frame edges (`check` tests it) |
| foreground | every shot has a foreground object near the lens (automatic) |

## 5. Acting
- One clear action per shot: anticipation -> move with overshoot -> settle (`poses.py`).
- Walks are locked to the distance travelled (no sliding): +-30 deg legs, counter-swinging arms, 2-3 cm dip, sway.
- Nobody stands still: an idle layer (breathing, sway, head drift) on everyone.
- Gestures go toward the side of the frame, never toward the lens (a hand toward the lens hides the face).
- Heads lead: the head turns toward what the character notices before the body does.

## 6. Captions
- 1-2 lowercase words, switched 2 frames before the word onset, Poppins ExtraBold (OFL, included), white with a black
  outline and a soft shadow, centred at 68 % of the height, inside 76 % of the width, popping in 50 -> 112 -> 100 %.
- Story facts that must read muted go on signs, tags and held signs inside the set.

## 7. Sound
- Voice first word at 0.0 s, about 4 words per second for a narrated Short; captions-only at ~2.3-2.5 words/s.
- Music only from the user's own file; the bed sits ~14 dB under the voice. Final mix -14 LUFS, true peak <= -1 dBTP.
