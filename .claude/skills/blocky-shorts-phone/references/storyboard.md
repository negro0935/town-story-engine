# storyboard.json: the format and the library

Claude writes one `storyboard.json` per Short. `python <SKILL>/blocky.py plan PROJECT` checks it and lists every problem
(unknown name, word index out of range, a spot that does not exist). Word indices come from `words.json` (print them).

## Top level
```json
{
  "title": "The Brick Backpack",
  "set": "street", "mood": "day", "set_args": {"sign": "LOST DOG"},
  "cast": {
    "max": {"look": "teen", "at": "left", "face": "cam", "over": {"bag": 0.3}},
    "mia": {"look": "girl", "at": [1.2, 0.3], "face": "max"}
  },
  "props": [{"prop": "bench", "at": [2.0, -1.0], "yaw": 0.4}],
  "shots": [ ... ],
  "end_pad": 0.6
}
```
* `at`: a spot name of the first set, or `[x, z]` in metres (stage centre 0,0; the camera side is +z).
* `face`: `"cam"` (the audience side, +z; fixed, so shots from behind show the back), another cast name, or degrees
  (0 = toward +z).
* `over`: change any look key, e.g. `{"shirt": "#7a2e2e", "bag": 0.5, "print": "TEAM"}`.
* `end_pad`: seconds of picture after the last word (`silent` prints the value for an exact length).

## Shots
```json
{"w": 7, "frame": "close", "on": "max", "angle": -20, "height": "eye",
 "set": "shop", "mood": "golden", "cast": ["max", "clerk"],
 "do": [ ... ]}
```
* `w`: the word the cut lands on (cuts are always on word onsets). Shots longer than ~1.6 s are split into beats
  (~1.4 s) with a new angle and a tighter frame; the camera pushes in ~9 %/s inside every beat.
* `frame` (visible height at the subject, head position):

| frame | visible height | head |
|---|---|---|
| `wide` | 3.80 m | - |
| `full` | 2.35 m | - |
| `medium` | 1.90 m | 30 % from the top |
| `close` | 1.45 m | 36 % from the top |
| `face` | 1.00 m | 42 % from the top |
| `two` | 2.30 m | - |
| `ots` | 1.80 m | 35 % from the top |
| `insert` | 0.80 m | - |

  `two` and any shot with `"on": [a, b]` frame the group by its width on screen. `ots` (with `"on": [a, b]`) looks over
  a's shoulder at b. `insert` needs `"at": [x, y, z]` (a prop close-up).
* `angle`: degrees around the subject. One subject: relative to where they face (0 = from the front, 90 = profile,
  140 = rear 3/4 to show something on the back). Groups (`"on": [a, b]`) and shots with `"world_angle": true`: around
  the stage (0 = from +z). If someone stands on the lens line or group members overlap, the angle turns by 20-degree
  steps by itself. Indoors the camera stays inside the room.
* `height`: `eye`, `low` (looking up: power, surprise), `high` (looking down: small, sad), `top`.
* `set`, `set_args`, `mood`, `cast` carry forward to the next shots until changed. A scene changes only when the set or
  the light changes. `cast` lists who is in the scene (others are not drawn). Move people into a new set with
  `"act": "teleport"` on the shot's first word.
* `fov` (default 50), `dist` (multiplies the lens distance), `fg: false` (no foreground object), `lock: true` (no
  extra beats).

## do: what happens, on which word
Each item: `{"w": word, "who": cast_name, ...}` with any of:
* `"act"`: `cheer`, `clap`, `confess`, `cry`, `dance`, `facepalm`, `jump`, `nod`, `point`, `point_fwd`, `pop`, `recoil`, `shake`, `shrug`, `sit`, `stagger`, `talk`, `think`, `wave`, `walk`/`run` (with `"to"`: spot or [x, z], optional `"from"`), `teleport` (with
  `"to"`), `turn` (with `"face"`), `look` (with `"at"`), `idle`/`stand` (ends `sit`, `talk`, `dance`), `drop` (items
  fall off: `"n": 12`).
  Gesture options: `wave`/`point`/`point_fwd` take `"side": "L"|"R"` (point to the side of the frame, not at the lens);
  `sit` takes `"h"` (seat height, m); any gesture takes `"dur"` (s). `confess` = hand on the chest, then open toward
  the listener; `stagger` = struggling under a weight. A teleport ends `sit`, `talk` and `dance`.
* `"expr"`: `angry`, `cry`, `grin`, `joy`, `love`, `neutral`, `o`, `sad`, `shock`, `sleepy`, `sly`, `smile`, `talk`, `worried`.
* `"look"`: a cast name, `"cam"`, a spot, `[x, z]` or `[x, y, z]` (head and eyes follow, eased).
* `"face"`: turn the body (cast name, `"cam"`, degrees).
* `"say": [first, last]`: mouth moves on those words; talking hands unless `"hands": false`.
* `"hold"`: `phone`, `cup`, `box`, `book`, `icecream`, `planet`, `wrench`, `letter`, `sign:YOUR TEXT`, or `null`.
* `"wear"`: look keys that change from that word on; numbers ease with a pop. `{"bricks": 3}` sets how many bricks
  sit on the character's backpack: new ones land one by one from above with a jolt, the character leans more under
  each (give the cast member `"over": {"acc": ["backpack"], "bricks": 0}`). `"act": "drop"` sends them flying off,
  top first, and they stay on the ground of that set.

## Library

### Sets and spots
| set | spots |
|---|---|
| `street` | `center` (0, 0), `left` (-1.8, 0.4), `right` (1.8, 0.4), `bench` (4.2, -1.0), `sidewalk` (0, -3.1), `road` (0, -7.0), `hydrant` (2.0, -2.2), `mailbox` (-2.9, -2.0), `far` (0, -12.2) |
| `shop` | `center` (0, 0), `counter` (3.6, -0.6), `behind_counter` (3.6, -2.3), `aisle` (-1.6, -0.6), `left` (-2.4, 0.3), `right` (2.0, 0.6), `fridge` (5.7, -2.6), `door` (-5.5, 1.5) |
| `room` | `center` (0, 0), `bed` (-2.2, -0.6), `desk` (2.4, -1.6), `window` (0.6, -2.4), `door` (3.5, 1.2), `left` (-1.4, 0.3), `right` (1.4, 0.3) |
| `space` | `center` (0, 0), `rocket` (-3.2, -3.6), `dome` (5.0, -4.8), `rover` (2.2, -1.4), `crater` (-3.5, -1.4), `left` (-1.8, 0.4), `right` (1.8, 0.4) |

* `street`: lawn (stage), sidewalk, road with a parked car, picket fences, brick and siding houses, trees, bench,
  hydrant, mailbox, street lamps (light at night), lit windows at night. `set_args`: `sign` (a sign by the sidewalk).
* `shop`: tiled store, shelves with two rows of products, counter + register, glowing fridges, neon sign, price tags,
  fruit crates, ceiling lights. `set_args`: `sign` (neon text), `tag` (price), `wall` (colour).
* `room`: bedroom with bed, desk + monitor + desk lamp, bookshelf, wardrobe, rug, plant, window, poster.
  `set_args`: `poster` (text), `wall`, `blanket` (colours).
* `space`: dusty planet, craters, rocks, glowing crystals and plants, rocket, dome base, rover, two planets in the sky.
Every shot gets a foreground object near the lens automatically (flowers, a crate, a plant, rocks).

### Moods
`day` (afternoon sun from the lens's front-left), `golden` (low warm sun, long shadows: drama, endings), `night`
(moonlight, stars, warm practical lamps carry the scene, lit windows), `space` (black sky with stars, hard sun).
Rule of thumb: day for the setup, night for the low point, golden for the turn and the ending.

### Characters (looks)
| look | top | hair | accessories |
|---|---|---|---|
| `teen` | hoodie | swept | - |
| `friend` | jacket | short | headphones |
| `girl` | tee | buns | backpack |
| `dad` | tee | short | glasses |
| `mom` | cardigan | bob | - |
| `clerk` | apron | short | cap |
| `kid` | tee | short | cap |
| `grandpa` | vest | sides | glasses |
| `astronaut` | suit | short | helmet, backpack |
| `alien` | suit | none | antennae |

Override colours and parts per character with `over`: `skin shirt pants shoes sole hair hair_style` (`swept short
ponytail buns bob sides none`) `top` (`tee hoodie jacket cardigan vest apron suit`) `acc` (list: `cap beanie glasses
headphones backpack helmet antennae`) `print` (text on the shirt) `face` (`classic cute alien`) `scale` (0.8 child ..
1.1) `graphic` (`star`, `circle` on a tee) `bricks` (bricks on the backpack).

### Props you can place
`alien_plant`, `bed`, `bench`, `bookshelf`, `bush`, `car`, `chair`, `counter`, `crate`, `crystal`, `desk`, `dome`, `flowers`, `fridge`, `hydrant`, `mailbox`, `plant`, `register`, `rock`, `rocket`, `rover`, `shelf`, `sign`, `street_lamp`, `trash_bin`, `tree`, `wardrobe`. Example: `{"prop": "sign", "at": [1.5, -2.5], "words": "LOST DOG"}`, `{"prop": "car", "at": [0, -8],
"yaw": 1.57, "col": "#2f5fa0"}`.

## Checklist before rendering
* The rule is visible in the first shot, with the hero's face (an effect you can see: a sign, a bag, a glow, a prop).
* One clear action per shot, staged toward the side of the frame (not toward the lens).
* `check` passes: cuts on words, heads inside the frame, captions inside the safe width.
* The stills sheet reads with the sound off.
