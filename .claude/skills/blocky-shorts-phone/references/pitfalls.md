# Pitfalls (re-checked for the Python renderer)

Every item was a real defect found in a test render.

## Story readability
| defect | fix |
|---|---|
| the hook shows a shoe, a hand or the back of a head | the hero's face and the rule's visible effect in the first shot, from 0.0 s |
| an action cut away (the catch, the fall) | give the action its own beat; `check` fails if a head leaves the frame |
| two people in a vertical frame end up at the edges | use `"frame": "two"` with `"on": [a, b]`: the group is framed by its width on screen; keep them 1.5-2.5 m apart |
| a third person stands in front of the lens | the director turns the angle by itself; still, place extras off the lens line |
| a gesture toward the lens hides the face | `point` and `wave` go to the side (`"side"`); `point_fwd` only in profile shots |
| a hand-to-face gesture (`think`, `facepalm`) in a close-up hides the face | use them in medium or full shots |
| shots from behind (angle > 120) | 90-110 shows a backpack or a profile and keeps a face edge visible |

## Look
| defect | cause | fix |
|---|---|---|
| looked like flat vector art | flat faces with outlines | per-pixel light, no outlines (the default) |
| looked childish | bright primaries, big cartoon eyes, freckles | plain clothes, the classic face, saturation <= 1 |
| candy-bright or grey-washed frames | light too strong, or fog on the huge ground polygon | the moods' numbers; fog only on objects |
| pixelated soft shadows | quarter-resolution masks scaled with blocks | bilinear upsampling (built in) |
| far hills painted over the road | layers drawn in the wrong order | far scenery is layer -1, drawn before the ground |
| dark band at the top of interiors | the ceiling only got ground bounce | interior ceilings are lit flat (built in) |

## Motion
| defect | fix |
|---|---|
| the walk read as a slide | walks are driven by distance (built in); keep speed ~1.25 m/s (run 3) |
| the character walked out of the shot | a beat that contains a walk frames the whole path (built in) |
| poses snapped with no weight | every gesture has anticipation, overshoot and settle; don't stack two big gestures on one word |
| three near-identical frames | one pose change, head turn or expression per ~0.5-1 s |
| items appeared in the wrong scene | dropped items stay in the set they fell in (built in) |

## Rendering and files
| defect | fix |
|---|---|
| final.mp4 at 29.8 fps / extra frames | `final` re-encodes the joined segments at a fixed 30 fps (built in) |
| a command was cut off on the phone | `render --budget 90`; finished segments are kept, a cut-off segment starts again from zero. If one segment takes longer than the cut-off (`render` prints the seconds per segment), use `--fast` or `--draft`, or nothing ever finishes |
| `plan.json` changed after rendering | `render` removes the old segments by itself; render again until DONE |
| Windows kept a segment file locked | the renderer retries the rename (built in) |
| skia shaders, images and alpha are slow on the CPU | the renderer uses opaque ID fills in skia and does light and blending in numpy (don't add skia shaders) |

## Process
- A strict critic always finds something, and some items are wrong: verify each on full frames before fixing.
- Trust the numeric checks for framing and timing; judge the look on full-size stills, not on the contact sheet.
- Keep each version's stills; compare side by side.
