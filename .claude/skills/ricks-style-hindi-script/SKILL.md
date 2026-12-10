---
name: ricks-style-hindi-script
description: Write a one-video Hindi/Hinglish "true story with a twist" Short in the Ricks Clips format (flat 2D cartoon people in 3D sets, one fast storyteller, mocker proven wrong, last line is the reveal). Covers topic choice, fact checking, a measured beat-by-beat structure with word budgets, everyday Hindi, hook and title craft, and a script checker. Use before film.json is written for any single-episode true-story or facts Short for YouTube Shorts and Reels.
---

# Ricks-style Hindi script

Goal: a 55 to 70 second Hindi Short that a stranger watches to the last word and then replays.
Nobody can guarantee views. What we can do is remove the known reasons people swipe: a slow start, no open question, no turns, a flat ending, stiff language.

Latest channel data and why it goes viral: `docs/RicksClips-Research-2026-12.md`.
Read order: this file, then `references/format-research.md` (why each rule exists), `references/hindi-everyday.md` (word choices), `references/topic-bank.md` (story leads), `references/example-script.md` (a finished, annotated script). Fill `templates/script-template.md`, run `scripts/check_script.py`, then build `film.json` (section 8).

## 0. Rules that never bend
1. Study the format, never copy. No reuse of another creator's script, title, jokes, characters or voice. Every video gets its own story and cast.
2. The story is **real**. Find it with web_search, confirm every number and claim in two independent sources, list them in `research.md`. If a detail cannot be confirmed, cut it. Do not use well-known myths (for example the Brihadeeswarar "no shadow" claim).
3. Dramatised parts (the mocker, quoted lines, small scenes) are allowed and must be labelled in the description: **"सच्ची घटना पर आधारित, नाट्य रूपांतरण"**. Never put invented words in the mouth of a named real person; use roles ("एक अफ़सर", "ट्रेनर").
4. No dates or years in the narration, at most one real name, only if it is public and essential.
5. No moral. The last line is the biggest reveal and nothing follows it.
6. Everyday Hinglish only (section 3): talk like you are explaining it to a friend. If you would not say a line to a friend over chai, rewrite it.

## 1. What the format is (measured)
From the 15 newest Ricks Clips Shorts (about 167M views in total, 5 above 10M): length 56 to 78 s with a median of 64 s, roughly 200 to 280 English words, flat 2D cartoon people in lit 3D toon sets, one energetic narrator, captions of 1 to 2 words, music and sound effects ducked under the voice, a warm low sun against purple-blue shadows, a low wide camera that keeps gliding with few hard cuts.
The story is always **someone does something that looks silly, people laugh, the ending proves them right**. Titles are a curiosity gap: "Why ...", "How a ... Did ...", "The ... That ...".
The longest, least "true story" video of the batch (78 s, a hypothetical "what if" idea) got the fewest views (about 0.5M against 33M for the best). Keep it true, keep it at or under about 70 s.
Hindi runs slower per idea than English, so budget **150 to 190 Hindi words** for 60 to 68 seconds.

## 2. Pick the story (all five must be yes)
1. **Strange in one sentence.** It makes a stranger ask "wait, why?"
2. **A mocker and a calm hero.** Someone laughs; the hero does not argue.
3. **Verifiable.** News, government, museum or book sources exist.
4. **Draws well.** Works with round-head characters, 3 or 4 places, 2 or 3 props.
5. **Close to a Hindi viewer.** Ghar, thana, sadak, mausam, khet, train, school, shaadi.
Good veins: unusual government services, local or tribal knowledge outsiders mocked, old things kept on purpose, jugaad that beat costly technology, disasters where the "outdated" thing worked. See `references/topic-bank.md` for leads (every lead must be re-verified).
Avoid: politics, religion, gossip, living private people, anything that needs a real villain, anything you cannot source.

## 3. Everyday Hinglish (equal in weight to structure)
Talk like you are explaining it to a friend ("यार, सुन..."), never like a newsreader. Not shudh Hindi.
- **English words are welcome** when people really say them: phone, bridge, steel, boss, seriously, wait, simple, problem, monsoon.
  Write them in Latin letters inside the Devanagari line: `यार, मेघालय में लोग bridge बनाते नहीं... उगाते हैं.`
  Captions show them in English; `studio/hinglish.py` gives the voice the Indian pronunciation (bridge -> ब्रिज).
- **Pronunciation must be clear.** Run `python tools/supertonic_lint.py film.json`: every English word it does not know is
  printed with its guessed sound. If the guess is wrong, add `"pronounce": {"Cherrapunji": "चेरापूंजी"}` to film.json.
  Read `output/VoiceReport.txt` ("voice read:" lines) and listen once.
- Max about one English word in four. Hindi grammar, English nouns/adjectives. Never full English sentences.
- Sentences of 6 to 14 words, one idea each. Spoken glue, sparingly: यार, देखो, अब सोचो, पता है क्या हुआ, बस, एकदम, सीधा, अरे.
- Talk to "तुम" (the friend), never "दर्शकों"; never "आज हम जानेंगे", "क्या आप जानते हैं", "like और subscribe".
- Numbers as people say them, in Devanagari words: पंद्रह साल, सात सौ (the voice has no number reader).
- Swap list and examples: `references/hindi-everyday.md`; `scripts/check_script.py` flags heavy words.

## 4. The structure and word budget (Hindi, about 170 words, 62 s)
| # | Beat | Time | Words | Job |
|---|------|------|-------|-----|
| 1 | Hook | 0 to 3 s | 9 to 14 | The odd thing someone did, reason hidden. No date, no "पहले की बात है" |
| 2 | Setup | 3 to 12 s | 18 to 26 | Who, where, one exact number, what is at stake. Camera glides across the set |
| 3 | Real detail | | 10 to 16 | One small object that makes it feel true |
| 4 | Mocker | 12 to 20 s | 10 to 16 | Someone laughs, one sarcastic line in quotes, big close-up. Hero stays calm, no speech |
| 5 | Escalation x3 | 20 to 42 s | 45 to 60 | It gets weirder three times; the mocker gets cockier each time. Viewer now waits to see who is right |
| 6 | "देखो..." | once | 14 to 24 | Explain the trick once, through something the viewer has done (blowing on chai, a phone slipping off a table) |
| 7 | Crisis | | 8 to 14 | Danger arrives. Music and sound change |
| 8 | Everything modern fails | | 6 to 10 | Short hard lines |
| 9 | Payoff on the mocker | 50 to 58 s | 12 to 18 | Shown, not explained. The mocker needs the thing he laughed at |
| 10 | Last line | last 4 s | 10 to 16 | Biggest reveal, slow. Then 1 to 2 s of held silence. No card, no moral |
Two shapes both work. **A:** explain the trick in the middle ("देखो...") and land the payoff last. **B (the top performer):** introduce the strange object early with "देखो...", then keep *how it works* for the final lines so the answer is the last thing heard.
Turn rule: something new (fact, place, voice, sound, picture) every 6 to 8 seconds. If two beats in a row feel alike, cut one.

## 5. Hook craft
Write 10 first lines, then pick the one that passes all of: (a) a picture in the first second, (b) an unanswered question, (c) an odd object or number, (d) the viewer's first guess is wrong, (e) the first frame of the film shows it.
Patterns that work in Hindi:
- "X ने Y के साथ Z भी रख लिए" (unexpected pairing)
- "उसने ... से कहा, अगर ये कभी गिरे, तो भाग जाना" (a rule given with no reason)
- "जिसे सब बेकार समझते थे, उसी ने ..." (proven wrong)
Reject: greetings, "आज की कहानी", questions to the viewer, any line over 14 words.

## 6. Keeping people to the last word
- Open loop in line 1, closed only in the last line.
- Never reveal early. "देखो..." explains the *how*, not the result.
- The mocker gets a separate deeper or flatter voice so the cut feels like a new person.
- Sound is a beat: music drops before the biggest line, a hit on the reveal, a soft chime after.
- Last line slow, then silence. The video loops cleanly because the first line asks what the last line answers.
- Titles: curiosity gap, under 100 characters, one emoji. Examples: "पुलिस ने कबूतर क्यों पाले? 🕊️", "वो घड़ा जो राजा को बचा गया" (adapt, do not copy). Cover frame: the strangest object, not a face.

## 7. Process
1. Pick 5 candidate stories (leads or new), search each, discard any that fail section 2. Keep the best. Write `research.md` with links and the one-line verdict of every discarded story.
2. Write 10 hooks into `hooks.md`, pick one.
3. Fill `templates/script-template.md` beat by beat, then say every line aloud.
4. Run `python .claude/skills/ricks-style-hindi-script/scripts/check_script.py <script.txt or film.json>`. Fix every warning or justify it.
5. Score yourself (section 9). Under 16 of 20 means rewrite, not polish.
6. Build the film (section 8).

## 8. Build in this repo
- Voice: one narrator for the film (energetic male M1, or a darker female F3). Give the mocker a different voice with the beat field `voice` (M5 works) and `speaker`. Speeds 0.95 to 1.05; slowness comes from `pause`.
- Add `<breath>` before 2 or 3 reveals and one `<sigh>` on a sad turn. Run `python tools/supertonic_lint.py <film.json>`.
- Music: light or comic start, `wonder` in the calm middle, `storm` or `dark` in the crisis, `none` just before the reveal, `triumph` or a single hit at the end. Optional `music.bed="thriller"` with `bedUntil`.
- SFX via `sfx:[{"name":"knock","at":0.5}]`; extras `riser`, `braam`, `sting`.
- Look: warm `dusk` or `warm` places, low glide, `target` 1.4 to 1.7 s per shot, `nums` for the one big number, `insert` shots for the strange object.
- New objects go in `studio/stage/kit/props.js` (see `pigeon`, `coop`, `river`, `rootbridge`, `steelbridge`). For big props give `frame` (size the insert camera should fit) and `frameAt` [x,y,z] so inserts aim at the right spot.
- Keep characters out of the insert line of sight (stand them at x about ±1.0), or override one cut: `"shots": {"1": {"cam": {"preset": "insert", "focus": "sb", "az": -35}}}` (cut index counts from 0).
- Finished example in this style: `episodes/Bridge-Jo-Ugaya-Jata-Hai/` (Hinglish, mocker voice, three bridge stages).
- Pipeline: `make_video.py <film.json>` (look at `output/Storyboard.jpg`), `--steps sound`, `render.py --full --budget 255` repeated until `remaining 0`, then `--steps finish`.

## 9. Score before you hand over (0 to 2 each, aim 16 of 20)
1. First line makes a question.  2. A number in the first 12 seconds.  3. A concrete small object.  4. A mocker with his own line.  5. A calm hero.  6. Three escalations, each bigger.  7. "देखो" with an everyday comparison.  8. The mocker is proven wrong on screen.  9. Last line is the biggest reveal, nothing after.  10. Every line passes the "say it to a friend" test, and every English word is pronounced right (lint + VoiceReport).
Also confirm: two sources per claim, dramatised parts labelled, no dates, runtime 55 to 70 s.

## 10. Publishing pack
Title, a 2 line description with the "नाट्य रूपांतरण" line and 3 to 5 hashtags, Instagram with at most 5 hashtags, and a first comment that asks viewers to guess. Post the video, wait for the first hour of replies and answer them.
