# Fact reels: a short explainer with timed icons, titles, a voice and subtitles

A recipe for a 15-30 s vertical reel (3:4 or 9:16): a character on a drawn background, a narrator with three facts, an icon for each fact that comes in on its words and leaves when the line ends, a title at the start and the end, calm music, and subtitles in many languages. It was worked out over seven rounds and the reviews after them; every rule below fixed a fault seen in one of them.

**What does what.** Dreamina makes the voice, the pictures and the moving clip. `scripts/reel.py` on your own computer turns your voice take into the prompt's beat seconds, lays the take over the clip, writes the subtitles and builds the finals. Read [VIDEO.md](VIDEO.md), [AUDIO.md](AUDIO.md) and [IMAGE.md](IMAGE.md) for the general rules; this page is the order and the cards.

**Needs:** a Dreamina plan (Unlimited makes the pictures and the clip free), Dreamina's CLI `dreamina-canvas` signed in ([CLI.md](CLI.md)), Python 3.10 or newer with numpy (`pip install numpy`), and ffmpeg with ffprobe on the PATH. Below, `reel.py` stands for `python "<skill folder>/scripts/reel.py"`.

## Your take is the clock; the clip gets no voice

Make the voice first. Its phrase times become the seconds of every beat in the Seedance prompt, and the clip is made **without the voice file**: silent but for a breeze. Then your take goes on top **in one piece**, never cut or moved, and the subtitles follow its phrases.

Why no voice file: Seedance does not keep a voice it is given; it speaks it again in its own copy. That copy runs slower than your take and is stretched to fill the clip (an 18.2 s take in a 21 s clip came out 17% slower, with "S-so big" drawn out). Graphics that wait for that slow copy come late; padding the take with silence to the clip's length still left it 8% slow. Without a voice there is nothing to stretch: the graphics come on the prompt's seconds, which are your take's seconds.

## The flow

```mermaid
flowchart TD
  S["1 Script<br/>real spellings, three facts"] --> V["Voice take<br/>AI Audio, ElevenLabs v4, about 8 credits<br/>the clock of the whole reel"]
  V --> R["2 reel.py pauses, space, beats<br/>1.5 s between lines; the phrases' seconds<br/>= the beats' seconds"]
  S --> A["3 Assets, before any motion<br/>plate, character, one icon per fact,<br/>a blank leaf strip + its titles by edit<br/>Seedream 5.5, transparent, Unlimited"]
  A --> E["Elements in Dreamina<br/>+ keep every PNG file"]
  A --> C["4 Seedance card<br/>CLI: upload the pictures (no voice file)<br/>beats on the take's seconds, a silent clip"]
  R --> C
  C --> P["Press Generate on the canvas<br/>Unlimited on, price 0"]
  P --> K["5 reel.py preview<br/>your take in whole + subtitles over the clip,<br/>a sheet of frames: each icon with its words?"]
  K -- "a beat off: change that one beat, run again" --> C
  K --> F["6 Subtitles in every language<br/>reel.py srt"]
  M["Music<br/>AI Music, 35 credits"] --> B
  F --> B["7 Finals<br/>reel.py build: your take + music + subtitles<br/>24 fps, 1080 wide (out_fps, out_width)"]
  B --> D["8 Other languages' voices (optional)<br/>a take per language, about 6-8 credits<br/>reel.py dub, then build: the same clip"]
```

## The steps

1. **The script and the voice** (Dreamina AI Audio, a few credits).
2. **The phrases, the gaps and the beats** (`reel.py pauses`, `space`, `beats`): the take's phrase times, 1.5 s of silence between its lines, and the prompt's seconds from them.
3. **The assets** (Seedream 5.5, free with Unlimited): a background plate, the character, one icon per fact, a blank title strip, and each title as an edit of that strip. Save each as an Element and keep its file.
4. **The Seedance card** (Seedance 2.5, free with Unlimited at 720P): the pictures as references, no voice file, the prompt below.
5. **Check it** (`reel.py preview`): your take and the subtitles over the clip, and a sheet of frames. Fix one beat per run.
6. **Subtitles** in every language (`reel.py srt`).
7. **Music and the finals** (`reel.py build`). Keep everything (the files, the Elements, the settings file) for the next reel.
8. **Other languages' voices**, when a market wants the voice and not only subtitles (`reel.py dub`): one take per language, each line laid at its original line's second, over the same clip.

## 1. The script and the voice

- **Write every name in its real spelling** (Latin, foreign, brand): *Apis mellifera*, never a made-up "sound-spelling". The script's words become the take's own subtitles and are copied into later prompts. If a take says a name wrong, try another take or voice model and listen; then ask the person who owns the reel.
- One sentence a line, numbers in words. Three facts make about 18 s of speech; the end line adds 2 s.
- **1-2 s of silence between lines.** End every line with `[long pause]` and start the next on a new line, so the take already breathes; `reel.py space` then makes every gap between lines exactly 1.5 s (step 2). The gap gives each icon time to come in and blow away before the next line, takes up Seedance's half second of timing slack, keeps two subtitle lines from touching, and makes the phrases easy to find. Short pauses inside a line stay as they are.
- **The voice:** AI Audio > Voiceover > ElevenLabs v4. A delivery tag per line in square brackets (`[warmly]`, `[curious]`, `[softly]`, `[with quiet wonder]`, `[warm smile]`). An 18 s take costs about 8 credits. For a voice of your own, use Voice library > Create voice: upload a clean 10-60 s reading in a voice you have the rights to, then star it, and it shows under Favorites.
- **Get the file:** on the generate page an audio card shows its download arrow (top right) only while the pointer is over it; or add the take to a canvas (the canvas's All panel > Audio > "+") and use the card's toolbar Download. Dreamina also keeps an SRT of each take (the script's lines with rough times).
- **Listen to the take before anything else.** It is the clock and the sound of the final: every later step is timed to it, and nothing later changes it.

## 2. The phrases and the beats

Copy `scripts/reel.example.json` into your reel's folder as `reel.json` and fill in `name`, `take`, the phrases and `subtitles.groups` (which phrases make one line; the settings table is in step 6).

- `reel.py pauses take.mp3` lists the take's speech spans between short pauses. Join them into phrases (a sentence, or a part of one that has its own icon) at the longer pauses: start by breaking at pauses of 0.4 s or more, then check the grouping against Dreamina's SRT of the take (step 1), which marks where its lines begin. Cut each phrase a few hundredths of a second into the pause on both sides; the first phrase starts at the take's first word. Each phrase's [start, end] goes in `phrases`, in order, each starting after the one before ends: they time the beats and the subtitles.
- `reel.py space reel.json` evens the silence between lines to 1.5 s (`space reel.json 1` for 1 s): it writes `<take>-spaced.wav`, points `take` at it, moves every phrase to its new time, keeps the original as `take_unspaced`, and sets `clip_seconds`. Lines are the subtitle groups. From here on the spaced take is the take. An 18.2 s take of seven lines with 0.1-0.3 s between them becomes 25.7 s.
- **The clip's length** (`clip_seconds`): the take's last word plus 2-3 s for the closing title, in whole seconds (Seedance makes 4-30 s); `space` sets it. Over 30 s: 1 s gaps, fewer lines, or two segments.
- `reel.py beats reel.json` prints each phrase's seconds for the beats (to a tenth of a second, finer than Seedance keeps), the sentence that tells Seedance the voice comes later, and the SOUND line.

## 3. The assets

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

- **The titles** are pictures made first, so every letter is exact; the clip only moves them. **Make the strip blank first, once:** the blank leaf strip (for a paper look, replace the leaf sentence with "a torn strip of off-white paper with a rough fibrous edge") is the look you keep and save as an Element; it carries no words, because every reel's words differ. Each title is then an edit of that blank strip with its words. Seedream 5.5 · 16:9 for one line, 4:3 for two strips · 2K · Background: Transparent · Unlimited on.

```
A blank title strip for an animated nature explainer, 16:9: one torn strip of leaf, centred, tilted about two degrees, filling about 85% of the width, with nothing written on it. The strip is torn by hand from a fresh green leaf and laid flat like a cut-out in a paper collage: leaf green #6F9F4B, a pale green #CFE6B8 midrib along its length with fine branching veins, ragged torn ends, one edge slightly curled, a thin cream #F4EEDF cut border all round. Editorial collage look: flat cut-out shapes, halftone-dot shading in a darker green along the lower edge, a light grain, light from the upper left. The strip alone, nothing else in the picture. Avoid: any words, letters, numbers or marks, 3D, glossy shine, gradients, a drop shadow, a frame, a background.
```

For two lines (4:3): "two blank torn strips of leaf laid one above the other like cut-outs in a paper collage, slightly offset and tilted about two degrees in opposite directions, the lower one longer, together filling about 85% of the width", and "Each strip is ..." for the leaf sentence.

Save the blank strip as an Element (type Other, for example `Leaf Strip Blank`); a picture made on a canvas becomes an Element by right-clicking its card > Save to Assets. Each title is an edit of it, with the blank strip as the reference picture (or the Element with @):

```
Edit <the blank strip>: keep the torn leaf strip exactly as it is: its shape, size, tilt, colours, midrib, veins, torn ends, curled edge, cream cut border and shading. Print the words "<WORDS>" straight across it in bold condensed sans-serif capitals in deep ink #222222, large and evenly spaced, centred on the strip, spelled exactly "<WORDS>". Nothing else changes; the strip alone, nothing else in the picture.
```

For the two-strip version: "Print "<LINE 1>" across the upper strip and "<LINE 2>" across the lower strip". Check the spelling of every result before it goes into a clip.

- **Save every approved asset as an Element** (Assets & Elements > Add > Select from Assets, so no upload is needed; a name of up to 20 characters; a type; a description of what it is and "use it exactly as it is"). Icons and titles are type Other. Also save one **Style** Element per look (the icons together, the title strips together) with the card's look in words, so a new icon or title matches. **Keep the PNG files as well:** the CLI and `reel.py` work from files; Elements are for @ on the web.

## 4. The Seedance card

```
dreamina-canvas canvas create "<reel name>" --use
dreamina-canvas resource upload --file <plate.png>          # once per picture: plate, character, icons, titles
dreamina-canvas node create video --mode m2v --model seedance_2.5 --ratio 3:4 --resolution 720p --duration <clip_seconds> \
  --ref res:<id> --ref res:<id> ... --prompt "<the prompt below>" --title "<reel name> v1"
```

Each upload prints a resource id; the prompt names each one where it is meant (`{{res:<id>}}`). **No voice file goes in.** Saving the card costs nothing ([CLI.md](CLI.md)). On the canvas, select the card, switch Unlimited on, read the price as 0 and press Generate (if the card hangs on "Checking price and access" with Generate greyed out, reload the page and select the card again). With Unlimited only one task runs at a time; at busy hours it waits in a queue. When it is done, `dreamina-canvas resource download <its resource id> -o clip.mp4` saves the clip (`node show --node-id <card>` lists the id).

**The beats use the take's own seconds** (the ones `beats` prints) and quote the line each one belongs to, so the prompt reads like the script. Seedance puts the graphics on those seconds, within about half a second.

```
{{res:<plate>}} is the place. {{res:<character>}} is the <character>. Our icons: {{res:<icon 1>}} <what it shows>, {{res:<icon 2>}} <...>. Our titles: {{res:<title 1>}} the opening title, {{res:<title 2>}} the closing title.
A <clip_seconds>-second <ratio> hand-drawn 2D animated explainer about <subject>, timed to a voice-over that is added later, with our icon pictures carried in and out by the breeze like leaves, and two leaf titles laid on like cut-outs in a paper collage.
THE PLACE: the <place> from the place picture, kept in its exact drawing style and colours: <three or four things in it>. The camera stays low, at the <character>'s height, and drifts slowly.
THE <CHARACTER>: the <character> from its picture, with its exact design and colours: <key colours and parts, with counts>. Drawn in the same flat, inked style as the place, so it belongs in it, with a soft shadow under its feet.
HOW IT MOVES: it always moves head first, in the direction its head points: it enters from the <side> and goes <direction>, never backwards and never turned away from us. <its gait>. When it stops it stays alive: <small movements>.
THE ICONS: use the icon pictures exactly as they are, never redrawn. They sit in the open sky above the <character>, never over it.
THE LEAF EFFECT: each icon drifts in like a falling leaf, swaying gently on the breeze, with two or three small green leaves in the drawn style twirling around it, and settles in the sky. When its line ends, a soft gust lifts it away, tumbling like a leaf, with its little leaves.
THE LEAF TITLES: use the title pictures exactly as they are: the same torn leaf strips, the same letters, never redrawn, re-spelled, re-coloured or cropped. Each title arrives like a cut-out laid on the frame by hand in a paper-collage explainer: it slides in from the left in three or four quick, slightly choppy steps, as if moved a frame at a time, lands with a small bounce, its torn edge flutters once, and two or three small green leaves twirl around it. While it is on screen it sits flat and still, with only a slight paper wobble. It leaves the way the icons do. A title sits in the upper part of the sky, centred, about four fifths of the frame wide, never over the <character>. A title of two strips is one piece: both strips are always fully on screen together.
THE BEATS below give the voice-over's own seconds; the quoted words are its lines, added later, never spoken or written in the clip.
ONE THING AT A TIME: each icon or title comes in on the words that name it and leaves when its line ends. When a line ends, everything it brought blows away, and the sky is empty for a moment before the next line's graphics come. Only the graphics of the line being spoken are ever on screen.
NO OTHER TEXT: apart from the letters on the title pictures, no words, letters, numbers, labels or captions anywhere. Subtitles are added later, so the bottom eighth of the frame stays plain ground.
<a>-<b>s ("<intro line>", when it comes before the title's words): the <character> is already standing <where>, looking around; the sky is empty.
<a>-<b>s ("<the line with the title's words>"): at <s>s, on "<name words>", the opening title slides in; at <b>s it blows away and the sky is empty.
<a>-<b>s ("<fact 1>"): at <s>s, on "<words>", <icon> drifts in ...; at <b>s a gust carries it away; the sky is empty.
<one line per fact, the same way, with the seconds `beats` printed>
<a>-<clip_seconds>s ("<end line>", then silence): at <s>s the closing title slides in and stays whole to the very end; the <character> looks at us.
SOUND: no voice and no speech of any kind: only a quiet ambience. The voice-over and the music are added later.
Avoid: any letters other than the titles, a title redrawn, misspelled or cut off, a title with only one of its strips, an icon or a title staying after its line, graphics of two facts on screen together, the <character> walking backwards or seen from behind, extra legs, a 3D look, any music, any voice or speech.
```

One beat line per phrase group, in the take's order: a line before the title, the title's line, one per fact, the end line; split a fact into two beats when it has two icons on different words. **Let the character be in place at the start.** When it also has to walk in during the opening line, the walk can take longer and push the opening title seconds late (seen in round 7): start it standing, or give the walk its own second before the first words.

For a paper look instead of leaves, replace THE LEAF EFFECT with: "each icon is laid on like a paper cut-out: it slides or pops in with a slight paper wobble and leaves the same way", and drop the small leaves.

## 5. Check it

`reel.py preview reel.json` lays your take in whole over the clip with the subtitles of one language (English when there are English lines; add a language code to choose another) and makes a sheet of its frames half a second apart (row r, column c is at 3.5 r + 0.5 c seconds). Free, a minute. Look at the sheet:

- **Each icon or title is on screen while its words are in the subtitle**, and gone when the next line starts. Then the clip is the one: go to step 6.
- **Every graphic late by the same amount:** set `voice_offset` to that many seconds (it moves your take later) and run preview again. Your take still goes in whole. Graphics that are early can be met with a negative `voice_offset` only as far as the take's silence before its first word; beyond that, fix the beats.
- **One beat off** (an icon early, a title late, an icon that never leaves, a two-strip title missing a strip): fix that one beat in the prompt and make the clip again (free with Unlimited). One change per run. Common fixes: a leave time for an icon that stays; "one piece" for a two-strip title; the character standing at the start when the opening title is late.
- **Also look for:** no letters but the titles, the character head first, nothing over the character.

## 6. Your take in whole, and the settings

`reel.py voice reel.json` writes the final's voice track: your take in one piece, as long as the clip (`preview` and `build` run it for you, so a changed `voice_offset` always reaches the finals). The clip's own sound is not used: the final's audio is your take and the music.

| Setting | What it is |
|---|---|
| `name` | The reel's name, used in every file name: letters, digits, spaces, dots, dashes and underscores only. |
| `take`, `clip`, `music` | The voice take, the clip from Seedance and the music file, relative to `reel.json` (or full paths). Leave out `music` to build without it. |
| `clip_seconds` | The clip's length in whole seconds: the take's last word plus 2-3 s (`space` sets it). The Seedance card asks for it. |
| `take_unspaced` | Written by `space`: the original take, before the gaps between lines were evened. |
| `voice` | `"whole"` (the default): your take in one piece. `"placed"` is only for an old clip that carries Seedance's own voice (below). |
| `voice_offset` | Where your take starts in the clip, in seconds (default 0). Set it after `preview` when every graphic is off by the same amount. |
| `music_start`, `music_volume` | Where the music starts in its file (s), to skip a weak opening, and its level under the voice (about 0.3). Music shorter than the clip is looped. |
| `out_dir` | Where the voice track, `subtitles/`, `preview/` and the finals go. |
| `phrases` | One entry per phrase, in the take's order: its `text` (for your eyes and the printouts) and its `take` span [start, end] in seconds. |
| `subtitles.groups` | Which phrases make one subtitle line, by number, counting from 0: `[[0], [1], [2, 3]]` puts phrases 2 and 3 on one line. |
| `subtitles.lines` | One list per language, one entry per group, `\n` for a line break. The keys are language codes (`en`, `es`, `zh-Hans`, `ja`, `ko`, ...). |
| `subtitles.skip` | Groups to leave out in one language, for example `{"en": [5]}` when a title already shows those words in English. |
| `subtitles.lead`, `tail`, `hold_last_to` | Seconds a line shows before its first phrase and after its last (a line never runs into the next), and the time (s) the last line stays until; leave `hold_last_to` out and it stays to the clip's end. |
| `fonts` | A font per language key (the key must match the one in `lines`). The defaults are Windows fonts; on a Mac use, for example, "Helvetica Neue" and "PingFang SC" / "Hiragino Sans" / "Apple SD Gothic Neo". |
| `subtitle_style` | Optional: the subtitle look in ffmpeg's style words (size, colours, outline, margin). |
| `out_fps`, `out_width` | Optional delivery settings. `out_fps: 24` gives an even 24 frames a second: Seedance draws 24 a second but stores them on a 60 fps grid, so its file plays unevenly spaced frames. Do not raise it to 30 or 60; that only repeats frames, or invents in-between ones that smear a drawn line. `out_width: 1080` scales a 720P clip (834 x 1112 at 3:4) up to 1080 x 1440, the size most platforms prefer. It adds no detail; the subtitles are drawn after the scaling, so they stay sharp. |
| `place` | Only with `"voice": "placed"`: where each phrase starts in an old clip. `find --write` fills it. |

**An old clip made with the voice file** (before this recipe), which cannot be made again: its own voice runs slow, and its graphics partly follow it. `reel.py find reel.json --write` finds where that clip speaks each phrase and sets `"voice": "placed"`; `voice` then moves each phrase there, and `sync` must say ok in every 3 s window. The pauses between phrases grow to the clip's slower pace, and a graphic that came on the prompt's seconds can show up before its words, so use it only when the clip cannot be made again.

## 7. Subtitles, music and the finals

- **Subtitles** are never drawn by the video model: they are SRT files burned in at the end, so every language uses the same clip. In the settings, "groups" says which phrases make one subtitle line, "lines" has one list per language (the same number of lines as groups), and "skip" leaves out a line in one language (for example where a title already shows those words in English). They are timed to your take's phrases.
- **Music** comes from AI Audio > AI Music (MiniMax Music 3.0, 35 credits a track, no Unlimited). The "Instrumental" switch can still sing later in a long track, so use the clean opening part. In the settings, "music_start" skips a weak opening and "music_volume" is about 0.3 under a voice.
- `reel.py build reel.json en es ja` (any languages in "lines"; `en` when none is named). It remakes the voice track and the subtitles, then makes `<name>-<lang>-music.mp4` and `-nomusic.mp4` for each. (`reel.py srt reel.json` alone writes just the SRT files, for a platform that takes them beside the video.) Fonts: Segoe UI for Latin and Cyrillic, Microsoft YaHei for Chinese, Yu Gothic for Japanese, Malgun Gothic for Korean (change them in "fonts").

## 8. The same reel in other languages' voices

The clip holds no spoken words, so one clip serves every language: a take in each language, each line laid at the second its original line starts. Subtitles alone (step 7) are enough where a market reads them; a voice is for the markets that get their own channel. (Dreamina's Video dubbing tool can dub a finished clip too, but it translates and times the speech itself, so names and the icons' seconds are not yours to keep.)

1. **The spoken lines.** Translate each line for speech, not for reading: a line has to fit the seconds its original has on screen (from its start to the next line's start, less a quarter second), so it is often shorter than the subtitle translation. A native speaker checks them before anything is posted.
2. **The take.** AI Audio > Voiceover with the original's voice and model (a designed or cloned voice speaks other languages too). Keep the original's tags line for line, end every line with `[long pause]`, and put none inside a line. One take line may hold two subtitle lines (a name after the opening line, a sentence split over two lines). About 6-8 credits for a 23 s take. Listen for every name; never respell it.
3. **The lines file**: `{"<lang>": [...]}` with one entry per subtitle line of the original, holding what the take says.
4. `reel.py dub reel.json <lang> <take> --lines lines.json --blocks 1+2,3,4,5+6,7` (`--blocks` only when a take line holds several subtitle lines; here take line 1 holds subtitle lines 1 and 2). It finds the take's lines at its long pauses, splits a joined line at the pause nearest each subtitle line's share of the text, and starts each line at its original line's second. A line that runs past its room gets, in order: its pauses longer than 0.3 s cut to 0.3 s, a start up to 0.25 s earlier, then up to 1.10x speed. Past that it stops and names the line to shorten in the script. It prints what it did to each line and writes `reel-dub-<lang>.json` beside the settings.
5. `reel.py build reel-dub-<lang>.json <lang>`: `<name>-dub-<lang>-music.mp4` and `-nomusic.mp4` in `<out_dir>/dub/<lang>/`. Look at a frame on each line: each icon with its words.

Titles drawn into the clip stay in the clip's language. For a title in each language, edit the blank strip with that language's words and make a clip per language (free with Unlimited).

## What it costs (seen November 2026, a paid plan)

| Step | Credits |
|---|---|
| Voiceover, ElevenLabs v4, about 18 s | about 8 |
| Voiceover in another language, about 23 s with its long pauses | 6-8 |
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
| 4 | Leaf titles made as pictures; the 18.2 s take given to a 21 s clip as its voice | The clip's own voice ran up to 2.8 s late by the end; a two-strip title lost one strip | A two-strip title is "one piece". (The late voice was read as "the graphics follow Seedance's voice", so the take was cut into phrases and moved to it; rounds 6 and 7 showed that was wrong.) |
| 5 | A name written as it sounds, so the voice would say it well | The made-up spelling went into the take's subtitles and every later prompt | Real spellings everywhere; listen, then ask |
| 5 | The same voice file, the take's phrases moved to the clip's voice | A word stretched in the clip's voice ("S-so big" at 14-15 s), and the moved take put the radar icon 1.5 s before its words | The final never uses the clip's sound |
| 6 | Measured: the clip's voice filled all 21 s, 17% slower than the take, while most icons came on the prompt's seconds. Then the take padded with silence to 21 s as the voice file | Still 8% slower; the closing title waited for that slow voice (1.8 s late) and lost a strip | A voice file only makes a second clock |
| 7 | No voice file at all; the beats on the take's seconds; the take laid over the silent clip in one piece | Every fact's icons on their words (within about 0.5 s), the closing title whole; only the opening title 2.5 s late, behind the character's walk-in | This recipe: the clip is silent, the take goes in whole; the character stands in place at the start |
| After 7 | The owner's rules for the next reels | (not a fault) | 1-2 s between lines (`space`, 1.5 s); the title strip kept blank as an Element, each title an edit of it; the silent clip's way (round 7) is the way from now on |
| Dub | Four languages' takes over the finished clip, each line at its original second | The subtitle translations were too long to say in their seconds; a comma's 0.12 s pause was missed, so one line split after its first word | Spoken lines written to fit, `[long pause]` after each; `dub` finds pauses from 0.08 s and splits at the one nearest the text's share |

## Checklist

- [ ] Every name in its real spelling, in the script, the prompts and the subtitles.
- [ ] 1-2 s between the take's lines (`[long pause]`, then `reel.py space`).
- [ ] Plate, character, icons and titles made and approved before the clip; each saved as an Element, each file kept.
- [ ] No voice file in the Seedance card; its SOUND line asks for no voice or speech.
- [ ] Every graphic has the words and the take's seconds it comes in on, and the moment it leaves; ONE THING AT A TIME is in the prompt.
- [ ] Titles are pictures, made as edits of the blank strip Element; a two-strip title is "one piece"; the character stands in place at the start.
- [ ] `preview`'s sheet shows each graphic with its words; the final's voice is your take in whole.
- [ ] Subtitles in the edit, one SRT per language; music under the voice at about 0.3.
- [ ] A dub: spoken lines that fit their seconds, the original's voice and tags, `[long pause]` after each line; `dub` needs no more than 1.10x on any line.
