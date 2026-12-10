# SI Animation Studio

SI Animation Studio is a set of skills, rules and check scripts for making phone-first animated short videos for X. It covers movie-style action clips (flat 2D hand-drawn cel or stylized 3D), cooking videos, serialized character episodes, faceless explainers and calm looping posts. Every video gets original sound or TTS voices, burned-in subtitles, lip-sync care and a verified final mix.

The studio makes the video and writes the caption. **The owner posts.** Nothing is posted, uploaded or submitted without the owner's explicit approval.

> This repository is **private** for now. It holds the studio's know-how plus a few short finished example videos in `examples/videos/`.

## What's inside

```
si-animation-studio/
├── README.md
├── .gitignore
├── skills/                                   # agent skills (SKILL.md format)
│   ├── si-animation-studio/                  # main production skill: plan → picture → sound → QA → caption
│   ├── getting-started-si-animation-studio/  # first-run setup questions for a new owner
│   ├── imagine-cinematic-filmmaking/         # cinematic companion: references, keyframes, seven-block motion prompts
│   └── imagine-film-preproduction/           # reference-first preproduction: character sheets, locations, shot lists
├── rules/                                    # approved rules, playbooks and templates
│   ├── MOVIE-MOTION-PROMPT-TEMPLATE_v1.md    # the movie-motion prompt template (every animation prompt uses it)
│   ├── FLUID-MOTION-PLAYBOOK_v1.md           # cutting and motion rules for fluid, non-stiff action
│   ├── EDIT-PLAN-TEMPLATE_v1.md              # short plan sent before any costly render
│   ├── VIDEO-SELF-CHECK_v1.md                # self-check checklist run before independent review
│   ├── PRECHECK-RULE_v1.md                   # automatic pre-check rule (caption, claims, media gates)
│   ├── RULES-COOKING-SI_v1.md                # Cooking with SI rules (compliance, look, co-star)
│   ├── MOCHI-STEP-BY-STEP_v1.md              # step-by-step cooking-shot rules
│   └── KITCHEN-QA-GATES_v1.md                # cooking-video QA gates (loudness, mouths, step completion)
├── scripts/                                  # generic ffmpeg-based check helpers (Python stdlib only)
│   ├── video_self_check.py                   # loudness, true peak, clipping, tails, black/frozen frames, captions
│   ├── video_presubmit_check.py              # audio tail, splice clicks, caption-vs-speech drift
│   ├── precheck_build_v1.py                  # caption length/ending, banned claims, media gates
│   └── README-video-presubmit.md
└── examples/
    ├── prompts/                              # two-take army-and-warlord prompts written in the movie-motion template
    ├── videos/                               # four short finished example videos (see Examples)
    └── stills/                               # two small contact sheets from the motion-reference clips
```

## Workflow

1. **Before you start.** Read the show's series bible and lessons file. Find the highest existing version and never overwrite a finished file; every new cut gets a new version name. Check licences: commercial-use TTS voices, original sound only, no third-party logos or copyrighted characters, no real faces.
2. **Plan.** Write the script and a numbered shot list, then a short edit plan (see `rules/EDIT-PLAN-TEMPLATE_v1.md`) before any costly render. Lock each character with a reference sheet on plain grey and each location with its geography, light and palette. Approve still keyframes before animating.
3. **Picture: one continuous take.** If the piece fits the video tool's maximum clip length (15 s), make it one continuous take. Don't stitch stills. Fix misses by rewording the prompt and regenerating. Longer pieces chain full takes: take B is image-to-video from take A's real last frame, and the seam is checked.
4. **Prompt with the movie-motion template.** Every action or animation prompt follows `rules/MOVIE-MOTION-PROMPT-TEMPLATE_v1.md`: opening spec line, style, visual identity, main character, special ability with movement-tied effects, enemies/cast, timed shot list with lens and camera direction, climax, and an anti-stiffness negative prompt. Dialogue and realistic-look shots use the seven-block prompt (Camera / Action / Environment / Physics / Audio / SFX / Constraints) from the cinematic skills.
5. **Voices and lip-sync.** One consistent voice per character, one speaker per speaking shot, the exact line in the prompt. Spoken words play over a solo shot of the speaker or a face-free insert. Never patch or composite mouths, and never retime face video.
6. **Sound and finish.** Original synthesized sound only. Dialogue sits 6–10 dB over the bed. Target about −14 to −15 LUFS integrated, true peak −1.5 dBTP or lower. Single-line burned-in subtitles inside a safe box. The final 2 s is a "Made with SI" end card.
7. **Self-check, then independent review.** Run the scripts below and the manual checks (hands sweep, hard-word listen, frame sheet, lip-sync). Then a separate reviewer checks the video. Log every render (episode | start | end | duration | output) and add each lesson to the lessons file.
8. **Caption.** Short hook plus a reply-worthy question, under 280 characters. **Every X caption ends with "Made with SI".** Say "SI", not "AI".

## How to use the skill

- **Agent setup:** copy `skills/si-animation-studio/` (and the companion skills) into your agent's skills/workflows folder. The skill's frontmatter `description` tells the agent when to load it.
- **New owner:** start with `skills/getting-started-si-animation-studio/SKILL.md`. It asks for the show name, first video type, look, characters, voice service, format and caption style, one question at a time.
- **Every build brief** should include the movie-motion prompt template. Put a series bible, a lessons file and a render log in each series folder.

A suggested per-series project layout:

```
<series>/
├── SERIES-BIBLE.md        characters, wardrobe colours, props, canon
├── LESSONS.md             mistakes and the rule that prevents each one
├── RENDER-LOG.md          episode | start | end | duration | output
└── epNN/
    ├── refs/              character sheets, location refs
    ├── keyframes/         approved still keyframes
    ├── clips/             generated takes (takeA, takeB)
    ├── audio/             voice lines, synthesized beds, mix
    ├── build/             build scripts for this episode
    ├── qa/                frame sheets, seam checks, self-check output
    └── final/             master + phone share copy + CAPTION.txt
```

## Examples

Four short finished videos the creator picked, in `examples/videos/` (all 16:9, 720x406, H.264 + AAC, about 10 MB together):

- `swordswoman-temple-duel-samurai-15s.mp4`: 15 s cinematic 3D action. A black-haired swordswoman in a dark kimono fights armored samurai warriors and a purple-lit mechanical samurai in a rainy temple courtyard, with red energy slashes.
- `elf-swordswoman-shrine-duel-15s.mp4`: 15 s anime action. An orange-haired elf swordswoman in a navy school-style uniform duels an armored ninja with a katana in a moonlit shrine lined with cherry blossoms.
- `anime-barista-latte-art-sneeze-30s.mp4`: 30 s anime comedy. A cool blond barista makes a swan latte art for a customer, then sneezes and blows the foam onto the customer's nose.
- `pov-monster-creature-battle-45s.mp4`: 45 s cinematic creature battle in a widescreen letterboxed frame. Giant monsters trade energy blasts and explosions in a burning, ruined city, ending in a fade to white.

Two small contact sheets from the motion-reference clips are in `examples/stills/`, and two example prompts are in `examples/prompts/`.

## Check scripts

All three need Python 3 and `ffmpeg`/`ffprobe` on the PATH. They use only the standard library and never edit their inputs.

```bash
# Full automatic self-check (also runs the pre-submit check next to it)
python3 scripts/video_self_check.py <series>/epNN/final/final_v1.mp4 --captions captions.srt --lufs-target -15

# Audio tail, splice clicks, caption timing
python3 scripts/video_presubmit_check.py <video>

# Caption length and ending, banned claims, media gates on a build folder
python3 scripts/precheck_build_v1.py <series>/epNN --out <series>/epNN/qa
```

## Caption rule

Every X caption ends with **"Made with SI"**, stays under 280 characters, and makes no health, income or guarantee claims.

## Secrets

No keys are stored here. Voice services such as Azure Speech read their key from an environment variable (for example `AZURE_SPEECH_KEY`) or a local `.env` file that is git-ignored. Never commit or print keys.
