"""Assemble a fact reel: the voice take on the clip's clock, subtitles in many languages, music, the finals.

Seedance re-speaks a voice reference at its own pace and times its graphics to that, so the original take is cut into
phrases and each phrase is placed where the clip speaks it. Everything is driven by one JSON settings file (see
reel.example.json); paths in it are relative to that file. Needs Python 3.10+, numpy, and ffmpeg + ffprobe on the PATH.

  python reel.py pauses <audio>            speech spans of a take or a clip (where to cut the phrases)
  python reel.py find   <settings.json>    where the clip speaks each phrase; suggests "place" (add --write to save it)
  python reel.py place  <settings.json>    builds the placed voice track (<name>-voice-placed.wav)
  python reel.py sync   <settings.json>    proves the placed voice is on the clip's clock (lag per 3 s window)
  python reel.py srt    <settings.json>    one SRT per language, timed to the placed phrases
  python reel.py build  <settings.json> <lang>   the finals: <name>-<lang>-music.mp4 and -nomusic.mp4
  python reel.py sheet  <video> [fps]      a contact sheet of frames (default 2 frames a second)
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ENV_SR = 8000          # sample rate for loudness envelopes
VOICE_SR = 48000       # sample rate of the placed voice track
PAD = 100              # envelope frames (1 s) of silence added around the clip, so edges and cut-off phrases match
GAP = 0.15             # the shortest pause kept between two placed phrases, s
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


def validate(cfg: dict, need_place: bool = False, need_subtitles: bool = False) -> None:
    for key in ("name", "take", "clip", "phrases"):
        if key not in cfg:
            fail(f'the settings need "{key}"')
    if not re.fullmatch(r"[A-Za-z0-9._ -]+", cfg["name"]):
        fail('"name" may hold only letters, digits, spaces, dots, dashes and underscores')
    for i, ph in enumerate(cfg["phrases"]):
        a, b = ph.get("take", [0, 0])
        if not 0 <= a < b:
            fail(f'phrase {i} ("{ph.get("text", "")}"): its "take" span must be [start, end] with 0 <= start < end')
    if need_place:
        if "place" not in cfg:
            fail('no "place" yet: run "find <settings> --write" first, then check the suggested times')
        if len(cfg["place"]) != len(cfg["phrases"]):
            fail(f'"place" has {len(cfg["place"])} times for {len(cfg["phrases"])} phrases')
    if need_subtitles:
        sub = cfg.get("subtitles")
        if not sub or "groups" not in sub or "lines" not in sub:
            fail('the settings need "subtitles" with "groups" and "lines"')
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


def cmd_find(settings_path: str, write: bool) -> None:
    import numpy as np
    cfg, base = load_settings(settings_path)
    validate(cfg)
    take, clip = envelope(base / cfg["take"]), padded(envelope(base / cfg["clip"]))
    length = duration(base / cfg["clip"])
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
        Path(settings_path).write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
        print("written to", settings_path, "(the file is rewritten with 2-space indents)")


def placed_path(cfg: dict, base: Path) -> Path:
    return base / cfg.get("out_dir", ".") / f"{cfg['name']}-voice-placed.wav"


def cmd_place(settings_path: str) -> None:
    import numpy as np
    cfg, base = load_settings(settings_path)
    validate(cfg, need_place=True)
    src = decode(base / cfg["take"], VOICE_SR)
    length = duration(base / cfg["clip"])
    dst = np.zeros(int(length * VOICE_SR), dtype=np.float32)
    fade = int(0.010 * VOICE_SR)
    ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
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
    out = placed_path(cfg, base)
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(VOICE_SR), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_s16le", str(out)], input=dst.tobytes(), check=True)
    print("wrote", out)


def cmd_sync(settings_path: str) -> None:
    import numpy as np
    cfg, base = load_settings(settings_path)
    validate(cfg, need_place=True)
    voice_path = placed_path(cfg, base)
    if not voice_path.is_file():
        fail(f"no placed voice at {voice_path}: run place first")
    clip, voice = padded(envelope(base / cfg["clip"])), envelope(voice_path)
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


def stamp(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def cmd_srt(settings_path: str) -> None:
    cfg, base = load_settings(settings_path)
    validate(cfg, need_place=True, need_subtitles=True)
    sub = cfg["subtitles"]
    groups = sub["groups"]
    times = []
    for gi, g in enumerate(groups):
        last = cfg["phrases"][g[-1]]
        start = cfg["place"][g[0]] + sub.get("lead", 0.0)
        end = cfg["place"][g[-1]] + (last["take"][1] - last["take"][0]) + sub.get("tail", 0.1)
        if gi == len(groups) - 1 and sub.get("hold_last_to"):
            end = max(end, sub["hold_last_to"])
        times.append((max(0.0, start), end))
    out = base / cfg.get("out_dir", ".") / "subtitles"
    out.mkdir(parents=True, exist_ok=True)
    for lang, lines in sub["lines"].items():
        if len(lines) != len(groups):
            fail(f"{lang}: {len(lines)} lines for {len(groups)} groups")
        skip = set(sub.get("skip", {}).get(lang, []))
        blocks, n = [], 0
        for gi, ((a, b), text) in enumerate(zip(times, lines)):
            if gi in skip:
                continue
            n += 1
            blocks.append(f"{n}\n{stamp(a)} --> {stamp(b)}\n{text}\n")
        path = out / f"{cfg['name']}.{lang}.srt"
        path.write_text("\n".join(blocks), encoding="utf-8")
        print(path.name, n, "lines")


def cmd_build(settings_path: str, lang: str) -> None:
    cfg, base = load_settings(settings_path)
    validate(cfg, need_place=True)
    clip = (base / cfg["clip"]).resolve()
    voice = placed_path(cfg, base).resolve()
    subs = (base / cfg.get("out_dir", ".") / "subtitles").resolve()
    out_dir = (base / cfg.get("out_dir", ".")).resolve()
    srt = subs / f"{cfg['name']}.{lang}.srt"
    if not voice.is_file():
        fail(f"no placed voice at {voice}: run place first")
    if not srt.is_file():
        fail(f"no subtitles at {srt}: run srt first (and check that \"{lang}\" is a key in \"lines\")")
    shutil.copyfile(srt, subs / "_build.srt")  # a plain name, so the subtitles filter needs no escaping
    fonts = {**DEFAULT_FONTS, **cfg.get("fonts", {})}
    if lang not in fonts and lang.split("-")[0] in ("zh", "ja", "ko", "th", "ar", "hi", "fa", "ur", "bn"):
        print(f'note: no font set for "{lang}", using {fonts["default"]}; add a font for its letters to "fonts"')
    style = f"Fontname={fonts.get(lang, fonts['default'])}," + cfg.get("subtitle_style", DEFAULT_STYLE)
    # Optional delivery settings: an even frame rate (Seedance draws 24 frames a second on a 60 fps grid) and a
    # bigger width for platforms that prefer 1080 px; the subtitles are drawn after the scaling, so they stay sharp.
    pre = []
    if cfg.get("out_fps"):
        pre.append(f"fps={cfg['out_fps']}")
    if cfg.get("out_width"):
        pre.append(f"scale={int(cfg['out_width'])}:-2:flags=lanczos")
    vf = ",".join(pre + [f"subtitles=_build.srt:force_style='{style}'"])  # run inside the subtitles folder
    d = duration(clip)
    enc = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    plain = out_dir / f"{cfg['name']}-{lang}-nomusic.mp4"
    fc = f"[1:a]apad,atrim=duration={d:.3f}[vo];[0:v]{vf}[v]"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(clip), "-i", str(voice),
                        "-filter_complex", fc, "-map", "[v]", "-map", "[vo]", *enc, str(plain)],
                       cwd=subs, capture_output=True, text=True)
    print(plain.name, "ok" if r.returncode == 0 else r.stderr[-800:])
    if cfg.get("music"):
        music = (base / cfg["music"]).resolve()
        m0, vol = cfg.get("music_start", 0.0), cfg.get("music_volume", 0.3)
        loop = []
        if duration(music) < m0 + d:
            print(f"note: the music is shorter than music_start + the clip ({m0 + d:.1f} s); it is looped")
            loop = ["-stream_loop", "-1"]
        withm = out_dir / f"{cfg['name']}-{lang}-music.mp4"
        fc = (f"[2:a]apad,atrim=duration={d:.3f}[vo];"
              f"[1:a]atrim=start={m0}:duration={d:.3f},asetpts=PTS-STARTPTS,volume={vol},"
              f"afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.0, d - 2):.3f}:d=2[m];"
              f"[vo][m]amix=inputs=2:duration=first:normalize=0[a];[0:v]{vf}[v]")
        r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(clip), *loop,
                            "-i", str(music), "-i", str(voice), "-filter_complex", fc,
                            "-map", "[v]", "-map", "[a]", *enc, str(withm)], cwd=subs, capture_output=True, text=True)
        print(withm.name, "ok" if r.returncode == 0 else r.stderr[-800:])
    (subs / "_build.srt").unlink(missing_ok=True)


def cmd_sheet(video: str, fps: str = "2") -> None:
    v = Path(video).resolve()
    n = max(1, int(duration(v) * float(fps)))
    cols = 7
    rows = (n + cols - 1) // cols
    out = v.with_name(v.stem + "-sheet.png")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(v), "-vf",
                    f"fps={fps},scale=278:-1,tile={cols}x{rows}", "-frames:v", "1", str(out)], check=True)
    print("wrote", out, f"({cols} frames a row, {1 / float(fps):g} s apart)")


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd, arg = sys.argv[1], sys.argv[2]
    if cmd == "pauses":
        cmd_pauses(arg)
    elif cmd == "find":
        cmd_find(arg, "--write" in sys.argv)
    elif cmd == "place":
        cmd_place(arg)
    elif cmd == "sync":
        cmd_sync(arg)
    elif cmd == "srt":
        cmd_srt(arg)
    elif cmd == "build":
        cmd_build(arg, sys.argv[3] if len(sys.argv) > 3 else "en")
    elif cmd == "sheet":
        cmd_sheet(arg, sys.argv[3] if len(sys.argv) > 3 else "2")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
