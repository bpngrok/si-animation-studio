# Kitchen QA gates (from EP37 verifier FIX) — apply to EP38–EP45

Lessons from the 2026-11-24 EP37 pre-check. Follow these before spending I2V and before any cut is called final or handed to Verifier 2 or Verifier 1.

1. **Loudness.** Mix from a clean pre-limiter wav (`mix_*_pre.wav`). `loudnorm` linear mode can miss the target when LRA is high — use a chain that actually lands, then verify **after AAC** with ebur128: about **−15 LUFS**, **TP ≤ −1.5 dBTP**. If the limited wav itself hits 0 dBFS, do not encode it. Do not treat a quiet integrated level as a reason to raise a limiter that will clip.

2. **Script = mix.** Do not shorten a scripted line to fit a short mouth window. Extend or retake the talking shot so the native mouth covers the full line. STT (or a careful listen) of hard words on each take **before** any video render. Place VO only on a continuous speaking window.

3. **Mouths.** Build a mouth-frame grid for every talking shot. A closed mouth mid-line is a fail. Re-generate the clip or pick a different window. Native mouths only; no stretch, no atempo, no generator audio.

4. **Complete the step on screen.** Every lift, drop, handoff, ladle, grate, and mill must start and finish in the picture. Prefer first-to-last-frame I2V for those actions. Do not cut while the food is still in the air, and do not jump to a finished plate. Pasta going into the pot must be released; pasta going into the sauce must be lifted from the pot first.

5. **Tool identity.** If tongs become a spoon (or any tool morphs mid-shot), reject and regenerate. Sweep every frame.

6. **Hands / producer check.** Sweep every frame for fingers in shot, extra digits, or morphing; crop or regenerate. Build a producer frame sheet and inspect it yourself. One SI video review is not enough. Note all three owner checks (hands, hard-word STT, producer sheet) in the episode QA note.

7. **RENDER-LOG.** Record the **successful** encode that actually wrote the files: true start, end, and duration, status `ok`. Failed attempts stay in the log as FAIL, but must not be the last word when a later run wrote the cut. Log only after the write, with real clock times.

8. **Character continuity.** Kumo is teapot-sized, three soft puffs, teal cap. Mochi has one hair leaf and one chest pocket patch — no extra lower apron leaf. Fix in the still before I2V.

9. **Count every placed item.** If the hero shows N shards (or slices, rosettes, dots), the placement shot must show each of the N items set down, one after another. Do not cut from N-1 in-progress to a finished plate of N. Before locking a garnish clip, step through it at 2 fps and count. If a last-frame still already has the full count, the motion still has to *place* the last piece — a pop-in is a fail.

10. **Utensils must stay consistent across a shot and across the cut into the next shot.** If the hand holds two chopsticks, they stay two chopsticks for the whole take; they must not collapse into a single stick, a spoon, or tongs mid-shot. When joining two clips, the outgoing tool should match the incoming tool, or the cut should happen on a tool-free frame. Sweep the stitch at 2 fps.

11. **Close the mouth when the line ends.** Covering the line is not enough: after the last phoneme, the mouth must return to a closed rest and stay closed. Do not leave a talking shot running 0.4 s past the line with the mouth still open. Trim, freeze a closed-mouth frame, or regenerate so the hold after the line is a rest face.

12. **End card hold (EP38 onward).** "Made with SI" must be fully visible for at least **2.5 s** (not only the old 2.2 s floor). Budget the card first; do not steal from it to tighten the cut.
13. **Runtime (EP38 onward).** Land about **30–40 s**. Prefer a complete action over a mid-flip cut; if the cut is running long, drop a talk beat or tighten a hold, not a finish.
14. **No teal knife flashes.** Do not let a knife, blade, or metal tool pick up a teal/cyan neon glint or change color mid-shot. If a flash appears, crop, recut, or regenerate.

15. **Pre-submit audio and caption check (added Nov 29, 2026, approved rule; this adds to the Nov 24 three-check rule, which stays).** Before handing a cut to Verifier 1 or Verifier 2, run `python3 scripts/video_presubmit_check.py <video>`. It must PASS on (a) the audio tail at end of file (no clipped speech or abrupt cut, no long dead tail; the script reports the last-speech-to-end gap), (b) splice clicks, and (c) caption timing against audio when an `.srt` or `.ass` is beside the video or passed in (flag drift > 0.3s). A FIX is not a submit. The three owner checks (hands, hard-word STT, producer frame sheet) still apply.

