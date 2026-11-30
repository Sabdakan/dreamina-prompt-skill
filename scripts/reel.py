"""Assemble a fact reel: the voice take on the clip's clock, subtitles in many languages, music, the finals.

Seedance re-speaks a voice reference at its own pace and times its graphics to that, so the original take is cut into
phrases and each phrase is placed where the clip speaks it. Everything is driven by one JSON settings file (see
reel.example.json); paths in it are relative to that file. Needs Python 3.10+, numpy, and ffmpeg on the PATH.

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
import subprocess
import sys
from pathlib import Path

ENV_SR = 8000          # sample rate for loudness envelopes
VOICE_SR = 48000       # sample rate of the placed voice track
DEFAULT_STYLE = ("Fontsize=15,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H001A161B,BackColour=&H801A161B,"
                 "BorderStyle=1,Outline=1.6,Shadow=0.8,MarginV=16")
DEFAULT_FONTS = {"default": "Segoe UI", "zh-Hans": "Microsoft YaHei", "ja": "Yu Gothic", "ko": "Malgun Gothic"}


def load_settings(path: str) -> tuple[dict, Path]:
    p = Path(path).resolve()
    return json.loads(p.read_text(encoding="utf-8")), p.parent


def decode(path: Path, sr: int):
    import numpy as np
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


def duration(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def cmd_pauses(audio: str) -> None:
    """Print the speech spans between pauses of 0.12 s or longer (quieter than -38 dB)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio, "-vn", "-af", "silencedetect=n=-38dB:d=0.12", "-f", "null",
                        "-"], capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    total = duration(Path(audio))
    t = 0.0
    for s, e in zip(starts, ends + [total] * (len(starts) - len(ends))):
        if s > t:
            print(f"speech {t:6.2f} - {s:6.2f}   then a pause of {e - s:.2f} s")
        t = e
    if t < total:
        print(f"speech {t:6.2f} - {total:6.2f}")


def cmd_find(settings_path: str, write: bool) -> None:
    import numpy as np
    cfg, base = load_settings(settings_path)
    take, clip = envelope(base / cfg["take"]), envelope(base / cfg["clip"])
    rows = []
    for ph in cfg["phrases"]:
        a, b = ph["take"]
        p = take[int(a * 100): int(b * 100)]
        p = (p - p.mean()) / (p.std() + 1e-9)
        best, at = -9.0, 0
        for s in range(0, len(clip) - len(p)):
            w = clip[s: s + len(p)]
            r = float(np.dot(p, (w - w.mean()) / (w.std() + 1e-9))) / len(p)
            if r > best:
                best, at = r, s
        rows.append({"text": ph["text"], "a": a, "b": b, "at": at / 100, "match": best})
    # Anchors: confident matches (0.75+) that keep the order. The rest go between their anchors by the anchors' shifts.
    anchors = []
    for i, r in enumerate(rows):
        if r["match"] >= 0.75 and (not anchors or r["at"] > rows[anchors[-1]]["at"]):
            anchors.append(i)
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
        else:
            shift = (rows[(before or after)[0]]["at"] - rows[(before or after)[0]]["a"]) if anchors else 0.0
        place.append(r["a"] + shift)
    length = duration(base / cfg["clip"])
    for i in range(1, len(rows)):  # at least 0.15 s between phrases
        prev = rows[i - 1]
        place[i] = max(place[i], place[i - 1] + (prev["b"] - prev["a"]) + 0.15)
    over = place[-1] + rows[-1]["b"] - rows[-1]["a"] - (length - 0.05)
    if over > 0:
        place[-1] -= over
    print(f"{'phrase':40s} {'take':>6s} {'clip':>6s} {'shift':>6s} match  suggested")
    for r, p in zip(rows, place):
        flag = "" if r["match"] >= 0.75 else "   <- weak match: check it by ear or against the clip's pauses"
        print(f"{r['text'][:40]:40s} {r['a']:6.2f} {r['at']:6.2f} {r['at'] - r['a']:+6.2f} {r['match']:5.2f}  "
              f"{p:6.2f}{flag}")
    if write:
        cfg["place"] = [round(p, 2) for p in place]
        Path(settings_path).write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
        print("written to", settings_path)


def placed_path(cfg: dict, base: Path) -> Path:
    return base / cfg.get("out_dir", ".") / f"{cfg['name']}-voice-placed.wav"


def cmd_place(settings_path: str) -> None:
    import numpy as np
    cfg, base = load_settings(settings_path)
    src = decode(base / cfg["take"], VOICE_SR)
    length = duration(base / cfg["clip"])
    dst = np.zeros(int(length * VOICE_SR), dtype=np.float32)
    fade = int(0.010 * VOICE_SR)
    ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
    last_end = -1.0
    for ph, at in zip(cfg["phrases"], cfg["place"]):
        a, b = ph["take"]
        seg = src[int(a * VOICE_SR): int(b * VOICE_SR)].copy()
        seg[:fade] *= ramp
        seg[-fade:] *= ramp[::-1]
        start = int(at * VOICE_SR)
        if at < last_end:
            sys.exit(f"'{ph['text']}' at {at} s overlaps the phrase before it (ends {last_end:.2f} s)")
        if start + len(seg) > len(dst):
            sys.exit(f"'{ph['text']}' runs past the clip's end")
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
    clip, voice = envelope(base / cfg["clip"]), envelope(placed_path(cfg, base))
    n = min(len(clip), len(voice))
    for w0 in range(0, n - 300, 300):
        v = voice[w0: w0 + 300]
        if v.std() < 1e-4:
            continue
        v = (v - v.mean()) / v.std()
        best, lag = -9.0, 0
        for d in range(-100, 101):
            s = w0 + d
            if s < 0 or s + 300 > n:
                continue
            c = clip[s: s + 300]
            r = float(np.dot(v, (c - c.mean()) / (c.std() + 1e-9))) / 300
            if r > best:
                best, lag = r, d
        ok = "ok" if abs(lag) <= 20 else "CHECK"
        print(f"{w0 / 100:5.1f}-{(w0 + 300) / 100:5.1f} s  lag {lag / 100:+.2f} s  match {best:.2f}  {ok}")


def stamp(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def cmd_srt(settings_path: str) -> None:
    cfg, base = load_settings(settings_path)
    sub = cfg["subtitles"]
    groups = sub["groups"]
    times = []
    for gi, g in enumerate(groups):
        first, last = cfg["phrases"][g[0]], cfg["phrases"][g[-1]]
        start = cfg["place"][g[0]] + sub.get("lead", 0.0)
        end = cfg["place"][g[-1]] + (last["take"][1] - last["take"][0]) + sub.get("tail", 0.1)
        if gi == len(groups) - 1 and sub.get("hold_last_to"):
            end = sub["hold_last_to"]
        times.append((max(0.0, start), end))
    out = base / cfg.get("out_dir", ".") / "subtitles"
    out.mkdir(parents=True, exist_ok=True)
    for lang, lines in sub["lines"].items():
        if len(lines) != len(groups):
            sys.exit(f"{lang}: {len(lines)} lines for {len(groups)} groups")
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
    clip = (base / cfg["clip"]).resolve()
    voice = placed_path(cfg, base).resolve()
    subs = (base / cfg.get("out_dir", ".") / "subtitles").resolve()
    out_dir = (base / cfg.get("out_dir", ".")).resolve()
    fonts = {**DEFAULT_FONTS, **cfg.get("fonts", {})}
    style = f"Fontname={fonts.get(lang, fonts['default'])}," + cfg.get("subtitle_style", DEFAULT_STYLE)
    vf = f"subtitles={cfg['name']}.{lang}.srt:force_style='{style}'"  # run inside the subtitles folder: no path escaping
    d = duration(clip)
    enc = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    plain = out_dir / f"{cfg['name']}-{lang}-nomusic.mp4"
    fc = f"[1:a]apad,atrim=duration={d:.3f}[vo];[0:v]{vf}[v]"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(clip), "-i", str(voice),
                        "-filter_complex", fc, "-map", "[v]", "-map", "[vo]", *enc, str(plain)],
                       cwd=subs, capture_output=True, text=True)
    print(plain.name, "ok" if r.returncode == 0 else r.stderr[-800:])
    if not cfg.get("music"):
        return
    m0, vol = cfg.get("music_start", 0.0), cfg.get("music_volume", 0.3)
    withm = out_dir / f"{cfg['name']}-{lang}-music.mp4"
    fc = (f"[2:a]apad,atrim=duration={d:.3f}[vo];"
          f"[1:a]atrim=start={m0}:duration={d:.3f},asetpts=PTS-STARTPTS,volume={vol},"
          f"afade=t=in:st=0:d=0.5,afade=t=out:st={d - 2:.3f}:d=2[m];"
          f"[vo][m]amix=inputs=2:duration=first:normalize=0[a];[0:v]{vf}[v]")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(clip),
                        "-i", str((base / cfg["music"]).resolve()), "-i", str(voice), "-filter_complex", fc,
                        "-map", "[v]", "-map", "[a]", *enc, str(withm)], cwd=subs, capture_output=True, text=True)
    print(withm.name, "ok" if r.returncode == 0 else r.stderr[-800:])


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
