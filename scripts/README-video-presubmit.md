# Video pre-submit audio + caption check

`scripts/video_presubmit_check.py` is the automatic gate producers run before submitting a cut to Verifier 1 or Verifier 2.

This **adds to** the owner's Nov 24 three-check rule (hands sweep, hard-word STT / listen-check, producer frame sheet). The three checks stay. This does not replace them.

```
python3 scripts/video_presubmit_check.py <video>
python3 scripts/video_presubmit_check.py <video> --captions path/to/file.ass
python3 scripts/video_presubmit_check.py <video> --json
```

If an `.srt` or `.ass` sits next to the video (same stem), it is picked up automatically.

Checks:
- (a) Audio tail: reports the last-speech-to-end gap. FIX if speech is still loud at EOF (clipped / abrupt cut) or if the silent tail is longer than 1.5s.
- (b) Splice clicks: sudden sample discontinuities and short spikes, with timestamps.
- (c) Caption timing: cue starts vs speech onsets from ffmpeg silencedetect. FIX if drift is greater than 0.3s (and the cue is not already inside a speech window).

Output is PASS or FIX with timestamps. A FIX is not a submit.

Standing checklists that include this rule: `rules/KITCHEN-QA-GATES_v1.md` item 15 and `rules/VIDEO-SELF-CHECK_v1.md`.
