#!/usr/bin/env python3
"""precheck_build_v1.py - automatic pre-check to run on every build BEFORE Verifier 1.

Usage:
  precheck_build_v1.py BUILD_DIR_OR_MP4 [--caption FILE] [--script FILE ...]
                       [--extra FILE_OR_DIR ...] [--out DIR] [--no-claims-strict]

Given a build folder (or one mp4 plus its caption/script files) it flags:
  * TTS voice rate outside 0%..+10%, or any `atempo`, in commands/logs/SSML/configs
  * X caption over 280 characters (X weighting: CJK/emoji count 2)
  * caption that does not end with "Made with SI", or that contains the word "AI"
  * banned-claim phrases in caption / script / subtitles / YT description
  * mp4: size <= 16 MiB, integrated loudness -15 LUFS +-1, true peak <= -1 dBTP,
    LRA >= 3 LU, 0 decode errors
Output: PASS / FLAG / INFO / SKIP lines on stdout, plus <video-stem>.PRECHECK.md in --out
(default: next to the build). Never overwrites: if the .md exists, _2, _3... is appended.
Read-only on its inputs; never deletes anything. Exit code 1 if anything is FLAGged.
"""
import argparse, json, os, re, subprocess, sys, unicodedata, datetime

MAX_BYTES = 16 * 1024 * 1024
LUFS_TARGET, LUFS_TOL = -15.0, 1.0
TP_MAX, LRA_MIN, CAPTION_MAX = -1.0, 3.0, 280
RATE_MIN, RATE_MAX = 0.0, 10.0

# Banned-claim phrases: health and guarantee claims that captions and scripts must not make.
BANNED = [
    r"99\s?% of people", r"\b99\s?%", r"commodity brokers?", r"plant birth certificates?",
    r"birth certificates?", r"DNA[ -]?fingerprint(ed|ing)?", r"DNA\b.{0,20}fingerprint",
    r"\bcures?\b", r"\bcured\b", r"\btreat(s|ed|ing|ment)?\b", r"\bprevent(s|ed|ing|ion)?\b",
    r"\bguarantee(d|s)?\b", r"as little as 20 minutes", r"lock(s|ed)? in peak phytonutrients",
    r"safe, pure,? and effective", r"more powerful", r"health benefits?", r"world'?s best",
    r"highest standards", r"maximum effectiveness", r"50 times more vitamin C",
    r"no more, no less", r"peak potency", r"100\s?% label claim", r"clinically (proven|tested)",
    r"boosts? (your )?immun", r"heal(s|ing)?\b",
]
# Some words are claims in supplement posts but ordinary in cooking (a "sweet treat"): reported
# as FLAG everywhere; the human decides. Context is printed with every hit.

TEXT_EXT = {".txt", ".md", ".srt", ".vtt", ".ass", ".json", ".ssml", ".xml", ".sh", ".py",
            ".log", ".cfg", ".conf", ".yaml", ".yml", ".csv", ".ini", ".toml"}
SKIP_DIRS = {"frames", "node_modules", ".git", "__pycache__"}

out_lines = []
flags = 0

def emit(kind, check, msg):
    global flags
    if kind == "FLAG":
        flags += 1
    line = f"{kind:4} {check}: {msg}"
    out_lines.append(line)
    print(line)

# ---------- X caption weighting (twitter-text v3 config, simplified) ----------
LIGHT = [(0, 4351), (8192, 8205), (8208, 8223), (8242, 8247)]
ZERO_W = {0x200D, 0xFE0E, 0xFE0F} | set(range(0x1F3FB, 0x1F400)) | set(range(0xE0020, 0xE0080))
def x_len(s):
    s = unicodedata.normalize("NFC", s)
    n, prev_emoji = 0, False
    s = re.sub(r"https?://\S+", "x" * 23, s)
    for ch in s:
        cp = ord(ch)
        if cp in ZERO_W or (prev_emoji and unicodedata.category(ch) == "Mn"):
            continue
        light = any(a <= cp <= b for a, b in LIGHT)
        n += 1 if light else 2
        prev_emoji = cp >= 0x1F000 or 0x2600 <= cp <= 0x27BF
    return n

def x_len_zwj(s):
    # collapse ZWJ emoji sequences to their first emoji before weighting
    s = re.sub("[\u200d][\U0001F000-\U0001FFFF\u2600-\u27BF]", "", s)
    return x_len(s)

# ---------- file discovery ----------
def walk(root):
    if os.path.isfile(root):
        yield root; return
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not d.startswith("venv") and not d.startswith(".venv")]
        for f in fns:
            yield os.path.join(dp, f)

def read_text(p):
    try:
        if os.path.getsize(p) > 5_000_000:
            return None
        with open(p, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None

def is_caption(p):
    b = os.path.basename(p).lower()
    return b.endswith(".txt") and ("caption" in b) and "yt-desc" not in b
def is_script(p):
    b = os.path.basename(p).lower()
    return ("script" in b and os.path.splitext(b)[1] in {".md", ".txt"}) or os.path.splitext(b)[1] in {".srt", ".vtt", ".ass"}
def is_desc(p):
    return "yt-desc" in os.path.basename(p).lower() or "description" in os.path.basename(p).lower()

def latest(paths):
    def ver(p):
        m = re.findall(r"_v(\d+)", os.path.basename(p)); return (int(m[-1]) if m else 0, os.path.getmtime(p))
    return sorted(paths, key=ver)[-1] if paths else None

# ---------- checks ----------
RATE_PATTERNS = [
    re.compile(r"""rate\s*=\s*["']?([+-]?\d+(?:\.\d+)?)\s*%""", re.I),          # SSML / python kw
    re.compile(r"""["']rate["']\s*:\s*["']?([+-]?\d+(?:\.\d+)?)\s*%""", re.I),  # json
    re.compile(r"""--rate[= ]["']?([+-]?\d+(?:\.\d+)?)%""", re.I),               # edge-tts CLI
    re.compile(r"""([+-]?\d+(?:\.\d+)?)\s*%\s*(?:voice\s*)?rate""", re.I),       # prose "+14% rate"
    re.compile(r"""rate\s+(?:of\s+)?([+-]\d+(?:\.\d+)?)\s*%""", re.I),           # "rate +14%"
]
RATE_WORDS = re.compile(r"""prosody[^>]*rate\s*=\s*["'](x-slow|slow|medium|fast|x-fast)["']""", re.I)
ATEMPO = re.compile(r"\batempo\b", re.I)
NEG_CONTEXT = re.compile(r"\b(no|without|never|zero|0x|none|not used|banned)\b[^\n]{0,25}atempo|atempo[^\n]{0,15}\b(none|not used|banned|0 hits|absent)\b", re.I)

def check_rates(files):
    hits, at = [], []
    for p in files:
        if os.path.splitext(p)[1].lower() not in TEXT_EXT: continue
        t = read_text(p)
        if not t: continue
        for i, line in enumerate(t.splitlines(), 1):
            for rp in RATE_PATTERNS:
                for m in rp.finditer(line):
                    try: v = float(m.group(1))
                    except ValueError: continue
                    hits.append((p, i, v, line.strip()[:160]))
            for m in RATE_WORDS.finditer(line):
                w = m.group(1).lower()
                if w != "medium" and w != "fast":
                    hits.append((p, i, -99.0, line.strip()[:160]))
            if ATEMPO.search(line):
                at.append((p, i, bool(NEG_CONTEXT.search(line)), line.strip()[:160]))
    if not files:
        emit("SKIP", "voice-rate", "no build text files supplied (mp4 only); pass the build folder to check rate/atempo")
        return
    seen = set(); bad = 0
    for p, i, v, l in hits:
        key = (p, i, v)
        if key in seen: continue
        seen.add(key)
        if not (RATE_MIN <= v <= RATE_MAX):
            bad += 1
            emit("FLAG", "voice-rate", f"{v:+g}% outside 0..+10% at {p}:{i}: {l}")
    if hits and not bad:
        vals = sorted({v for _, _, v, _ in hits})
        emit("PASS", "voice-rate", f"{len(seen)} rate setting(s) found, all within 0..+10% ({', '.join(f'{v:+g}%' for v in vals)})")
    elif not hits:
        emit("INFO", "voice-rate", "no TTS rate setting found in the build text files (cannot confirm the rate)")
    real = [a for a in at if not a[2]]
    for p, i, _, l in real:
        emit("FLAG", "atempo", f"atempo used at {p}:{i}: {l}")
    if not real:
        emit("PASS", "atempo", "no atempo in build commands/logs/SSML" + (f" ({len(at)} negated mention(s) ignored)" if at else ""))

def check_caption(cap):
    if not cap:
        emit("SKIP", "caption", "no caption file found/supplied"); return
    t = read_text(cap) or ""
    body = t.strip()
    n = x_len_zwj(body)
    emit("PASS" if n <= CAPTION_MAX else "FLAG", "caption-length", f"{n} X-weighted chars ({len(body)} code points), limit {CAPTION_MAX} [{os.path.basename(cap)}]")
    emit("PASS" if body.endswith("Made with SI") else "FLAG", "caption-ending",
         "ends with 'Made with SI'" if body.endswith("Made with SI") else f"does not end with 'Made with SI' (ends: {body[-40:]!r})")
    ai = [m.start() for m in re.finditer(r"(?<![A-Za-z])(AI|A\.I\.)(?![A-Za-z])", body)]
    emit("FLAG" if ai else "PASS", "caption-no-AI", f"'AI' appears {len(ai)}x: " + "; ".join(repr(body[max(0,a-25):a+25]) for a in ai) if ai else "no 'AI' word")

def check_banned(files):
    if not files:
        emit("SKIP", "banned-claims", "no caption/script/subtitle/description text supplied"); return
    n = 0
    for p in files:
        t = read_text(p) or ""
        for pat in BANNED:
            for m in re.finditer(pat, t, re.I):
                n += 1
                ctx = t[max(0, m.start()-30): m.end()+30].replace("\n", " ")
                emit("FLAG", "banned-claims", f"'{m.group(0)}' in {os.path.basename(p)}: ...{ctx}...")
    if not n:
        emit("PASS", "banned-claims", f"0 hits for {len(BANNED)} patterns in {len(files)} file(s): {', '.join(os.path.basename(f) for f in files)}")
    # also: no 'AI' in spoken/visible script text
    for p in files:
        if p in files and not is_caption(p):
            t = read_text(p) or ""
            if re.search(r"(?<![A-Za-z])(AI|A\.I\.)(?![A-Za-z])", t):
                emit("FLAG", "script-no-AI", f"'AI' word in {os.path.basename(p)}")

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def check_media(mp4):
    sz = os.path.getsize(mp4)
    emit("PASS" if sz <= MAX_BYTES else "FLAG", "size", f"{sz} bytes = {sz/1048576:.2f} MiB (limit 16 MiB)")
    pr = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,codec_name",
              "-of", "json", mp4])
    try:
        info = json.loads(pr.stdout); dur = float(info["format"]["duration"])
        streams = ",".join(f"{s['codec_type']}:{s['codec_name']}" for s in info.get("streams", []))
        emit("INFO", "probe", f"duration {dur:.2f}s, streams {streams}")
        has_audio = any(s["codec_type"] == "audio" for s in info.get("streams", []))
    except Exception as e:
        emit("FLAG", "probe", f"ffprobe failed: {pr.stderr.strip()[:200] or e}"); return
    dec = run(["ffmpeg", "-nostdin", "-hide_banner", "-v", "error",
               "-i", mp4, "-map", "0", "-f", "null", "-"])
    errs = [l for l in dec.stderr.splitlines() if l.strip()]
    emit("PASS" if not errs and dec.returncode == 0 else "FLAG", "decode-errors",
         f"{len(errs)} decode error line(s)" + (f": {errs[0][:160]}" if errs else ""))
    if not has_audio:
        emit("FLAG", "loudness", "no audio stream"); return
    lo = run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", mp4, "-map", "0:a:0",
              "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = lo.stderr; summ = s[s.rfind("Summary:"):] if "Summary:" in s else ""
    def grab(lbl):
        m = re.search(lbl + r":\s*(-?[\d.]+|-inf)", summ)
        return float(m.group(1)) if m and m.group(1) != "-inf" else None
    I, LRA, TP = grab(r"\bI"), grab(r"LRA"), grab(r"Peak")
    if I is None:
        emit("FLAG", "loudness", "could not measure (ebur128 summary missing)"); return
    emit("PASS" if abs(I - LUFS_TARGET) <= LUFS_TOL else "FLAG", "loudness", f"{I:.1f} LUFS (target -15 +-1)")
    emit("PASS" if TP is not None and TP <= TP_MAX else "FLAG", "true-peak", f"{TP} dBTP (must be <= -1.0)")
    emit("PASS" if LRA is not None and LRA >= LRA_MIN else "FLAG", "LRA", f"{LRA} LU (must be >= 3)")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target"); ap.add_argument("--caption"); ap.add_argument("--script", action="append", default=[])
    ap.add_argument("--extra", action="append", default=[], help="more files/dirs to scan for rate/atempo")
    ap.add_argument("--out"); a = ap.parse_args()
    tgt = os.path.abspath(a.target)
    if not os.path.exists(tgt): sys.exit(f"not found: {tgt}")
    build = tgt if os.path.isdir(tgt) else None
    files = list(walk(build)) if build else []
    for e in a.extra: files += list(walk(os.path.abspath(e)))
    if os.path.isfile(tgt): mp4 = tgt
    else:
        mp4s = [f for f in files if f.lower().endswith(".mp4") and "_preview" not in f]
        mp4 = latest([f for f in mp4s if os.path.dirname(f) == build] or mp4s)
    cap = a.caption or latest([f for f in files if is_caption(f)])
    scripts = a.script or [f for f in files if is_script(f)]
    descs = [f for f in files if is_desc(f)]
    claim_files = [f for f in dict.fromkeys(([cap] if cap else []) + scripts + descs + a.script) if f]
    rate_files = [f for f in files if f not in (mp4,)] + [os.path.abspath(s) for s in a.script]
    print(f"precheck_build_v1  target={tgt}\n  mp4={mp4}\n  caption={cap}\n  scripts/descs={claim_files}")
    check_caption(cap)
    check_banned(claim_files)
    check_rates(rate_files)
    if mp4: check_media(mp4)
    else: emit("SKIP", "media", "no mp4 found")
    verdict = "FLAG" if flags else "PASS"
    print(f"RESULT {verdict} ({flags} flag(s))")
    outdir = os.path.abspath(a.out) if a.out else (build or os.path.dirname(tgt))
    os.makedirs(outdir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(mp4 or tgt))[0]
    md = os.path.join(outdir, f"{stem}.PRECHECK.md"); k = 2
    while os.path.exists(md):
        md = os.path.join(outdir, f"{stem}.PRECHECK_{k}.md"); k += 1
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M %Z").strip()
    with open(md, "x", encoding="utf-8") as fh:
        fh.write(f"# PRECHECK {verdict}: {stem}\n\nRun {now} PT by precheck_build_v1.py (pre-Verifier-1 auto-check; not a replacement for Verifier 1's QA, STT or visual review).\n\n"
                 f"- Target: `{tgt}`\n- Video: `{mp4}`\n- Caption: `{cap}`\n- Claim-scanned text: {', '.join('`'+os.path.basename(f)+'`' for f in claim_files) or 'none'}\n\n"
                 f"**Result: {verdict}** ({flags} flag(s))\n\n```\n" + "\n".join(out_lines) + "\n```\n")
    print(f"wrote {md}")
    sys.exit(1 if flags else 0)

if __name__ == "__main__":
    main()
