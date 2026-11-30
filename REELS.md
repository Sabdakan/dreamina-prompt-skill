# Fact reels: a short explainer with timed icons, titles, a voice and subtitles

A recipe for a 15-30 s vertical reel (3:4 or 9:16): a character on a drawn background, a narrator with three facts, an icon for each fact that comes in on its words and leaves when the line ends, a title at the start and the end, calm music, and subtitles in many languages. It was worked out over five rounds; every rule below fixed a fault seen in one of them.

**What does what.** Dreamina makes the voice, the pictures and the moving clip. `scripts/reel.py` on your own computer puts the original voice on the clip's clock, writes the subtitles and builds the finals. Read [VIDEO.md](VIDEO.md), [AUDIO.md](AUDIO.md) and [IMAGE.md](IMAGE.md) for the general rules; this page is the order and the cards.

**Needs:** a Dreamina plan (Unlimited makes the pictures and the clip free), Dreamina's CLI `dreamina-canvas` signed in ([CLI.md](CLI.md)), Python 3.10 or newer with numpy (`pip install numpy`), and ffmpeg with ffprobe on the PATH. Below, `reel.py` stands for `python "<skill folder>/scripts/reel.py"`.

## The flow

```mermaid
flowchart TD
  S["1 Script<br/>real spellings, three facts"] --> V["Voice take<br/>AI Audio, ElevenLabs v4, about 8 credits<br/>+ the take's own SRT"]
  S --> A["2 Assets, before any motion<br/>plate, character, one icon per fact, titles as pictures<br/>Seedream 5.5, transparent, Unlimited"]
  A --> E["Elements in Dreamina<br/>+ keep every PNG file"]
  A --> C["3 Seedance card<br/>CLI: upload every file, save one m2v card<br/>beats led by the words, seconds 'about'"]
  V --> C
  C --> P["Press Generate on the canvas<br/>Unlimited on, price 0"]
  P --> K["4 Check the clip<br/>reel.py sheet"]
  K -- "a fault: change one thing" --> C
  K --> F["5 Voice on the clip's clock<br/>reel.py find, place, sync<br/>(Seedance's own voice is never used)"]
  V --> F
  F --> T["6 Subtitles, one SRT per language<br/>reel.py srt"]
  M["Music<br/>AI Music, 35 credits"] --> B
  T --> B["Finals<br/>reel.py build: voice + music + subtitles<br/>24 fps, 1080 wide"]
```

## The steps

1. **The script and the voice** (Dreamina AI Audio, a few credits).
2. **The assets** (Seedream 5.5, free with Unlimited): a background plate, the character, one icon per fact, the titles. Save each as an Element and keep its file.
3. **The Seedance card** (Seedance 2.5, free with Unlimited at 720P): every asset and the voice as references, the prompt below.
4. **Check the clip** (a contact sheet). Fix one thing per run.
5. **The voice on the clip's clock** (`reel.py find`, `place`, `sync`).
6. **Subtitles and music** (`reel.py srt`, `build`).
7. **Keep everything** (the files, the Elements, the settings file) for the next reel.

## 1. The script and the voice

- **Write every name in its real spelling** (Latin, foreign, brand): *Apis mellifera*, never a made-up "sound-spelling". The script's words become the take's own subtitles and are copied into later prompts. If a take says a name wrong, try another take or voice model and listen; then ask the person who owns the reel.
- One sentence a line, a pause ("...") where the viewer needs a beat, numbers in words. Three facts make about 18 s; the end line adds 2 s.
- **The voice:** AI Audio > Voiceover > ElevenLabs v4. A delivery tag per line in square brackets (`[warmly]`, `[curious]`, `[softly]`, `[with quiet wonder]`, `[warm smile]`). An 18 s take costs about 8 credits. For a voice of your own, use Voice library > Create voice: upload a clean 10-60 s reading in a voice you have the rights to, then star it, and it shows under Favorites.
- **Get the file:** the generate page shows no Download button on an audio card. Add the take to a canvas (the canvas's All panel > Audio > "+") and use the card's toolbar Download. Dreamina also keeps an SRT of each take with its line times.
- `reel.py pauses take.mp3` lists the take's speech spans between short pauses. Join them into phrases (a sentence, or a part of one that has its own icon) at the longer pauses. Cut each phrase a few hundredths of a second into the pause on both sides, so its breath and tail stay. These are the phrase cuts for step 5.

## 2. The assets

Make the background and the character first; graphics are laid on them, never the other way round.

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

- **The titles** are pictures made first, so every letter is exact; the clip only moves them. The leaf label (for a nature subject; for a paper look, replace the leaf sentence with "a torn strip of off-white paper with a rough fibrous edge"). Seedream 5.5 · 16:9 for one line, 4:3 for two strips · 2K · Transparent · Unlimited on. All six tries spelled right on the first run.

```
A title label for an animated nature explainer, 16:9: the words "<WORDS>" in one line on a torn strip of leaf, centred, tilted about two degrees, the strip filling about 85% of the width. The strip is torn by hand from a fresh green leaf and laid flat like a cut-out in a paper collage: leaf green #6F9F4B, a pale green #CFE6B8 midrib along its length with fine branching veins, ragged torn ends, one edge slightly curled, a thin cream #F4EEDF cut border all round. The words are bold condensed sans-serif capitals in deep ink #222222, printed straight across the leaf, large and evenly spaced, spelled exactly "<WORDS>". Editorial collage look: flat cut-out shapes, halftone-dot shading in a darker green along the lower edge, a light grain, light from the upper left. The label alone, nothing else in the picture. Avoid: 3D, glossy shine, gradients, a drop shadow, extra words or letters, a frame, a background.
```

For two lines: "two torn strips of leaf laid one above the other like cut-outs in a paper collage, slightly offset and tilted about two degrees in opposite directions, together filling about 85% of the width. The upper strip says "<LINE 1>", the lower, longer strip says "<LINE 2>"", and "Each strip is ..." for the leaf sentence.

- **Save every approved asset as an Element** (Assets & Elements > Add > Select from Assets, so no upload is needed; a name of up to 20 characters; a type; a description of what it is and "use it exactly as it is"). Icons and titles are type Other. Also save one **Style** Element per look (the icons together, the title strips together) with the card's look in words, so a new icon or title matches. **Keep the PNG files as well:** the CLI and `reel.py` work from files; Elements are for @ on the web.

## 3. The Seedance card

```
dreamina-canvas canvas create "<reel name>" --use
dreamina-canvas resource upload --file <plate.png>          # once per file: plate, character, icons, titles, the voice take
dreamina-canvas node create video --mode m2v --model seedance_2.5 --ratio 3:4 --resolution 720p --duration <seconds> \
  --ref res:<id> --ref res:<id> ... --prompt "<the prompt below>" --title "<reel name> v1"
```

Each upload prints a resource id; the prompt names each one where it is meant (`{{res:<id>}}`). Saving the card costs nothing ([CLI.md](CLI.md)). On the canvas, select the card, switch Unlimited on, read the price as 0 and press Generate. With Unlimited only one task runs at a time; at busy hours it waits in a queue. When it is done, `dreamina-canvas resource download <its resource id> -o clip.mp4` saves the clip (`node show --node-id <card>` lists the id).

**Time the beats loosely, by the words.** Seedance re-speaks the voice at its own pace whatever the prompt says (it ran 0.1 s late at the start and 2.8 s late at the end), and a tight second-by-second plan can make it stretch or double a sound ("S-so big"). Name the words each graphic comes in on, give the seconds as "about", and fix the timing in step 5. The final never uses Seedance's own voice.

```
{{res:<plate>}} is the place. {{res:<character>}} is the <character>. Our icons: {{res:<icon 1>}} <what it shows>, {{res:<icon 2>}} <...>. Our titles: {{res:<title 1>}} the opening title, {{res:<title 2>}} the closing title. {{res:<voice>}} is the voice-over.
A <length>-second <ratio> hand-drawn 2D animated explainer about <subject>, timed to the voice-over, with our icon pictures carried in and out by the breeze like leaves, and two leaf titles laid on like cut-outs in a paper collage.
THE PLACE: the <place> from the place picture, kept in its exact drawing style and colours: <three or four things in it>. The camera stays low, at the <character>'s height, and drifts slowly.
THE <CHARACTER>: the <character> from its picture, with its exact design and colours: <key colours and parts, with counts>. Drawn in the same flat, inked style as the place, so it belongs in it, with a soft shadow under its feet.
HOW IT MOVES: it always moves head first, in the direction its head points: it enters from the <side> and goes <direction>, never backwards and never turned away from us. <its gait>. When it stops it stays alive: <small movements>.
THE ICONS: use the icon pictures exactly as they are, never redrawn. They sit in the open sky above the <character>, never over it.
THE LEAF EFFECT: each icon drifts in like a falling leaf, swaying gently on the breeze, with two or three small green leaves in the drawn style twirling around it, and settles in the sky. When its line ends, a soft gust lifts it away, tumbling like a leaf, with its little leaves.
THE LEAF TITLES: use the title pictures exactly as they are: the same torn leaf strips, the same letters, never redrawn, re-spelled, re-coloured or cropped. Each title arrives like a cut-out laid on the frame by hand in a paper-collage explainer: it slides in from the left in three or four quick, slightly choppy steps, as if moved a frame at a time, lands with a small bounce, its torn edge flutters once, and two or three small green leaves twirl around it. While it is on screen it sits flat and still, with only a slight paper wobble. It leaves the way the icons do. A title sits in the upper part of the sky, centred, about four fifths of the frame wide, never over the <character>. A title of two strips is one piece: both strips are always fully on screen together.
ONE THING AT A TIME: each icon or title comes in on the words that name it and leaves when its line ends. When a line ends, everything it brought blows away, and the sky is empty for a moment before the next line's graphics come. Only the graphics of the line being spoken are ever on screen.
NO OTHER TEXT: apart from the letters on the title pictures, no words, letters, numbers, labels or captions anywhere. Subtitles are added later, so the bottom eighth of the frame stays plain ground.
THE BEATS, in the voice's order (the seconds are about; the words lead):
- About 0-3 s ("<line 1>"): the <character> comes in and stops <where>. On "<name words>", the opening title slides in; it leaves before the next line.
- About <a-b> s ("<fact 1>"): on "<words>", <icon> drifts in ...; when the line ends, a gust carries it away.
- <one line per fact, the same way>
- About <c> s to the end ("<end line>", then no voice): the closing title slides in and stays whole to the end; the <character> looks at us.
SOUND: the voice-over as the only sound, at its own speed: never re-spoken, slowed down or repeated. No music, no ambience, no sound effects: music is added later.
Avoid: any letters other than the titles, a title redrawn, misspelled or cut off, a title with only one of its strips, an icon or a title staying after its line, graphics of two facts on screen together, the <character> walking backwards or seen from behind, extra legs, a 3D look, any music.
```

The clip's own sound is dropped at the end (the final has only your original voice and the music), so the prompt asks for the voice alone: extra sounds would only make step 5 harder.

For a paper look instead of leaves, replace THE LEAF EFFECT with: "each icon is laid on like a paper cut-out: it slides or pops in with a slight paper wobble and leaves the same way", and drop the small leaves.

## 4. Check the clip

`reel.py sheet clip.mp4` makes a sheet of frames half a second apart. Look for: each graphic in only during its line; a two-strip title whole; no letters but the titles; the character head first. One change per new run (it is free on Unlimited, but each run takes minutes). Common faults: an icon that never leaves (its beat lacks a leave time), a title with one strip missing (say "one piece"), an icon early (put it on later words).

## 5. The voice on the clip's clock

Copy `scripts/reel.example.json` into your reel's folder as `reel.json` and fill it in (the table below). Then:

```
reel.py find  reel.json            # where the clip speaks each phrase; suggests a start for each
reel.py find  reel.json --write    # saves the suggestion as "place" (the file is rewritten with 2-space indents)
reel.py place reel.json            # builds the placed voice track
reel.py sync  reel.json            # every 3 s window should say "ok" (lag within 0.2 s, match 0.6 or more)
```

`find` searches each phrase from 1 s before to 6 s after its place in the take. The confident matches that keep the order are anchors; a phrase marked "not an anchor" is placed in a straight line between its anchors. Check those by ear, or against the clip's pauses (`reel.py pauses clip.mp4`), and edit their numbers in "place" by hand. A "CHECK" from `sync` says "off" when a phrase sits at the wrong time, and "weak match" when the clip's own voice there is garbled (listen to that part). Each phrase keeps its own sound and length; only the pauses between phrases change, so the voice stays exactly the take you approved.

| Setting | What it is |
|---|---|
| `name` | The reel's name, used in every file name: letters, digits, spaces, dots, dashes and underscores only. |
| `take`, `clip`, `music` | The voice take, the clip from Seedance and the music file, relative to `reel.json` (or full paths). Leave out `music` to build without it. |
| `music_start`, `music_volume` | Where the music starts in its file (s), to skip a weak opening, and its level under the voice (about 0.3). Music shorter than the clip is looped. |
| `out_dir` | Where the placed voice, `subtitles/` and the finals go. |
| `phrases` | One entry per phrase: its `text` (for your eyes and the printouts) and its `take` span [start, end] in seconds. |
| `place` | Where each phrase starts in the clip, in the same order. `find --write` fills it; edit by hand after checking. |
| `subtitles.groups` | Which phrases make one subtitle line, by number, counting from 0: `[[0], [1], [2, 3]]` puts phrases 2 and 3 on one line. |
| `subtitles.lines` | One list per language, one entry per group, `\n` for a line break. The keys are language codes (`en`, `es`, `zh-Hans`, `ja`, `ko`, ...). |
| `subtitles.skip` | Groups to leave out in one language, for example `{"en": [5]}` when a title already shows those words in English. |
| `subtitles.lead`, `tail`, `hold_last_to` | Seconds a line shows before its first phrase and after its last, and the time (s) the last line stays until: usually the clip's length. |
| `fonts` | A font per language key (the key must match the one in `lines`). The defaults are Windows fonts; on a Mac use, for example, "Helvetica Neue" and "PingFang SC" / "Hiragino Sans" / "Apple SD Gothic Neo". |
| `subtitle_style` | Optional: the subtitle look in ffmpeg's style words (size, colours, outline, margin). |
| `out_fps`, `out_width` | Optional delivery settings. `out_fps: 24` gives an even 24 frames a second: Seedance draws 24 a second but stores them on a 60 fps grid, so its file plays unevenly spaced frames. Do not raise it to 30 or 60; that only repeats frames, or invents in-between ones that smear a drawn line. `out_width: 1080` scales a 720P clip (834 x 1112 at 3:4) up to 1080 x 1440, the size most platforms prefer. It adds no detail; the subtitles are drawn after the scaling, so they stay sharp. |

## 6. Subtitles and music

- **Subtitles** are never drawn by the video model: they are SRT files burned in at the end, so every language uses the same clip. In the settings, "groups" says which phrases make one subtitle line, "lines" has one list per language (the same number of lines as groups), and "skip" leaves out a line in one language (for example where a title already shows those words in English).
- **Music** comes from AI Audio > AI Music (MiniMax Music 3.0, 35 credits a track, no Unlimited). The "Instrumental" switch can still sing later in a long track, so use the clean opening part. In the settings, "music_start" skips a weak opening and "music_volume" is about 0.3 under a voice.
- `reel.py srt reel.json`, then `reel.py build reel.json en` (and each other language). It makes `<name>-<lang>-music.mp4` and `-nomusic.mp4`. Fonts: Segoe UI for Latin and Cyrillic, Microsoft YaHei for Chinese, Yu Gothic for Japanese, Malgun Gothic for Korean (change them in "fonts").

## 7. What it costs (seen November 2026, a paid plan)

| Step | Credits |
|---|---|
| Voiceover, ElevenLabs v4, about 18 s | about 8 |
| Music, AI Music, one track | 35 |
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
| 4 | Leaf titles made as pictures; the voice file laid over the clip at its own times | The graphics ran up to 2.8 s after the voice; a two-strip title lost one strip | Seedance re-speaks the voice and times the graphics to that, so place the take where the clip speaks (`reel.py`); a two-strip title is "one piece" |
| 5 | A name written as it sounds, so the voice would say it well | The made-up spelling went into the take's subtitles and every later prompt | Real spellings everywhere; listen, then ask |
| 5 | The clip's own sound | It stretched a word ("S-so big") | The final never uses the clip's sound; beats led by the words, seconds "about" |
| Final | `reel.py` on the clip, 24 fps, 1080 wide | (none) | The checklist below |

## Checklist

- [ ] Every name in its real spelling, in the script, the prompts and the subtitles.
- [ ] Plate, character, icons and titles made and approved before the clip; each saved as an Element, each file kept.
- [ ] Every graphic has the words it comes in on and the moment it leaves; ONE THING AT A TIME is in the prompt.
- [ ] Titles are pictures; a two-strip title is "one piece".
- [ ] Beats are loose ("about"), led by the words.
- [ ] The final's voice is the original take placed by `reel.py`, and `sync` says ok in every window.
- [ ] Subtitles in the edit, one SRT per language; music under the voice at about 0.3.
