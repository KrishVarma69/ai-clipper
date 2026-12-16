# Power Through Time: history parable Short format

Reverse-engineered from Mr. Yan — Psychology Explained (UCoJzAY97F-c74lVRoOlZZcQ). No channel with the handle "@theyanexplorer" exists, so this is the closest match.

Their top Shorts, as checked on 16 Dec 2026:

| Short | Views | Length |
|---|---|---|
| Too Much Comfort Gives You Shallow Roots (Antifragility) | 10.7M | 1:41 |
| Why Other People's Success Makes You Feel Small | 1.2M | 1:38 |
| Why Being the Reliable One Ruins You (The Diligence Trap) | 541K | 1:45 |

Most of their other Shorts get 2K–60K views. The winners all run 1:30–1:45 and use the full structure below. Their shorter 40–50s list videos get far fewer views.

We copy the **structure, pacing and layout** only. Characters, art, music and scripts are our own.

## 1. Beat sheet (target 80–105s, about 145 wpm, 30–40 shots)

| Beat | Time | What happens | Our version |
|---|---|---|---|
| Hook | 0–8s | "Two [people] once [did] the exact same [thing]." Same ___ / Same ___ / outcome tease | Split screen with a VS badge; pills "SAME PLACE", "SAME ICE", "SAME YEAR", then "ONLY ONE CAME HOME" |
| The choice | 8–20s | A does the impressive thing, B does the plain thing | Each person gets a full-name pill, then a pill for what they chose |
| Ridicule | 20–23s | B is laughed at; A looks like the winner | "LAUGHED AT", "TOO SIMPLE" |
| Twist | 23–50s | Crisis arrives (storm or test); A's choice fails one piece at a time | One pill per failure: "BROKEN", "FROZEN"…; numbers as big counters |
| The why | 50–60s | Diagram explains why B survived (their cross-section shots) | Blueprint map / bars |
| Concept reveal | 60–64s | "Psychologists call it..." then a pause and the big teal concept name | `concept` card on blueprint grid, impact SFX |
| Human pivot | 64–77s | "And we all do it." Three quick modern examples | Essay / budget / trip shots with the stick-figure cast |
| Moral | 77–81s | One-line rule, A vs B | Split screen "BEST DAY vs WORST DAY" |
| Loop | last 3s | Last sentence is left unfinished ("Because…") and the shot matches the opening frame | Ends on the hook frame so the replay feels seamless; no fade |

## 2. Screen layout (9:16)

- **Brand badge:** always shown at top centre, y ≈ 10%: "Power Through Time / HISTORY EXPLAINED", a teal pill.
- **Label pill:** under the badge, y ≈ 20%. Dark slate background, white bold capitals, 1–4 words, one per beat (every 1.5–3s). A thin coloured outline marks whose side it's on: blue for A, gold for B, red for danger.
- **Captions:** word by word, white with the spoken word in gold, black outline, 3 words at a time, at y ≈ 78% (below the characters' feet, above the Shorts buttons).
- **Concept name:** large teal (#3fd0c8) text, glowing.

## 3. Pacing and sound

- A hard cut every 2–3s (median 2.3s). The camera slowly pushes in on every shot.
- A sound on every action: a pop when a pill appears, a whoosh on cuts and pans, a hit or impact on bad news, a counter tick on numbers, a riser into the concept reveal.
- One soft music bed (calm/lo-fi) under the whole video, ducked under the voice. Background sound (wind, city, room) changes per scene.
- Narrator: calm, confident storyteller, about 145 wpm, 0.3–0.5s pauses before the twist and the reveal. Ours is the Kokoro am_michael voice at rate 1.18.

## 4. Titles (their formulas)

- `[Concrete story hook] (The [Concept Name])`, e.g. "Two Men Raced to the South Pole. Only One Came Home (The Planning Fallacy)"
- `Why [intuitive good thing] [destroys the outcome] ([Concept])`, e.g. "Why the Fancy Plan Always Fails (Amundsen vs Scott)"

The description gets a one-paragraph summary, a **Sources** section, the AI-voice line and 3 hashtags.

## 5. Episode slate (history stories that each teach a psychology idea)

1. Amundsen vs Scott: planning fallacy ✅ (ep1)
2. Titanic lookouts with no binoculars: normalcy bias
3. Napoleon marching into Russia: sunk cost
4. Venice quarantine vs cities that waited: present bias
5. Sparta vs Athens: survivorship bias
6. Two kings and the Roman tribute: loss aversion

## 6. How to build an episode

1. Write the script to the beat sheet above, ending on an unfinished "Because…" line.
2. Voice it: `tts_kokoro.py script.txt vo.wav --rate 1.18`
3. Set up the project: `tools/new_project.py` (9:16, 1080p, captions), then `transcribe.py`, then copy `scenes/` from `parable-pole-v2`.
4. Write the beats in a copy of `ep1-storyboard-v2.py`. Keys are (sentence, word), and the last beat should be the hook shot with no pill.
5. Make a contact sheet (`render.mjs --sheet`), fix any problems, do the full render, then run `audio/mix.py`.
