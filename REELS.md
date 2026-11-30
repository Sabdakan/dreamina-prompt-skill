# Fact reels: a short explainer with timed icons, titles, a voice and subtitles

A recipe for a 15-30 s vertical reel (3:4 or 9:16): a character on a drawn background, a narrator with three facts, an icon for each fact that comes in on its words and leaves when the line ends, a title at the start and the end, calm music, and a voice and subtitles in every language. It was worked out over seven rounds and the reviews after them; every rule below fixed a fault seen in one of them.

**What does what.** Dreamina makes the voices, the pictures and the moving clip. `scripts/reel.py` on your own computer does everything else: it lists the pictures the script needs and writes each new one's prompt from the series' kit, turns your voice take into the prompt's beat seconds, picks this reel's part of the series' music, lays every voice over the clip, writes the subtitles and the title words (one SRT and one title layer per language; Dreamina never writes them), and builds the finals. Read [VIDEO.md](VIDEO.md), [AUDIO.md](AUDIO.md) and [IMAGE.md](IMAGE.md) for the general rules; this page is the order and the cards.

**Needs:** a Dreamina plan (Unlimited makes the pictures and the clip free), Dreamina's CLI `dreamina-canvas` signed in ([CLI.md](CLI.md)), Python 3.10 or newer with numpy (`pip install numpy`), and ffmpeg with ffprobe on the PATH. Below, `reel.py` stands for `python "<skill folder>/scripts/reel.py"`.

## Your take is the clock; the clip gets no voice

Make the voice first. Its phrase times become the seconds of every beat in the Seedance prompt, and the clip is made **without the voice file**: silent but for a breeze. Then your take goes on top **in one piece**, never cut or moved, and the subtitles follow its phrases.

Why no voice file: Seedance does not keep a voice it is given; it speaks it again in its own copy. That copy runs slower than your take and is stretched to fill the clip (an 18.2 s take in a 21 s clip came out 17% slower, with "S-so big" drawn out). Graphics that wait for that slow copy come late; padding the take with silence to the clip's length still left it 8% slow. Without a voice there is nothing to stretch: the graphics come on the prompt's seconds, which are your take's seconds.

## Every language is a block; nothing written is in the clip

- **Nothing written is ever drawn into the clip.** Titles, names, numbers, labels and subtitles are layers that `reel.py` puts on top, one set per language. The clip carries the **blank** title strips only: the strip is the same in every language, and each language's words go on it while it lies still. One clip serves every language, and a word is changed by changing a line in the settings, never by making a picture or a clip again.
- **Every language has its own voice**, not only subtitles. The source take (the first language) is the clock; every other language gets one take in the same voice, its lines written to fit the source's line seconds.
- **One block per language** in `reel.json` holds it all: `subtitles` (its lines), `take` (its voice take), `take_lines` (which subtitle lines each take line holds) and `titles` (the words on each strip). Adding a language is adding a block; `reel.py build reel.json all` makes every language's finals.

## A series: what each reel changes, what stays

Every reel may look different on purpose: another creature, another plate, a leaf strip in one, a petal or a scrap of bark in the next. The series still looks like one, because what makes its look is kept in one place and used by everyone who makes a picture for it.

| Each reel chooses | The series keeps |
|---|---|
| The creature, its facts and its lines in every language | The narrator's voice (one voice for every language) |
| The character and the plate (saved Elements, or new ones) | **The kit** (`reel-kit.json`): per kind of picture, the locked card (prompt), its Style Element and its approved pictures as style references |
| One icon per fact, made with the kit's icon card | The icon look, the colours, the paper border |
| **The title carrier: any blank thing** (a leaf strip, a petal, bark, a paper tag), made with the kit's carrier card | The title words' font and the subtitle look |
| How the graphics come in (a breeze, a paper slide, a pop) | The beat rules: each graphic on its words, gone at its line's end |
| **Its own part of the music** (`music_start`) | **One music track for the whole series** |

- **The script lists every picture** the reel needs (`assets`): the plate, the characters, one icon per fact, the title carriers, any prop, each marked as ready (an Element and its file) or new. `reel.py assets reel.json` checks the files and writes a sheet with each new picture's prompt from the kit, its settings and its style pictures, so a teammate makes it without this chat and in the same style.
- **Anyone uses the kit, never their own wording.** A new icon is the kit's icon card with only `<subject>` and `<details>` filled, the Style Element @-mentioned and two or three approved icons uploaded as style references. When a new kind of picture is approved, its card goes into the kit.
- **One music track, a different part each reel.** `reel.py music reel.json` lists the parts other reels of the series use (every settings file in the same folder) and the free ones; `--write` moves this reel to the first free part. `"video"` names the video a settings file belongs to, so its rounds and languages share one part.

## The flow

```mermaid
flowchart TD
  S["1 Script<br/>real spellings, three facts,<br/>[long pause] after every line"] --> V["Source voice take<br/>AI Audio, ElevenLabs v4, about 8 credits<br/>the clock of the whole reel"]
  S --> J["reel.json<br/>every language's lines = its subtitles,<br/>its title words; the asset list"]
  J --> X["reel.py assets<br/>ready or new; each new one's prompt<br/>from the series' kit"]
  X --> A
  V --> R["2 reel.py pauses, space, beats<br/>1.5 s between lines; the phrases' seconds<br/>= the beats' seconds"]
  V --> L["Every other language<br/>lines written to fit the source lines' seconds,<br/>one take each: same voice, same tags, 6-8 credits"]
  S --> A["3 Assets, before any motion<br/>plate, character, one icon per fact,<br/>blank title carriers: no letters, ever<br/>Seedream 5.5, transparent, Unlimited"]
  A --> E["Elements in Dreamina<br/>+ keep every PNG file"]
  A --> C["4 Seedance card<br/>CLI: upload the pictures (no voice file)<br/>beats on the take's seconds, a silent clip,<br/>each blank strip lying still"]
  R --> C
  C --> P["Press Generate on the canvas<br/>Unlimited on, price 0"]
  P --> T["5 reel.py titles --write<br/>where each blank carrier lies still<br/>(found by its own colour)"]
  T --> K["reel.py preview<br/>a language's voice, its words on the carriers,<br/>its subtitles: each icon with its words?"]
  K -- "a beat off: change that one beat, run again" --> C
  L --> B
  J --> B
  K --> B["6-7 One block per language in reel.json<br/>reel.py build reel.json all: its voice,<br/>its title words, its subtitles (SRT), the music<br/>24 fps, 1080 wide"]
  M["The series' music track<br/>AI Music, 35 credits, once;<br/>reel.py music: this reel's own part"] --> B
```

## The steps

1. **The script and the voices** (Dreamina AI Audio, a few credits a language): the script's lines in every language (they are the subtitles), the title words, the list of pictures and the music part, all into `reel.json`; then the source take, then each language's take, its lines written to fit the source lines' seconds.
2. **The phrases, the gaps and the beats** (`reel.py pauses`, `space`, `beats`): the source take's phrase times, 1.5 s of silence between its lines, and the prompt's seconds from them.
3. **The assets** (Seedream 5.5, free with Unlimited; `reel.py assets` writes each new one's prompt from the kit): a background plate, the character, one icon per fact and the blank title carriers, with no letters on any of them. Save each as an Element and keep its file.
4. **The Seedance card** (Seedance 2.5, free with Unlimited at 720P): the one video generation. A card on Dreamina's canvas holds the model, its settings, every picture as a reference and the prompt with the beats; pressing Generate on it makes the clip. No voice file; each carrier lies still while its words are said.
5. **Check it** (`reel.py titles --write`, then `reel.py preview`): where each carrier lies still; then a language's voice, title words and subtitles over the clip, and a sheet of frames. Fix one beat per run.
6. **One block per language** in the settings: its subtitle lines, its voice take, its title words.
7. **Music and the finals** (`reel.py music`, then `reel.py build reel.json all`). Keep everything (the files, the Elements, the settings file) for the next reel.

## 1. The script and the voice

The script is one sheet, written before anything is made. Besides the lines, it says what every line needs on screen and what the reel is built from:

```
REEL SCRIPT - <name>
LINES (the source language: one sentence a line, a tag first, [long pause] last)
1 [warmly] Meet the <creature>. [long pause]
2 [curious] <Latin name>. [long pause]
3 [softly] One: <fact>. [long pause]
...
TITLES       opening: "<words>"; closing: "<words>" / "<words>" (two strips)
LANGUAGES    <codes>: each gets its lines (for speech, fitting the source seconds), its title words, its own take
ASSETS       (ready = an Element and its file; new = made with the kit)
  plate      ready  @<plate>
  character  ready  @<character>
  icon       new    line 3, on "<words>": <subject>; <shapes and colours>
  icon       ready  @<icon>  line 4, on "<words>"
  carrier    new    <a blank leaf strip / petal / scrap of bark / anything>, opening title (16:9)
  carrier    new    the same, two strips, closing title (4:3)
MUSIC        the series' track; this reel's part from reel.py music
```

It goes into `reel.json`: LINES and TITLES into each language's block, ASSETS into `assets` (one entry each; `subject`, `details` and any other field fill the kit card's blanks of the same name), MUSIC into `music` and `music_start`. **The subtitles are the script's lines**, one block per language; `reel.py` times them to each language's voice and writes the SRT files and the burned-in subtitles at the end. Dreamina writes none of them (it keeps a rough SRT of each take, used only to check the phrases in step 2).

- **Write every name in its real spelling** (Latin, foreign, brand): *Apis mellifera*, never a made-up "sound-spelling". The script's words become the take's own subtitles and are copied into later prompts. If a take says a name wrong, try another take or voice model and listen; then ask the person who owns the reel.
- One sentence a line, numbers in words. Three facts make about 18 s of speech; the end line adds 2 s.
- **1-2 s of silence between lines.** End every line with `[long pause]` and start the next on a new line, so the take already breathes; `reel.py space` then makes every gap between lines exactly 1.5 s (step 2). The gap gives each icon time to come in and blow away before the next line, takes up Seedance's half second of timing slack, keeps two subtitle lines from touching, and makes the phrases easy to find. Short pauses inside a line stay as they are.
- **The voice:** AI Audio > Voiceover > ElevenLabs v4. A delivery tag per line in square brackets (`[warmly]`, `[curious]`, `[softly]`, `[with quiet wonder]`, `[warm smile]`). An 18 s take costs about 8 credits. For a voice of your own, use Voice library > Create voice: upload a clean 10-60 s reading in a voice you have the rights to, then star it, and it shows under Favorites.
- **Get the file:** on the generate page an audio card shows its download arrow (top right) only while the pointer is over it; or add the take to a canvas (the canvas's All panel > Audio > "+") and use the card's toolbar Download. Dreamina also keeps an SRT of each take (the script's lines with rough times).
- **A voice for every language.** After the source take, write each language's lines for speech: each has to fit the seconds its source line has on screen (from its start to the next line's start, less a quarter second), so it is often shorter than a reading translation. Keep the source's tags line for line, end each line with `[long pause]` and put none inside a line; one take line may hold two subtitle lines (a name after the opening words). One take per language in the same voice (a designed or cloned voice speaks other languages too): about 6-8 credits for a 23 s take. A native speaker checks the lines before anything is posted. Step 6 lays them in.
- **Listen to the take before anything else.** It is the clock and the sound of the final: every later step is timed to it, and nothing later changes it.

## 2. The phrases and the beats

Copy `scripts/reel.example.json` into your reel's folder as `reel.json` and fill in `name`, `take`, the phrases and `subtitles.groups` (which phrases make one line; the settings table is in step 6).

- `reel.py pauses take.mp3` lists the take's speech spans between short pauses. Join them into phrases (a sentence, or a part of one that has its own icon) at the longer pauses: start by breaking at pauses of 0.4 s or more, then check the grouping against Dreamina's SRT of the take (step 1), which marks where its lines begin. Cut each phrase a few hundredths of a second into the pause on both sides; the first phrase starts at the take's first word. Each phrase's [start, end] goes in `phrases`, in order, each starting after the one before ends: they time the beats and the subtitles.
- `reel.py space reel.json` evens the silence between lines to 1.5 s (`space reel.json 1` for 1 s): it writes `<take>-spaced.wav`, points `take` at it, moves every phrase to its new time, keeps the original as `take_unspaced`, and sets `clip_seconds`. Lines are the subtitle groups. From here on the spaced take is the take. An 18.2 s take of seven lines with 0.1-0.3 s between them becomes 25.7 s.
- **The clip's length** (`clip_seconds`): the take's last word plus 2-3 s for the closing title, in whole seconds (Seedance makes 4-30 s); `space` sets it. Over 30 s: 1 s gaps, fewer lines, or two segments.
- `reel.py beats reel.json` prints each phrase's seconds for the beats (to a tenth of a second, finer than Seedance keeps), the sentence that tells Seedance the voice comes later, and the SOUND line.

## 3. The assets

Make the background and the character first; graphics are laid on them, never the other way round.

`reel.py assets reel.json` lists every picture in the script as ready or to make and writes `<name>-assets.md` in the output folder: for each new one, the kit's card with its blanks filled, the settings, the Style Element to @-mention and the approved pictures to upload as style references (their look only), and where to save it; and the ready files to upload for the Seedance card. A kind with no card in the kit (a new prop, say) is written with the skill as usual, and its card goes into the kit once approved. The cards below are the starting cards of a kit; copy `scripts/reel-kit.example.json` beside your reels as `reel-kit.json`, put in your own colours and approved pictures, and keep it unchanged after that.

- **The plate:** an empty background in your look, with a level, pale floor from the bottom edge to a horizon a little below the middle, the camera at the character's height. Nothing standing on it.
- **The character:** your approved picture, saved as an Element (type Character). A picture that faces left walks left: make the path follow the way the head points.
- **One icon per fact**, the card below. Seedream 5.5 · 1:1 · 2K · Background: Transparent · Unlimited on (at most 3 pictures a run with Unlimited; 1.5K and 2K are free, 3K is paid).

```
A single icon for an animated editorial explainer, 1:1: <subject>, centred, filling about 70% of the square.
<the subject's shapes and colours, one short sentence>
Editorial collage style: the icon is one bold flat shape cut from coloured paper, with a thin <light colour #hex> paper border all round, as if cut out with scissors. Shading is a pattern of halftone dots in a darker tone of the same colour on the lower right, light from the upper left. A light paper grain over the whole cut-out. A thin <dark colour #hex> line only for small inner details. Bold, simple, minimal shapes, readable at a glance on a phone.
Palette: <six to eight colours, each a name and a #hex>. The cut-out alone, nothing else in the picture.
Avoid: 3D, glossy shine, smooth gradients, a drop shadow, a face, text.
```

- **The title carriers are blank, always.** The clip carries the carrier; the words are a layer that `reel.py` writes on it in each language (step 6), so no letter is ever drawn into a picture or a clip. **A carrier can be anything blank and flat enough for words**: a leaf strip (the card below), a petal, a scrap of bark, a paper tag, a pebble; each reel may use its own, made with the kit's carrier card so it keeps the series' look. Two rules make it findable: **a clear colour of its own** (not pale grey or white, which look like clouds) **that stands apart from the sky and the ground around the titles**, and a place in the sky, away from the frame's edges. `reel.py titles` finds it in the clip by the colours of its own picture (`title_carrier.picture`, or the first `carrier` asset), and the words' ink turns light on a dark carrier by itself. Make each blank carrier once and keep it as an Element. Seedream 5.5 · 16:9 for one strip, 4:3 for two · 2K · Background: Transparent · Unlimited on.

```
A blank title strip for an animated nature explainer, 16:9: one torn strip of leaf, centred, tilted about two degrees, filling about 85% of the width, with nothing written on it. The strip is torn by hand from a fresh green leaf and laid flat like a cut-out in a paper collage: leaf green #6F9F4B, a pale green #CFE6B8 midrib along its length with fine branching veins, ragged torn ends, one edge slightly curled, a thin cream #F4EEDF cut border all round. Editorial collage look: flat cut-out shapes, halftone-dot shading in a darker green along the lower edge, a light grain, light from the upper left. The strip alone, nothing else in the picture. Avoid: any words, letters, numbers or marks, 3D, glossy shine, gradients, a drop shadow, a frame, a background.
```

For two strips (4:3): "two blank torn strips of leaf laid one above the other like cut-outs in a paper collage, with a clear gap between them, slightly offset and tilted about two degrees in opposite directions, the lower one longer, together filling about 85% of the width", and "Each strip is ..." for the leaf sentence. The gap keeps them two shapes, so `titles` finds each one. Another carrier: replace the leaf sentences with its own (for a paper look, "a torn strip of off-white paper with a rough fibrous edge"; for bark, "a flat scrap of birch bark with dark flecks and a curled torn end").

Save the blank carrier as an Element (type Other, for example `Leaf Strip Blank`); a picture made on a canvas becomes an Element by right-clicking its card > Save to Assets. A still picture with words (a post, a thumbnail) follows the same rule: the words go on as a layer in an editor, one layer per language.

- **Save every approved asset as an Element** (Assets & Elements > Add > Select from Assets, so no upload is needed; a name of up to 20 characters; a type; a description of what it is and "use it exactly as it is"). Icons and titles are type Other. Also save one **Style** Element per look (the icons together, the title carriers together) with the card's look in words, so a new icon or title matches; it goes in the kit as that kind's `element`, with two or three approved pictures as its `refs`. **Keep the PNG files as well:** the CLI and `reel.py` work from files; Elements are for @ on the web.

## 4. The Seedance card

**What it is:** the reel's one video generation. A card is a box on a Dreamina canvas that holds everything one generation needs: the model (Seedance 2.5) and its settings (ratio, resolution, length), every picture as a reference (the plate, the character, the icons, the blank carriers) and the prompt, whose beats put each graphic on the seconds of your take. The CLI saves the card for free; pressing Generate on it (Unlimited on, price 0) makes the silent clip. A beat that comes out wrong is changed in the same card and run again.

```
dreamina-canvas canvas create "<reel name>" --use
dreamina-canvas resource upload --file <plate.png>          # once per picture: plate, character, icons, blank strips
dreamina-canvas node create video --mode m2v --model seedance_2.5 --ratio 3:4 --resolution 720p --duration <clip_seconds> \
  --ref res:<id> --ref res:<id> ... --prompt "<the prompt below>" --title "<reel name> v1"
```

Each upload prints a resource id; the prompt names each one where it is meant (`{{res:<id>}}`). **No voice file goes in.** Saving the card costs nothing ([CLI.md](CLI.md)). On the canvas, select the card, switch Unlimited on, read the price as 0 and press Generate (if the card hangs on "Checking price and access" with Generate greyed out, reload the page and select the card again). With Unlimited only one task runs at a time; at busy hours it waits in a queue. When it is done, `dreamina-canvas resource download <its resource id> -o clip.mp4` saves the clip (`node show --node-id <card>` lists the id).

**The beats use the take's own seconds** (the ones `beats` prints) and quote the line each one belongs to, so the prompt reads like the script. Seedance puts the graphics on those seconds, within about half a second.

```
{{res:<plate>}} is the place. {{res:<character>}} is the <character>. Our icons: {{res:<icon 1>}} <what it shows>, {{res:<icon 2>}} <...>. Our titles: {{res:<blank carrier>}} the opening title, {{res:<blank two carriers>}} the closing title.
A <clip_seconds>-second <ratio> hand-drawn 2D animated explainer about <subject>, timed to a voice-over that is added later, with our icon pictures carried in and out by the breeze like leaves, and two blank <carrier> titles laid on like cut-outs in a paper collage.
THE PLACE: the <place> from the place picture, kept in its exact drawing style and colours: <three or four things in it>. The camera stays low, at the <character>'s height, and drifts slowly.
THE <CHARACTER>: the <character> from its picture, with its exact design and colours: <key colours and parts, with counts>. Drawn in the same flat, inked style as the place, so it belongs in it, with a soft shadow under its feet.
HOW IT MOVES: it always moves head first, in the direction its head points: it enters from the <side> and goes <direction>, never backwards and never turned away from us. <its gait>. When it stops it stays alive: <small movements>.
THE ICONS: use the icon pictures exactly as they are, never redrawn. They sit in the open sky above the <character>, never over it.
THE LEAF EFFECT: each icon drifts in like a falling leaf, swaying gently on the breeze, with two or three small green leaves in the drawn style twirling around it, and settles in the sky. When its line ends, a soft gust lifts it away, tumbling like a leaf, with its little leaves.
THE TITLES: use the title pictures exactly as they are: blank <carriers> with nothing written on them, never redrawn, re-coloured or cropped, and never given any letters. Each title arrives like a cut-out laid on the frame by hand in a paper-collage explainer: it slides in from the left in three or four quick, slightly choppy steps, as if moved a frame at a time, lands with a small bounce, its edge flutters once, and two or three small green leaves twirl around it and drift off. Then it lies flat, straight and perfectly still, facing us, until its line ends: no wobble, no turning, nothing passing over it, because words are laid on it later. It leaves the way the icons do. A title sits in the upper part of the sky, centred, about four fifths of the frame wide, never over the <character> and never touching the ground or the frame's edges. A title of two strips is one piece: both strips are always fully on screen together, with a clear gap between them.
THE BEATS below give the voice-over's own seconds; the quoted words are its lines, added later, never spoken or written in the clip.
ONE THING AT A TIME: each icon or title comes in on the words that name it and leaves when its line ends. When a line ends, everything it brought blows away, and the sky is empty for a moment before the next line's graphics come. Only the graphics of the line being spoken are ever on screen.
NO TEXT AT ALL: no words, letters, numbers, labels or captions anywhere, and the titles stay blank: every word is added later. The bottom eighth of the frame stays plain ground for the subtitles.
<a>-<b>s ("<intro line>", when it comes before the title's words): the <character> is already standing <where>, looking around; the sky is empty.
<a>-<b>s ("<the line with the title's words>"): at <s>s, on "<name words>", the opening title slides in and lies still; at <b>s it blows away and the sky is empty.
<a>-<b>s ("<fact 1>"): at <s>s, on "<words>", <icon> drifts in ...; at <b>s a gust carries it away; the sky is empty.
<one line per fact, the same way, with the seconds `beats` printed>
<a>-<clip_seconds>s ("<end line>", then silence): at <s>s the closing title slides in, lies still and stays whole to the very end; the <character> looks at us.
SOUND: no voice and no speech of any kind: only a quiet ambience. The voice-over and the music are added later.
Avoid: any letters, words or numbers anywhere (the titles stay blank), a title redrawn or cut off, a title that wobbles or turns while it lies still, a title with only one of its strips, an icon or a title staying after its line, graphics of two facts on screen together, the <character> walking backwards or seen from behind, extra legs, a 3D look, any music, any voice or speech.
```

`<carrier>` is what the titles are (for example "torn leaf strip"), `<carriers>` its plural. One beat line per phrase group, in the take's order: a line before the title, the title's line, one per fact, the end line; split a fact into two beats when it has two icons on different words. **Give each title at least 1.5 s of lying still** (from its landing to its gust): that is when its words show. **Let the character be in place at the start.** When it also has to walk in during the opening line, the walk can take longer and push the opening title seconds late (seen in round 7): start it standing, or give the walk its own second before the first words.

For a paper look instead of leaves, replace THE LEAF EFFECT with: "each icon is laid on like a paper cut-out: it slides or pops in with a slight paper wobble and leaves the same way", and drop the small leaves.

## 5. Check it

First `reel.py titles reel.json --write`: for each entry in `titles` (its `in` and `out` from the beats, and `strips: 2` for a two-strip title) it finds where the blank carrier lies still in the clip, by the colours of the carrier's own picture (`title_carrier.picture`, or the first `carrier` asset with a file; a green leaf when there is neither), and saves the seconds, the box and the tilt the words follow. It prints the colours it looked for. It searches about 1.5 s around `in` and `out`, so after a new clip set them from the new beats before running it again. Then `reel.py preview reel.json` lays a language's voice, its title words and its subtitles over the clip (the voice: your take in whole, or that language's own take; the subtitles: one language (English when there is an English block; add a language code to choose another)) and makes a sheet of its frames half a second apart (row r, column c is at 3.5 r + 0.5 c seconds). Free, a minute. Look at the sheet:

- **Each icon or title is on screen while its words are in the subtitle**, and gone when the next line starts. Then the clip is the one: go to step 6.
- **Every graphic late by the same amount:** set `voice_offset` to that many seconds (it moves your take later) and run preview again. Your take still goes in whole. Graphics that are early can be met with a negative `voice_offset` only as far as the take's silence before its first word; beyond that, fix the beats.
- **One beat off** (an icon early, a title late, an icon that never leaves, a two-strip title missing a strip): fix that one beat in the prompt and make the clip again (free with Unlimited). One change per run. Common fixes: a leave time for an icon that stays; "one piece" for a two-strip title; the character standing at the start when the opening title is late.
- **Title words** sit on their carrier, inside its edges and tilted with it, while it lies still, and are gone before it moves. `titles` finds none: either the carrier never lies still (make its beat say so and run the clip again), or something of its colour touches it (the ground, a plant): set `title_carrier.area` to the sky only, like `[0, 0, 1, 0.4]`, or set its `box` and `angle` by hand.
- **Also look for:** no letters anywhere in the clip itself, the character head first, nothing over the character.

## 6. Your take in whole, and the settings

`reel.py voice reel.json` writes the source language's voice track: your take in one piece, as long as the clip (`preview` and `build` run it for you, so a changed `voice_offset` always reaches the finals). The clip's own sound is not used: the final's audio is your take and the music.

| Setting | What it is |
|---|---|
| `name` | The reel's name, used in every file name: letters, digits, spaces, dots, dashes and underscores only. |
| `video` | The video this file belongs to: its rounds and language files share it, and so share one part of the music. Leave it out and the clip decides. |
| `take`, `clip`, `music` | The voice take, the clip from Seedance and the music file, relative to `reel.json` (or full paths). The music is the series' one track. Leave out `music` to build without it. |
| `kit` | The path of the series' kit file (`reel-kit.json`, shared by every reel; its paths are relative to it): per kind of picture, `card` (the prompt, text or a list of lines, with `<key>` blanks), `settings`, `element` (its Style Element), `refs` (approved pictures, uploaded as style references) and `save` (where a new one goes). |
| `assets` | Every picture the script needs, one entry each: `id`, `kind` (plate, character, icon, carrier, prop, ...), `line` (the subtitle line it comes in on, from 1), `words` (the words it comes in on), `file`, `element`, `note`; any other field (`subject`, `details`, `ratio`, ...) fills the kit card's blank of the same name. `reel.py assets` reads it. |
| `clip_seconds` | The clip's length in whole seconds: the take's last word plus 2-3 s (`space` sets it). The Seedance card asks for it. |
| `take_unspaced` | Written by `space`: the original take, before the gaps between lines were evened. |
| `voice` | `"whole"` (the default): your take in one piece. `"placed"` is only for an old clip that carries Seedance's own voice (below). |
| `voice_offset` | Where your take starts in the clip, in seconds (default 0). Set it after `preview` when every graphic is off by the same amount. |
| `music_start`, `music_volume` | This reel's part of the series' track: where it starts in the file (s; `reel.py music --write` sets it to a free part), and its level under the voice (about 0.3). It fades in over 0.5 s and out over the last 2 s. Music shorter than the part is looped. |
| `out_dir` | Where the voice track, `subtitles/`, `preview/` and the finals go. |
| `phrases` | One entry per phrase, in the take's order: its `text` (for your eyes and the printouts) and its `take` span [start, end] in seconds. |
| `subtitles.groups` | Which phrases make one subtitle line, by number, counting from 0: `[[0], [1], [2, 3]]` puts phrases 2 and 3 on one line. |
| `languages` | **One block per language**, keyed by its code (`en`, `es`, `zh-Hans`, `ja`, `ko`, ...): `subtitles` (one line per group, `\n` for a line break); `take` (that language's own voice take; leave it out and the language speaks with the source take); `take_lines` (which subtitle lines each take line holds, like `"1+2,3,4,5+6,7"`; leave it out when there is one take line per subtitle line); `titles` (the words on each title strip, in order; `\n` puts the next words on the next strip of a two-strip title; `""` leaves a strip blank); `skip` (subtitle lines to leave out, counted from 1 like `take_lines`). Older files keep the lines in `subtitles.lines` and `subtitles.skip`; one language lives in one place only. |
| `titles` | One entry per title in the clip: `in` and `out` (the seconds it lies still: set them from the beats, and `titles --write` measures them), `strips` (2 for a title of two strips), and `box` and `angle` (where it lies, as parts of the frame, and its tilt in degrees), written by `titles --write`. |
| `title_carrier` | How `titles` finds the carrier: `picture` (the blank carrier's file: its colours are read from it; the first `carrier` asset with a file when left out), and by hand when needed: `hue` [from, to] in degrees ([330, 20] wraps round red), `saturation` and `value` (the least it has, 0-1) and `area` [left, top, right, bottom] where titles sit (default the upper 60%). |
| `title_style`, `title_fonts` | The words' look: `colour` (by default dark #222222, or light #F4EEDF on a dark carrier), `opacity` (0.92), `fade` (0.25 s in and out), `width` and `height` (the share of the strip the words may fill: 0.80 and 0.62); a font per language (defaults: Impact for Latin and Cyrillic, Microsoft YaHei, Yu Gothic, Malgun Gothic; on a Mac, for example, "Avenir Next Condensed" and "PingFang SC"). |
| `subtitles.lead`, `tail`, `hold_last_to` | Seconds a line shows before its first phrase and after its last (a line never runs into the next), and the time (s) the last line stays until; leave `hold_last_to` out and it stays to the clip's end. |
| `fonts` | The subtitles' font per language key (the key must match the block's). The defaults are Windows fonts; on a Mac use, for example, "Helvetica Neue" and "PingFang SC" / "Hiragino Sans" / "Apple SD Gothic Neo". |
| `subtitle_style` | Optional: the subtitle look in ffmpeg's style words (size, colours, outline, margin). |
| `out_fps`, `out_width` | Optional delivery settings. `out_fps: 24` gives an even 24 frames a second: Seedance draws 24 a second but stores them on a 60 fps grid, so its file plays unevenly spaced frames. Do not raise it to 30 or 60; that only repeats frames, or invents in-between ones that smear a drawn line. `out_width: 1080` scales a 720P clip (834 x 1112 at 3:4) up to 1080 x 1440, the size most platforms prefer. It adds no detail; the subtitles are drawn after the scaling, so they stay sharp. |
| `place` | Only with `"voice": "placed"`: where each phrase starts in an old clip. `find --write` fills it. |

**An old clip made with the voice file** (before this recipe), which cannot be made again: its own voice runs slow, and its graphics partly follow it. `reel.py find reel.json --write` finds where that clip speaks each phrase and sets `"voice": "placed"`; `voice` then moves each phrase there, and `sync` must say ok in every 3 s window. The pauses between phrases grow to the clip's slower pace, and a graphic that came on the prompt's seconds can show up before its words, so use it only when the clip cannot be made again.

## 7. Subtitles, music and the finals

- **Subtitles and title words** are never drawn by the video model: they are layers burned in at the end, so every language uses the same clip. "groups" says which phrases make one subtitle line; each language block has its lines (as many as groups) and its title words. A language's subtitles are timed to its own voice.
- **Music: one track for the whole series, a different part in each reel.** Make it once in AI Audio > AI Music (MiniMax Music 3.0, 35 credits a track, no Unlimited): a 2-minute track holds about five parts of 21-24 s, and a longer one more. `reel.py music reel.json` lists the parts the series' other reels use (the settings files in the same folder, and any folders named after it) and the free parts as long as this reel, each starting at a quiet moment; `--write` moves this reel to the first free one, and `build` notes it when a part is shared. Listen to the part in `preview`: the "Instrumental" switch can still sing later in a long track, so skip a part with singing. "music_volume" is about 0.3 under a voice.
- `reel.py build reel.json all` (or some language codes; `en` when none is named). For each language it makes its voice track (the source take whole, or its own take laid line by line), its title words and its subtitles again, then `<name>-<lang>-music.mp4` and `-nomusic.mp4`. (`reel.py srt reel.json` alone writes just the SRT files, for a platform that takes them beside the video.) Fonts: Segoe UI for Latin and Cyrillic, Microsoft YaHei for Chinese, Yu Gothic for Japanese, Malgun Gothic for Korean (change them in "fonts").

## 8. How a language's own take is laid in

The clip holds no words, spoken or written, so one clip serves every language: each language's take is laid line by line at the seconds the source take says its lines, and its words go on the same blank strips. (Dreamina's Video dubbing tool can dub a finished clip too, but it translates and times the speech itself, so names and the icons' seconds are not yours to keep.)

- `build` (and `preview`) find the take's lines at its long pauses, split a take line that holds two subtitle lines (`take_lines`) at the pause nearest each line's share of the text, and start each line at its source line's second. A line that runs past its room (until a quarter second before the next line starts) gets, in order: its pauses longer than 0.3 s cut to 0.3 s, a start up to 0.25 s earlier, then up to 1.10x speed. Past that it stops and names the line to shorten in the script; it prints what it did to every line.
- `reel.py dub reel.json <lang> <take> --lines lines.json --blocks 1+2,3,...` does the same into a settings file of its own (`<settings>-dub-<lang>.json`, built with `build <that file> <lang>`): the older way, before the language blocks.

## What it costs (seen November 2026, a paid plan)

| Step | Credits |
|---|---|
| Voiceover, ElevenLabs v4, about 18 s | about 8 |
| Voiceover in another language, about 23 s with its long pauses | 6-8 (eight languages: about 50-65) |
| Music, AI Music, one track for the whole series | 35, once |
| Icons and titles, Seedream 5.5 at 1.5K or 2K with Unlimited | 0 (at most 3 a run; 6-9 a picture without Unlimited) |
| The clip, Seedance 2.5 at 720P with Unlimited | 0 (the list price for 21 s is about 600-780) |
| Uploading, saving cards, Elements, `reel.py` | 0 |

Unlimited depends on the plan; read the price on the button before every press. An automated press on a freshly saved card is sometimes refused ("Unusual activity detected"): wait, then press it by hand. Never work around it.

## How this recipe was found (the rounds behind each rule)

| Round | What was tried | What went wrong | The rule it gave |
|---|---|---|---|
| 1 | A motion-graphics tool that writes animation as code, with its own style template | The template's own pictures came into the animation, and the world looked flat | Assets first: an approved plate, character and icons before any motion |
| 2 | Seedance with the icons as references | The icons came in and never left | Every graphic has the words it comes in on, and the moment it leaves; ONE THING AT A TIME |
| 3 | Words drawn by the video model | Hard to read, and the same in every language | No words in the clip: subtitles, one SRT per language |
| 4 | Leaf titles made as pictures; the 18.2 s take given to a 21 s clip as its voice | The clip's own voice ran up to 2.8 s late by the end; a two-strip title lost one strip | A two-strip title is "one piece". (The late voice was read as "the graphics follow Seedance's voice", so the take was cut into phrases and moved to it; rounds 6 and 7 showed that was wrong.) |
| 5 | A name written as it sounds, so the voice would say it well | The made-up spelling went into the take's subtitles and every later prompt | Real spellings everywhere; listen, then ask |
| 5 | The same voice file, the take's phrases moved to the clip's voice | A word stretched in the clip's voice ("S-so big" at 14-15 s), and the moved take put the radar icon 1.5 s before its words | The final never uses the clip's sound |
| 6 | Measured: the clip's voice filled all 21 s, 17% slower than the take, while most icons came on the prompt's seconds. Then the take padded with silence to 21 s as the voice file | Still 8% slower; the closing title waited for that slow voice (1.8 s late) and lost a strip | A voice file only makes a second clock |
| 7 | No voice file at all; the beats on the take's seconds; the take laid over the silent clip in one piece | Every fact's icons on their words (within about 0.5 s), the closing title whole; only the opening title 2.5 s late, behind the character's walk-in | This recipe: the clip is silent, the take goes in whole; the character stands in place at the start |
| After 7 | The owner's rules for the next reels | (not a fault) | 1-2 s between lines (`space`, 1.5 s); the title strip kept blank as an Element, each title an edit of it (replaced by the Titles row: the words are a layer); the silent clip's way (round 7) is the way from now on |
| Titles | The finished reel dubbed into four languages | Its titles were drawn into the clip in English, so every dub showed English words | Nothing written in the clip: the strips stay blank, and each language's words are a layer on them (`titles`, language blocks) |
| Dub | Four languages' takes over the finished clip, each line at its original second | The subtitle translations were too long to say in their seconds; a comma's 0.12 s pause was missed, so one line split after its first word | Spoken lines written to fit, `[long pause]` after each; `dub` finds pauses from 0.08 s and splits at the one nearest the text's share |
| Series | The owner's rules for a series of reels | (not a fault) | The script lists every picture (`assets`); new ones come from the series' kit, so anyone keeps the look; any blank carrier for the titles, found by its own colours; one music track, a different part per reel (`music`) |

## Checklist

- [ ] Every name in its real spelling, in the script, the prompts and the subtitles.
- [ ] The script lists every picture with its line (`assets`); `reel.py assets` shows each as ready, and every new one was made from the kit's card, Style Element and style pictures.
- [ ] 1-2 s between the take's lines (`[long pause]`, then `reel.py space`).
- [ ] Plate, character, icons and title carriers made and approved before the clip; each saved as an Element, each file kept; each carrier a clear colour of its own, unlike the sky and ground around it.
- [ ] `reel.py music` says this reel has a part of the series' track of its own, and the part was listened to.
- [ ] No voice file in the Seedance card; its SOUND line asks for no voice or speech.
- [ ] Every graphic has the words and the take's seconds it comes in on, and the moment it leaves; ONE THING AT A TIME is in the prompt.
- [ ] No letter anywhere in the clip: the title carriers are blank pictures (Elements), each lying still at least 1.5 s while its words are said; a two-strip title is "one piece" with a gap; the character stands in place at the start.
- [ ] `preview`'s sheet shows each graphic with its words; the final's voice is your take in whole.
- [ ] Subtitles in the edit, one SRT per language; music under the voice at about 0.3.
- [ ] Every language block complete: its subtitle lines, its own take (lines that fit their seconds, the source's voice and tags, `[long pause]` after each; never more than 1.10x), its title words; `titles --write` run; `build all`.
