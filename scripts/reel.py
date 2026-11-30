"""Assemble a fact reel from your own voice take and a silent Seedance clip: the take laid in whole, subtitles in many
languages, music, the finals.

Your take is the clock. The Seedance prompt gives every beat in the take's own seconds, and the clip gets no voice at
all: Seedance does not keep a voice reference, it speaks it again, slower, and stretches it to fill the clip ("S-so
big"), and the graphics that wait for its voice come late. A silent clip has nothing to stretch, and the take goes on
top in one piece. Everything is driven by one JSON settings file (see reel.example.json); paths in it are relative to
that file. Needs Python 3.10+, numpy, and ffmpeg + ffprobe on the PATH.

Before the clip:
  python reel.py pauses  <audio>                the speech spans of a take (where each phrase starts and ends)
  python reel.py space   <settings.json> [gap]  evens the pause between lines to gap seconds (default 1.5): a spaced
                                                copy of the take becomes the take, the phrase times follow it
  python reel.py beats   <settings.json>        the beat seconds and the SOUND line for the Seedance prompt
After the clip:
  python reel.py preview <settings.json> [lang] your take in whole + subtitles over the clip, and a sheet of frames:
                                                each icon should be on screen while its words are in the subtitle
  python reel.py voice   <settings.json>        the final's voice track: the take in one piece (<name>-voice.wav)
  python reel.py srt     <settings.json>        one SRT per language, timed to the phrases
  python reel.py build   <settings.json> [lang ...]  the finals for each language (default en):
                                                <name>-<lang>-music.mp4 and -nomusic.mp4; it remakes the voice
                                                track and the subtitles first
  python reel.py sheet   <video> [fps]          a contact sheet of any video (default 2 frames a second)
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
DEFAULT_STYLE = ("Fontsize=15,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BackColour=&H80202020,"
                 "BorderStyle=1,Outline=1.6,Shadow=0.8,MarginV=16")
DEFAULT_FONTS = {"default": "Segoe UI", "zh-Hans": "Microsoft YaHei", "ja": "Yu Gothic", "ko": "Malgun Gothic"}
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
        if not sub or "groups" not in sub or "lines" not in sub:
            fail('the settings need "subtitles" with "groups" and "lines"')
        if not sub["lines"]:
            fail('"subtitles.lines" has no language yet: add at least one, for example "en"')
        for g in sub["groups"]:
            if not g or any(not 0 <= i < len(cfg["phrases"]) for i in g):
                fail(f"subtitle group {g} points to a phrase that does not exist (phrases are counted from 0)")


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


def cmd_voice(settings_path: str) -> None:
    """The final's voice track, as long as the clip: the take in one piece, or (old clips) the phrases moved."""
    import numpy as np
    cfg, base = load_settings(settings_path)
    validate(cfg, need_voice=True)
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
        first = cfg["phrases"][0]["take"][0]
        last_end = cfg["phrases"][-1]["take"][1] + off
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
        shift = int(round(off * VOICE_SR))
        dst = np.concatenate([np.zeros(shift, dtype=np.float32), src]) if shift >= 0 else src[-shift:].copy()
        if shift < 0:
            dst[:fade] *= ramp
        dst = np.concatenate([dst[:n], np.zeros(max(0, n - len(dst)), dtype=np.float32)])
        dst[-fade:] *= ramp[::-1]
        print(f"the take in one piece, {'from' if off >= 0 else 'cut at'} {abs(off):.2f} s, "
              f"its last word ending at {last_end:.2f} s of the {length:.2f} s clip")
        write_wav(voice_path(cfg, base), dst)
        return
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
    write_wav(voice_path(cfg, base), dst)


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


def cmd_srt(settings_path: str) -> None:
    cfg, base = load_settings(settings_path)
    validate(cfg, need_voice=True, need_subtitles=True)
    sub = cfg["subtitles"]
    groups = sub["groups"]
    at = phrase_starts(cfg)
    hold = sub.get("hold_last_to") or duration(base / cfg["clip"])  # by default the last line stays to the clip's end
    times = []
    for gi, g in enumerate(groups):
        last = cfg["phrases"][g[-1]]
        start = at[g[0]] - sub.get("lead", 0.0)  # lead: seconds a line shows before its first phrase
        end = at[g[-1]] + (last["take"][1] - last["take"][0]) + sub.get("tail", 0.1)
        if gi == len(groups) - 1:
            end = max(end, hold)
        times.append((max(0.0, start), end))
    out = out_dir(cfg, base) / "subtitles"
    out.mkdir(parents=True, exist_ok=True)
    for lang, lines in sub["lines"].items():
        if len(lines) != len(groups):
            fail(f"{lang}: {len(lines)} lines for {len(groups)} groups")
        skip = set(sub.get("skip", {}).get(lang, []))
        kept = [(a, b, text) for gi, ((a, b), text) in enumerate(zip(times, lines)) if gi not in skip]
        blocks = []
        for n, (a, b, text) in enumerate(kept, 1):
            if n < len(kept):  # never two lines on screen at once
                b = min(b, kept[n][0] - 0.01)
            blocks.append(f"{n}\n{stamp(a)} --> {stamp(b)}\n{text}\n")
        n = len(kept)
        path = out / f"{cfg['name']}.{lang}.srt"
        path.write_text("\n".join(blocks), encoding="utf-8")
        print(path.name, n, "lines")


def render(cfg: dict, base: Path, lang: str, out: Path, music: bool, quick: bool = False) -> None:
    """The clip with the voice track (and the music), the subtitles of one language burned in."""
    clip = (base / cfg["clip"]).resolve()
    voice = voice_path(cfg, base).resolve()
    subs = (out_dir(cfg, base) / "subtitles").resolve()
    srt = subs / f"{cfg['name']}.{lang}.srt"
    if not voice.is_file():
        fail(f"no voice track at {voice}: run voice first")
    if not srt.is_file():
        fail(f"no subtitles at {srt}: run srt first (and check that \"{lang}\" is a key in \"lines\")")
    shutil.copyfile(srt, subs / "_build.srt")  # a plain name, so the subtitles filter needs no escaping
    try:
        _render(cfg, base, lang, out, music, quick, clip, voice, subs)
    finally:
        (subs / "_build.srt").unlink(missing_ok=True)


def _render(cfg: dict, base: Path, lang: str, out: Path, music: bool, quick: bool, clip: Path, voice: Path,
            subs: Path) -> None:
    fonts = {**DEFAULT_FONTS, **cfg.get("fonts", {})}
    if lang not in fonts and lang.split("-")[0] in ("zh", "ja", "ko", "th", "ar", "hi", "fa", "ur", "bn"):
        print(f'note: no font set for "{lang}", using {fonts["default"]}; add a font for its letters to "fonts"')
    style = f"Fontname={fonts.get(lang, fonts['default'])}," + cfg.get("subtitle_style", DEFAULT_STYLE)
    # Optional delivery settings: an even frame rate (Seedance draws 24 frames a second on a 60 fps grid) and a
    # bigger width for platforms that prefer 1080 px; the subtitles are drawn after the scaling, so they stay sharp.
    pre = []
    if cfg.get("out_fps"):
        pre.append(f"fps={cfg['out_fps']}")
    if cfg.get("out_width") and not quick:
        pre.append(f"scale={int(cfg['out_width'])}:-2:flags=lanczos")
    vf = ",".join(pre + [f"subtitles=_build.srt:force_style='{style}'"])  # run inside the subtitles folder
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
    """The finals for each language given: the voice track and the subtitles are made again first, so a changed
    voice_offset or line always reaches the finals."""
    cfg, base = load_settings(settings_path)
    validate(cfg, need_voice=True, need_subtitles=True)
    for lang in langs:
        if lang not in cfg["subtitles"]["lines"]:
            fail(f'"{lang}" is not a language in "subtitles.lines" (there: {", ".join(cfg["subtitles"]["lines"])})')
    if cfg.get("music"):
        duration(base / cfg["music"])  # fails now, before any render, when the music file is missing
    cmd_voice(settings_path)
    cmd_srt(settings_path)
    dest = out_dir(cfg, base).resolve()
    for lang in langs:
        render(cfg, base, lang, dest / f"{cfg['name']}-{lang}-nomusic.mp4", music=False)
        if cfg.get("music"):
            render(cfg, base, lang, dest / f"{cfg['name']}-{lang}-music.mp4", music=True)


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
    """Your take in whole and one language's subtitles over the clip, quickly, and a sheet of its frames."""
    cfg, base = load_settings(settings_path)
    validate(cfg, need_voice=True, need_subtitles=True)
    langs = list(cfg["subtitles"]["lines"])
    lang = lang or ("en" if "en" in langs else langs[0])
    cmd_voice(settings_path)
    cmd_srt(settings_path)
    out = out_dir(cfg, base).resolve() / "preview" / f"{cfg['name']}-preview-{lang}.mp4"
    render(cfg, base, lang, out, music=False, quick=True)
    cmd_sheet(str(out), "2", 360)
    print("Look at the sheet: each icon or title should come in while its words are in the subtitle, and be gone when "
          "the next line starts. If every graphic is late or early by the same amount, set \"voice_offset\" to that "
          "many seconds (plus moves the voice later) and run preview again. If one graphic is off, fix that beat in "
          "the prompt and make the clip again.")


def main() -> None:
    write = "--write" in sys.argv
    argv = [a for a in sys.argv[1:] if a != "--write"]
    if len(argv) < 2:
        sys.exit(__doc__)
    cmd, arg, rest = argv[0], argv[1], argv[2:]
    if write and cmd != "find":
        fail("--write belongs to find only")
    most = {"pauses": 0, "space": 1, "beats": 0, "preview": 1, "voice": 0, "place": 0, "srt": 0, "sheet": 1, "find": 0,
            "sync": 0}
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
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
