#!/usr/bin/env python3
"""video_self_check.py v1 (2026-12-02): automatable part of rules/VIDEO-SELF-CHECK_v1.md.
Runs on a COPY-safe, read-only basis (never edits the video). Needs ffmpeg + ffprobe.
Checks: container/stream sanity, loudness (EBU R128 integrated LUFS, LRA, true peak), clipping (peak sample + clipped-run count),
tail silence, black frames, frozen frames, caption spelling/sync (if .srt/.ass sits beside it), and runs the existing
scripts/video_presubmit_check.py (audio tail, splice clicks, caption-vs-speech drift).
NOT automated (needs eyes/ears: see the .md): lip-sync, prop/hand continuity, character identity.
Usage: video_self_check.py VIDEO [--captions FILE] [--words /path/wordlist.txt] [--lufs-target -16] [--json] [--log-render START END EPISODE]
Exit: 0 PASS (only INFO/WARN), 1 FIX (a FAIL), 2 tool error."""
import argparse, json, re, subprocess, sys, shutil
from pathlib import Path

def run(cmd, timeout=600):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

def probe(v):
    r = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", v])
    return json.loads(r.stdout or "{}")

def loudness(v):
    r = run(["ffmpeg", "-nostats", "-hide_banner", "-i", v, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    t = r.stderr
    sm = t[t.rfind("Summary:"):] if "Summary:" in t else ""
    g = lambda pat: (re.search(pat, sm) or [None, None])[1]
    return {"integrated_lufs": float(g(r"I:\s+(-?[\d.]+) LUFS") or "nan"), "lra": float(g(r"LRA:\s+(-?[\d.]+) LU") or "nan"),
            "true_peak_dbtp": float(g(r"Peak:\s+(-?[\d.]+) dBFS") or "nan")}

def clipping(v):
    r = run(["ffmpeg", "-nostats", "-hide_banner", "-i", v, "-vn", "-af", "astats=metadata=0:reset=0", "-f", "null", "-"])
    t = r.stderr
    ov = t[t.rfind("Overall"):] if "Overall" in t else t
    peak = re.search(r"Peak level dB:\s+(-?[\d.inf]+)", ov)
    flat = re.search(r"Flat factor:\s+([\d.]+)", ov)
    peakcount = re.search(r"Peak count:\s+(\d+)", ov)
    return {"peak_db": float(peak.group(1)) if peak and peak.group(1) not in ("-inf", "inf") else None,
            "flat_factor": float(flat.group(1)) if flat else None, "peak_count": int(peakcount.group(1)) if peakcount else None}

def tail_silence(v, dur):
    r = run(["ffmpeg", "-nostats", "-hide_banner", "-i", v, "-vn", "-af", "silencedetect=n=-45dB:d=0.3", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    tail = None
    if starts and (len(starts) > len(ends) or abs(ends[-1] - dur) <= 0.15):
        tail = round(dur - starts[-1], 2)
    return {"tail_silence_s": tail, "n_silences": len(starts)}

def video_events(v):
    r = run(["ffmpeg", "-nostats", "-hide_banner", "-i", v, "-an", "-vf", "blackdetect=d=0.2:pic_th=0.98,freezedetect=n=-60dB:d=1.0", "-f", "null", "-"])
    t = r.stderr
    black = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", t)]
    fs = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", t)]
    fd = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", t)]
    return {"black": black, "freeze": list(zip(fs, fd))}

def parse_caps(path):
    txt = Path(path).read_text(errors="replace")
    cues = []
    if path.lower().endswith(".srt"):
        for m in re.finditer(r"(\d+):(\d+):(\d+)[,.](\d+) --> (\d+):(\d+):(\d+)[,.](\d+)\s*\n(.*?)(?:\n\n|\Z)", txt, re.S):
            g = m.groups()
            s = int(g[0]) * 3600 + int(g[1]) * 60 + int(g[2]) + int(g[3]) / 1000
            e = int(g[4]) * 3600 + int(g[5]) * 60 + int(g[6]) + int(g[7]) / 1000
            cues.append((s, e, re.sub(r"\s+", " ", g[8]).strip()))
    else:
        for m in re.finditer(r"^Dialogue:\s*\d+,(\d+):(\d+):([\d.]+),(\d+):(\d+):([\d.]+),[^,]*,[^,]*,\d+,\d+,\d+,[^,]*,(.*)$", txt, re.M):
            g = m.groups()
            s = int(g[0]) * 3600 + int(g[1]) * 60 + float(g[2]); e = int(g[3]) * 3600 + int(g[4]) * 60 + float(g[5])
            cues.append((s, e, re.sub(r"\{[^}]*\}", "", g[6]).replace("\\N", " ").strip()))
    return cues

def caption_checks(cues, dur, words):
    out = {"n_cues": len(cues), "issues": []}
    prev_e = 0
    for i, (s, e, t) in enumerate(cues):
        if e <= s: out["issues"].append(f"cue {i+1}: end <= start")
        if s < prev_e - 0.01: out["issues"].append(f"cue {i+1}: overlaps previous at {s:.2f}s")
        if e - s < 0.35: out["issues"].append(f"cue {i+1}: shown {e-s:.2f}s (<0.35s)")
        if e > dur + 0.25: out["issues"].append(f"cue {i+1}: ends {e:.2f}s after video end {dur:.2f}s")
        cps = len(t) / max(e - s, 0.01)
        if cps > 21: out["issues"].append(f"cue {i+1}: {cps:.0f} chars/s (hard to read)")
        if re.search(r"\s{2,}|\b(\w+)\s+\1\b", t, re.I): out["issues"].append(f"cue {i+1}: doubled word/space: '{t[:40]}'")
        prev_e = e
    if words:
        ws = {w.strip().lower() for w in Path(words).read_text().split() if w.strip()}
        bad = sorted({w for _, _, t in cues for w in re.findall(r"[A-Za-z']+", t) if w.lower() not in ws and len(w) > 3})
        out["not_in_wordlist"] = bad[:40]
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--captions"); ap.add_argument("--words")
    ap.add_argument("--sfx-music", action="store_true", help="music/SFX short with no speech: splice-click FIX becomes WARN")
    ap.add_argument("--lufs-target", type=float, default=-16.0); ap.add_argument("--json", action="store_true")
    ap.add_argument("--log-render", nargs=3, metavar=("START_PT", "END_PT", "EPISODE"))
    a = ap.parse_args()
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")): print("ffmpeg/ffprobe missing"); return 2
    v = a.video
    P = probe(v); fmt = P.get("format", {}); dur = float(fmt.get("duration", 0) or 0)
    vs = [s for s in P.get("streams", []) if s["codec_type"] == "video"]; au = [s for s in P.get("streams", []) if s["codec_type"] == "audio"]
    R = {"file": v, "duration_s": round(dur, 2), "checks": []}
    def add(name, status, detail): R["checks"].append({"check": name, "status": status, "detail": detail})
    if not vs: add("video stream", "FAIL", "none")
    else:
        s = vs[0]; add("video stream", "INFO", f"{s.get('width')}x{s.get('height')} {s.get('codec_name')} {s.get('r_frame_rate')} fps")
    if not au: add("audio stream", "FAIL", "none")
    else:
        d0 = float(au[0].get("duration", dur) or dur); dv = float(vs[0].get("duration", dur) or dur) if vs else dur
        add("A/V duration match", "PASS" if abs(d0 - dv) <= 0.15 else "FAIL", f"audio {d0:.2f}s vs video {dv:.2f}s")
        L = loudness(v); add("loudness", "PASS" if abs(L["integrated_lufs"] - a.lufs_target) <= 3 else "WARN",
                             f"{L['integrated_lufs']} LUFS (target {a.lufs_target}+/-3), LRA {L['lra']}, true peak {L['true_peak_dbtp']} dBTP")
        add("true peak", "PASS" if L["true_peak_dbtp"] <= -1.0 else ("WARN" if L["true_peak_dbtp"] <= 0 else "FAIL"), f"{L['true_peak_dbtp']} dBTP (want <= -1.0)")
        C = clipping(v); add("clipping", "PASS" if (C["flat_factor"] or 0) < 3 else "FAIL", f"flat factor {C['flat_factor']}, peak db {C['peak_db']}")
        T = tail_silence(v, dur)
        add("audio tail", "PASS" if (T["tail_silence_s"] or 0) <= 1.5 else "FAIL", f"silent tail {T['tail_silence_s'] if T['tail_silence_s'] is not None else 0}s (<=1.5s)")
    E = video_events(v)
    add("black frames", "PASS" if not E["black"] else "WARN", f"{E['black']}" if E["black"] else "none >=0.2s")
    long_freeze = [x for x in E["freeze"] if x[1] >= 1.5]
    add("frozen frames", "PASS" if not long_freeze else "WARN", f"{long_freeze}" if long_freeze else "none >=1.5s (short holds are normal for Ken Burns/still-hold)")
    caps = a.captions
    if not caps:
        for ext in (".srt", ".ass"):
            c = Path(v).with_suffix(ext)
            if c.exists(): caps = str(c); break
    if caps:
        cues = parse_caps(caps); C2 = caption_checks(cues, dur, a.words)
        add("caption format/timing", "PASS" if not C2["issues"] else "WARN", f"{C2['n_cues']} cues; " + ("; ".join(C2["issues"][:6]) if C2["issues"] else "no issues"))
        if "not_in_wordlist" in C2: add("caption spelling", "WARN" if C2["not_in_wordlist"] else "PASS", f"not in wordlist: {C2['not_in_wordlist'][:15]}")
        else: add("caption spelling", "MANUAL", "no --words list given: read captions against the script/LOCKED_TEXTS")
    else: add("captions", "MANUAL", "no .srt/.ass beside the video and none passed")
    pre = Path(__file__).resolve().parent / "video_presubmit_check.py"  # sibling script in this repo
    if pre.exists():
        r = run(["python3", str(pre), v] + (["--captions", caps] if caps else []), timeout=300)
        out = r.stdout
        parts = {k: re.search(rf"^{k}: (\w+)(.*)$", out, re.M) for k in ("AUDIO TAIL", "SPLICE", "CAPTIONS")}
        for k, m in parts.items():
            if not m: continue
            st, rest = m.group(1), m.group(2)[:110]
            if st == "FIX" and k == "SPLICE" and a.sfx_music:
                add(f"presubmit {k.lower()}", "WARN", f"{rest.strip(' —-')} (detector may be noisy on music/SFX shorts; --sfx-music downgrades it. Listen at the flagged times, esp. at cuts)")
            else:
                add(f"presubmit {k.lower()}", "FAIL" if st == "FIX" else "PASS", rest.strip(" —-"))
        if not any(parts.values()): add("existing presubmit", "WARN", "could not parse output")
    add("lip-sync", "MANUAL", "character video: sample frame sheet at every speech onset (see VIDEO-SELF-CHECK_v1.md section 4)")
    add("frame continuity (props/hands/identity)", "MANUAL", "producer frame sheet every 1s around cuts")
    if a.log_render:
        add("render time log", "INFO", f"append to <series>/RENDER-LOG.md: {a.log_render[2]} | {a.log_render[0]} -> {a.log_render[1]} PT | {Path(v).name}")
    else: add("render time log", "MANUAL", "Owner rule 2026-10-20: log start/end/duration PT + episode + output name in RENDER-LOG.md (pass --log-render START END EPISODE to print the line)")
    fails = [c for c in R["checks"] if c["status"] == "FAIL"]
    R["verdict"] = "FIX" if fails else "PASS (manual items remain)"
    if a.json: print(json.dumps(R, indent=1))
    else:
        print(f"SELF-CHECK {Path(v).name}  {dur:.1f}s")
        for c in R["checks"]: print(f"  [{c['status']:6}] {c['check']}: {c['detail']}")
        print("VERDICT:", R["verdict"])
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
