# Model notes: what the guides say, and what the user's Dreamina shows

Dreamina changes its models and limits often, and the guides disagree. A figure in the middle column is a claim; the right column is what the screen showed. Fill it the first time each fact comes up, by asking the user what their screen shows.

The right column was read on 20.11.2026 in Claude's browser pane, on a **free-plan** Dreamina login (120 credits). **The section "A paid plan and the CLI (22.11.2026)" below is newer and wins where they differ.**

## A paid plan and the CLI (22.11.2026)

Read on a paid "Advanced" account's screen, every model and mode opened without generating, and from Dreamina's CLI (`dreamina-canvas` 1.4.0: `model list`, `voice list`). Prices are credits, before the Unlimited switch; "list" = the struck-through price.

**Images (20 models on the screen; 13 callable from the CLI).** Per picture:
| Model | Sizes | Pictures a run | Credits | Unlimited | Prompt limit, references |
|---|---|---|---|---|---|
| Seedream 5.5 | 1.5K, 2K (CLI also lists 3K for members) | 1-8 | 6 / 9 (list 8 / 13) | yes, 1.5K and 2K, up to 3 a prompt | 5,000; 10 |
| Seedream 5.0 Flash | 1.5K, 2K, 4K | 1-4 | 6, 6, 10 | 1.5K and 2K | - |
| Seedream 5.0 Pro | 1.5K, 2K, 4K | 1-4 | 9, 12, 18 | no | 5,000; 10 |
| Seedream 5.0 Lite / 4.5 | 2K, 4K | 1-8 | 6, 8 | no | 4,000; 6 |
| Seedream 4.7 / 4.6 / 4.1 | 2K, 4K | 1-8 | 2, 4 | no | 4,000; 6 (4.6, 4.7: 14 in text-to-image) |
| Seedream 4.0, 3.1, 3.0 | 2K-4K; 1K-2K | 1-8; 1 | 2-4 (a few free uses) | no | 4,000 |
| GPT Image 2.5 Flare / Sunburst | 1K, 2K, 4K, Custom; 15 ratios incl. 1:2, 2:1, 4:5, 5:4, 1:3, 3:1 | 1 | Medium 4-6; High 17-30; Ultra 26-63; Max 54-104 | Medium at 1K, 2K | 7,000; 16 |
| GPT Image 2 | 1K, 2K, 4K | 1-4 | Medium 21 / 38 / 48; High 4K 180 | no | 7,000; 6 |
| Nano Banana 2.1 / Pro | 1K, 2K, 4K | 1-4 | 12, 18, 37 / 42, 42, 75 | 1K, 2K | 5,000; 14 / 6 |
| Grok Imagine 2.0, FLUX 3 Image, Ideogram 4.5 / 4.0 | 1K-2K | 1 | 12-55 | no | - |
- Background (Auto / Opaque / Transparent): Seedream 5.5 and the GPT Image models. "Draw text on image": Seedream 5.5, 3.x and GPT Image. No negative-prompt box, no seed, no prompt-enhance switch. The chosen resolution carries over when the model changes.
- **Seen in use (22.11.2026, about 60 runs on the canvas, all Unlimited):** the Unlimited switch appears on the canvas card too ("Turn on for unlimited free generations, up to 1 concurrent task at a time. During peak times, you may need to queue"; up to 3 pictures a prompt); runs took 20-40 s each, but at an evening peak one waited over 45 minutes ("Waiting to be queued"). Nano Banana Pro with reference pictures gave full 2K on the canvas (2048x2048 at 1:1, 2752x1536 at 16:9; Seedream 5.5 2560x1440), while the user's AI Image page offered it only 1K with a reference. Asked for a new straight view of an object from its picture, Nano Banana Pro returned the picture nearly unchanged (twice); Seedream 5.5 turned the camera (front, sides, back). Both drew a white-ground object at 89-98% of the frame when asked for a "small margin": ask for "about three quarters of the frame's height, with wide empty white space on all four sides". The canvas Cinema Kit "Style" button lists Dreamina's preset looks only (Retro Symmetry, 3D Anime, Japanese Anime, ...), not saved Elements; the account menu's "Remove watermarks" is a switch with "Save preference" that "Applies to future generated content and exports".
- Dreamina's own image examples (three "Try it" prompts on Seedream 5.5): 2,500-4,500 characters in labelled paragraphs, layout in percentages, quoted text with size and font, a "preserve the reference" sentence, and a closing "Avoid:" or "Negative prompt:" paragraph. Explore shows community prompts in both long prose and comma-tag styles.

**Video (31 models on the screen; 25 callable from the CLI).** Credits for the default length:
| Model | Length | Sizes | References (CLI) | Credits |
|---|---|---|---|---|
| Seedance 2.5 | 4-30 s | 480P, 720P, 1080P, 4K | 50: 30 images, 10 clips, 10 audio | 0 with Unlimited at 480P, 720P (list 85, 185); 1080P 455 |
| Seedance 2.5 Draft | 4-30 s | 480P | 50 | 0 with Unlimited (list 85) |
| Seedance 2.5 Flash | 4-30 s | 480P, 720P | 20 (screen); CLI 10 images, 5 clips, 5 audio | 0 with Unlimited (list 55, 120) |
| Seedance 2.0 | 4-15 s | 720P, 1080P, 4K | 12: 9 images, 3 clips, 3 audio | 1080P 205, 4K 490 |
| Seedance 2.0 Fast | 4-15 s | 720P-4K | 12 | 1080P 70, 2K 85, 4K 110 |
| Seedance 2.0 Mini | 4-15 s | 720P (CLI); screen also 1080P-4K | 12 | 1080P 55, 4K 95 |
| Seedance 1.0 / 1.0 Fast | 5-10 s | 1080P / 720P-1080P | first frame | 125 / 25-40 |
| Recreate / Recreate Lite | up to 30 s / 15 s | 720P | a template clip | 29 / 17 |
| Veo 3.1 / Fast / Lite | 8 s fixed; 16:9, 9:16 | 720P-4K | 3 images | 800-1,200 / 200-600 / 104-160 |
| Others (Wan 3.0, Grok Imagine, FLUX 3 Video, Vidu Q2-Q4, LTX 2.5, PixVerse 5-5.6, Luma Ray 3.2, HappyHorse 1.1, Gemini Omni) | 4-20 s | 360P-4K | 0-20 | 25-944 |
- Prompt limits: Seedance 2.5 family 15,000 characters; Seedance 2.0 family, Veo 4,000; Wan, FLUX 3 Video 20,000; PixVerse 512.
- Choosing a reference mode switches the model: Multiframes -> Seedance 1.0 Fast; Smart edit -> Seedance 2.5 Flash; Video recreator -> Recreate Lite; Long video -> Seedance 2.5 at 30 s.
- Dreamina's own video examples (three "Try it" prompts on Seedance 2.0 Mini): a one-line opener, time-coded beats ("0-1.5s:"), ACTIVE REFERENCES with "@image1 ... 100% matches the reference", shot sizes with field of view, "HARD CUT", dialogue in quotes with delivery notes, an AUDIO section with a BPM beat grid, LIGHTING, OUTPUT, POSITIVE LOCKS and an Avoid list.

**Audio.** AI Audio modes: Omni audio (SeedAudio 1.0) and Voiceover (ElevenLabs v3, v4, MiniMax Speech 2.8 HD, Turbo, Seed TTS). AI Music is a separate mode: MiniMax Music 3.0, 35 credits shown (still 35 on 2026-11-29; MiniMax Music 3.0 is its only model and it has no Unlimited; the Instrumental music switch removes the Lyrics and Vocals controls). Prompt limits: ElevenLabs v4 and MiniMax 10,000; ElevenLabs v3 2,000; SeedAudio 3,000; Seed TTS 600. Voices: ElevenLabs 105, Seed TTS 24, MiniMax and SeedAudio 13. Tags: ElevenLabs square brackets (a preset list plus free phrases), MiniMax round brackets (vocal sounds only), Seed TTS none. SeedAudio takes up to 3 audio references or 1 image (not both) and timestamps for speech, effects and music. AUDIO.md has the details.

**Tools (All tools).** Smart edit, Creative upscale (images to 8K, video to 4K), Video recreator, Edit segment, Visual to prompt, Extend video, Reframe video (6 ratios), Video dubbing (9 languages and more), Create avatar, Remove BG, Image resizer (up to 8 sizes at once), Expand image, Separate layers, Recreate image, Look swap, Localize image, Angles, Relight, Panorama, 3D Director Console, Motion capture, Clay renderer (Blender and Maya). The CLI adds video interpolation to 30 or 60 fps (free for members) and depth capture.

**Not read yet:** the plan page, queue and concurrency limits, Create avatar's panel, Seedance 2.5 at 4K, the length controls of Veo, LTX, PixVerse and Luma.

## As seen in the user's Dreamina

| Fact | Per the guides (read 2026-11-19) | Seen on the screen (20.11) |
|---|---|---|
| Image models offered | Seedream 5.0 Pro, 5.0 Lite, 4.x | Seedream 5.5 (default), 5.0 Pro, 5.0 Flash, 5.0 Lite, 4.7, 4.6 ("improved character consistency, efficient on credits"), 4.5 ("reliable character and style consistency"), 4.1, 4.0 ("multiple references and batch generation"), 3.1, 3.0; GPT Image 2.5 Flare, 2.5 Sunburst, 2; Nano Banana 2.1 ("consistent subjects"), Nano Banana Pro; Grok Imagine 2.0; FLUX 3 Image; Ideogram 4.5, 4.0 |
| Seedream 5.5 | - | **6 credits a picture** (8 struck through), **4 pictures a run**, 1.5K or 2K (no 4K, Custom greyed), ratios Auto, 1:1, 3:4, 16:9, 4:3, 9:16, 2:3, 3:2, 21:9. **Background: Auto / Opaque / Transparent.** A "Draw text on image" switch |
| Seedream 5.0 Pro | - | **9 credits a picture, 2 pictures a run**, 1.5K, 2K or **4K**, ratios as above plus 9:21. No background switch |
| Image references per prompt | Up to 10 on 5.0 Pro (Runware); 6 on 4.0 | The box takes uploads (the + square) and **@ to mention elements**; the count per model was not shown without an upload |
| Negative prompt box for images | None in the API; exclusions go in the prompt | None on the screen |
| Transparent output / background remover | No real transparency from the model | **Seedream 5.5 has Background: Transparent.** A separate **Remove BG** tool ("keep the subject, drop the rest") and **Separate layers** ("split images into editable layers") |
| Saved style and characters | The user says Dreamina has it; no help page found | **Elements** (Assets & Elements, Elements tab): types Character, Scene, Prop, Product, Style, Other. Set up: a name of up to 20 characters ("so you can mention it with @"), a type, an Element Reference (upload, or pick from Assets), a description. Its note: "Save an element to keep results consistent. Reuse it anytime with "@" to maintain style, characters, or key elements across your creations." It is a saved reference, not a trained model. None saved yet on this login |
| Other image tools | - | Smart edit ("target every edit with precision"), Creative upscale (to 8K), Expand image, Image resizer, Recreate image ("make the style yours"), Look swap ("restyle your character"), **Angles** ("generate new camera angles from a reference image while keeping your subject visually consistent"), Relight, **Visual to prompt** ("turn an image or video into a prompt you can use to create similar visuals"), Clay renderer (a Blender and Maya plugin), Canvas |
| Unlimited image generation | Dreamina's offer of 9 to 16.11.2026: eligible paid plans got credit-free generation per model (Seedream 5.0 Flash for 180 or 365 days, others for days). Basic monthly excluded | On the free login: none active. Pop-ups offer "Up to 30-Day Unlimited Gen" of Seedance 2.5 with a plan, and up to 83% off credits for Black Friday. A paid account's plan page shows what is active |
| Video models offered | Seedance 2.5, 2.0, 2.0 Mini | Seedance 2.5 Flash ("faster, fewer credits"), **2.5 Draft (480p drafts to test ideas before spending more credits)**, 2.5 ("up to 50 references"), Recreate and Recreate Lite (motion transfer, object swap; 30 s and 15 s), 2.0 Mini (default), 2.0 Fast, 2.0, 1.0, 1.0 Fast; also Veo 3.1 (and Fast, Lite), Gemini Omni, Wan 3.0, Grok Imagine Video, FLUX 3 Video, Vidu, LTX 2.5, PixVerse, Luma Ray 3.2, HappyHorse |
| Video entry modes | First and last frame; all-reference (Omni) mode | **Omni reference** (default), First and last frames, Multiframes, Smart edit, Long video, Video recreate |
| Video references | Up to 9 pictures, 3 clips, 3 audio files, 12 files together (2.0); "up to 50" (2.5 page) | 2.0 Mini: "Upload up to **12 references**, mixing images, videos, and audio, or use @ to mention elements" |
| Clip length per generation | 4-15 s (2.0); up to 30 s (2.5 page) | 2.0 Mini: a slider to 15 s, default 5 s; 16:9, 720P; **25 credits** for 5 s (60 struck through) |
| Reference tag in the prompt | @Image1, @Video1, @Audio1; typing @ opens the picker | Typing @ mentions uploads and saved Elements |
| Extending a clip | Supported | "Extend video" tool ("continue the shot naturally") |
| Realistic human faces in uploads | Blocked on the Chinese platform | Not checked |
| Sound | Generated with the clip | Not checked |
| Agent access | - | "Plugins & CLI: create with Dreamina in your Agent" (not used: Claude makes no art) |

## Motion Studio (seen on the user's screen, 28.11.2026)

- **What it is:** motion-graphics videos written as code ("Where code sets your ideas in motion"), not a diffusion video model. Credits "are charged per million tokens used. Usage depends on video complexity. Actual usage may vary from the estimate." Code draws letters cleanly, so on-screen titles and captions can go in the prompt in double quotes. It shows no Unlimited switch.
- **The box:**
  - Style chip: a style from the gallery; "Use style" puts the style and its sample prompt in the box.
  - The prompt.
  - Your media: Import from link, Select from Assets (tabs Assets / Elements; Images, Videos, Audio, Docs), Upload from device.
  - Ratio: 21:9, 16:9, 4:3, 1:1, 3:4, 9:16.
  - Duration: a slider from 0 to 360 s, with a number box.
  - **@** ("Use @ to add saved elements"): the account's saved Elements, by type.
  - The model menu.
- **Models** (on 22.11 one model was shown, "Dreamina Motion Standard"):
  - **Dreamina Motion Lite**: "For everyday creative work - Low credit usage".
  - **Dreamina Motion Pro**: "For more polished results - High credit usage".
  - Estimates on the style cards (Pro / Lite): 3D Mosaic, 1:1, 20 s, about 389 / 52; Pop-Up Storybook, 16:9, 30 s, 427 / 43; Symbol Evolution Promo, 16:9, 20 s, 763 / 60; 3D Science Explainer, 16:9, 100 s, 705 / 92. Pro costs about 7-13 times Lite. Test on Lite; make the keeper on Pro.
- **Styles:**
  - The tabs: All, Marketing, Explainers, Visual Effects, Animated Charts, Storytelling, Other.
  - The 53 styles: Pop-Up Storybook, Logo to Brand Identity, Liquid Glass Product Walkthrough, Pixel Art Explainer, Creative Tool Demo, Minimalist Web-Style Showcase, Card Motion Product Showcase, Geometric Motion Graphics, 3D Science Explainer, Minimal Brand Story, Editorial Web-Style Showcase, Pixel Adventure, Fuse Bead Art, 3D Product Showcase, Risograph Cards, Surreal Paper Collage, Visual Explainer, Retro Film-Grain Collage, Paper Keyword Film, Vinyl Record Showcase, Isometric Miniature Scene Animation, Kinetic Typography, Split-Flap Signage, 3D Image Sphere Brand Showcase, Glowing Particles, Retro Magazine Collage, Tufted Type Collage, Spectrum Logo Showcase, Scrolling Art Gallery, Single-Line Drawing, Elastic Typography, Futuristic Glass, 1980s Retrofuturism, Sci-Fi HUD, Minimalist Infographics, ASCII Art Animation, Five-Color Risograph, Classical Chinese Poetry Animation, Eased Transitions, Neon Spatial Typography, Bubble Carousel, Bauhaus Beat, Text Squeeze, Photo Diary, Psychedelic Kaleidoscope, Gradient Trail Typography, Y2K Anime Pop Collage, 3D Mosaic, Symbol Evolution Promo, Pet Sticker Diary, Textured Prints (the last "Load more" was not opened further).
  - Each style's card shows its Description, its References (some have none), its sample Prompt, ratio, length and credits.
- **3D Mosaic:**
  - Its card: "Tile-like 3D blocks form animals and landscapes as day turns to night, creating a playful mosaic world for nature stories, artistic intros, or fun shorts. Describe your subject, setting, and action; optionally add time-of-day changes, colors, and mood."
  - Its sample: a deer in a forest, "as the scene transitions from daytime to dusk and then night".
  - The preview: small square tiles, a sky of concentric tile rings, the tiles scattering and re-forming between moments.
  - It takes no references of its own.
  - (Fuse Bead Art is a different bead-relief look, shown with a wave.)
- **Narration:** Pop-Up Storybook's sample asks for captions "in time with two short lines of narration per spread", so the studio voices its own narration. Whether it follows an attached audio file is untested.
- **Not in the CLI** (1.4.0): no command, no model. Motion Studio is reached only from the web page.
- **What a first run showed (28.11):**
  - A style is a template with its own sample subject: the 3D Mosaic deer appeared inside the user's video, as part of the animation.
  - The set came out as flat vector shapes (a leaf, low-poly hills, a moon), and the @Element was pasted in as a flat picture. A detailed character then looks stuck onto a flat world.
  - The output was 1080x1920 at 30 fps for a 9:16 run.
  - Use Motion Studio for graphic pieces: titles, captions, maps, charts. Characters in a world go through stills and Seedance (VIDEO.md, "Assets first").
- **A second try (28.11), with no style chip and the look written in words** (watercolour set, cel-painted character):
  - it drew the set and the character in one matching look;
  - but a prompt that described a still picture gave 20 s in which nothing moved.
  - It animates only what the prompt names: every move, icon, label and caption needs its own line with its seconds.
  - So it can carry an explainer with a character: actions, icons, callouts, cards that pop open, captions. The approved assets (background plate, character cut-outs, icons) can go in through Your media, and the prompt gives each one its role.
- **What Dreamina's own Motion Studio page says (read 28.11, dreamina.capcut.com/tools/motion-studio):**
  - It is a coding agent: it writes animation code and renders it in the background. It is built for type, numbers, charts, icons and moving the pictures it is given, not for painting a world or moving a character's limbs (that is Seedance's work).
  - Styles come from a preset library; no way to save one's own style was seen. A custom look goes in as words plus a **Reference** picture (the user's own approved frame); assets go in through Your media.
  - Follow-up messages edit the same animation (text, colours, layout, timing): fix a run by talking to it, not by starting over.
  - Its suggested order: the layout, then the motion (entrances, transitions, paths, speed, pauses), then colours, fonts and style.
- **For the best quality:**
  - Give it finished pictures (a painted background plate, cut-outs with no background, icons) at 2K or more, one per file, each named by its role in the prompt; let it draw only type and simple shapes.
  - Lite for drafts, Pro for the final.
  - Leave frame interpolation off for a hand-drawn look (it turns drawn motion into smooth video); Upscale only a soft result.
- **The same kind of work can be done outside Dreamina** with a code-to-video framework (Remotion, HyperFrames) on the user's own machine: exact timing, a template reused for every video, renders without credits. It paints no art either.
- **Writing for it:**
  - Answer what the style card's Description asks for.
  - Open with the style's own first words ("Create a mosaic-style motion graphics video ...").
  - Give each beat its seconds.
  - Quote on-screen words exactly.
  - Name one fixed set when the scene must stay the same.
  - Mention an Element by typing @ and picking it (pasted text does not link).
  - In Motion Studio's box (seen 29.11), the @ button under the box opens the picker; typing "@" in the text does not. A pick replaces whatever was typed since the previous pick, so text between two picks is lost. Put every @ Element first, one after another, then name each one's role ("the first is the background plate, the second is the character") and type the prompt.
  - An attached audio file (Your media > Select from Assets > Audio) shows as a chip above the text and keeps its own title. Shift+Enter makes a new line.
- **Prices read on 29.11:**
  - Motion Studio, 3:4, 17 s: Lite about 49 credits (list 81), Pro about 470 (list 780), so Pro costs about ten times as much.
  - A Lite run of 17 s took 6 min 53 s and used about 54 credits.
- **AI Video, Seedance 2.5, Omni reference (seen 29.11):**
  - The box's "Upload references" opens the computer's file window only; there is no "Select from Assets" here, unlike Motion Studio's Your media. Saved Elements still come in with the @ button.
  - Unlimited at 720P costs 0 credits for 21 s, at 3:4 (list 777).
  - At busy hours a free job waits in a queue ("High demand").
- **Uploading to AI Video from a script:** the Reference button opens the system's file window through the browser's file-picker interface, and there is no file field in the page. An assistant driving the browser cannot fill it; the user picks the files.
- **Typing after an @ pick (AI Video and Motion Studio):** text typed at once after a pick can vanish. Click into the text, wait about a second, then type; read the box back before sending.
- **A character picture that faces one way walks that way:** in Motion Studio it only slides, so a left-facing picture told to enter from the left goes backwards. Make the path follow the way the head points.
- **Seedream 5.5 on AI Image (29.11):**
  - With Unlimited on, only one generation runs at a time; a second send is refused until the first ends. At busy hours a free job can wait in the queue for over 10 minutes ("High demand"), and nothing else free can start meanwhile.
  - Paid, 1:1: 1.5K costs 6 credits (list 8), 2K costs 9 (list 13).
  - Background: Transparent works, but once it left half-clear blocks at the ends of a thin bar.
- **Seen on 30.11:**
  - **Seedream 5.5 with Unlimited:**
    - It allows at most **3 pictures a run**. At 4 the switch greys out ("You can generate up to 3 images per prompt with unlimited generations on this model").
    - 1.5K and 2K are Unlimited; 3K costs credits.
    - "Draw text on image" (the T button) only types a pair of quotes into the box.
    - Title lettering came out spelled right in 6 of 6 pictures, with real transparency (RGBA PNG). Each run took about 30 s.
  - **Voiceover, ElevenLabs v4:** an 18 s take costs **8 credits** (the card's Details).
    - The generate page shows no Download button on an audio card; a download arrow shows at the card's top right while the pointer is over it (30.11). The card's "..." menu holds only Delete audio.
    - Dreamina keeps an SRT of every take, with line start and end times. Those times are the beat times for a video timed to the voice. (30.11: for a take with `[long pause]` tags the SRT is the script's lines with rough times, the tags written as their own lines; measure the take's pauses instead.)
    - **Other languages (30.11):** a custom English voice on ElevenLabs v4 spoke Russian, Chinese, Japanese and Korean scripts; the button showed 8 credits for the Russian take and 6 for each of the others (22.6-24.1 s). `[long pause]` came out as 1.0-1.8 s of silence, never spoken; the English tags (`[warmly]`, `[curious]`, `[softly]`, `[gently]`, `[with quiet wonder]`, `[warm smile]`) worked inside the other languages' text. Four presses in a row queued and finished within about a minute. "Edit prompt" on an earlier take loads its voice, model and tagged text into the box, and the text can then be replaced line by line.
  - **Custom voices** made with Create voice appear under My voices (and Favorites if starred) on the web. They are not in the CLI's `voice list`.
  - **Seedance 2.5's clips are 24 fps** (505 frames in 21.06 s), stored on a 60 fps grid, so ffprobe shows `r_frame_rate=60/1`, an `avg_frame_rate` of about 24, and frames 50 and 33 ms apart. Deliver at an even 24 (`fps=24`), not 30 or 60.
  - **A finished local video goes onto a canvas** as its own card: `resource upload --file <mp4>`, then `node create video --import-kind local_upload --resource-id <id> --title "<name>"`. It costs nothing, and the card's Download gives the file back on any device.
  - **A Generate press on a fresh CLI video card went through** on the canvas with Unlimited on (Seedance 2.5, 720P, 21 s: 0 credits, list 609 with eleven references). The "Unusual activity" refusal of 29.11 is not every time.
  - **Seedance 2.5 (m2v) re-speaks a voice file and stretches it to fill the clip**, measured by matching the clip's sound against the take phrase by phrase. An 18.16 s take in a 21 s clip: its copy spoke over all 21.06 s, 17% slower, one sound drawn out ("S-so big" at 14-15 s), though the prompt said "from 0 to 18.2 s, at its own speed". The same take padded with silence to exactly 21.0 s: still 8% slower, and the closing title waited for that voice (1.8 s late). In both, the icons came on the prompt's seconds within about 0.5 s.
  - **With no voice file and "no voice and no speech of any kind"** (the same 21 s card), the clip was silent but for a breeze, and every fact's icons came on the prompt's seconds within about 0.5 s; the original take laid over it in one piece matched. The opening title came 2.5 s late, behind a walk-in that took longer than its beat.
  - **A canvas picture becomes an Element** by right-clicking its card > Save to Assets: that opens Create element with the picture already in it (name up to 20 characters, type, description). The Elements page's own Add > Select from Assets does not list canvas pictures, and its Upload from device opens the computer's file window.
  - **Seedream 5.5 on a canvas card** has Background (Auto, Opaque, Transparent) and the Unlimited switch in the card's own panel; the CLI has neither. One of three pictures of a run can hang on "running" for over 20 minutes; while it does, a Generate press on another card does nothing (Unlimited is one task at a time).
  - **The canvas price check can hang:** a freshly saved card showed "Checking price and access" with Generate greyed out; reloading the page and selecting the card again showed Unlimited on and 0.

## Where these facts change the instructions

- SETTINGS line (SKILL.md, "Output format"): model, ratio, resolution, pictures a run, Background on Seedream 5.5, any Element to mention with @.
- Model choice: IMAGE.md, "Which image model"; VIDEO.md, "Which video model" (test on 2.5 Draft, keeper on the full model).
- Ratios and sizes: FORMATS.md (no 4:5 and no 2:1 on the screen: generate at the nearest and crop).
- Elements: SKILL.md workflow step 7, IMAGE.md "References", SERIES.md step 1 and 4, STYLE-BRIDGE.md section 4.
- Fix tools: FEEDBACK.md, "The cheapest fix first".
- Video modes and reference tags: VIDEO.md, "Modes" and "References".

## The paid-plan screen pass (done on 22.11.2026, above; repeat it after a big Dreamina update)

On 20.11 only a free-plan login was read, and the info icons were not opened. When the paid plan is bought, read the whole screen again, read-only (nothing that spends credits without the user's word):

**How to read:** hover every "?" and "i" icon and copy its tooltip; read every badge (New, Beta, a struck-through price, the blue mark beside a setting); for every greyed option, read why it is greyed; read placeholders and empty-state lines; open every menu and scroll it to its end; after each setting change, read the credits beside the Generate arrow; read the small print of banners and pop-ups. Write each fact into the table above with the date.

**What to read:**
1. The plan: its name, credits and renewal, which models are free or unlimited and until when, the queue and how many tasks at once.
2. AI Image, model by model: credits a picture, pictures a run, sizes, ratios, the Background setting, "Draw text on image", the tooltip of each control, and the model's own tooltip in the list.
3. References: how many pictures the + box takes on each model (the user drops one test picture in; reading the box costs nothing), what @ offers.
4. Elements: the Set up element form's every field and hint, how many pictures one Element takes, how a saved Element shows in the @ list.
5. All tools, one by one, opened without running: Angles, Remove BG, Separate layers, Smart edit, Creative upscale, Expand image, Recreate image, Look swap, Relight, Visual to prompt, Image resizer: each one's controls, tooltips and price. Tools that show controls only after a picture: the user drops one test picture in.
6. AI Video, model by model: credits a second, lengths, sizes, the mode menu (Omni reference, First and last frames, Multiframes, Smart edit, Long video, Video recreate) and each mode's tooltip, references a model takes, the sound setting.
7. Canvas, Marketing Studio, Motion Studio, Drama Studio: what each is for, read from its own screen. (Motion Studio done 28.11, section above.)
8. Plugins & CLI: what it offers (read only; Claude makes no art).

## Points where the guides disagree

- **Image prompt length:** Dreamina's own article says it has "no word limitations"; fal (5.0 Lite) advises under about 200 words, Runware (5.0 Pro) under 600. The skill uses 200.
- **Image formula order:** Dreamina's article: the use case, then subject, description (colour, texture, action), style, context; short sentences, no ambiguous words. Runware puts format first and style last; fal puts subject first. The skill uses format and purpose (the use case), subject with its colour, texture and action, place, composition, light, text, style. It matches Dreamina's order except that place comes before style, as in Runware.
- **Text in pictures:** fal says double quotes are required; Runware's examples use plain capitals. The skill uses double quotes. Seedream 5.5 also has the "Draw text on image" switch.
- **Reference tags:** the guides write @Image1; the Seedance 2.5 page writes @Image 1. Use whatever tag Dreamina inserts when @ is typed, and name its role in words.
- **Clip length and reference counts:** see the table. Nothing longer than 15 s or with more than 12 references is planned until the user's paid account shows more.

## Sources

- The user's Dreamina, read in Claude's browser pane on 20.11.2026 (free-plan login): the AI Image and AI Video panels, the model lists, the size menus, Assets & Elements, All tools.
- Dreamina: "text-to-image prompts" article (dreamina.capcut.com/resource/text-to-image-prompts), the Seedance 2.5 page (reference tags @Image 1, @Video 1, @Audio 1, timecoded shots "0-4s: ..."), the pricing page (read 17.11 by a helper). Seedream 4.0's page at seed.bytedance.com: edits by plain instruction ("Remove the boy in this picture."), "Keep the colour scheme ... unchanged".
- Runware: Seedream 5.0 Pro prompting guide. fal: Seedream 5.0 Lite prompting guide. Provider pages about the same models through an API.
- songguoxs/seedance-prompt-skill (GitHub): community skill for Seedance 2.0 on the Chinese platform.
- Steamworks: store assets and library assets pages.
- Not read: BytePlus' official Seedream guide (its body did not load on 19.11 or 20.11) and Dreamina's YouTube tutorials.
