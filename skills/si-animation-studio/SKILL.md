---
name: SI animation studio
description: >-
  Use when making an animated short-form episode, action clip, cooking clip,
  explainer, or loop video (3D or flat 2D, movie-style character episodes,
  faceless motion graphics, calm looping posts) with generated video, original
  sound or TTS voices, subtitles, and a verified final mix ready to post on X.
---
# SI animation studio

Make phone-first animated videos that move like a movie, with lips that match the voice, and verify them before anyone posts. You make the video and a caption; the owner posts. Never post for them.

## 0. Before you start
- Read the show's series bible (characters, wardrobe colours, props, canon) and the lessons file. Check the episode folder for the highest existing version and name the new file after it. Never overwrite a finished file: new version, new filename.
- Licenses: voices from a TTS service whose terms allow commercial use; no third-party logos, brands or copyrighted characters; no real faces or real people's likeness; story and characters stay original. No copyrighted music or SFX: use original synthesized or generator-made sound.
- Confirm what the video tool supports now (duration, resolution, reference-image count, start/end frames, native audio) before promising a shot plan. Do not pad a short generation into a "longer film" with loops, freezes or stretched faces.
- Lock each character with a reference sheet on plain grey (close-up, full front, full back; one sheet per costume or age) plus a short acting block (how they move, speak, react) pasted into every prompt. Lock stripe counts, colours, prop states and left/right attachments. Reference sheets support identity; never animate the sheet itself.
- Lock each location: time/weather, materials, geography (doors, windows, props, distances), motivated light directions, palette. Draw blocking, screen direction and eyelines.

## 1. Plan: story, shot list, edit plan
- Write the script and a numbered shot list before generating. Per shot: story purpose, shot size/angle, lens feel, ONE camera move, start state -> action -> end state, exact speaker and line, sound, reference IDs, take/version.
- Hook = something strange plus something normal by 2 s, motion and a caption of 5 words or fewer by 0.3 s. Frame 1 should work as a thumbnail.
- Serialized episodes (~40 s): pay off the last cliffhanger by ~0:08, escalate, turn, open a new question. Rotate cliffhanger types. Write the finale first. Every character wants something on screen; show one clue and let viewers work it out (2+2, not 4).
- Cuts of 1.5-3 s, 3-4 inserts (hands, props), one unusual angle, one deliberate silence before the reveal. Keep the 180-degree rule; write 'facing screen-left/right' into prompts.
- Edit plan before any costly render (many generations, long assemble): one short block with goal, length/format, shot list, audio plan, costly steps with estimated time and retries, cheaper alternative, checks that will run. Get the owner's yes for new formats; an approved series format needs only a one-liner.
- Approve still keyframes (character placed in location) before animating. A wrong still is not fixed by motion.

## 2. Picture: the single-take rule
- If the piece fits in the tool's max clip length (15 s here), make it ONE continuous take. Do not stitch stills or cut-together clips, and do not fix a miss by stitching: fix it by rewording the prompt (shorter, one action per beat, name the missing thing, add it to the negative prompt) and regenerate.
- Longer pieces: chain full continuous takes. Take B is image-to-video from take A's real last frame (extract by index), says 'continuous take, starting exactly on the provided first frame', and restates every identity, scale and light detail. Seam check: compare last frame A vs first frame B, same location, same hero, same scale.
- Always request 720p or better and the target aspect (9:16 phone, 16:9 landscape). Pass character/location references, start frame (and end frame for camera moves).
- Light: name one warm and one cold source plus a rim in every prompt. One named camera move per clip as its own short sentence at the end ('Slow push-in.' or 'Camera locked.'). Lock the camera when a character must hold size.
- Seamless loop: same still as start and end frame, one slow constant move, 'No readable text. No cuts or fades.'; first-vs-last SSIM 0.9 or higher.
- Failure modes: extra limbs ('exactly two arms'), face/costume drift (reuse a frame as reference), spins morph held props, look-alike props blend, logos or fake text creep in ('blank, no writing'), melting hands, unmotivated objects. Paint correct design details into the start frame. Inspect real frames before acting on any automated flag.

## 3. Movie-motion prompt template (use for every action or animation prompt)
Why it works: motion plus cause and effect (not just looks), clear escalation (waves, then boss in the final seconds), and a negative prompt that bans stiffness. Fill every section; copy-paste this:

```
Create an exactly [N]-second, [16:9|9:16], 24fps, [premium flat 2D hand-drawn cel | cinematic 3D | ...] [genre] animation, one continuous take, featuring [HERO] [doing what] against [opposition] before [CLIMAX] during the last [X] seconds.

STYLE: [flat 2D hand-drawn cel animation, no 3D render look, visible linework, flat cel shading, smear frames] (say the unwanted look away up front).

VISUAL IDENTITY: art style, line quality, shading, textures, faces/expressions; EXACT named palette (e.g. sage green, mint cyan, ivory, peach, charcoal); environment details (architecture, foliage, water, particles, light shafts); the one contrast to keep even in action (e.g. cute characters, devastating power).

MAIN CHARACTER: [name], age/build, hair, eyes, costume piece by piece, silhouette. 'Consistent facial features and identical costume throughout, from every angle including behind.' How they fight or move.

SPECIAL ABILITY / MOTION RULE: map each move to a specific physical effect: punches -> compressed shockwaves; palm strikes -> expanding seals; spinning kicks -> curved wind blades; dashes -> colored afterimages and displaced leaves/dust; foot impacts -> ripples; defence -> translucent shields. 'Every effect must follow the direction, velocity and force of the character's actual body movement.' Keep the physical weapon visible beneath any energy.

ENEMIES / CAST: count, design, behaviour ('coordinated waves from several directions'), what they hold.

TIMED SHOT LIST (each shot: seconds, action with cause and effect, lens/camera direction):
SHOT 01 - 0.0-2.0s: [wide, low-angle ... hero action; foreground/midground/background layers; named camera move]
SHOT 02 - 2.0-4.0s: [75mm face close-up, eyes track the threat, then redirect it]
SHOT 03 - 4.0-6.0s: [five attackers, readable silhouettes, real contact, tracking medium-wide]
SHOT 04 - ... brief 'time slows' beat only if it is a deliberate payoff, then 'Instantly return to full speed.'
Last shot(s): CLIMAX: scale locked ('same 8 m scale in every shot'), weight and momentum, hero dodges, counters, boss reacts (armor cracks, drops to a knee).

NEGATIVE PROMPT: photorealism or glossy 3D (match your style), plastic textures, clutter, washed-out colours, permanent energy aura hiding characters, random explosions, disconnected VFX, repetitive attacks, passive enemies, static slideshow, held/frozen poses, prolonged slow motion, meaningless posing, teleportation, floating weapons, duplicated protagonist, inconsistent costume, deformed anatomy, extra limbs, attacks passing through bodies, blood, gore, text, subtitles, logos, watermark.
```
Lessons baked in: flat-2D requests need the 'no 3D render look, hand-drawn cel' line first; split big crowds into named waves with time ranges (e.g. 0-3 s rush, 3-6 s line, 6-10 s flood); pin colours that drift (jacket colour, eye colour, emblem) in both the character block and the negative prompt; write the climax as cause and effect, never 'epic battle'. For a 15-30 s piece with a boss reveal, two takes (A: crowd action, B: boss, from A's last frame) beat one overloaded prompt.

## 3b. Cinematic lessons for dialogue and realistic-look shots
- Reference-first: character sheet, location prompt, then a still keyframe of the character placed in the location. Review the still (identity, anatomy, eyeline, prop state) before any motion. Compare takes side by side for face, wardrobe and light; keep rejected takes with the reason.
- For shots with performance or speech, use seven blocks: Camera (size, height, lens feel, ONE move or locked) / Action (start -> one main action -> end state) / Environment (motivated background motion) / Physics (contact, weight, material) / Audio (speaker and EXACT line, or 'no music') / SFX (original sound and its physical source) / Constraints (only the essentials). If a prompt fails, shorten it instead of piling on detail. A locked camera still needs breathing, cloth and background motion, never a freeze.
- Realistic-look action: give every camera setup a foreground, midground and background layer that move at different speeds (pillars, petals, dust, passing weapons) for depth, without blocking the choreography. Pin palette and any colour the model drifts on (no yellow/orange grade, jacket stays black, boss eyes stay violet) in both the positive and negative prompts.
- Camera grammar: wides for geography, mediums for behaviour, close-ups earn emotional changes, inserts carry one fact or bridge an edit. Pick a move only if it reveals something; lens numbers are visual targets, not guarantees.
- Story gate before generating: who wants what, what changes, why the ending follows. Every shot adds new information or removes itself.

## 4. Fluid-motion rules (apply to every series)
Directional stitching (exit right, enter left; never cut on a still frame). Cut mid-action: end clip A at the impact, open B on the settle from a new angle. Eyeline cuts. Follow-through on every stop (skid, lean, settle). Secondary motion in every prompt (hair, cloth, steam, leaves, breathing). Squash and stretch on props and gags. A 1-2 s near-silent 'read time' beat before each punchline. Alternate locked-off (reactions) with fast tracking (action); slow dolly-in for realisation. Low angle on big things, high angle on small. Rule of three escalation. Restate any changed trait (soot, swelling, prop) in every later prompt. Strong silhouette, uncluttered background for fast action. Prefer pantomime to lines (fewer lip-sync risks). Hit-sync an original SFX on every impact; music drops out on read-time beats.

## 5. Cooking-video step rules
- One action per shot (~1.5-2 s), in true cooking order: prep/cut -> sear/cook -> second step (toast, baste, reduce) -> rest/slice -> assemble -> garnish/sauce -> hero lift. Nothing skipped, nothing appears finished from nowhere.
- Macro contact on every step: knife edge on tomato, tool on food, sauce ribbon leaving the bottle. Show the visible result of each step (sear crust after the flip, clean cut faces, cheese draping).
- Steps run through the WHOLE video, start to finish. No talk-only stretch, no montage-only ending. Dialogue sits over step shots or short reaction cutaways, never in place of the dish progressing.
- Plate layer by layer in order, each layer placed deliberately, then one slow push-in or lift as the hero shot. Plate like a chef: one focal point, odd numbers, height by leaning, a third of the plate bare, clean rim, garnish last.
- Draw lines over step shots; intercut ONE reaction shot (a diner or the cook) mid-montage so it feels like a performance, not a tutorial. Money shot first, steps, money shot again.
- Same kitchen, hands, tools, light and food scale in every prompt (paste identical blocks). Name counts and say they stay ('exactly three prawns'). Hands need one tool and one job or leave frame. Keep pours to 1-2 s; show state change gradually or split into two shots; name exact garnish and 'no other herbs'.
- Negative prompt: morphing food, floating ingredients, extra hands, deformed fingers, flicker, abrupt transitions, unrealistic physics, text, logos, watermark. Sound: sizzle on contact, knife taps, clinks; sync each transient to its contact frame; sound only where the picture shows the cause.
- Gag option: dead-serious fast first half (0.5 s extreme close-up cuts, afterimages, speed lines), then an anticlimax payoff, in one continuous 15 s clip.

## 6. Voices, speech and lip-sync
- Synthesize each line separately, one consistent voice per character. Check every line with speech-to-text alone and in the final mix; re-word what is misheard. Prefer hard consonants in short lines.
- The generator makes its own audio and moves mouths to it. Per speaking shot: ONE speaker, the EXACT line in the prompt, slow clear delivery, closed mouth at start and end, non-speakers out of frame or lips closed. 2+ takes for hard lines.
- Spoken words play over a SOLO shot of the speaker or a face-free insert, never a group shot. J/L-cuts only on face-free inserts. No mouth motion before or after its line.
- NEVER paste or composite mouth patches, blend faces, or retime face video. Every face frame is untouched from one clip. Align voice to clip (fit TTS to the clip's word timings with SSML rate/breaks, whole phrases, one even stretch of about 4% or less; cut only in silence). End each face shot 1 frame after the voice stops. If a line won't sync, cover it with an insert or over-the-shoulder shot.
- Judge lips by eye at phone size in 16-frame windows, not only by numbers.

## 7. Sound and finish
- Original sound only: synthesized pad/bed, foley, generator sound where it is clean. Give every sound a visible cause; keep room perspective across cuts; motivated silence of 0.25-0.5 s (room tone near -55 dBFS, never digital zero) before the reveal.
- Phone mix: mono-centered dialogue 6-10 dB over the bed, presence 2-5 kHz, de-ess the voice stem only, no SFX on top of a word. Loudness about -14 to -15 LUFS integrated, true peak -1.5 dBTP or lower.
- Single-line burned-in subtitles inside a safe box, off faces and props. Optional short freeze on the cliffhanger. Final 2 s end card 'Made with SI'.
- Export a master plus a phone share copy (about 16 MiB or less, faststart). X limits: 2:20 and 512 MB per video, up to 4 videos per post.

## 8. Self-check, render log, then independent review
- Run your own checks BEFORE any independent review and attach the output: audio levels and clipping, silent tail, caption timing and spelling vs the script (cue under 0.35 s, over 21 chars/s, doubled words), black and frozen frames, a 1-frame-per-second frame sheet plus frames around every cut (props in the same hand, same identity), lip-sync at every speech onset and plosive, hard-word listen, full decode with zero errors.
- Log every render: episode | start | end | duration | output name. Costly renders need the edit plan first. If a render runs past 45 minutes, stop it, find the cause and fix it; never leave it grinding. Cancel only the named project.
- Then an independent review by a separate reviewer or video-review pass that did not build the video. Self-QA is never final. Reject failures at the root (prompt, reference, blocking); never hide them with padding or face compositing.
- After every review, append each mistake and the rule that prevents it to the lessons file. Back up build scripts next to each version.

## 9. Caption and posting
- Short caption with a hook and a reply-worthy question (replies and shares outrank likes on X). Space posts so each gets its own first ~2 hours. Say 'SI', not 'AI'.
- Captions end with 'Made with SI', stay under 280 characters, make no health, income or guarantee claims, and disclose any business relationship when promoting a product.
- The owner posts; never post, upload or submit on their behalf without explicit approval. Never print keys or passwords; request secrets only through a secure secret request.
