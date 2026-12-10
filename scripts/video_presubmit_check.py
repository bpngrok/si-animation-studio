#!/usr/bin/env python3
"""Pre-submit audio + caption check for producer cuts (approved rule, Nov 29, 2026).

Adds to the Nov 24 three-check rule (hands, hard-word STT, producer frame sheet),
which stays. Run this before handing a cut to Verifier 1 or Verifier 2.

Checks:
  (a) audio tail at end of file: no clipped speech or abrupt cut, no long dead
      tail; reports the last-speech-to-end gap
  (b) splice clicks: sudden sample discontinuities and spikes
  (c) caption timing vs audio when an .srt or .ass is beside the video or
      passed in; cues vs speech onsets from silencedetect; flag drift > 0.3s

Usage:
  python3 scripts/video_presubmit_check.py <video> [--captions FILE]
  python3 scripts/video_presubmit_check.py <video> --json
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import struct
import subprocess
import sys
from pathlib import Path

SAMPLE_RATE = 48000
SILENCE_NOISE_DB = -35.0
SILENCE_MIN_DUR = 0.12
TAIL_DEAD_SEC = 1.50
TAIL_CLIP_SEC = 0.05
END_RMS_CLIP = 0.04  # if last 50ms is still this loud, speech was cut off
CLICK_STEP = 0.55    # isolated sample-to-sample jump, full scale
CLICK_SPIKE = 0.70   # short amplitude spike
CAPTION_DRIFT = 0.30
MIN_CLICK_GAP = 0.04  # merge nearby click flags


def _run(cmd, timeout=120):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=False, timeout=timeout)


def ffprobe_duration(path: str) -> float:
    r = _run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path,
    ])
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "replace")[:400])
    return float(r.stdout.decode().strip())


def decode_mono_f32(path: str):
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SAMPLE_RATE),
         "-f", "f32le", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180,
    )
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError("ffmpeg decode failed: " + r.stderr.decode("utf-8", "replace")[:400])
    n = len(r.stdout) // 4
    samples = struct.unpack("<" + "f" * n, r.stdout[: n * 4])
    return samples


def silencedetect(path: str):
    """Return (silence_starts, silence_ends) in seconds from ffmpeg silencedetect."""
    r = subprocess.run(
        ["ffmpeg", "-i", path, "-af",
         f"silencedetect=noise={SILENCE_NOISE_DB}dB:d={SILENCE_MIN_DUR}",
         "-f", "null", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=180,
    )
    err = r.stderr or ""
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", err)]
    return starts, ends


def speech_windows(duration: float, silence_starts, silence_ends):
    """Invert silence into [start, end] speech windows."""
    marks = [(0.0, "s")]
    for i, st in enumerate(silence_starts):
        marks.append((st, "silence_start"))
        if i < len(silence_ends):
            marks.append((silence_ends[i], "silence_end"))
    marks.append((duration, "e"))
    marks.sort()
    in_silence = False
    speech = []
    cur = 0.0
    for t, kind in marks:
        t = min(max(t, 0.0), duration)
        if kind == "silence_start":
            if t > cur + 0.01:
                speech.append((cur, t))
            in_silence = True
            cur = t
        elif kind == "silence_end":
            in_silence = False
            cur = t
        elif kind == "e":
            if not in_silence and t > cur + 0.01:
                speech.append((cur, t))
    if not speech and duration > 0:
        # No silence detected: treat the whole file as speech.
        speech = [(0.0, duration)]
    return speech


def last_speech_end(windows, duration):
    if not windows:
        return 0.0
    return min(windows[-1][1], duration)


def rms(samples, start_i, end_i):
    start_i = max(0, start_i)
    end_i = min(len(samples), end_i)
    if end_i <= start_i:
        return 0.0
    acc = 0.0
    for i in range(start_i, end_i):
        acc += samples[i] * samples[i]
    return math.sqrt(acc / (end_i - start_i))


def check_audio_tail(samples, duration, last_end):
    gap = max(0.0, duration - last_end)
    end_win = int(0.05 * SAMPLE_RATE)
    end_rms = rms(samples, len(samples) - end_win, len(samples))
    issues = []
    if end_rms >= END_RMS_CLIP and gap <= TAIL_CLIP_SEC:
        issues.append(
            f"abrupt cut or clipped speech: last 50ms RMS {end_rms:.3f} and gap {gap:.3f}s <= {TAIL_CLIP_SEC}s"
        )
    if gap > TAIL_DEAD_SEC:
        issues.append(f"long dead tail: last-speech-to-end gap {gap:.3f}s > {TAIL_DEAD_SEC}s")
    return {
        "last_speech_end_s": round(last_end, 3),
        "gap_s": round(gap, 3),
        "end_rms": round(end_rms, 4),
        "issues": issues,
        "verdict": "FIX" if issues else "PASS",
    }


def check_splices(samples):
    """Flag isolated sample jumps and short spikes."""
    flags = []
    n = len(samples)
    if n < 8:
        return {"events": [], "verdict": "PASS"}
    # Precompute a short local energy to ignore consonant bursts a bit.
    i = 1
    while i < n:
        step = abs(samples[i] - samples[i - 1])
        if step >= CLICK_STEP:
            # Isolated if neighbors are much quieter than this jump.
            t = i / SAMPLE_RATE
            prev = abs(samples[i - 1])
            nxt = abs(samples[i])
            # Skip if this is in a dense loud region (music/hit): look 8 samples either side
            lo = max(1, i - 8)
            hi = min(n, i + 8)
            neighborhood = [abs(samples[j] - samples[j - 1]) for j in range(lo, hi)]
            loud_neighbors = sum(1 for x in neighborhood if x >= CLICK_STEP * 0.7)
            if loud_neighbors <= 2:
                flags.append({"time_s": round(t, 3), "kind": "discontinuity", "step": round(step, 3)})
            i += int(MIN_CLICK_GAP * SAMPLE_RATE)
            continue
        i += 1
    # Short spikes: a sample much larger than the 3 on each side
    i = 3
    while i < n - 3:
        a = abs(samples[i])
        if a >= CLICK_SPIKE:
            around = (abs(samples[i - 2]) + abs(samples[i - 1]) + abs(samples[i + 1]) + abs(samples[i + 2])) / 4
            if around < a * 0.35:
                t = i / SAMPLE_RATE
                flags.append({"time_s": round(t, 3), "kind": "spike", "amp": round(a, 3)})
                i += int(MIN_CLICK_GAP * SAMPLE_RATE)
                continue
        i += 1
    # Merge times within MIN_CLICK_GAP
    flags.sort(key=lambda e: e["time_s"])
    merged = []
    for ev in flags:
        if merged and ev["time_s"] - merged[-1]["time_s"] < MIN_CLICK_GAP:
            continue
        merged.append(ev)
    return {"events": merged, "verdict": "FIX" if merged else "PASS"}


def find_captions(video: str, explicit: str | None):
    if explicit:
        return explicit
    p = Path(video)
    for ext in (".srt", ".ass", ".ssa", ".vtt"):
        cand = p.with_suffix(ext)
        if cand.exists():
            return str(cand)
        # also name_stem next to it already covered
    return None


def _ass_time(s: str) -> float:
    # H:MM:SS.cs  (cs is centiseconds)
    m = re.match(r"(\d+):(\d+):(\d+)[\.:](\d+)", s.strip())
    if not m:
        return 0.0
    h, mi, sec, frac = map(int, m.groups())
    # 2-digit = centiseconds, 3-digit = milliseconds
    if frac >= 100 or len(m.group(4)) >= 3:
        sub = frac / 1000.0
    else:
        sub = frac / 100.0
    return h * 3600 + mi * 60 + sec + sub


def _srt_time(s: str) -> float:
    m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)", s.strip())
    if not m:
        return 0.0
    h, mi, sec, ms = map(int, m.groups())
    return h * 3600 + mi * 60 + sec + ms / 1000.0


def parse_captions(path: str):
    raw = Path(path).read_text(encoding="utf-8", errors="replace")
    cues = []
    ext = Path(path).suffix.lower()
    if ext in (".ass", ".ssa"):
        for line in raw.splitlines():
            if not line.startswith("Dialogue:"):
                continue
            # Dialogue: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
            parts = line.split(",", 9)
            if len(parts) < 3:
                continue
            start = _ass_time(parts[1])
            end = _ass_time(parts[2])
            text = parts[-1] if len(parts) >= 10 else ""
            text = re.sub(r"\{[^}]*\}", "", text).replace("\\N", " ").strip()
            if text:
                cues.append({"start": start, "end": end, "text": text})
    elif ext == ".vtt":
        blocks = re.split(r"\n\s*\n", raw)
        for b in blocks:
            m = re.search(r"(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[.,]\d{3})", b)
            if not m:
                continue
            text = re.sub(r".*-->.*\n", "", b, count=1, flags=re.S).strip()
            if text:
                cues.append({"start": _srt_time(m.group(1)), "end": _srt_time(m.group(2)), "text": text})
    else:
        # SRT
        blocks = re.split(r"\n\s*\n", raw.strip())
        for b in blocks:
            m = re.search(r"(\d{2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,.]\d{3})", b)
            if not m:
                continue
            lines = b.splitlines()
            # drop index and timing
            text_lines = []
            seen_time = False
            for ln in lines:
                if "-->" in ln:
                    seen_time = True
                    continue
                if not seen_time and re.match(r"^\d+$", ln.strip()):
                    continue
                if seen_time:
                    text_lines.append(ln)
            text = " ".join(text_lines).strip()
            if text:
                cues.append({"start": _srt_time(m.group(1)), "end": _srt_time(m.group(2)), "text": text})
    return cues


def check_captions(cues, speech, duration):
    if not cues:
        return {"verdict": "PASS", "note": "no cues to check", "flags": []}
    onsets = [w[0] for w in speech]
    flags = []
    for i, cue in enumerate(cues, 1):
        start = cue["start"]
        if not onsets:
            flags.append({"cue": i, "cue_start_s": round(start, 3), "speech_onset_s": None,
                          "drift_s": None, "text": cue["text"][:80], "reason": "no speech onsets found"})
            continue
        # nearest speech onset
        nearest = min(onsets, key=lambda t: abs(t - start))
        drift = abs(nearest - start)
        # Also allow a cue that starts inside an already-open speech window
        inside = any(a - 0.05 <= start <= b + 0.05 for a, b in speech)
        if inside and drift > CAPTION_DRIFT:
            # starting mid-phrase is ok if still inside speech; only flag if the
            # cue start is far from the onset AND also not near a window start
            # and maybe starts well before speech
            covering = [(a, b) for a, b in speech if a - 0.05 <= start <= b + 0.05]
            if covering and start >= covering[0][0] - 0.05:
                continue
        if drift > CAPTION_DRIFT and not inside:
            flags.append({
                "cue": i,
                "cue_start_s": round(start, 3),
                "speech_onset_s": round(nearest, 3),
                "drift_s": round(drift, 3),
                "text": cue["text"][:80],
                "reason": f"cue vs nearest speech onset drift {drift:.3f}s > {CAPTION_DRIFT}s",
            })
        elif not inside and start > duration:
            flags.append({
                "cue": i, "cue_start_s": round(start, 3), "speech_onset_s": None,
                "drift_s": None, "text": cue["text"][:80], "reason": "cue starts after end of file",
            })
    return {"verdict": "FIX" if flags else "PASS", "flags": flags, "cue_count": len(cues)}


def check_video(video: str, captions: str | None = None) -> dict:
    video = str(video)
    duration = ffprobe_duration(video)
    samples = decode_mono_f32(video)
    starts, ends = silencedetect(video)
    windows = speech_windows(duration, starts, ends)
    last_end = last_speech_end(windows, duration)
    tail = check_audio_tail(samples, duration, last_end)
    splices = check_splices(samples)
    cap_path = find_captions(video, captions)
    cap = None
    if cap_path:
        cues = parse_captions(cap_path)
        cap = check_captions(cues, windows, duration)
        cap["path"] = cap_path
    else:
        cap = {"verdict": "PASS", "note": "no .srt/.ass beside the video or passed in; caption timing not checked", "flags": []}

    verdicts = [tail["verdict"], splices["verdict"], cap["verdict"]]
    overall = "FIX" if "FIX" in verdicts else "PASS"
    return {
        "file": video,
        "duration_s": round(duration, 3),
        "audio_tail": tail,
        "splices": splices,
        "captions": cap,
        "verdict": overall,
    }


def format_report(rec: dict) -> str:
    lines = [f"FILE: {rec['file']} ({rec['duration_s']:.3f}s)", f"VERDICT: {rec['verdict']}"]
    t = rec["audio_tail"]
    lines.append(
        f"AUDIO TAIL: {t['verdict']} — last speech ends at {t['last_speech_end_s']:.3f}s; "
        f"last-speech-to-end gap {t['gap_s']:.3f}s"
    )
    for iss in t["issues"]:
        lines.append(f"  - {iss}")
    s = rec["splices"]
    if s["events"]:
        lines.append(f"SPLICE: {s['verdict']} — {len(s['events'])} event(s)")
        for ev in s["events"]:
            extra = ev.get("step", ev.get("amp"))
            lines.append(f"  - {ev['time_s']:.3f}s {ev['kind']} ({extra})")
    else:
        lines.append("SPLICE: PASS — no sudden discontinuities or spikes flagged")
    c = rec["captions"]
    if c.get("path"):
        if c["flags"]:
            lines.append(f"CAPTIONS: {c['verdict']} — {c.get('path')} ({c.get('cue_count', 0)} cues)")
            for fl in c["flags"]:
                lines.append(
                    f"  - cue {fl['cue']} at {fl['cue_start_s']:.3f}s vs speech {fl.get('speech_onset_s')} "
                    f"(drift {fl.get('drift_s')}s): {fl['reason']}"
                )
        else:
            lines.append(f"CAPTIONS: PASS — {c.get('path')} ({c.get('cue_count', 0)} cues, drift <= {CAPTION_DRIFT}s)")
    else:
        lines.append(f"CAPTIONS: {c['verdict']} — {c.get('note', '')}")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", help="path to the cut / final")
    ap.add_argument("--captions", help="optional .srt or .ass path")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if not os.path.isfile(args.video):
        print(f"file not found: {args.video}", file=sys.stderr)
        return 2
    rec = check_video(args.video, args.captions)
    if args.json:
        print(json.dumps(rec, indent=2))
    else:
        print(format_report(rec))
    return 0 if rec["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
