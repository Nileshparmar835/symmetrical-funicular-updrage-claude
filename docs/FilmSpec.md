# film.json - the data format for studio films

One JSON file describes a whole film. `python studio/make_video.py <film.json> --full` turns it into the MP4 (voice, automatic
shots, characters, rooms, music, effects, encode, QA). No JavaScript is needed. Start from `python new_video.py "Title"`.
The working example is `episodes/The-Porch-Light/film.json`.

## Top level
| field | meaning |
|---|---|
| `title` | on the cast sheet, storyboard, file name |
| `narrator` | `{voice: "am_michael", name, lang, pace}`; `lang` is `en-us` (default) or `hi` (Hindi: voices hf_alpha, hf_beta female / hm_omega, hm_psi male; default hf_alpha; `pace` defaults to 0.8 for Hindi so cuts stay 1.0-1.6 s); voices: any Kokoro voice, or a blend like `"am_michael:0.7,am_puck:0.3"` |
| `music` | `{key: 57 (MIDI root), start: "mystery"}` |
| `pronounce` | Supertonic Hindi only: `{"English word": "Devanagari"}` overrides for Latin words in `spoken` (see studio/hinglish.py) |
| `accent` | caption words drawn in yellow (digits and ALL-CAPS are automatic) |
| `cast` | id -> character (below) |
| `places` | id -> place (below) |
| `beats` | list of narration lines with staging (below) |

## cast entry
`name, role, size (0.9 child ... 1.12 tall), coat, shade, accent, hair, skin,`
`hairStyle: short | fringe | spiky | bun | curly | neat | long | ponytail | cap | hood | bald`,
`pattern: buttons | hoodie | stars | cardigan | suit | stripes | scarf | apron | overalls | raincoat`,
`accessory: headphones | none`, flags `blush freckles glasses elder lashes`, `eyeScale, brow, headScale`.

## places
`{kind, time, palette:{wall,motif,floor,floor2,trim,accent}, wallStyle: diamonds|stripes|plain, window:{x}|false, door:false|true, doorSign, props:[...], extra:[...], ground, rain}`
- indoor kinds: `bedroom kitchen livingroom hallway bathroom classroom office attic shop` (each has default furniture; `props` replaces it, `extra` adds)
- outdoor kinds: `street park roof yard busstop woods`
- `time`: `night day dusk dawn storm dark warm cold` (sets sky, window art, light colour)
- prop entry: `{p, x, y, z, ry, s, color, color2, text, id, ...}`; floor props use z in -1.5..2, wall props (window clock mirror frame poster board door sticky) default to the back wall z=-1.78. `id` lets shots aim at it (`insert`) or hide/show it; `frame` (metres) and `frameAt` [x,y,z] set how an insert frames a big prop.
- props: bed table chair sofa lamp shelf wardrobe door window clock tv fridge counter toaster kettle mirror frame poster plant rug box suitcase desk monitor laptop board trunk phone book cup key letter balloon ball backpack cake gift candle lantern radio teddy camera stairs bench streetlamp tree bush house car fence mailbox busstop hydrant swing stool bathtub sink ceilinglight sticky glow
- Portrait frame is narrow: the camera sees about 1.3 m across at medium distance, so keep two characters about 1 m apart.

## beats (one per narration row)
Voice
- `spoken` text read aloud; `caption` optional different on-screen text; `id` unique name.
- `delivery`: `hook rush story setup reveal confess hit hold whisper twist build final`. If missing it is chosen automatically (first=hook, last=final, 1-3 words=hit, short sentence runs=rush, questions=setup, else story). Each sets speed, pause and a per-sentence contour (see Playbook, section 4). Override with `speed`, `pause`, `gap`, `contour: fall|punch|build|null`, `whole: true` (one take), `voice`.
- Vary delivery. voice.py warns when speed std < 0.03 or the last pause < 1.2 s.

Staging and shots
- `place`, `who` (ids on screen; kept from the previous beat when omitted), `stand: {id:{x,z,face}}` (`face`: "cam", an actor id, radians, or [x,z]), `focus`.
- `mood` and `pose` (string, list per cut, or {id: string|list}). Moods: calm smile grin laugh surprise panic disgust smug deadpan frown angry sad evil think. Poses: rest wave point hold phone chin cheer fear press shrug nose hips glass clap eyes torch hug head reach.
- `acts: {id:{tear, sweat, blush, sit, lean, tilt, turn, look:[x,y], y, s}}`, `speaker: id` (lip flap), `move: {id:{from:[x,z], to:[x,z], dur, chunk}}` (walks, with footsteps).
- `energy` 1 slow, 2 normal, 3 fast (shot length about 1.3, 1.0, 0.75 s). `target` forces seconds per cut. `style`: calm tense chase intimate reveal wide comic wonder (camera sequence). `cam`: force a preset or list: wide medium close extreme low high over insert. `insert: [itemId,...]` cuts to props. `holdCam`, `hold`.
- Cuts land on phrase boundaries; a long pause after a beat becomes its own held shot.

Effects and overlays
- `light` (a time name), `exp`, `warm`, `vig`, `clock:[h,m]`, `wind`.
- `flash: true` (white pop), `whip: true`, `reveal: true` (last cut punches in with flash, zoom and shake), `lines: true`.
- `card: "TEXT|SECOND LINE"` (full-screen title card, with `cardBg cardColor cardSize`), `pill: "9:41 PM"`, `nums: {id: "1"}` (floating number over a head, persists until null).
- `world: [{type:"item", id, show:false, chunk:2}, {type:"torch", by:id, aim:[x,y,z]}]` per-cut prop control. `shots: {"2": {...}}` overrides any field of this beat's cut number 2 counted from 0 (so "0" is the first cut of the beat) (same shape as output/stage.json shots).

Sound
- `music`: `mystery comic suspicion relief storm chase warm sad wonder tick dark triumph none` (continues until changed). `clue: true` mutes music through that line and plays a heartbeat. `sfx: ["heartbeat", {name:"knock", word:"knocked"}, {name:"click", at:0.5}]`.
- sfx names: ding boom thud click whoosh step tick sparkle rumble rain chime heartbeat tear knock ring creak buzz gasp door clap. Keywords such as knock, door, phone, thunder add a quiet automatic effect (`autofoley: false` to stop).

## What you get
`output/<Title>.mp4`, `Storyboard.jpg` (numbered shots), `Cast.jpg`, `Script.md`, `Film.srt`, stems (`narration score effects mix .wav`), `VoiceReport.txt`, `QA.txt`, `Demo-Frames.zip`.

## Honest limits
Everything is built from primitives, so shots look consistent but not hand-animated. Hand-tune a cut with `shots` overrides, or new props/rooms by adding a function to `studio/stage/kit/props.js` or `rooms.js`. Mouth movement is a flap, not lip-sync, so narrate reported speech.
