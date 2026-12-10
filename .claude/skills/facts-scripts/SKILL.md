---
name: facts-scripts
description: Write scripts and pitch ideas for vertical facts / explainer Shorts acted out by blocky Roblox-style characters ("5 weird facts about...", "Did you know...", "Why does... happen?"). Covers picking a topic the engine can show, checking every fact is true, the hook, the beat map, word budgets, a scorecard and titles. Use when the user wants a facts video, an explainer, trivia, "did you know" ideas, or gives a topic to turn into a facts script.
---

# Facts scripts

You write the script. The `make-facts-video` skill turns it into a video. Talk simply: many users are beginners.
Show them the script as plain text and ask before building.

## 1. Before writing

1. No topic yet? Pitch ideas (section 6) and let the user pick. Ask at most one question.
2. Length: suggest **30-45 s for a first video** (fast to render). Facts videos work best short: 30-60 s.
3. If `my-notes/what-works.md` exists, read it first: the user's own results beat anything in this file.

## 2. Every fact must be TRUE

This is the big difference from story videos. A wrong fact gets the video called out in the comments.

- Check each fact with a web search if you can (two good sources: a museum, university, NASA, NIH, National
  Geographic, an encyclopedia). Write the source next to it in the saved file.
- Use exact numbers only when a source gives them. Otherwise "about", "more than", "up to".
- Drop famous myths: goldfish 3-second memory, we use 10% of our brain, the Great Wall seen from space, bulls hate
  red, lightning never strikes twice, bats are blind, sugar makes kids hyper, swallowed gum stays 7 years.
- If you can't check something, say so to the user and leave it out or mark it "not checked".
- Kid-safe: no gore, no scary medical details, no real tragedies or disasters as entertainment.

## 3. Pick a topic the engine can show

The characters are blocky people. Facts about **people, bodies, kids, school, home, food, games, sleep, money,
everyday stuff and history told with people acting it out** are easy. Check `bounce/STORY_PIPELINE.md` for what
exists. The main kinds:

- places: school front/hallway/cafeteria, bedroom, dining room, driveway, park, playground, doctor's office, North
  Pole, maze, map room, and a plain Roblox baseplate (great for "imagine this" facts)
- **floating signs** for numbers and words over a person or a spot ("300 BONES", "8 HOURS", "1 IN 4") -- use these a
  lot, they are what make a facts video feel like a facts video
- 20+ faces (shock, joy, dizzy, scream...), poses, pointing, waving, falling, flying, growing wider, crowds that
  appear or copy an action, sitting, sleeping, eating, riding a bike
- props: phone, controller, pizza, cookie, mug, toothbrush, homework, bike, skateboard, lamp, TV + console...
- animals that exist: turkey, pigeon, dog, bugs, beetles, fireflies, and dinosaurs (T. rex, Stegosaurus, a
  long-neck; see "Dino kit" in STORY_PIPELINE). **Sharks, cats, space, the ocean, volcanoes do not exist yet.** For those topics, either show people acting it out ("if you were as strong as an ant, you
  could lift a car" -> a kid lifting the bus), or flag it "to build" (Claude can add sets, props and creatures).

**Best trick: put a person in the fact.** "Your heart beats 100,000 times a day" -> a kid with a "100,000" sign
popping over him while he runs. "If you were as strong as an ant" -> a kid lifting a bus. Second person ("you",
"your") pulls viewers in.

## 4. The numbers

| thing | target |
|---|---|
| narration pace | about 4.3 words per second |
| first sentence | 12 words or fewer, the most surprising fact or a question it answers |
| facts | one fact every 6-10 s; each with its own picture and a sign |
| shots | a new picture about every 1.5 s |
| ending | stop on the last word; ideally it loops back to the first line |

| video | words | facts |
|---|---|---|
| 30 s | 130 | 3-4 |
| 45 s | 195 | 4-5 |
| 60 s | 260 | 5-7 |

Count the words; don't estimate. Stay within 5%.

## 5. Beat map (for ~45 s; scale to the length)

| time | beat | what happens |
|---|---|---|
| 0-2.5 s | hook | The single most shocking fact (or "Why does ...?"), shown with big motion from frame 1. |
| 2.5-5 s | promise | One line that keeps them: "And the last one is the weirdest." / "Number one broke my brain." |
| 5-38 s | facts | Each fact: the claim, a concrete comparison ("that's as heavy as a car"), a reaction face. Each one more surprising than the last. |
| 38-45 s | best fact | The best one, saved for last. Biggest action, biggest sign. |
| last | button | One short line that loops to the start or a tiny joke. Never "follow for more", never a lecture. |

**Writing rules**
- One sentence = one picture. If blocky characters can't act it out, rewrite or cut it.
- Short sentences, 4-12 words. Concrete numbers and comparisons ("as long as two school buses").
- Every fact has a "so what": compare it to something kids know (a classroom, a pizza, a school bus, a phone).
- Number the facts out loud only if it helps ("Fact three:"); a countdown works well (5 to 1).
- A recurring host is optional: one character (I or "you") reacting to each fact ties it together.
- Original writing only. Never copy another creator's script, names or channel.

## 6. Ideas

1. **Brainstorm 20, throw away the first 10** (the obvious ones everyone has done).
2. Good angles: "facts about YOUR body", "things that happen while you sleep", "school facts teachers don't tell
   you", "how weird history was for kids", "food facts", "what if you were as strong / fast / tiny as ...",
   "why do we ...?" (yawn, hiccup, get brain freeze, get goosebumps).
3. Ask the user what they love (a game, a sport, a food, an animal): those make the best topics.
4. If you can, search YouTube for the topic and drop anything that's already everywhere, or find a fresh angle.

Pitch the top 3, each with: (a) the first sentence, (b) the first picture, (c) the best fact, (d) the last line,
(e) anything that needs building. Let the user pick.

**Scorecard** (0/1/2 each, 16 max; write at 11+):

| # | question | 0 | 1 | 2 |
|---|---|---|---|---|
| 1 | First sentence surprising? | "here are some facts" | mildly | "wait, what?" |
| 2 | Moves in the first second? | a kid standing | after 2 s | frame 1 |
| 3 | Every fact checked? | no | most | all, with sources |
| 4 | Each fact has a picture + sign? | talking only | some | all |
| 5 | Comparisons kids know? | raw numbers | some | every fact |
| 6 | Gets more surprising? | flat | a bit | best one last |
| 7 | Ending? | "follow for more" | an image | loops or a gag |
| 8 | Can the engine show it today? | no | one new thing | yes |

## 7. Titles

2-5 words, at most one word in CAPS: "Your Body Is WEIRD", "5 Facts About Sleep", "Why Do We Yawn?". Offer three.

## 8. Output

Save to `scripts/<slug>.md`:

```
# <Title>
type: facts | length: 45 s | words: 194
cast: host (<character>), others
score: <n>/16

## Script
<the full narration, one paragraph>

## Facts
| # | fact | source | sign text | picture | engine has it? |
```

Then give the user just the title and the script text, and ask if they want it made.

## 9. Check before showing

- [ ] First sentence 12 words or fewer, and surprising.
- [ ] Every fact checked, with a source in the Facts table (or clearly marked "not checked" and told to the user).
- [ ] No famous myths.
- [ ] Every fact has a picture and a sign the engine can show (or it's flagged "to build").
- [ ] Word count within 5% of the budget.
- [ ] Best fact last. Last line is a loop or a gag, not "follow for more".
- [ ] Kid-safe, original, no real brands or creator names.
