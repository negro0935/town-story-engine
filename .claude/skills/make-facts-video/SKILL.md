---
name: make-facts-video
description: Make a finished vertical facts / explainer Short ("5 weird facts about...", "Did you know...", "Why do we...?") acted out by blocky Roblox-style characters, start to finish (script, fact check, staging with signs, voice, checks, render). Use when the user wants a facts video, an explainer, a trivia video, or pastes a facts script. Talks to the user like a beginner and does all the commands for them.
---

# Make a facts video

Same engine and commands as `make-town-video`; only the script and the staging change. The user talks; you do the
work. Keep them posted in short, friendly lines. Never show them JSON or code unless they ask.

## 0. Ready?

If `settings.json` is missing or a command says something isn't installed, use the `setup` skill first.

## 1. The script

- **They pasted a script:** use it word for word unless they ask for changes. Still check the facts (see
  `facts-scripts` section 2). If one looks wrong, tell them which one, why, and suggest a fix. Don't change it
  without asking.
- **They gave a topic:** write it with the `facts-scripts` skill. Show the title and the script and ask "Want me to
  make this, or change anything?" Wait for a yes.
- **They have nothing:** use `facts-scripts` to pitch 3 ideas.
- **Length:** suggest 30-45 s for a first video.
- Pick a short folder name: lowercase, underscores (`body_facts`).

## 2. Start it

```
python make_video.py new <name> --text "<the whole script>"
python make_video.py cast
```

Look at `assets/cast_lineup.jpg`. Pick one **host** (the "I"/"you" kid who reacts to every fact) and a few others.
Need someone who doesn't exist (a scientist, a doctor, a robot)? Use the `new-character` skill.

## 3. Stage it: write plan.json

Before the first video in a session, read:
1. `bounce/STORY_PIPELINE.md`: the whole file (hooks, sets, props, verbs, signs, checks).
2. The docstring at the top of `bounce/tools/plan_story.py` (the plan.json format and every verb).
3. `examples/demo/plan.json` (a small working example).

Facts-video staging rules (on top of the house rules):
- **Every fact gets a floating sign** with its number or key word, shown on the word that says it:
  `"signs": [{"text": "300 BONES", "over": "host", "show": "w4", "hide": "w10"}]`. Short: 1-3 words, CAPS. Use a
  different `color` for the best fact.
- **Act the fact out, don't just stand there.** "Your heart beats 100,000 times a day" -> the host sprints with the
  sign over him. "You grow taller in space" -> launch him up. A comparison ("as heavy as a car") -> show the thing
  next to a person.
- **The host reacts** after each fact: a face (`shock`, `dizzy`, `joy`...) or a pose, on the punch word.
- **Places:** if the line names a place, use it. If it's an "imagine this" or "your body" fact with no place, use
  `baseplate` (plain Roblox world) or the place where it happens (sleep -> bedroom, food -> cafeteria/dining_room,
  doctor stuff -> doctor_office). Change places between facts so each one feels new.
- **Beat 1 is the hook:** the most surprising fact happening with big motion from the first frame. `check` fails
  it otherwise.
- **The best fact (last) gets the biggest action:** a crowd, a launch, a crash, the biggest sign.
- Fewer extras than a story video: `"life": [0, 0]` on the baseplate, a few on busy places.
- Something the engine can't show (a shark, space)? Build it (STORY_PIPELINE "Making and keeping new sets") or act it
  out with people. Tell the user which.

## 4. Voice

```
python make_video.py voice <name> --target <seconds>
```

A brighter, faster voice suits facts. If the user wants to change it, set it in `settings.json`. A recording at
`bounce/clips/<name>/audio/vo_raw.mp3` always wins. `--redo` makes a fresh voice after a script change.

## 5. Check and fix (repeat until 0 problems)

```
python make_video.py check <name>
```

Fix **every** problem it lists, then run it again (tags explained in STORY_PIPELINE section 5).

## 6. Preview and look

Tell the user: "Making a quick preview so I can check how it looks (a minute or two)."

```
python make_video.py preview <name>
```

Look at the contact sheets yourself: `bounce/clips/<name>/sheet_01.jpg`, ... Check: every fact has its sign and
it's readable, the sign doesn't cover a face, the picture matches the fact, faces visible, the hook moves. Fix in
plan.json, then check + preview again.

## 7. Final

Tell the user: "Now drawing the full-quality video. This is the slow part: roughly 5-20 minutes. I'll tell you
when it's done."

```
python make_video.py final <name>
```

Run it in the background if you can.

## 8. Done!

- Tell them the file: `bounce/clips/<name>/out.mp4` (1080x1920, ready for YouTube Shorts / TikTok).
- List the facts and their sources so they can put them in the video description.
- Say you can't hear the audio: ask them to listen to the voice.
- Music (optional): same as `make-town-video` step 8 (save `audio/music.mp3`, then `python make_video.py post <name>`).
