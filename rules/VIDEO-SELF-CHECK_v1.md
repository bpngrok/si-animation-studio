# Video self-check v1 (2026-12-02). Producers run this BEFORE handing a cut to Verifier 1 or Verifier 2

Approved rule (Dec 2, 2026). It adds to, and does not replace: the owner's Nov 24 three checks (hands sweep, hard-word STT / listen-check, producer frame sheet), `scripts/video_presubmit_check.py`, and `scripts/precheck_build_v1.py` (PRECHECK-RULE_v1.md). Originals are never edited; work on copies.

## 0. Run the automatic part (about 2-10 seconds)
```
python3 scripts/video_self_check.py <final.mp4> [--captions file.srt|.ass] [--words wordlist.txt] [--sfx-music] [--lufs-target -16] [--log-render "START PT" "END PT" "EPISODE"]
```
`--sfx-music` for music/SFX Shorts with no speech: the existing splice-click detector reports many events on the puppy Shorts (26 on EP12, 50 on EP6, 2 on EP2), so under that flag a splice FIX becomes a WARN you listen to at the flagged times. Exit 0 = no FAIL, 1 = FIX, 2 = tool error. Attach the output to the hand-off.

## 1. Audio levels and clipping (automatic)
- Integrated loudness within 3 LU of the target (default -16 LUFS; Shorts masters so far sit near -15 to -14.8); true peak at or below -1.0 dBTP (WARN above -1.0, FAIL above 0); clipping flat factor under 3; no silent tail longer than 1.5 s; last speech not cut off at the end.
- Manual: listen to the first 3 s, every splice, and the last 3 s with headphones. Music must not mask a spoken hard word.

## 2. Caption sync and spelling
- Automatic: cue overlap, cue shown under 0.35 s, over 21 characters/second, end after the video ends, doubled words, drift against speech onsets (existing presubmit), and spelling against a wordlist you pass with `--words` (build it from the script and LOCKED_TEXTS; names and hard words count).
- Manual: read every cue against SCRIPT/LOCKED_TEXTS. Spot-check the first, last and any cue after a cut at 0.5x speed.

## 3. Frame continuity (automatic part + manual)
- Automatic: black frames of 0.2 s or more (WARN) and frozen frames of 1.5 s or more (WARN; short holds are normal for Ken Burns and still-hold shots).
- Manual: producer frame sheet, one frame per second plus the frame before and after every cut: props stay in the same hand, food/state matches the previous shot, background does not switch mid-shot, same character identity (reference image beside the sheet).

## 4. Lip-sync (character video; manual)
- Pull a frame at every speech onset and every plosive (p, b, m) and compare mouth shape to the audio; also the 0.3 s after each line ends. For native-mouth talking shots mark any window where the mouth moves with no audio or audio plays with a closed mouth. Denser sampling (every 0.25 s) in the first and last line.
- Not applicable for music/SFX-only Shorts (state "n/a: no speech").

## 5. Render time log (owner's Oct 20 rule)
Every render: append `EPISODE | start PT | end PT | duration | output file name` to `<series>/RENDER-LOG.md` (the Puppy shop series also keeps `render-log.txt` beside each episode). Use `--log-render` to print the exact line. Costly renders (AI video generation, long assemble) need an edit plan first (section 6).

## 6. Edit plan before costly renders
Use `rules/EDIT-PLAN-TEMPLATE_v1.md`. For talking-head or simple Shorts, send the owner the short plan and wait for their yes before any generation or full render. For series with an approved format (Daily Blossom, puppy Shorts), a one-line plan to Verifier 1 is enough and no extra wait is needed unless the format changes.

## Hand-off block (paste into the submission)
```
SELF-CHECK: <paste video_self_check.py output>
MANUAL: hands sweep [ ]  hard-word listen [ ]  frame sheet [ ]  lip-sync [ ] / n/a  captions read vs script [ ]  render logged [ ]
```

## Test results (2026-12-02)
- Daily Blossom finals (`2026-11-09-db01...azure.mp4`, `2026-12-01-db03_proverb_peach_v1_s0.mp4`): PASS, -15.0 LUFS, -2.0 dBTP.
- Puppy Shorts EP12 master: -14.8 LUFS, -1.8 dBTP, no black or frozen frames, audio tail PASS; splice detector FAIL (26 events) without `--sfx-music`, WARN with it.
- Synthetic bad file (loud tone, 4 s silent tail, black picture, bad captions): FIX; caught the 4.0 s tail, black frames, loudness, 0.2 s cue, 90 chars/s, overrun cue and doubled word.
