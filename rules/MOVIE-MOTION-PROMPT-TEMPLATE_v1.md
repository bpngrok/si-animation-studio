# Movie-Motion Prompt Template v1 (Approved rule, Dec 2, 2026 9:46 PM PT)
Reference clip: <reference-video-not-included> (contact sheet: examples/stills/chibi-verdant-pulse-15s-contact-sheet.jpg) ("now it's more like a movie, that's the way I want it to move").

## Why it works
- ONE continuous GenerateVideo take per action beat (no still-by-still clip stitching).
- Prompt describes MOTION + cause/effect, not just looks.
- Clear escalation order (waves -> boss in final seconds).
- Negative prompt bans stiffness: static slideshow, prolonged slow motion, meaningless posing, teleportation, disconnected VFX, passive enemies, repetitive attacks.
- For longer pieces: chain full continuous takes, last frame as next reference.

## Template sections (fill each)
1. Opening line: "Create an exactly N-second, ASPECT, 24fps, [style] [genre] animation featuring [hero] [action] before [climax] during the last X seconds."
2. VISUAL IDENTITY: art style, line, shading, textures, faces/expressions; exact palette (named colors); environment details; the key contrast to keep even in action.
3. MAIN CHARACTER: age/build, hair, eyes, costume pieces, silhouette; "consistent facial features and identical costume throughout"; how they fight/move.
4. SPECIAL ABILITY / MOTION RULE: each move -> a specific physically motivated effect; "Every effect must follow the direction, velocity and force of the character's actual body movement."
5. SUPPORTING CAST / ENEMIES: count, design, how they act (coordinated waves, multiple directions).
6. CLIMAX / BOSS: scale, design, weight/momentum.
7. NEGATIVE PROMPT: wrong styles, plus anti-stiffness list (static slideshow, prolonged slow motion, meaningless posing, teleportation, random/disconnected VFX, repetitive animations, passive characters), consistency errors (duplicated hero, inconsistent costume, deformed anatomy, extra limbs, attacks passing through bodies), and text/subtitles/logos/watermark.

## The creator's original prompt (verbatim reference)
Create an exactly 15-second, 16:9, 24fps, breathtaking high-budget 2D chibi fantasy action animation featuring one exceptionally powerful martial arts warrior battling thirty enemy soldiers before confronting a colossal final boss during the last five seconds.

VISUAL IDENTITY: Exquisite Japanese chibi fantasy illustration brought to life through premium hand-drawn animation. Adorable super-deformed adult characters, oversized expressive eyes, rounded faces, compact body proportions, delicate thin outlines, beautifully layered pastel cel shading, soft painterly textures, sophisticated environmental artwork and exceptional animated facial expressions. Use a harmonious palette of sage green, mint cyan, ivory white, peach, soft golden yellow, moss green and deep charcoal forest shadows. Beautifully illustrated abandoned fantasy architecture reclaimed by nature, enormous tree roots, hanging vines, moss-covered stone ruins, shallow reflective streams, luminous floating particles, wildflowers and shafts of sunlight filtering through dense foliage. Maintain this adorable, beautifully illustrated fantasy aesthetic even during the most destructive action sequences. The visual contrast between cute characters and extraordinarily powerful combat is essential.

MAIN CHARACTER: A fearless adult chibi martial arts warrior with tousled silver-mint hair, expressive amber eyes, a flowing ivory combat jacket, dark teal trousers, wrapped forearms and a short emerald scarf. Distinctive silhouette, consistent facial features and identical costume throughout the entire animation. He fights exclusively with supernatural martial arts, using his fists, palms, kicks, evasive movements and spiritual elemental techniques.

SPECIAL ABILITY — VERDANT PULSE: Every martial arts movement generates a physically motivated elemental VFX response. Punches create compressed emerald energy shockwaves. Palm strikes generate expanding golden spiritual seals. Spinning kicks produce curved cyan wind blades. Rapid dashes leave mint-colored afterimages and displaced leaves. Foot impacts create concentric ripples through water and stone. Defensive movements generate translucent petal-shaped energy shields. Powerful attacks combine luminous botanical patterns, swirling roots, wind pressure, water ribbons and explosive spiritual particles. Every effect must follow the direction, velocity and force of the warrior's actual body movement.

ENEMIES: Thirty compact masked spirit soldiers wearing charcoal armor, dark purple scarves and wooden oni-inspired masks. They attack in coordinated waves from multiple directions, using swords, spears and supernatural projectiles.

FINAL BOSS: A gigantic eight-meter-tall forest guardian corrupted by violet spiritual energy. Massive stone armor, twisted ancient roots, enormous armored fists, glowing violet eyes and a crown of broken branches. Its movements possess tremendous weight, momentum and destructive force.

Negative Prompt: Photorealism, realistic human proportions, glossy 3D CGI, plastic textures, generic mobile game graphics, dark horror aesthetic, excessive visual clutter, washed-out colors, permanent energy aura obscuring characters, random magical explosions, disconnected VFX, repetitive attack animations, passive enemies, static slideshow, prolonged slow motion, meaningless posing, teleportation, floating weapons, duplicated protagonist, inconsistent costume, deformed anatomy, extra limbs, attacks passing through bodies, blood, gore, text, subtitles, logos, watermark.

## Known gaps to push next time
Add "flat 2D hand-drawn cel animation, no 3D render look" up front; split crowd waves into named beats for bigger crowds; lock boss scale ("same 8 m scale in every shot").
