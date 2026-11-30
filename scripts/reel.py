"""Assemble a fact reel from your own voice take and a silent Seedance clip: the take laid in whole, subtitles in many
languages, music, the finals.

Your take is the clock. The Seedance prompt gives every beat in the take's own seconds, and the clip gets no voice at
all: Seedance does not keep a voice reference, it speaks it again, slower, and stretches it to fill the clip ("S-so
big"), and the graphics that wait for its voice come late. A silent clip has nothing to stretch, and the take goes on
top in one piece. Everything is driven by one JSON settings file (see reel.example.json); paths in it are relative to
that file. Needs Python 3.10+, numpy, and ffmpeg + ffprobe on the PATH.

One block per language ("languages"): its subtitle lines, its own voice take ("take", each line laid at the source
take's line seconds; "take_lines" when one take line holds several subtitle lines) and the words on each title strip
("titles"). Nothing written is ever drawn into the clip: the clip carries blank title strips, and each language's
words go on as their own layer while the strip lies still, so changing a language is changing its block.

Before the clip:
  python reel.py pauses  <audio>                the speech spans of a take (where each phrase starts and ends)
  python reel.py space   <settings.json> [gap]  evens the pause between lines to gap seconds (default 1.5): a spaced
                                                copy of the take becomes the take, the phrase times follow it
  python reel.py beats   <settings.json>        the beat seconds and the SOUND line for the Seedance prompt
After the clip:
  python reel.py titles  <settings.json>        where each blank title strip lies still (seconds, box, tilt), found in
                                                the clip; --write saves it in "titles"
  python reel.py preview <settings.json> [lang] that language's voice, title words and subtitles over the clip, and a
                                                sheet of frames: each icon on screen while its words are said
  python reel.py voice   <settings.json>        the source take's voice track, in one piece (<name>-voice.wav)
  python reel.py srt     <settings.json>        one SRT per language, timed to its own voice
  python reel.py build   <settings.json> [lang ... | all]  the finals for each language (default en):
                                                <name>-<lang>-music.mp4 and -nomusic.mp4. A language with its own
                                                take gets it laid line by line (long breaths shortened, up to 0.25 s
                                                earlier or 1.10x faster where a line runs long); the voice tracks,
                                                subtitles and title words are made again first
  python reel.py sheet   <video> [fps]          a contact sheet of any video (default 2 frames a second)
A language's take as a settings file of its own (the older way; a language block with "take" does the same in one file):
  python reel.py dub     <settings.json> <lang> <take> [--lines lines.json] [--blocks 1+2,3,...]
                                                writes <settings>-dub-<lang>.json; then build that file with <lang>
Only for an old clip that carries Seedance's own voice and cannot be made again ("voice": "placed"):
  python reel.py find    <settings.json>        where that clip speaks each phrase; --write saves it as "place"
  python reel.py voice   <settings.json>        then builds the voice from the phrases moved to those times
  python reel.py sync    <settings.json>        and proves it against the clip's voice, per 3 s window
"""
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

ENV_SR = 8000          # sample rate for loudness envelopes
VOICE_SR = 48000       # sample rate of the voice track
PAD = 100              # envelope frames (1 s) of silence added around the clip, so edges and cut-off phrases match
GAP = 0.15             # placed mode: the shortest pause kept between two moved phrases, s
DUB_LINE_PAUSE = 0.8   # dub: a pause this long or longer ends a line of the take (the script's [long pause])
DUB_BREATH = 0.30      # dub: the longest pause kept inside a line that has to be fitted, s
DUB_EARLY = 0.25       # dub: how much earlier than its original line a fitted line may start, s
DUB_FAST = 1.10        # dub: the most a line is sped up
DUB_ROOM = 0.25        # dub: silence kept before the next line's original start, s
DUB_EDGE = 0.04        # dub: seconds of each pause kept at a line's edges, so no breath or tail is cut
DEFAULT_STYLE = ("Fontsize=15,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BackColour=&H80202020,"
                 "BorderStyle=1,Outline=1.6,Shadow=0.8,MarginV=16")
DEFAULT_FONTS = {"default": "Segoe UI", "zh-Hans": "Microsoft YaHei", "zh-Hant": "Microsoft JhengHei",
                 "ja": "Yu Gothic", "ko": "Malgun Gothic"}
# Title words, drawn over a blank strip: a heavy condensed face for Latin and Cyrillic, bold CJK faces.
DEFAULT_TITLE_FONTS = {"default": "Impact", "zh-Hans": "Microsoft YaHei", "zh-Hant": "Microsoft JhengHei",
                       "ja": "Yu Gothic", "ko": "Malgun Gothic"}
# colour and opacity of the ink; fade in and out (s); the words fill at most this share of the strip's width/height
DEFAULT_TITLE_STYLE = {"colour": "#222222", "opacity": 0.92, "fade": 0.25, "width": 0.80, "height": 0.62}
NUM = r"(-?\d+(?:\.\d+)?(?:e-?\d+)?)"


def fail(msg: str) -> None:
    sys.exit("reel.py: " + msg)


def load_settings(path: str) -> tuple[dict, Path]:
    p = Path(path).resolve()
    if not p.is_file():
        fail(f"no settings file at {p}")
    return json.loads(p.read_text(encoding="utf-8-sig")), p.parent


def save_settings(path: str, cfg: dict) -> None:
    Path(path).write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    print("written to", path, "(the file is rewritten with 2-space indents)")


def mode(cfg: dict) -> str:
    m = cfg.get("voice", "whole")
    if m not in ("whole", "placed"):
        fail('"voice" is "whole" (the take in one piece, the default) or "placed" (only for an old clip)')
    return m


def validate(cfg: dict, need_clip: bool = True, need_voice: bool = False, need_subtitles: bool = False) -> None:
    for key in ("name", "take", "phrases") + (("clip",) if need_clip else ()):
        if key not in cfg:
            fail(f'the settings need "{key}"')
    if not re.fullmatch(r"[A-Za-z0-9._ -]+", cfg["name"]):
        fail('"name" may hold only letters, digits, spaces, dots, dashes and underscores')
    if not cfg["phrases"]:
        fail('"phrases" is empty')
    last_end = -1.0
    for i, ph in enumerate(cfg["phrases"]):
        a, b = ph.get("take", [0, 0])
        if not 0 <= a < b:
            fail(f'phrase {i} ("{ph.get("text", "")}"): its "take" span must be [start, end] with 0 <= start < end')
        if a < last_end - 1e-6:
            fail(f'phrase {i} ("{ph.get("text", "")}") starts at {a:.2f} s, before the phrase above it ends '
                 f'({last_end:.2f} s): keep the phrases in the take\'s order, each starting after the one before ends')
        last_end = b
    if not isinstance(cfg.get("voice_offset", 0.0), (int, float)):
        fail('"voice_offset" is a number of seconds')
    if need_voice and mode(cfg) == "placed":
        if "place" not in cfg:
            fail('"voice": "placed" needs "place": run "find <settings> --write" first, then check the times')
        if len(cfg["place"]) != len(cfg["phrases"]):
            fail(f'"place" has {len(cfg["place"])} times for {len(cfg["phrases"])} phrases')
    if need_subtitles:
        sub = cfg.get("subtitles")
        if not sub or "groups" not in sub:
            fail('the settings need "subtitles" with "groups" (which phrases make each subtitle line)')
        for g in sub["groups"]:
            if not g or any(not 0 <= i < len(cfg["phrases"]) for i in g):
                fail(f"subtitle group {g} points to a phrase that does not exist (phrases are counted from 0)")
        if not languages(cfg):
            fail('no language yet: add a block to "languages", for example "en": {"subtitles": [...]}')
    title_list(cfg)  # "titles", when there, are well formed


def languages(cfg: dict) -> dict:
    """Every language's block, in one place: "subtitles" (one line per subtitle line), and optionally "take" (that
    language's own voice take, laid line by line), "take_lines" (which subtitle lines each take line holds, like
    "1+2,3,4") and "titles" (the words on each title strip). Older files keep only lines, in "subtitles.lines"."""
    sub = cfg.get("subtitles") or {}
    n = len(sub.get("groups", []))
    old_skip = sub.get("skip") or {}
    blocks = {lang: {"subtitles": lines, "skip": old_skip.get(lang) or [], "old": True}
              for lang, lines in (sub.get("lines") or {}).items()}
    for lang, blk in (cfg.get("languages") or {}).items():
        if lang in blocks:
            fail(f'"{lang}" is in "languages" and in "subtitles.lines": keep each language in one place')
        if lang in old_skip:
            fail(f'"subtitles.skip" names "{lang}", which has a block in "languages": put it in that block as "skip" '
                 "(subtitle lines counted from 1)")
        if not isinstance(blk, dict) or not isinstance(blk.get("subtitles"), list) \
                or not all(isinstance(x, str) for x in blk["subtitles"]):
            fail(f'the "{lang}" block needs "subtitles": a list with one line of text per subtitle line')
        unknown = set(blk) - {"subtitles", "take", "take_lines", "titles", "skip", "note"}
        if unknown:
            fail(f'the "{lang}" block has {", ".join(sorted(unknown))}: it takes subtitles, take, take_lines, titles, '
                 "skip and note")
        for key in ("take", "take_lines"):
            if blk.get(key) is not None and not isinstance(blk[key], str):
                fail(f'"{lang}.{key}" is text, like ' + ('"voice/take-es.mp3"' if key == "take" else '"1+2,3,4"'))
        skip = blk.get("skip") or []
        if not isinstance(skip, list) or not all(isinstance(i, int) and 1 <= i <= max(n, 1) for i in skip):
            fail(f'"{lang}.skip" lists subtitle lines to leave out, counted from 1, like [6]')
        blocks[lang] = {**blk, "skip": [i - 1 for i in skip]}  # a block counts lines from 1, like take_lines
    for lang, blk in blocks.items():
        if n and len(blk["subtitles"]) != n:
            fail(f"{lang}: {len(blk['subtitles'])} subtitle lines for {n} groups")
    return blocks


def decode(path: Path, sr: int):
    import numpy as np
    if not Path(path).is_file():
        fail(f"no file at {path}")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def envelope(path: Path):
    """Loudness every 10 ms, normalised."""
    import numpy as np
    x = decode(path, ENV_SR)
    hop = ENV_SR // 100
    n = len(x) // hop
    e = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1))
    return (e - e.mean()) / (e.std() + 1e-9)


def padded(env):
    """The clip's envelope with 1 s of its quietest level on each side."""
    import numpy as np
    pad = np.full(PAD, env.min(), dtype=env.dtype)
    return np.concatenate([pad, env, pad])


def duration(path: Path) -> float:
    if not Path(path).is_file():
        fail(f"no file at {path}")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def out_dir(cfg: dict, base: Path) -> Path:
    return base / cfg.get("out_dir", ".")


def voice_path(cfg: dict, base: Path) -> Path:
    return out_dir(cfg, base) / f"{cfg['name']}-voice.wav"


def best_match(p, clip, lo: int, hi: int) -> tuple[float, int]:
    """The best normalised correlation of phrase envelope p inside clip between positions lo and hi."""
    import numpy as np
    best, at = -9.0, lo
    for s in range(max(0, lo), min(len(clip) - len(p), hi) + 1):
        w = clip[s: s + len(p)]
        r = float(np.dot(p, (w - w.mean()) / (w.std() + 1e-9))) / len(p)
        if r > best:
            best, at = r, s
    return best, at


def cmd_pauses(audio: str) -> None:
    """Print the speech spans between pauses of 0.12 s or longer (quieter than -38 dB)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio, "-vn", "-af", "silencedetect=n=-38dB:d=0.12", "-f", "null",
                        "-"], capture_output=True, text=True)
    starts = [max(0.0, float(x)) for x in re.findall(r"silence_start: " + NUM, r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: " + NUM, r.stderr)]
    total = duration(Path(audio))
    t = 0.0
    for s, e in zip(starts, ends + [total] * (len(starts) - len(ends))):
        if s > t:
            print(f"speech {t:6.2f} - {s:6.2f}   then a pause of {e - s:.2f} s")
        t = e
    if t < total:
        print(f"speech {t:6.2f} - {total:6.2f}")
    print("Join these spans into phrases at the longer pauses, and cut each phrase a few hundredths of a second into "
          "the pause on both sides, so its breath and tail stay.")


def cmd_space(settings_path: str, gap: float) -> None:
    """Even the pauses between lines to `gap` seconds: a spaced copy of the take becomes the take."""
    import numpy as np
    cfg, base = load_settings(settings_path)
    validate(cfg, need_clip=False)
    if not 0.3 <= gap <= 3.0:
        fail(f"a gap of {gap} s is not a pause between lines: use 1 to 2 s (1.5 is the default)")
    if not 1.0 <= gap <= 2.0:
        print(f"note: {gap} s is outside the usual 1-2 s")
    phrases = cfg["phrases"]
    groups = (cfg.get("subtitles") or {}).get("groups") or [[i] for i in range(len(phrases))]
    if sorted(i for g in groups for i in g) != list(range(len(phrases))) or any(
            g != list(range(g[0], g[-1] + 1)) for g in groups) or any(a[-1] >= b[0] for a, b in zip(groups, groups[1:])):
        fail('"subtitles.groups" must list every phrase once, in order, each line a run of phrases: the gaps go '
             "between lines")
    take = base / cfg["take"]
    src = decode(take, VOICE_SR)
    fade = int(0.010 * VOICE_SR)
    ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
    parts, new_starts, t = [], [], 0.0
    first_a = phrases[groups[0][0]]["take"][0]
    lead = src[: int(first_a * VOICE_SR)]  # the take's own silence before its first word stays
    parts.append(lead)
    t = len(lead) / VOICE_SR
    for k, g in enumerate(groups):
        a, b = phrases[g[0]]["take"][0], phrases[g[-1]]["take"][1]
        block = src[int(a * VOICE_SR): int(b * VOICE_SR)].copy()
        block[:fade] *= ramp
        block[-fade:] *= ramp[::-1]
        for i in g:
            pa, pb = phrases[i]["take"]
            new_starts.append((round(t + pa - a, 3), round(t + pb - a, 3)))
        parts.append(block)
        t += len(block) / VOICE_SR
        if k < len(groups) - 1:
            old = phrases[groups[k + 1][0]]["take"][0] - b
            print(f"line {k + 1} -> {k + 2}: the pause was {old:.2f} s, now {gap:.2f} s")
            parts.append(np.zeros(int(round(gap * VOICE_SR)), dtype=np.float32))
            t += round(gap * VOICE_SR) / VOICE_SR
    tail = src[int(phrases[groups[-1][-1]]["take"][1] * VOICE_SR):]
    parts.append(tail[: int(0.5 * VOICE_SR)])  # at most half a second of the take's own end
    stem = Path(cfg["take"]).stem
    stem = stem[: -len("-spaced")] if stem.endswith("-spaced") else stem
    out = out_dir(cfg, base) / f"{stem}-spaced.wav"  # spacing a spaced take again overwrites it with the same result
    write_wav(out, np.concatenate(parts))
    cfg.setdefault("take_unspaced", cfg["take"])
    cfg["take"] = str(out.relative_to(base)) if out.is_relative_to(base) else str(out)
    for ph, (a, b) in zip(phrases, new_starts):
        ph["take"] = [a, b]
    speech_end = new_starts[-1][1]
    print(f"the spaced take: {duration(out):.2f} s, its last word at {speech_end:.2f} s; a "
          f"{math.ceil(speech_end + 2.0)} s clip fits it")
    if math.ceil(speech_end + 2.0) > 30:
        print("note: that is longer than Seedance makes (30 s): use shorter gaps or fewer lines, or split the reel")
    cfg["clip_seconds"] = math.ceil(speech_end + 2.0)
    save_settings(settings_path, cfg)
    print('"take" now points to the spaced take, "phrases" and "clip_seconds" follow it, and "take_unspaced" keeps '
          "the original. Next: beats.")


def cmd_beats(settings_path: str) -> None:
    """The beat seconds and the SOUND line for the Seedance prompt, from the take's phrases."""
    cfg, base = load_settings(settings_path)
    validate(cfg, need_clip=False)
    take_len = duration(base / cfg["take"])
    first, speech_end = cfg["phrases"][0]["take"][0], cfg["phrases"][-1]["take"][1]
    cs = cfg.get("clip_seconds")
    if not isinstance(cs, (int, float)) or cs <= 0:
        cs = math.ceil(speech_end + 2.0)
        print(f'note: no "clip_seconds" in the settings; {cs} s fits this take (its last word + 2-3 s for the closing '
              "title). Add it to the settings.")
    if cs != int(cs):
        print(f"note: clip_seconds is {cs}; Seedance makes whole seconds, so ask for {int(cs)} or {int(cs) + 1}")
    if speech_end + 1.0 > cs:
        fail(f"the take's last word ends at {speech_end:.2f} s: a {cs:g} s clip leaves no room for the closing title")
    if cs > 30:
        fail(f"a {cs:g} s clip is longer than Seedance makes (4-30 s): shorten the take, or split the reel into "
             "segments (CLI.md, \"A long video through the CLI\")")
    print(f"The take: {take_len:.2f} s, its words from {first:.2f} to {speech_end:.2f} s. Ask Seedance for a "
          f"{cs:g}-second clip and give it no voice file.\n")
    print("The phrases in the take's own seconds (a beat's graphic comes on the words that name it, and leaves when "
          "its line ends):")
    for ph in cfg["phrases"]:
        a, b = ph["take"]
        print(f"  {a:5.1f}-{b:5.1f} s  \"{ph['text']}\"")
    print("\nThe opening sentence says the clip is \"timed to a voice-over that is added later\", and before the beats:")
    print("THE BEATS below give the voice-over's own seconds; the quoted words are its lines, added later, never spoken "
          "or written in the clip.")
    print("\nThe SOUND line:")
    print("SOUND: no voice and no speech of any kind: only a quiet ambience. The voice-over and the music are added later.")


def cmd_find(settings_path: str, write: bool) -> None:
    """Old clips only: where a clip with Seedance's own voice speaks each phrase, and a start time for each there."""
    cfg, base = load_settings(settings_path)
    validate(cfg)
    length = duration(base / cfg["clip"])
    take, clip = envelope(base / cfg["take"]), padded(envelope(base / cfg["clip"]))
    rows = []
    for ph in cfg["phrases"]:
        a, b = ph["take"]
        p = take[int(a * 100): int(b * 100)]
        p = (p - p.mean()) / (p.std() + 1e-9)
        # Search near where it should be: from 1 s early to 6 s late (Seedance usually speaks later, not earlier).
        match, at = best_match(p, clip, PAD + int((a - 1.0) * 100), PAD + int((a + 6.0) * 100))
        rows.append({"text": ph["text"], "a": a, "b": b, "at": (at - PAD) / 100, "match": match})
    # Anchors: the longest run of confident matches (0.75+) that keeps the phrases' order.
    good = [i for i, r in enumerate(rows) if r["match"] >= 0.75]
    best_chain: dict[int, list[int]] = {}
    for i in good:
        chain = [i]
        for j in good:
            if j < i and rows[j]["at"] + (rows[j]["b"] - rows[j]["a"]) <= rows[i]["at"] and len(best_chain[j]) + 1 > len(chain):
                chain = best_chain[j] + [i]
        best_chain[i] = chain
    anchors = max(best_chain.values(), key=len) if best_chain else []
    place = []
    for i, r in enumerate(rows):
        if i in anchors:
            place.append(r["at"])
            continue
        before = [j for j in anchors if j < i][-1:]
        after = [j for j in anchors if j > i][:1]
        if before and after:  # the shift grows in a straight line from one anchor to the next
            j0, j1 = before[0], after[0]
            s0, s1 = rows[j0]["at"] - rows[j0]["a"], rows[j1]["at"] - rows[j1]["a"]
            f = (r["a"] - rows[j0]["a"]) / max(1e-6, rows[j1]["a"] - rows[j0]["a"])
            shift = s0 + f * (s1 - s0)
        elif before or after:
            j = (before or after)[0]
            shift = rows[j]["at"] - rows[j]["a"]
        else:
            shift = 0.0
        place.append(r["a"] + shift)
    lens = [r["b"] - r["a"] for r in rows]
    place[0] = max(0.0, place[0])
    for i in range(1, len(rows)):  # forward: keep the gap after each phrase
        place[i] = max(place[i], place[i - 1] + lens[i - 1] + GAP)
    place[-1] = min(place[-1], length - lens[-1] - 0.02)
    for i in range(len(rows) - 2, -1, -1):  # backward: keep the gap before the next phrase, inside the clip
        place[i] = min(place[i], place[i + 1] - lens[i] - GAP)
    if place[0] < 0:
        fail(f"the phrases are {-place[0]:.2f} s too long for the {length:.2f} s clip, even with {GAP} s pauses: "
             "make a longer clip or cut the take's pauses shorter")
    print(f"{'phrase':40s} {'take':>6s} {'clip':>6s} {'shift':>6s} match  suggested")
    for i, (r, p) in enumerate(zip(rows, place)):
        flag = "" if i in anchors else "   <- not an anchor: check it by ear or against the clip's pauses"
        print(f"{r['text'][:40]:40s} {r['a']:6.2f} {r['at']:6.2f} {r['at'] - r['a']:+6.2f} {r['match']:5.2f}  "
              f"{p:6.2f}{flag}")
    if write:
        cfg["place"] = [round(p, 2) for p in place]
        cfg["voice"] = "placed"
        save_settings(settings_path, cfg)
        print('"voice" is now "placed": the phrases will be moved to these times (the old way, for this clip only)')


def write_wav(path: Path, samples) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(VOICE_SR), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_s16le", str(path)], input=samples.tobytes(), check=True)
    print("wrote", path)


def check_source_take(cfg: dict, length: float) -> float:
    """The source take's words inside the clip after voice_offset (every language is timed to them); returns the
    second its last word ends."""
    off = float(cfg.get("voice_offset", 0.0))
    first = cfg["phrases"][0]["take"][0]
    last_end = cfg["phrases"][-1]["take"][1] + off
    if mode(cfg) != "whole":
        return max(at + ph["take"][1] - ph["take"][0] for ph, at in zip(cfg["phrases"], cfg["place"]))
    if first + off < 0:
        room = (f"it can go down to {-first:+.2f} at most" if first > 0.005 else
                "the take starts speaking at once, so voice_offset cannot go below 0")
        fail(f"voice_offset {off:+.2f} would cut the take's first words (they start at {first:.2f} s): {room}. "
             "Graphics that come before their words need their beats fixed in the prompt instead.")
    if last_end > length + 1e-6:
        if off > 0:
            fail(f"with voice_offset {off:+.2f} the take's last word ends at {last_end:.2f} s, after the "
                 f"{length:.2f} s clip: lower voice_offset (a positive one moves your take later) or make a "
                 "longer clip")
        fail(f"the take's last word ends at {last_end:.2f} s, after the {length:.2f} s clip: make a longer clip")
    return last_end


def source_voice(cfg: dict, base: Path):
    """The reel's own take as a voice track as long as the clip: in one piece, or (old clips) the phrases moved."""
    import numpy as np
    src = decode(base / cfg["take"], VOICE_SR)
    length = duration(base / cfg["clip"])
    n = int(length * VOICE_SR)
    fade = int(0.010 * VOICE_SR)
    ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
    cs = cfg.get("clip_seconds")
    if isinstance(cs, (int, float)) and abs(length - cs) > 1.0:
        print(f"note: the clip is {length:.2f} s but clip_seconds says {cs}: is \"clip\" the right file?")
    if mode(cfg) == "whole":
        off = float(cfg.get("voice_offset", 0.0))
        last_end = check_source_take(cfg, length)
        shift = int(round(off * VOICE_SR))
        dst = np.concatenate([np.zeros(shift, dtype=np.float32), src]) if shift >= 0 else src[-shift:].copy()
        if shift < 0:
            dst[:fade] *= ramp
        dst = np.concatenate([dst[:n], np.zeros(max(0, n - len(dst)), dtype=np.float32)])
        dst[-fade:] *= ramp[::-1]
        print(f"the take in one piece, {'from' if off >= 0 else 'cut at'} {abs(off):.2f} s, "
              f"its last word ending at {last_end:.2f} s of the {length:.2f} s clip")
        return dst
    dst = np.zeros(n, dtype=np.float32)
    last_end = 0.0
    for ph, at in zip(cfg["phrases"], cfg["place"]):
        a, b = ph["take"]
        if at < 0:
            fail(f"'{ph['text']}' starts at {at} s: a time in \"place\" cannot be below 0")
        if at < last_end - 1e-6:
            fail(f"'{ph['text']}' at {at} s overlaps the phrase before it (that one ends at {last_end:.2f} s)")
        seg = src[int(a * VOICE_SR): int(b * VOICE_SR)].copy()
        if len(seg) < 2 * fade:
            fail(f"'{ph['text']}': its take span is shorter than 20 ms, or lies past the take's end")
        seg[:fade] *= ramp
        seg[-fade:] *= ramp[::-1]
        start = int(at * VOICE_SR)
        if start + len(seg) > len(dst):
            fail(f"'{ph['text']}' runs {(start + len(seg) - len(dst)) / VOICE_SR:.2f} s past the clip's end")
        dst[start: start + len(seg)] += seg
        last_end = at + (b - a)
        print(f"{ph['text'][:40]:40s} take {a:5.2f}-{b:5.2f}  clip {at:5.2f}-{last_end:5.2f}")
    return dst


def cmd_voice(settings_path: str) -> None:
    """The voice track from the reel's own take (<name>-voice.wav). A language block with its own take gets its
    track from build or preview (<name>-<lang>-voice.wav)."""
    cfg, base = load_settings(settings_path)
    validate(cfg, need_voice=True)
    write_wav(voice_path(cfg, base), source_voice(cfg, base))


def cmd_sync(settings_path: str) -> None:
    """Old clips only: the moved voice against the clip's own voice, per 3 s window."""
    cfg, base = load_settings(settings_path)
    validate(cfg, need_voice=True)
    if mode(cfg) == "whole":
        fail("sync compares your voice with the clip's own voice, for an old clip only; for a clip made without a "
             "voice, use preview and look at the sheet")
    vp = voice_path(cfg, base)
    if not vp.is_file():
        fail(f"no voice track at {vp}: run voice first")
    clip, voice = padded(envelope(base / cfg["clip"])), envelope(vp)
    n = len(voice)
    starts = list(range(0, max(1, n - 300 + 1), 300))
    if n > 300 and starts[-1] + 300 < n:
        starts.append(n - 300)  # the last window ends exactly at the clip's end
    bad = 0
    for w0 in starts:
        v = voice[w0: w0 + 300]
        if len(v) < 50 or v.std() < 1e-4:
            continue
        v = (v - v.mean()) / v.std()
        match, at = best_match(v, clip, PAD + w0 - 100, PAD + w0 + 100)
        lag = at - PAD - w0
        ok = abs(lag) <= 20 and match >= 0.6
        bad += not ok
        why = "" if ok else ("  (weak match: listen to this part)" if abs(lag) <= 20 else "  (off: move this phrase)")
        print(f"{w0 / 100:5.1f}-{(w0 + len(v)) / 100:5.1f} s  lag {lag / 100:+.2f} s  match {match:.2f}  "
              f"{'ok' if ok else 'CHECK'}{why}")
    print("all windows ok" if not bad else f"{bad} window(s) to check")


def phrase_starts(cfg: dict) -> list[float]:
    if mode(cfg) == "placed":
        return list(cfg["place"])
    off = float(cfg.get("voice_offset", 0.0))
    return [ph["take"][0] + off for ph in cfg["phrases"]]


def stamp(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def source_spans(cfg: dict) -> list[tuple[float, float]]:
    """Where the reel's own take speaks each subtitle line in the clip: (its first word, its last word)."""
    at = phrase_starts(cfg)
    spans = []
    for g in cfg["subtitles"]["groups"]:
        last = cfg["phrases"][g[-1]]
        spans.append((at[g[0]], at[g[-1]] + last["take"][1] - last["take"][0]))
    return spans


def line_times(cfg: dict, base: Path, spans: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Each subtitle line's time on screen: from its words ("lead" earlier) to just after them ("tail"); the last
    line stays to "hold_last_to", by default the clip's end."""
    sub = cfg["subtitles"]
    hold = sub.get("hold_last_to") or duration(base / cfg["clip"])
    times = []
    for i, (a, b) in enumerate(spans):
        end = b + sub.get("tail", 0.1)
        if i == len(spans) - 1:
            end = max(end, hold)
        times.append((max(0.0, a - sub.get("lead", 0.0)), end))
    return times


def write_srt(cfg: dict, base: Path, lang: str, lines: list[str], times: list[tuple[float, float]],
              skip: list[int]) -> Path:
    kept = [(a, b, text) for gi, ((a, b), text) in enumerate(zip(times, lines)) if gi not in set(skip)]
    blocks = []
    for n, (a, b, text) in enumerate(kept, 1):
        if n < len(kept):  # never two lines on screen at once
            b = min(b, kept[n][0] - 0.01)
        blocks.append(f"{n}\n{stamp(a)} --> {stamp(b)}\n{text}\n")
    out = out_dir(cfg, base) / "subtitles"
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{cfg['name']}.{lang}.srt"
    path.write_text("\n".join(blocks), encoding="utf-8")
    print(path.name, len(kept), "lines")
    return path


def lang_spans(cfg: dict, base: Path, lang: str, blk: dict, quiet: bool = False):
    """A language's fitted take (None when it speaks with the reel's own take) and the times its lines are spoken."""
    if not blk.get("take"):
        return None, source_spans(cfg)
    fit = fit_dub(cfg, base, base / blk["take"], blk["subtitles"], blk.get("take_lines"))
    if not quiet:
        print(f"{lang}: its own take, {Path(blk['take']).name}")
        print("\n".join("  " + r for r in fit["report"]))
    return fit, fit["spans"]


def cmd_srt(settings_path: str) -> None:
    cfg, base = load_settings(settings_path)
    validate(cfg, need_voice=True, need_subtitles=True)
    for lang, blk in languages(cfg).items():
        _, spans = lang_spans(cfg, base, lang, blk, quiet=True)
        write_srt(cfg, base, lang, blk["subtitles"], line_times(cfg, base, spans), blk.get("skip", []))


def frame_size(cfg: dict, base: Path, quick: bool) -> tuple[int, int]:
    """The final's frame size: the clip's own, or "out_width" wide (not in a quick preview)."""
    clip = base / cfg["clip"]
    duration(clip)  # a clear message when the clip is missing
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", str(clip)], capture_output=True, text=True, check=True)
    w, h = (int(x) for x in r.stdout.strip().split(",")[:2])
    if cfg.get("out_width") and not quick:
        width = int(cfg["out_width"])
        return width, int(round(h * width / w / 2)) * 2
    return w, h


def prepare(cfg: dict, base: Path, lang: str, blk: dict, size: tuple[int, int]) -> tuple[Path, Path, Path | None]:
    """One language's voice track, subtitles and title words, ready to render."""
    import numpy as np
    fit, spans = lang_spans(cfg, base, lang, blk)
    if fit:
        dst = np.zeros(int(duration(base / cfg["clip"]) * VOICE_SR), dtype=np.float32)
        for start, seg in fit["pieces"]:
            s = int(round(start * VOICE_SR))
            if s < 0:  # rounding at the clip's very start
                seg, s = seg[-s:], 0
            n = max(0, min(len(seg), len(dst) - s))
            dst[s: s + n] += seg[:n]
        voice = out_dir(cfg, base) / f"{cfg['name']}-{lang}-voice.wav"
        write_wav(voice, dst)
    else:
        voice = voice_path(cfg, base)
    srt = write_srt(cfg, base, lang, blk["subtitles"], line_times(cfg, base, spans), blk.get("skip", []))
    titles = write_titles(cfg, base, lang, blk, size) if cfg.get("titles") else None
    return voice, srt, titles


def render(cfg: dict, base: Path, lang: str, out: Path, music: bool, quick: bool, voice: Path, srt: Path,
           titles: Path | None) -> None:
    """The clip with the voice track (and the music), the title words and one language's subtitles burned in."""
    clip = (base / cfg["clip"]).resolve()
    subs = (out_dir(cfg, base) / "subtitles").resolve()
    if not voice.is_file():
        fail(f"no voice track at {voice}: run voice first")
    shutil.copyfile(srt, subs / "_build.srt")  # plain names, so the subtitles filter needs no escaping
    if titles:
        shutil.copyfile(titles, subs / "_titles.ass")
    try:
        _render(cfg, base, lang, out, music, quick, clip, voice.resolve(), subs, bool(titles))
    finally:
        (subs / "_build.srt").unlink(missing_ok=True)
        (subs / "_titles.ass").unlink(missing_ok=True)


def _render(cfg: dict, base: Path, lang: str, out: Path, music: bool, quick: bool, clip: Path, voice: Path,
            subs: Path, titles: bool) -> None:
    fonts = {**DEFAULT_FONTS, **cfg.get("fonts", {})}
    if lang not in fonts and lang.split("-")[0] in ("zh", "ja", "ko", "th", "ar", "hi", "fa", "ur", "bn"):
        print(f'note: no font set for "{lang}", using {fonts["default"]}; add a font for its letters to "fonts"')
    style = f"Fontname={fonts.get(lang, fonts['default'])}," + cfg.get("subtitle_style", DEFAULT_STYLE)
    # Optional delivery settings: an even frame rate (Seedance draws 24 frames a second on a 60 fps grid) and a
    # bigger width for platforms that prefer 1080 px; the words are drawn after the scaling, so they stay sharp.
    pre = []
    if cfg.get("out_fps"):
        pre.append(f"fps={cfg['out_fps']}")
    if cfg.get("out_width") and not quick:
        pre.append(f"scale={int(cfg['out_width'])}:-2:flags=lanczos")
    layers = (["subtitles=_titles.ass"] if titles else []) + [f"subtitles=_build.srt:force_style='{style}'"]
    vf = ",".join(pre + layers)  # run inside the subtitles folder
    d = duration(clip)
    enc = ["-c:v", "libx264", "-crf", "26" if quick else "18", "-preset", "veryfast" if quick else "medium",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    out.parent.mkdir(parents=True, exist_ok=True)
    if not music or not cfg.get("music"):
        fc = f"[1:a]apad,atrim=duration={d:.3f}[vo];[0:v]{vf}[v]"
        args = ["-i", str(clip), "-i", str(voice), "-filter_complex", fc, "-map", "[v]", "-map", "[vo]"]
    else:
        tune = (base / cfg["music"]).resolve()
        m0, vol = cfg.get("music_start", 0.0), cfg.get("music_volume", 0.3)
        loop = []
        if duration(tune) < m0 + d:
            print(f"note: the music is shorter than music_start + the clip ({m0 + d:.1f} s); it is looped")
            loop = ["-stream_loop", "-1"]
        fc = (f"[2:a]apad,atrim=duration={d:.3f}[vo];"
              f"[1:a]atrim=start={m0}:duration={d:.3f},asetpts=PTS-STARTPTS,volume={vol},"
              f"afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.0, d - 2):.3f}:d=2[m];"
              f"[vo][m]amix=inputs=2:duration=first:normalize=0[a];[0:v]{vf}[v]")
        args = ["-i", str(clip), *loop, "-i", str(tune), "-i", str(voice), "-filter_complex", fc,
                "-map", "[v]", "-map", "[a]"]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args, *enc, str(out)],
                       cwd=subs, capture_output=True, text=True)
    if r.returncode != 0:
        fail(f"ffmpeg could not make {out.name}: {r.stderr[-800:]}")
    print("wrote", out)


def cmd_build(settings_path: str, langs: list[str]) -> None:
    """The finals for each language given ("all": every language block). Each one's voice track, subtitles and
    title words are made again first, so a changed line or word always reaches the finals."""
    cfg, base = load_settings(settings_path)
    validate(cfg, need_voice=True, need_subtitles=True)
    blocks = languages(cfg)
    langs = list(blocks) if langs == ["all"] else langs
    for lang in langs:
        if lang not in blocks:
            fail(f'"{lang}" has no language block (there: {", ".join(blocks)}); "all" builds every one')
        if cfg.get("titles"):
            check_titles(cfg, lang, blocks[lang])  # every language's words are checked before any render
    if cfg.get("music"):
        duration(base / cfg["music"])  # fails now, before any render, when the music file is missing
    if any(not blocks[lang].get("take") for lang in langs):
        cmd_voice(settings_path)
    size = frame_size(cfg, base, False)
    dest = out_dir(cfg, base).resolve()
    for lang in langs:
        voice, srt, titles = prepare(cfg, base, lang, blocks[lang], size)
        render(cfg, base, lang, dest / f"{cfg['name']}-{lang}-nomusic.mp4", False, False, voice, srt, titles)
        if cfg.get("music"):
            render(cfg, base, lang, dest / f"{cfg['name']}-{lang}-music.mp4", True, False, voice, srt, titles)


def cmd_sheet(video: str, fps: str = "2", width: int = 278) -> Path:
    v = Path(video).resolve()
    n = max(1, int(duration(v) * float(fps)))
    cols = 7
    rows = (n + cols - 1) // cols
    out = v.with_name(v.stem + "-sheet.png")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(v), "-vf",
                    f"fps={fps},scale={width}:-1,tile={cols}x{rows}", "-frames:v", "1", str(out)], check=True)
    print("wrote", out, f"({cols} frames a row, {1 / float(fps):g} s apart: row r, column c is at "
                        f"{cols / float(fps):g}*r + {1 / float(fps):g}*c s, counting from 0)")
    return out


def cmd_preview(settings_path: str, lang: str | None) -> None:
    """One language's voice, title words and subtitles over the clip, quickly, and a sheet of its frames."""
    cfg, base = load_settings(settings_path)
    validate(cfg, need_voice=True, need_subtitles=True)
    blocks = languages(cfg)
    lang = lang or ("en" if "en" in blocks else next(iter(blocks)))
    if lang not in blocks:
        fail(f'"{lang}" has no language block (there: {", ".join(blocks)})')
    if not blocks[lang].get("take"):
        cmd_voice(settings_path)
    voice, srt, titles = prepare(cfg, base, lang, blocks[lang], frame_size(cfg, base, True))
    out = out_dir(cfg, base).resolve() / "preview" / f"{cfg['name']}-preview-{lang}.mp4"
    render(cfg, base, lang, out, False, True, voice, srt, titles)
    cmd_sheet(str(out), "2", 360)
    print("Look at the sheet: each icon or title should come in while its words are in the subtitle, and be gone when "
          "the next line starts; title words sit on their strip while it lies still. If every graphic is late or "
          "early by the same amount, set \"voice_offset\" to that many seconds (plus moves the voice later) and run "
          "preview again. If one graphic is off, fix that beat in the prompt and make the clip again.")


def silences(audio: Path, least: float) -> list[tuple[float, float]]:
    """The pauses of `least` seconds or longer (quieter than -38 dB), as (start, end)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(audio), "-vn", "-af", f"silencedetect=n=-38dB:d={least}",
                        "-f", "null", "-"], capture_output=True, text=True)
    starts = [max(0.0, float(x)) for x in re.findall(r"silence_start: " + NUM, r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: " + NUM, r.stderr)]
    total = duration(audio)
    return list(zip(starts, ends + [total] * (len(starts) - len(ends))))


def stretch(samples, factor: float):
    """The samples played `factor` times as fast, at the same pitch."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(VOICE_SR), "-ac", "1", "-i", "-", "-af",
                        f"atempo={factor:.4f}", "-f", "f32le", "-ar", str(VOICE_SR), "-ac", "1", "-"],
                       input=samples.tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def parse_blocks(spec: str | None, n: int) -> list[list[int]]:
    """'1+2,3,4' -> [[0, 1], [2], [3]]: which subtitle lines each line of the take covers, in order."""
    if not spec:
        return [[i] for i in range(n)]
    if not isinstance(spec, str):
        fail(f'"take_lines" (or --blocks) is text like "1+2,3,4,5+6,7", not {spec!r}')
    try:
        blocks = [[int(x) - 1 for x in part.split("+")] for part in spec.split(",")]
    except ValueError:
        fail(f'"take_lines" (or --blocks) is a list like 1+2,3,4,5+6,7 (subtitle lines counted from 1), not "{spec}"')
    if [i for b in blocks for i in b] != list(range(n)):
        fail(f'"take_lines" (or --blocks) {spec} must name every subtitle line 1 to {n} once, in order')
    return blocks


def fit_dub(cfg: dict, base: Path, take: Path, lines: list[str], blocks_spec: str | None) -> dict:
    """Lay another language's take onto the reel's clip line by line, each line at its original line's second."""
    import numpy as np
    groups = cfg["subtitles"]["groups"]
    n = len(groups)
    if len(lines) != n:
        fail(f"{len(lines)} lines for the reel's {n} subtitle lines")
    blocks = parse_blocks(blocks_spec, n)
    take = Path(take).resolve()
    src = decode(take, VOICE_SR)
    total = len(src) / VOICE_SR
    clip_len = duration(base / cfg["clip"])
    check_source_take(cfg, clip_len)  # every language is timed to the source take's lines
    line_start = [a for a, _ in source_spans(cfg)]

    # The take's lines: speech joined across pauses shorter than DUB_LINE_PAUSE.
    spans, t = [], 0.0
    for s, e in silences(take, 0.08):  # fine enough to find a comma's short pause where two subtitle lines meet
        if s > t + 0.02:
            spans.append((t, s))
        t = e
    if t < total - 0.02:
        spans.append((t, total))
    if not spans:
        fail(f"{take.name} has no speech louder than -38 dB")
    takes = [[spans[0]]]
    for sp in spans[1:]:
        if sp[0] - takes[-1][-1][1] >= DUB_LINE_PAUSE:
            takes.append([sp])
        else:
            takes[-1].append(sp)
    if len(takes) != len(blocks):
        fail(f"{take.name} has {len(takes)} lines (pauses of {DUB_LINE_PAUSE} s or more between them) but the reel "
             f"needs {len(blocks)}" + ("" if blocks_spec else " (one per subtitle line; when one take line holds "
                                                              "several subtitle lines, say which, like 1+2,3,...: "
                                                              "\"take_lines\" in a language block, --blocks for dub)")
             + ": end every line of the voice script with [long pause], and put none inside a line")

    pieces, out_spans, fitted, phrases, place, report = [], [], [], [], [], []
    prev_end, out_t = 0.0, 0.0
    for k, (blk, tk) in enumerate(zip(blocks, takes)):
        a, b = max(0.0, tk[0][0] - DUB_EDGE), min(total, tk[-1][1] + DUB_EDGE)
        inner = [(tk[i][1], tk[i + 1][0]) for i in range(len(tk) - 1)]  # the pauses inside this line
        # Where the subtitle lines inside this take line meet: the inner pause nearest each line's share of the text.
        cuts = []
        if len(blk) > 1:
            weight = [max(1, len(re.sub(r"\s", "", lines[g]))) for g in blk]
            free = [p for p in inner if p[1] - p[0] >= 0.10]  # not the closure of a stop inside a word
            for j in range(1, len(blk)):
                target = tk[0][0] + (tk[-1][1] - tk[0][0]) * sum(weight[:j]) / sum(weight)
                after = [p for p in free if not cuts or p[0] > cuts[-1][0]]
                if len(after) < len(blk) - j:
                    fail(f"take line {k + 1} holds lines {', '.join(str(g + 1) for g in blk)} but has too few pauses "
                         "inside it to split them: make the take again with a comma or a full stop between them")
                best = min(after[: len(after) - (len(blk) - j - 1)], key=lambda p: abs((p[0] + p[1]) / 2 - target))
                cuts.append(best)
        starts_in = [a] + [c[1] - DUB_EDGE for c in cuts]
        ends_in = [c[0] + DUB_EDGE for c in cuts] + [b]

        start = line_start[blk[0]]
        end_by = (line_start[blocks[k + 1][0]] - DUB_ROOM) if k + 1 < len(blocks) else clip_len - 0.3
        seg = src[int(a * VOICE_SR): int(b * VOICE_SR)].copy()
        removed = []  # (from this take time on, seconds removed)
        done = []
        if start + len(seg) / VOICE_SR > end_by:
            keep, parts, last = DUB_BREATH / 2, [], a
            for ps, pe in inner:
                if pe - ps > DUB_BREATH:
                    parts.append(src[int(last * VOICE_SR): int((ps + keep) * VOICE_SR)])
                    last = pe - keep
                    removed.append((pe - keep, (pe - ps) - DUB_BREATH))
            parts.append(src[int(last * VOICE_SR): int(b * VOICE_SR)])
            if removed:
                seg = np.concatenate(parts)
                done.append(f"breaths cut by {sum(r for _, r in removed):.2f} s")
        if start + len(seg) / VOICE_SR > end_by:
            start = max(line_start[blk[0]] - DUB_EARLY, prev_end + DUB_ROOM, 0.0)
            if start < line_start[blk[0]] - 0.005:
                done.append(f"{line_start[blk[0]] - start:.2f} s early")
        factor = 1.0
        room = end_by - start
        if room <= 0.3:
            fail(f"take line {k + 1} has {room:.2f} s of room (its source line starts at {start:.2f} s, and the next "
                 f"line or the clip's end comes at {end_by + (DUB_ROOM if k + 1 < len(blocks) else 0.3):.2f} s): "
                 "check voice_offset and the clip's length")
        if len(seg) / VOICE_SR > room:
            factor = (len(seg) / VOICE_SR) / (room - 0.02)  # 0.02 s spare: atempo's length is not exact
            if factor > DUB_FAST:
                fail(f"take line {k + 1} ({lines[blk[0]].splitlines()[0].rstrip('.。')}...) is "
                     f"{len(seg) / VOICE_SR:.2f} s, with {room:.2f} s of room: it would have to be {factor:.2f}x as "
                     f"fast (at most {DUB_FAST}x). Shorten its words in the voice script and make that take again")
            seg = stretch(seg, factor)
            done.append(f"{factor:.2f}x as fast")

        def new_t(x: float) -> float:
            return ((x - a) - sum(r for since, r in removed if x >= since - 1e-9)) / factor

        fade = min(int(0.010 * VOICE_SR), len(seg) // 2)
        ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        seg[:fade] *= ramp
        seg[len(seg) - fade:] *= ramp[::-1]
        for g, s_in, e_in in zip(blk, starts_in, ends_in):
            phrases.append({"text": lines[g].replace("\n", " "), "take": [round(out_t + new_t(s_in), 3),
                                                                           round(out_t + new_t(e_in), 3)]})
            place.append(round(start + new_t(s_in), 3))
            out_spans.append((start + new_t(s_in), start + new_t(e_in)))
        pieces.append((start, seg))
        fitted += [seg, np.zeros(VOICE_SR, dtype=np.float32)]  # one second between lines in the fitted take
        dur = len(seg) / VOICE_SR
        prev_end = start + dur
        report.append(f"line {k + 1:>2} (subtitles {'+'.join(str(g + 1) for g in blk)}): {dur:5.2f} s at "
                      f"{start:5.2f}-{prev_end:5.2f}, room until {end_by:5.2f}" + (f"  [{', '.join(done)}]" if done
                                                                                    else ""))
        out_t += dur + 1.0
    return {"take": take, "pieces": pieces, "spans": out_spans, "phrases": phrases, "place": place,
            "fitted": fitted[:-1], "report": report}


def cmd_dub(settings_path: str, lang: str, take_arg: str, lines_path: str | None, blocks_spec: str | None) -> None:
    """Fit another language's take onto the reel's clip and write it as a settings file of its own (the one-file
    way is a language block with "take" and "take_lines"; build makes it there)."""
    import numpy as np
    cfg, base = load_settings(settings_path)
    validate(cfg, need_voice=True, need_subtitles=True)
    sub = cfg["subtitles"]
    n = len(sub["groups"])
    blk = languages(cfg).get(lang, {})
    if lines_path:
        data = json.loads(Path(lines_path).read_text(encoding="utf-8-sig"))
        data = data.get("subtitles", data) if isinstance(data, dict) else {}
        if lang not in data:
            fail(f'{lines_path} has no lines for "{lang}" (give {{"{lang}": [one line per subtitle line]}})')
        lines = data[lang]
    else:
        if not blk:
            fail(f'the reel has no subtitle lines in "{lang}": add its language block, or give --lines')
        lines = blk["subtitles"]
    if cfg.get("titles"):
        check_titles(cfg, lang, blk)  # the dub's finals carry this language's title words too
    fit = fit_dub(cfg, base, Path(take_arg), lines, blocks_spec or blk.get("take_lines"))
    folder = out_dir(cfg, base) / "dub" / lang
    fitted_path = folder / f"{fit['take'].stem}-fitted.wav"
    write_wav(fitted_path, np.concatenate(fit["fitted"]))
    rel = lambda p: str(p.relative_to(base)) if p.is_relative_to(base) else str(p)  # noqa: E731
    dub = {k: cfg[k] for k in ("clip", "clip_seconds", "music", "music_start", "music_volume", "out_width", "out_fps",
                               "fonts", "subtitle_style", "titles", "title_style", "title_fonts") if k in cfg}
    block = {"subtitles": lines}
    if cfg.get("titles"):
        block["titles"] = blk["titles"]
    dub.update({"name": f"{cfg['name']}-dub", "dub_of": Path(settings_path).name, "dub_take": str(fit["take"]),
                "take": rel(fitted_path.resolve()), "voice": "placed", "place": fit["place"],
                "phrases": fit["phrases"], "out_dir": rel(folder.resolve()),
                "subtitles": {"groups": [[i] for i in range(n)], "lead": sub.get("lead", 0.0),
                              "tail": sub.get("tail", 0.1)},
                "languages": {lang: block}})
    out = Path(settings_path).resolve().with_name(f"{Path(settings_path).stem}-dub-{lang}.json")
    print("\n".join(fit["report"]))
    save_settings(str(out), dub)
    print(f"Next: python reel.py build {out.name} {lang}   (from the settings' folder), then look at a sheet")


# ---- Title words: their own layer over a blank strip ----

def title_list(cfg: dict) -> list[dict]:
    """The title strips: when each lies still ("in", "out"), where ("box": centre x, centre y, width, height, as parts
    of the frame; one box per strip) and its tilt ("angle", degrees clockwise, one per box)."""
    out = []
    for i, t in enumerate(cfg.get("titles") or []):
        if not isinstance(t, dict) or not all(isinstance(t.get(k), (int, float)) for k in ("in", "out")) \
                or not 0 <= t["in"] < t["out"]:
            fail(f'title {i + 1} needs "in" and "out": the seconds its strip lies still, "in" before "out"')
        boxes = t.get("box") or []
        if boxes and isinstance(boxes[0], (int, float)):
            boxes = [boxes]
        if any(not isinstance(b, list) or len(b) != 4 or not all(isinstance(v, (int, float)) for v in b)
               for b in boxes):
            fail(f'title {i + 1}: each "box" is [centre x, centre y, width, height], as parts of the frame (0 to 1)')
        angles = t.get("angle")
        angles = 0.0 if angles is None else angles
        if isinstance(angles, (int, float)):
            angles = [float(angles)] * len(boxes)
        elif isinstance(angles, list) and all(isinstance(x, (int, float)) for x in angles):
            angles = [float(x) for x in angles]
        else:
            fail(f'title {i + 1}: "angle" is the tilt in degrees, one number per box')
        if boxes and len(angles) != len(boxes):
            fail(f'title {i + 1}: one "angle" per box')
        out.append({**t, "box": boxes, "angle": angles, "strips": int(t.get("strips", len(boxes) or 1))})
    return out


def check_titles(cfg: dict, lang: str, blk: dict) -> list[str]:
    """A language's words for each title, checked against the titles' strips."""
    titles = title_list(cfg)
    for i, t in enumerate(titles):
        if not t["box"]:
            fail(f"title {i + 1} has no box yet: run reel.py titles <settings> --write (or set it by hand)")
    words = blk.get("titles")
    if blk.get("old"):
        fail(f'"{lang}" is in the older "subtitles.lines", which has no place for title words: move it into '
             '"languages" as a block with "subtitles" and "titles"')
    if not isinstance(words, list) or len(words) != len(titles) or not all(isinstance(w, str) for w in words):
        fail(f'the "{lang}" block needs "titles": {len(titles)} entries, the words on each title strip in order ("" '
             'leaves a strip blank; "\\n" puts the next words on the next strip of a title made of several)')
    for i, (t, w) in enumerate(zip(titles, words)):
        if len(t["box"]) > 1 and w.strip() and len(w.split("\n")) != len(t["box"]):
            fail(f'{lang}: title {i + 1} has {len(t["box"])} strips, so its words need {len(t["box"])} lines, one per '
                 "strip")
    return words


def ass_time(t: float) -> str:
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360_000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


def ass_text(text: str) -> str:
    return text.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", "\\N")


def ass_head(size: tuple[int, int], font: str, bold: bool, colour: str) -> str:
    w, h = size
    return ("[Script Info]\nScriptType: v4.00+\n"
            f"PlayResX: {w}\nPlayResY: {h}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
            "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
            "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Title,{font},100,{colour},&H000000FF,&H00000000,&H00000000,{-1 if bold else 0},0,0,0,100,100,0,"
            "0,1,0,0,5,0,0,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, "
            "Effect, Text\n")


def ink_box(text: str, font: str, bold: bool, folder: Path) -> tuple[int, int, float, float]:
    """The words' ink at font size 100, drawn once: width, height, and its centre's offset from where it is placed."""
    import numpy as np
    w, h = 4000, 1400
    (folder / "_measure.ass").write_text(
        ass_head((w, h), font, bold, "&H00FFFFFF") + "Dialogue: 0,0:00:00.00,0:00:05.00,Title,,0,0,0,,"
        f"{{\\an5\\pos({w // 2},{h // 2})}}{ass_text(text)}\n", encoding="utf-8")
    try:
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color=c=black:s={w}x{h}:d=1", "-vf",
                            "subtitles=_measure.ass", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                           cwd=folder, capture_output=True, check=True)
    finally:
        (folder / "_measure.ass").unlink(missing_ok=True)
    img = np.frombuffer(r.stdout, np.uint8).reshape(h, w)
    ys, xs = np.nonzero(img > 64)
    if not len(xs):
        fail(f'the font "{font}" draws nothing for "{text}": set a font with these letters in "title_fonts"')
    return (int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1),
            (xs.max() + xs.min()) / 2 - w // 2, (ys.max() + ys.min()) / 2 - h // 2)


def write_titles(cfg: dict, base: Path, lang: str, blk: dict, size: tuple[int, int]) -> Path:
    """One language's title words as their own layer: each title's words fitted to its blank strip, tilted with it,
    on screen only while the strip lies still. The clip itself never carries a letter."""
    words = check_titles(cfg, lang, blk)
    w, h = size
    st = {**DEFAULT_TITLE_STYLE, **cfg.get("title_style", {})}
    fonts = {**DEFAULT_TITLE_FONTS, **cfg.get("title_fonts", {})}
    font = fonts.get(lang, fonts.get(lang.split("-")[0], fonts["default"]))
    bold = st.get("bold", font != "Impact")  # Impact is heavy already; a made-up bold would blur it
    hexc = str(st["colour"]).lstrip("#")
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", hexc):
        fail('"title_style.colour" is a colour like "#222222"')
    alpha = int(round((1 - min(1.0, max(0.0, float(st["opacity"])))) * 255))
    colour = f"&H{alpha:02X}{hexc[4:6].upper()}{hexc[2:4].upper()}{hexc[0:2].upper()}"  # ASS: alpha, blue, green, red
    folder = out_dir(cfg, base) / "subtitles"
    folder.mkdir(parents=True, exist_ok=True)
    fade = int(float(st["fade"]) * 1000)
    events = []
    for t, text in zip(title_list(cfg), words):
        parts = text.split("\n") if len(t["box"]) > 1 else [text]
        for (cx, cy, bw, bh), ang, part in zip(t["box"], t["angle"], parts):
            if not part.strip():
                continue
            iw, ih, dx, dy = ink_box(part, font, bold, folder)
            s = min(bw * w * float(st["width"]) / iw, bh * h * float(st["height"]) / ih)
            a = math.radians(ang)
            px = cx * w - s * (dx * math.cos(a) - dy * math.sin(a))  # the ink's centre on the strip's centre
            py = cy * h - s * (dx * math.sin(a) + dy * math.cos(a))
            events.append(f"Dialogue: 0,{ass_time(t['in'])},{ass_time(t['out'])},Title,,0,0,0,,"
                          f"{{\\an5\\pos({px:.1f},{py:.1f})\\frz{-ang:.2f}\\fs{100 * s:.1f}\\fad({fade},{fade})}}"
                          f"{ass_text(part)}")
    path = folder / f"{cfg['name']}.{lang}.titles.ass"
    path.write_text(ass_head(size, font, bold, colour) + "\n".join(events) + "\n", encoding="utf-8")
    return path


def video_frames(video: Path, t0: float, t1: float, fps: int = 10, width: int = 270):
    import numpy as np
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", str(video)], capture_output=True, text=True, check=True)
    w, h = (int(x) for x in r.stdout.strip().split(",")[:2])
    height = int(round(h * width / w / 2)) * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", str(video), "-vf",
                          f"fps={fps},scale={width}:{height}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, height, width, 3)
    return [t0 + i / fps for i in range(len(frames))], frames


def leaf_mask(rgb, top: float = 0.6):
    """Green paper in the upper part of a frame: a leaf strip in the sky (the sky is blue, the clouds white)."""
    import numpy as np
    x = rgb.astype(np.float32) / 255
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    mx, mn = x.max(-1), x.min(-1)
    d = mx - mn + 1e-6
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    m = (hue > 55) & (hue < 160) & (d / (mx + 1e-6) > 0.15) & (mx > 0.25)
    m[int(m.shape[0] * top):] = False
    return m


def biggest_parts(m, k: int):
    """The k biggest connected parts of a mask, biggest first. Thin gaps (letters on an old strip) are closed first;
    then thin things touching a strip (grass blades, small twirling leaves) are cut off by shrinking the shapes by
    3 pixels, and each part is grown back by as much."""
    import numpy as np

    def grow(x, r):
        for _ in range(r):
            x = x | np.roll(x, 1, 0) | np.roll(x, -1, 0) | np.roll(x, 1, 1) | np.roll(x, -1, 1)
        return x

    def shrink(x, r):
        for _ in range(r):
            x = x & np.roll(x, 1, 0) & np.roll(x, -1, 0) & np.roll(x, 1, 1) & np.roll(x, -1, 1)
        return x

    filled = shrink(grow(m, 1), 1)
    big = shrink(filled, 3)
    h, w = m.shape
    lab = np.zeros(m.shape, np.int32)
    sizes = []
    for y0, x0 in zip(*np.nonzero(big)):
        if lab[y0, x0]:
            continue
        sizes.append(0)
        lab[y0, x0] = len(sizes)
        stack = [(y0, x0)]
        while stack:
            y, x = stack.pop()
            sizes[-1] += 1
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h and 0 <= xx < w and big[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = len(sizes)
                    stack.append((yy, xx))
    order = sorted(range(len(sizes)), key=lambda i: -sizes[i])[:k]
    parts = [grow(lab == i + 1, 3) & filled for i in order]
    return [(p, p.sum() / m.size) for p in parts]


def split_bands(sel, n: int) -> list:
    """Strips that touch or overlap, cut apart across their length where the shape is thinnest (the cream border
    between them is not green)."""
    import numpy as np
    ys, xs = np.nonzero(sel)
    pts = np.stack([xs, ys], 1).astype(np.float64)
    c = pts.mean(0)
    v = np.linalg.eigh(np.cov((pts - c).T))[1][:, 1]
    q = (pts - c) @ np.array([-v[1], v[0]])  # across the strips
    if v[0] < 0:
        q = -q  # so that the first band is the upper one
    lo, hi = np.percentile(q, [1, 99])
    edges = np.arange(lo, hi + 1.0)
    if len(edges) < 3 * n:
        return [sel]
    hist = np.convolve(np.histogram(q, edges)[0], np.ones(3) / 3, "same")
    cuts = []
    for j in range(1, n):
        mid, half = j * len(hist) / n, 0.3 * len(hist) / n
        k = min(range(int(mid - half), int(mid + half) + 1), key=lambda i: hist[min(max(i, 0), len(hist) - 1)])
        cuts.append(edges[min(max(k, 0), len(hist) - 1)])
    bounds = [-np.inf] + cuts + [np.inf]
    bands = []
    for a, b in zip(bounds, bounds[1:]):
        keep = (q >= a) & (q < b)
        band = np.zeros(sel.shape, bool)
        band[ys[keep], xs[keep]] = True
        bands.append(band)
    return bands


def part_box(sel) -> tuple[float, float, float, float, float]:
    """A strip's centre, width and height (parts of the frame) and its tilt (degrees, clockwise)."""
    import numpy as np
    ys, xs = np.nonzero(sel)
    pts = np.stack([xs, ys], 1).astype(np.float64)
    c = pts.mean(0)
    v = np.linalg.eigh(np.cov((pts - c).T))[1][:, 1]
    ang = (math.degrees(math.atan2(v[1], v[0])) + 90) % 180 - 90
    a = math.radians(ang)
    along = np.array([math.cos(a), math.sin(a)])
    across = np.array([-math.sin(a), math.cos(a)])
    u, q = (pts - c) @ along, (pts - c) @ across
    (u0, u1), (q0, q1) = np.percentile(u, [2, 98]), np.percentile(q, [2, 98])
    cc = c + along * (u0 + u1) / 2 + across * (q0 + q1) / 2
    h, w = sel.shape
    return cc[0] / w, cc[1] / h, (u1 - u0) / w, (q1 - q0) / h, ang


def find_still(video: Path, t0: float, t1: float, strips: int):
    """When and where a blank leaf strip (or a title of several strips) lies still between t0 and t1."""
    import numpy as np
    times, frames = video_frames(video, t0, t1)
    seen = []
    for f in frames:
        parts = biggest_parts(leaf_mask(f), strips)
        if strips > 1 and parts and (len(parts) < strips or parts[1][1] < 0.35 * parts[0][1]):
            _, _, bw, bh, _ = part_box(parts[0][0])
            fh, fw = f.shape[:2]
            if bh * fh > 0.36 * bw * fw:  # thick enough to be strips that touch (one strip is about 0.25 as tall as long)
                parts = [(b, b.sum() / b.size) for b in split_bands(parts[0][0], strips)]
        seen.append(None if len(parts) < strips or any(sz < 0.012 for _, sz in parts)
                    else sorted((part_box(p) for p, _ in parts), key=lambda b: b[1]))

    def close(p, q):
        return all(abs(a[0] - b[0]) < 0.008 and abs(a[1] - b[1]) < 0.008 and abs(a[2] - b[2]) < 0.02
                   and abs(a[3] - b[3]) < 0.02 and abs(a[4] - b[4]) < 1.5 for a, b in zip(p, q))

    best, i = None, 0
    while i < len(seen):
        if seen[i] is None:
            i += 1
            continue
        j = i
        while j + 1 < len(seen) and seen[j + 1] is not None and close(seen[j], seen[j + 1]):
            j += 1
        if j - i >= 4 and (best is None or j - i > best[1] - best[0]):
            best = (i, j)
        i = j + 1
    if not best:
        return None
    run = seen[best[0]: best[1] + 1]
    boxes = [[float(np.median([fr[s][v] for fr in run])) for v in range(4)] for s in range(strips)]
    angles = [float(np.median([fr[s][4] for fr in run])) for s in range(strips)]
    return times[best[0]], times[best[1]] + 0.1, boxes, angles


def cmd_titles(settings_path: str, write: bool) -> None:
    """Find where each title's blank strip lies still in the clip: its seconds, box and tilt."""
    cfg, base = load_settings(settings_path)
    validate(cfg)
    titles = title_list(cfg)
    if not titles:
        fail('the settings have no "titles": add one per title with "in" and "out" (the seconds its strip should lie '
             'still, from the beats) and "strips" (2 for a title of two strips), then run titles again')
    clip = base / cfg["clip"]
    length = duration(clip)
    for i, (t, raw) in enumerate(zip(titles, cfg["titles"])):
        t0, t1 = max(0.0, t["in"] - 1.5), min(length, t["out"] + 1.0)
        if t1 - t0 < 0.5:
            print(f"title {i + 1}: its seconds ({t['in']}-{t['out']}) are past the {length:.2f} s clip's end")
            continue
        found = find_still(clip, t0, t1, t["strips"])
        if not found:
            print(f"title {i + 1}: no still leaf strip found between {t0:.1f} and {t1:.1f} s (look at a sheet; set "
                  '"box" and "angle" by hand if the strip is there)')
            continue
        a, b, boxes, angles = found
        new_in = round(a + 0.15, 2)
        new_out = round(length if b >= length - 0.15 else b - 0.1, 2)
        print(f"title {i + 1}: still from {a:.2f} to {b:.2f} s, so its words {new_in}-{new_out} s; " + "; ".join(
            f"strip at {bx[0]:.3f},{bx[1]:.3f} size {bx[2]:.3f}x{bx[3]:.3f} tilt {an:+.1f}"
            for bx, an in zip(boxes, angles)))
        raw.update({"in": new_in, "out": new_out, "box": [[round(v, 4) for v in bx] for bx in boxes],
                    "angle": [round(an, 2) for an in angles]})
    if write:
        save_settings(settings_path, cfg)
    else:
        print('Add --write to save these in "titles"; then look at preview\'s sheet.')


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # a Windows console is not UTF-8: subtitle text in any script must print
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    write = "--write" in sys.argv
    argv = [a for a in sys.argv[1:] if a != "--write"]
    if len(argv) < 2:
        sys.exit(__doc__)
    cmd, arg, rest = argv[0], argv[1], argv[2:]
    if write and cmd not in ("find", "titles"):
        fail("--write belongs to find and titles only")
    most = {"pauses": 0, "space": 1, "beats": 0, "preview": 1, "voice": 0, "place": 0, "srt": 0, "sheet": 1, "find": 0,
            "sync": 0, "titles": 0}
    if cmd in most and len(rest) > most[cmd]:
        fail(f"{cmd} does not take {' '.join(rest)}" + (" (one language at a time)" if cmd == "preview" else ""))
    if cmd == "pauses":
        cmd_pauses(arg)
    elif cmd == "space":
        try:
            gap = float(rest[0]) if rest else 1.5
        except ValueError:
            fail(f"space takes a gap in seconds, like 1.5, not {rest[0]}")
        cmd_space(arg, gap)
    elif cmd == "beats":
        cmd_beats(arg)
    elif cmd == "preview":
        cmd_preview(arg, rest[0] if rest else None)
    elif cmd in ("voice", "place"):  # "place" is the old name of "voice"
        cmd_voice(arg)
    elif cmd == "srt":
        cmd_srt(arg)
    elif cmd == "build":
        cmd_build(arg, rest or ["en"])
    elif cmd == "sheet":
        cmd_sheet(arg, rest[0] if rest else "2")
    elif cmd == "find":
        cmd_find(arg, write)
    elif cmd == "sync":
        cmd_sync(arg)
    elif cmd == "titles":
        cmd_titles(arg, write)
    elif cmd == "dub":
        pos, opts, i = [], {}, 0
        while i < len(rest):
            if rest[i] in ("--lines", "--blocks"):
                if i + 1 >= len(rest):
                    fail(f"{rest[i]} needs a value")
                opts[rest[i]] = rest[i + 1]
                i += 2
            elif rest[i].startswith("--"):
                fail(f"dub does not know {rest[i]} (it takes --lines and --blocks)")
            else:
                pos.append(rest[i])
                i += 1
        if len(pos) != 2:
            fail("dub takes <settings.json> <lang> <take> [--lines lines.json] [--blocks 1+2,3,...]")
        cmd_dub(arg, pos[0], pos[1], opts.get("--lines"), opts.get("--blocks"))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
