# Dreamina's CLI: reading the catalog, placing prompts, running them

Dreamina has its own command-line tool, `dreamina-canvas` (Dreamina's "Plugins & CLI" page; the screen marks it "Private beta · Advanced subscribers only", 2026-11-22). Signed in to the user's account, it can do three things for this skill. Each needs a different level of the user's permission.

| What | Spends credits | Changes the account | Needs |
|---|---|---|---|
| **Read the catalog**: models, their limits, voices | no | no | the CLI installed and signed in |
| **Way 1: place a prompt** as a card on the user's Dreamina canvas; the user presses Generate | no | adds a canvas and cards | the user asked for this way |
| **Way 2: run it**, then show and save the results | **yes** | adds cards and results | the user's yes to the price, every run |

## Setup (once, by the user)

1. Install from Dreamina's "Plugins & CLI" page. Read the installer before running it: it downloads the CLI program and Dreamina's own agent skill, and adds the program's folder to the user's PATH.
2. Sign in: `dreamina-canvas auth login` gives a link and a code. The user opens it, signs in to their own Dreamina account and confirms; then `dreamina-canvas auth wait --device-code <code> --timeout 5m`. The sign-in grants the CLI access to that account and its credits.
3. Check: `dreamina-canvas auth status` shows `"loggedIn": true`.

The CLI ships its own skill, written for agents that generate by default and start sign-in on their own. Where it and this skill differ, this skill's approval rule below wins.

## Read the catalog (any time, read-only)

```
python "<skill folder>/scripts/catalog.py"              all models and voices
python "<skill folder>/scripts/catalog.py" video        one type: image, video, audio, voices
```
The script runs only `auth status`, `model list` and `voice list`, and prints each model's modes, ratios, resolutions, lengths, prompt limit and reference limits. Use it before SETTINGS when a limit matters, and to refresh MODEL-NOTES.md. Model names for commands are the canonical ones it prints in brackets (`seedream_5.5`, `seedance_2.5`), never the display names.

## Way 1: place the prompt on the canvas

```
dreamina-canvas canvas create "<canvas name>" --use
dreamina-canvas resource upload --file "<path to an approved reference picture>"
dreamina-canvas node create image --mode i2i --model seedream_5.5 --ratio 1:1 --resolution 2K --count 4 \
  --ref res:<resource id> --prompt "<the prompt; {{res:<resource id>}} where the reference is named>" \
  --title "<short title>"
```
- Without `--run` the card is only saved: it costs nothing. Send the user the canvas link (`dreamina-canvas canvas current` returns `webUrl`); they check the card and press Generate in Dreamina.
- Video: `node create video --mode t2v | first_last_frame | m2v --model <...> --ratio <...> --resolution <...> --duration <seconds>`. An Element or several mixed references use `m2v`; one image as the first frame uses `first_last_frame`.
- Voice: `node create audio --mode tts --model <...> --voice-name "<exact name>" --prompt "<script>"`. Music: `node create audio --mode music --model <...> --duration <seconds> --prompt "<description>"`.
- One card per picture or clip the user asked for, so each can be compared and edited on its own.
- A reference sits in the prompt where it is meant: `{{res:<id>}}` or `{{node:<id>}}`. Typing "@name" in a command does not link anything.
- Check flags with `dreamina-canvas <command> --help` and `--dry-run`; the installed version is the truth.

## Way 2: run it (credits)

When the user has chosen Way 2 as their default (PROJECT-NOTES.md says so), the skill goes straight from the prompt to the quote, with no Way 1 card step for them to press. The price approval below still happens for every run, or once for a batch whose items and total ceiling are listed before it runs.

1. Save the card as in Way 1, then get its price: `dreamina-canvas node quote` (see its `--help`). The quote is the list price even on an Unlimited model (the CLI cannot switch Unlimited on); a free run is pressed on Dreamina's own screen (see "Unlimited, the watermark and Elements" below).
2. **Ask the user**, every time: what will run, the price, and the most credits it may use. Wait for a clear yes. For a batch (a series, several variants), list every item with its price and the total, and ask once for the whole batch; a run that is not on the approved list needs its own yes. A free Unlimited run still gets a one-line notice before it is pressed.
3. Run with that ceiling: `... --run --credit-ceiling <approved amount> --wait`. The CLI stops if the price is higher. Never run without `--credit-ceiling`: small runs may need no confirmation from Dreamina's server, so the ceiling is the only guard. Never use `--yes` for a run.
4. Look at the result before calling it done. Download a result with `dreamina-canvas resource download <resource id> -o <file>` into the project's folder (pictures, and videos too: seen 30.11.2026); `node show --node-id <card>` lists a card's resource ids, newest by `createdAt`.
5. A result that missed: change one thing (FEEDBACK.md), and ask again before the next run.

### Unlimited, the watermark and Elements (seen 2026-11-22, CLI 1.4.0)

- **Unlimited is not in the CLI.** `node quote` and `--credit-ceiling` see the list price even on an Unlimited model, and no flag sets the Unlimited switch. A free run is started on Dreamina's own screen: on the canvas card, switch Unlimited on, read the price as 0, press Generate. The CLI still saves the cards, waits (`node show`) and downloads.
- **Unlimited is one task at a time per account, in a slower lane** (the switch's own line: "Turn off to use credits for faster generation"; at peak times a run can wait an hour). While one task waits, the other cards show the list price and no switch: do not press them. Never start a run while the user's own runs wait.
- **Cancel a waiting run from its own card** ("Cancel generation"). After the card is deleted the run keeps going on the server, and neither the CLI (it has no cancel for image runs) nor the History panel can stop it.
- **The visible "AI" mark is added at export.** After the user switches on "Remove watermarks" (account menu), download again any picture downloaded before: it comes clean, the same pixels otherwise.
- **Element cards** made with `node create element` (a main picture, extra pictures, a description) stay on that canvas; they do not appear in Assets & Elements. They work as a reference: `--ref node:<element node id>` with `{{node:<id>}}` in the prompt. An account Element needs the user's file upload in Assets & Elements.
- **A connected card** (`--ref node:<id>`) uses the shown picture of that card. A model may return the reference nearly unchanged when asked for a new view of the same object (MODEL-NOTES.md).

### More seen on 2026-11-29 (CLI 1.4.0)

- **Nano Banana Pro is in the CLI** as `gemini_3_image_pro` (`dreamina-canvas model find "Nano Banana Pro"`). It has two modes: t2i, and i2i with 1 to 6 picture references. Ratios 1:1, 3:4, 4:3, 16:9, 9:16, 2:3, 3:2, 21:9; 1K, 2K or 4K; up to 4 pictures a run.
- **Cut-outs (background removal):** `dreamina-canvas node cutout image` submits at once, with no `--run` (see its `--help`). Pair it with `resource download` to get a transparent picture into a folder.
- Other post-edits: `node upscale`, and `node interpolate` for videos.
- **Local files into a Seedance run:** AI Video's web page uploads only through the system file window. The CLI gets round that. `resource upload --file <path> --project-id <canvas>` takes pictures and audio. Then `node create video --mode m2v --model seedance_2.5` takes the `--ref res:<id>` list (up to 30 images, 10 videos and 10 audio), with `{{res:<id>}}` in the prompt where each one belongs. The user (or the page) switches Unlimited on and presses Generate on the card.
- **A long video through the CLI (more than one 30 s generation):**
  1. **The voice first:** `node create audio` (ElevenLabs v3 or v4, MiniMax Speech, Seed TTS) or an uploaded file. Its line timings set every segment.
  2. **The assets:** `resource upload` for approved pictures (backgrounds, characters, icons) and audio. Pictures still to be made: `node create image`.
  3. **Segments:** one Seedance 2.5 `m2v` card per 20-30 s. Each card carries the same references (pictures only: a narrator's voice file is re-spoken slower and stretched, so the beats carry the voice's seconds instead; VIDEO.md), its own slice of the script timed to the voice, and the previous segment (`--ref node:<previous video node>`) so the look and the character carry over.
  4. **Join:** `node create timeline --clip node_seg1 --clip node_seg2 … --audio-clip <music>,kind=resource,start=0,volume=0.3`. Options: trim, speed, volume, muted. A timeline has one picture track (clips one after another, no overlays) and **one** audio track whose clips cannot overlap ("Audio clips must follow input order without overlap"). So a voice and a music bed cannot be laid as two clips: mix the take and the music into one file first (ffmpeg, an editor) and lay that file as the one audio clip over the silent segments, or build the whole final on your computer with `scripts/reel.py build` (REELS.md) and upload it as a local video. It is only saved, never generated (its dry run's one step is "save"), so it costs no credits. Versions with and without music are two timelines over the same clip, or the clip alone; no second generation. Music made on the web page reaches the canvas without a download: the canvas's left panel, All, filter Audio, then the "+" on the track makes an audio node, which the timeline takes as `<node>,kind=canvas_node`.
  5. **Free runs:** Unlimited exists only on the web page. Each card is one Generate press with Unlimited switched on there, spaced out, not a fast run of clicks. Paid runs: `node run` / `--run` with `--credit-ceiling` after the user approves the price; no clicks are needed.
- **Music is not in the CLI** (1.4.0: the audio models are voices only; `node create audio --mode music` exists, but no model in `model list --type audio` offers it). Make it in AI Audio > AI Music on the web, or bring a licensed track, then lay it in the timeline under the voice.
- **"Unusual activity detected. Try again later."** (seen 29.11): Dreamina's anti-bot check can refuse a Generate press after a long run of automated steps; it refused the user's own press too, and cleared by itself after about 5-10 minutes. Later the same day it refused Claude's press on a fresh CLI card after only a few page actions, so a Generate press driven by automation may be refused on its own; then the user presses it. Do not try to get round it. Fewer, slower page actions avoid it: let the CLI do uploads and cards, and keep the page for the Generate presses only.
- **Motion Studio is still not in the CLI.** Pictures made through the CLI reach it from the web page: Motion Studio, Your media, then Upload from device (the downloaded files).

## Rules

- Nothing is deleted (cards, canvases, resources) without the user's word.
- Upload only pictures and audio the user owns or may use.
- A run whose outcome is unknown (timeout, lost connection) is checked with `dreamina-canvas operation status`, never submitted again with a new identity: that could pay twice.
- Keep the CLI's sign-in out of project files and logs; never print or store tokens.
