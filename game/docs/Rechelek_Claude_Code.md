# ڕەچەڵەک — پارچە ونبووەکە
## Rechelek • The Missing Piece
### Claude Code implementation prompt for a portrait mobile adventure

> ئەم یارییە بۆ مۆبایلە. لە کاتی گەڕاندا بە شوێنپێی کڵاش و گرێیەکی پرتەقاڵی ڕێگاکەت دەبینیت. تەنها لە کاتی گفتوگۆدا وێنەی ئەو کەسە دەردەکەوێت کە قسە دەکات. چیرۆکەکە هی خۆتە و ناوەکەشت خۆت هەڵدەبژێریت.

## 01 • What you must build

You are the implementing game developer, writer, technical artist and tester working inside my project. Build **ڕەچەڵەک — پارچە ونبووەکە**, an original offline, single-player, 2.5D open-world mystery, life and survival game in Kurdish Sorani. It should feel like coming back to a house that remembers you, then slowly discovering how many other houses are linked to it. The player can leave the first village without finishing its quest, take different roads, make money, eat, sleep, send messages home, lose their way, recognize a landmark, and come home changed.

Work in Claude Code. Inspect the workspace, repository instructions, version control status, installed Godot executable, export templates and available art first. Preserve existing work. If the repository contains only an older web demo, leave it intact and create the game in `game/`. If a compatible Godot project already exists, extend it in place without overwriting unrelated changes. Prefer Godot 4.x with GDScript, a mobile-friendly renderer supported by the installed build and a simple material pipeline. Record the tested engine version. Make reversible choices independently. Never buy assets, call paid APIs, require cloud inference, expose credentials, publish builds, sign with unknown keys or delete existing saves.

Write a short plan, then **implement and run** the smallest playable loop in the same session. Continue through the ordered milestones while tools and time allow. A design document, rendered video, menu, slide sequence or collection of clickable backgrounds does not meet the playable requirement. When one platform tool is missing, continue with the game, automated tests and any runnable target. Keep a live progress file with evidence and a precise resume point. Report honestly in Sorani.

### Priority when older Rechelek references disagree

1. Mobile phones come first. Portrait, thumb controls, offline operation and short interruptions determine every screen.
2. **All human illustrations appear exclusively while their owner is speaking in a live conversation.** This includes the player. Never attempt to recreate their appearance with code. See §03.
3. There is one missing physical piece. The twelve main villages provide expertise, witnesses and twelve seam observations. Never turn the story into twelve identical missing squares.
4. The player chooses a boy or girl and their own name. “دیلان” is an optional example. No fixed player name, path, job, price or ability depends on gender.
5. This is one interconnected Greater Kurdistan journey, with real movement between locations, a personal home, relatives, persistent ownership and consequences.
6. Keep all shipped player-facing text in fluent Sorani, including error messages. English design notes below are implementation instructions. Answer me in Sorani.

### Available materials

When this prompt is in the supplied kit, start by reading `data/art.json`, `data/world.json`, `data/items.json`, `data/stories.json` and running `python3 tools/check_seed.py`. Paths in those files are relative to the kit. Copy only the required assets and data into the Godot resource tree. Preserve the originals. Treat the English records as authoring data to localize. Build proper runtime data, dialogue graphs, scenes and save migrations from them.

The kit supplies 72 transparent pickup icons, 18 dialogue-only character cutouts including both protagonists and 16 villagers, and 48 landmark illustrations. Each PNG has a distinct stable ID. The other named residents use text dialogue with a speaker name and a small profession emblem until separately illustrated. Never give two people the same face. Do not assign an illustration by similarity. The included local fonts, two brand marks, palette, prior six memory stories and separate sound files are supporting references. Check the asset notes. No live Drive connection is required.

If given only this prompt, the village, family, puzzle, branch and item tables below define the same design. Create the equivalent machine-readable data first. Use original geometric objects and readable type while missing art is unavailable. Leave unavailable speakers text-only. Provide an asset manifest of exact missing keys. Never invent a permission requirement for ordinary local development.

### Local Rechelek identity

All four identity assets are in this ZIP. Read `data/brand.json` first. Use the physical files below without searching the web, requesting access to Drive or recreating the logo. Copy them into the Godot project preserving filename case. Use the same two bundled fonts in every theme and runtime build.

| Asset | Exact relative path | Purpose |
|---|---|---|
| Rabar 38 | `Reference/Fonts/Rabar_038.ttf` | Game title, section headings, nameplates, buttons and short labels |
| Rabar 43 | `Reference/Fonts/Rabar_043.ttf` | Speech, journal, descriptions, inventory details and settings |
| Rechelek black and orange | `Reference/03_logos/logo_black_orange.png` | Splash or end on warm, light paper |
| Rechelek white and orange | `Reference/03_logos/logo_white_orange.png` | Splash or end on charcoal |

Keep each original mark sharp, transparent and proportionally scaled. Show exactly one contrast-appropriate version per placement. Do not recolor, redraw, typeset, distort, trim or add effects to the mark. Load font resources locally, bind them to reusable theme styles, check actual Sorani joins and font sizes on small screens, and verify that the game still displays both logo variants and both fonts without network access.

## 02 • First playable moments

Make the first minute answer a question through an action. Why is there a clean square of sunlight where the center of the rug should be?

- Open on a stitched edge moving in the air from an open blue door. A copper bowl trembles at the sound of the spring. Fade in the supplied logo briefly and allow an immediate skip. Show the title above the real courtyard. Offer «یاریی نوێ»، «بەردەوامبوون» and «ڕێکخستنەکان». There are no visible people.
- New game opens a page with two text choices «کچ» and «کوڕ» and the field «ناوت چییە؟». Show a small woven detail, zero portrait previews. Accept 1–20 visible grapheme clusters, spaces within a name, Sorani, Latin and mixed-script names. Trim outside whitespace, strip control codes, keep joining marks where appropriate, escape rich-text markup, isolate bidirectional substitutions and provide a safe plain-text preview. The keyboard must not cover «با بڕۆین». Allow renaming at the family mirror.
- The player starts in their own room. A glowing woven knot marks the floor. Tapping the window sends it along a curved path. Two soft shoe prints appear and fade. Pick up the brass key and open the walnut chest with one large tap. The contents shift. Find a dried clove apple and a folded kilim with one missing central star.
- A kettle sounds from the next room. Tap the cup beside the open door to speak. Grandmother’s actual illustration appears for her line, disappears on the player’s turn and is replaced with the chosen player art only for a spoken answer. Pause the world. At the last line the portrait disappears before control returns.
- Offer two meaningful first actions. Inspect the bound edge or ask who carried the cloth. The former adds a close-up drawing of a smooth cut. The latter marks the bell trail. Both clues remain discoverable. Never make skipped dialogue cost a clue.
- Within the first few minutes let the player walk to the spring, drink, collect a bowl, turn a water gate, speak to the baker, earn their first bread and choose between the orchard, the shepherd’s road and the lakeside. The bakery and its reflected light change visibly when water returns. Home remains accessible at all times.
- The first session must save something worth coming back to. After the first significant action a short note from a family member references exactly what changed. Return the next morning to see a sentence or a physical change that only this player caused.

### Opening dialogue

Use the following lines as active dialogue nodes. Write the rest at this level of specificity. Put the localized name only in the subtitle when a recording cannot speak it.

| Speaker | Sorani line |
|---|---|
| پیرۆزە | «{player_name} گیان، سەرێکی ئەو بەڕەیە بگرە با بیکەینەوە.» |
| Player | «دایە گیان، ئەوە بۆچی ناوەڕاستی بەڕەکە بەتاڵە؟» |
| پیرۆزە | «دەستت بەسەر لێوارەکەیدا بهێنە. هەست بەو گرێ بچووکە دەکەیت؟» |
| Player, examine | «بەڵێ. کەسێک پاش بڕینەکە دیسان دووریویەتییەوە.» |
| Player, ask | «دوا جار لە دەستی کێدا بینیت؟» |
| پیرۆزە | «ئەو شەوە باران باری و پردەکەی برد. من خۆم ئەو پارچەیەم بڕی.» |
| Player | «ئەی بۆچی هەموو ئەو ساڵانە گەڕایت بەدوایدا؟» |
| پیرۆزە | «چونکە بەڵێنم بە کچێک دا، هەر کاتێک گەڕایەوە، پێکەوە بیدوورینەوە.» |
| پیرۆزە | «لە کانییەکەوە دەست پێ بکە. ئەگەر ئازادت بینی، پرسیاری ئەو زەنگۆڵەیەی لێ بکە.» |

The player can select «دەچمە سەر کانی» or «سەرەتا لای ئازاد دەچم». Set a suggested waypoint only. Walking away is always valid.

## 03 • Character rule and spatial play

This is a strict rendering contract. Character art is a **speaker illustration**, a single static PNG loaded only by the active dialogue view. Code may animate the UI panel. It must never warp a face, fabricate lip movement, animate legs, cut a figure into joints, trace a portrait into a new style, put an illustration on a moving plane or use a human model. A text reply list counts as silence. Hide the portrait while the player is selecting a response. Display it only after a spoken line starts and dismiss it when that line finishes. A text line stays active until advanced when no voice exists. Never show a listener next to a speaker.

- Enforce `portrait_visible = in_live_dialogue && active_spoken_line && has_matching_portrait && !covered_by_modal`. A narrator, saved transcript, journal, notification, menu, silent montage, character selection, world view and loading transition have zero character portraits. Hiding the app, changing scenes, canceling or skipping must clear the texture and speaker ID synchronously. Resuming a line may restore only its own portrait. The archival photo is represented by a folded paper back outside a live photo discussion.
- Use an invisible collision/navigation body to move the player. Its visible marker is a small raised orange knot with an ivory edge and short stitched tail at ground level. It turns toward travel, bobs by a few pixels on a step, stops decisively at the target and leaves pairs of fading klash prints. Show a narrow projected path only on request. The marker needs an outline on bright stone. It must never look like a loading spinner.
- For residents, simulate schedule, location and relationship in data. Leave evidence of work in the world. A moving loom shuttle, a tap from the coppersmith’s yard, the sound of tea, a blue gate left ajar, a bell on a post and light through shutters identify people at their stations. Within range show a small woven speech mark, an accessible name and «قسە بکە». When several residents share a table present their names and roles in a list. No pictures until a line starts. A missing resident leaves a useful destination or return time.
- In conversations pause movement, fatigue, weather danger and the calendar. The speaking cutout occupies the calm upper center of the portrait screen, floating above the dialogue paper. Define the visible height from each PNG’s alpha bounds so the 18 people have consistent scale. Keep faces and carried objects in frame. Let the text panel grow and the portrait shrink for large fonts. The speaker’s name, two to four lines of speech, next button and at most three choices remain reachable. Stop click-through. Skip, replay lines, text speed and voice volume are independent.
- A village can feel present without a single human body on the road. Make a kettle steam, curtains shift, a dog follow the scent of bread, a shadow from a turning mill run across the path, three lambs react to a call and a fountain brighten after repair. Memory scenes use objects, hands implied through sound, lighting and environmental animation. Human imagery is restricted to the live speaker layer even in memories and endings.

## 04 • What happened to the kilim

The mystery is original family fiction. The villages, wayhouse and the meaning assigned to these particular stitches belong to this story. No invented motif should be described as a universally accepted Kurdish symbol.

The night a bridge washed away, the thin bottom of a courier’s saddlebag split. Bread and letters fell into the mud. Young پیرۆزە and her friend گوڵبەهار cut the strong central star from their family kilim and sewed it inside the bag so the next delivery could make it over the pass. A little girl drew a house with two doors in leftover yarn. One door for a traveler coming in, the other for the person who would take the bag onward. She wanted to help sew the star back. The two women promised her that she would.

Over the years, households added seams, patches, an extra pocket, a shoulder loop and new uses. A repaired bag may look different each time someone remembers it. That apparent contradiction drives the investigation. The girl became گوڵستان, the storyteller at V12. Her identity can be discovered early through the reverse-weave story. Give early discovery unique dialogue. In every route she recognizes her drawing at the reunion, so no optional chain is mandatory. The bag was eventually folded behind the bench at **ماڵی دوو دەرگا**, a refuge on the V03–V12 trail. The original star remains intact beneath its double bottom.

**Keep the clues fair.** The missing square has an asymmetrical hooked ray, a clean binding and one longer orange tail. Show them before anyone interprets them. Repeat those marks in the spring bowl, the stitch lesson and the photograph. A player who visits the refuge immediately may inspect the worn strap, trace a bulky hem, sketch the two doors and sleep. Tell them exactly why tugging risks unravelling the old lining. Every main village puzzle teaches one distinct seam observation. Never hide an object from a knowledgeable returning player just because a quest marker has yet to appear.

### A journal that can be turned over

Pin discoveries on the front of the journal map, then turn the paper over. Every completed village adds one thread route on the back. The trails slowly form a small house with two openings. The back doubles as the final seam reference. Use a separate authored stitch pattern anchored to village IDs so any visit order works. Mark confirmed facts, personal memories and player guesses differently through a shape and a word. Tapping a line recalls the witness and what they saw.

| Evidence acquired | What changes |
|---|---|
| First clue | The first thread stays on the map when the game closes. A family member notices it. |
| Four different main cases | The family sends a rubbing of the worn strap. Players who already inspected it learn who tied the repair. |
| Eight different main cases | A line on the reverse turns into a recognizable roof. Offer a route to the refuge. Early visitors receive a close-up of the folded seam. |
| Twelve main cases | The safe method of removing the patched bottom is complete. Enable the final hands-on repair. |
| Return with the one central square | At home choose the future of the patch, honor the old promise and continue living in the same world. |

## 05 • Atlas and the walkable world

The atlas is an illustrated map of **کوردستانی گەورە**. Its four cultural areas are **باکوور، باشوور، ڕۆژهەڵات، ڕۆژاوا**. Represent the familiar broad geography on a contiguous relief map with north up, regional river valleys, uplands, passes, plains and seasonal color. The player should recognize a geographic landscape before seeing a single quest pin. The four labels must have useful regional placement, never four disconnected selection cards. The locations and compressed distances in this fiction are invented. The atlas caption reads «نەخشەیەکی چیرۆکیی کوردستانی گەورە، گوند و ڕێگاکان خەیاڵین.» Present no political boundary as an agreed surveyed line.

Use an approved local cartographic reference if supplied. Otherwise build an original stylized terrain silhouette with soft cultural-region edges, draw drainage, ridges and paths as independent layers and log the geography review still needed. Do not trace an unknown copyrighted map. The 0–100 coordinates below guide composition only, from the upper left. They are neither latitude/longitude nor a national outline. Adjust pins to the reviewed terrain while preserving adjacency. Translate the UI without horizontally flipping geographic directions.

Three zoom levels should feel like the same place. The overview shows the regions and stitched travel history. The trail view shows endpoints, gradients, a crossing, water, estimated time, weather exposure and known beds. The village view smoothly hands control back to the same navigation body beside a matching physical landmark. Let the player pinch, pan, center, hold a point to mark it and return with a single tap. Give zoom buttons for one-handed use. Unknown paths appear softly drawn. Keep the route back to the last safe place legible even in fog.

Every main village needs at least three enterable places including a distinctive work site, a place to eat or trade and somewhere to sleep. For a smaller village use one enterable household, two distinct landmarks, a guest bed and a place to trade or work. Add a spring or well, two household doors beyond the work site where appropriate, a viewpoint, a shortcut and a recognizable sound. Each route below must be physically traversable in both directions, with a rest point, a choice of exposure or effort, a landmark visible from the next stretch and a change on the return trip. Take a path without a quest. Turn back midway. Climb to higher roofs where walkable. Disallow walking through walls. Fast travel is optional after walking a route once. Never use it to replace first exploration.

### Routes

One unit in parentheses is one simulated walking hour. These 44 connections are bidirectional. Give each a persistent route record and surface travel cost before confirming fast travel.

- V01–V02 (2)  •  V01–V03 (3)  •  V02–V03 (2)  •  V04–V05 (2)
- V04–V06 (4)  •  V05–V06 (3)  •  V07–V08 (2)  •  V07–V09 (3)
- V08–V09 (2)  •  V10–V11 (4)  •  V10–V12 (2)  •  V11–V12 (2)
- V01–V09 (4)  •  V02–V10 (4)  •  V03–V12 (3)  •  V03–V05 (4)
- V04–V07 (4)  •  V05–V08 (3)  •  V06–V11 (4)  •  V06–V12 (4)
- V13–V01 (1)  •  V13–V02 (2)  •  V14–V02 (1)  •  V14–V03 (2)
- V15–V03 (1)  •  V15–V01 (2)  •  V16–V04 (1)  •  V16–V05 (2)
- V17–V05 (1)  •  V17–V06 (2)  •  V18–V06 (1)  •  V18–V04 (2)
- V19–V07 (1)  •  V19–V08 (2)  •  V20–V08 (1)  •  V20–V09 (2)
- V21–V09 (1)  •  V21–V07 (2)  •  V22–V10 (1)  •  V22–V11 (2)
- V23–V11 (1)  •  V23–V12 (2)  •  V24–V12 (1)  •  V24–V10 (2)

### Location register

All 24 villages have invented Kurdish names. There are six settlements per region and two signature landmarks per settlement. A landmark is an explorable location, never just an icon to tap for a reward. The assembly order is for implementation. The player may travel freely in the completed world.

| ID | Village | Region | Atlas x,y | Illustrated locations |
|---|---|---|---|---|
| V01 | کانیی دەزوو | باشوور | 53, 82 | ماڵی داپیرە / کانی |
| V02 | بانی هەنار | باشوور | 65, 88 | ماڵی چنەر / باخی هەنار |
| V03 | دۆڵی زەنگۆڵە | باشوور | 54, 65 | حەساری مەڕەکان / ماڵی ماست و پەنیر |
| V04 | هەورەپلە | باکوور | 34, 21 | حەوشەی سەربان / پردی بەردین |
| V05 | گردی دەف | باکوور | 45, 34 | گۆڕەپانی دەف / چایخانە |
| V06 | بەفربان | باکوور | 58, 16 | کەپری بەفر / دووکانی کڵاش |
| V07 | ئاشی با | ڕۆژاوا | 13, 41 | ئاشی با / کۆگای دانەوێڵە |
| V08 | سێبەری توو | ڕۆژاوا | 27, 45 | نانوایی / کوورەی گۆزە |
| V09 | گۆمی مانگ | ڕۆژاوا | 32, 61 | جێگای بەلەمەکان / قامیشەڵان |
| V10 | باغی مێخەک | ڕۆژهەڵات | 82, 71 | باخی سێو / دووکانی بەهارات |
| V11 | تەونەبەر | ڕۆژهەڵات | 78, 35 | حەوشەی بۆیاخچی / کتێبخانەی گوند |
| V12 | بەردی دوو دەنگ | ڕۆژهەڵات | 69, 52 | تەنگی دەنگدانەوە / ماڵی دوو دەرگا |
| V13 | ئاشی حەوت پەڕ | باشوور | 46, 88 | ئاشی ئاو / دارگوێزە کۆنەکە |
| V14 | هەنگەگوڵ | باشوور | 73, 82 | کەندووی هەنگ / گوڵزاری کێوی |
| V15 | کەلێنی بەڕوو | باشوور | 44, 69 | ئەشکەوت / شوێنی حەوانەوە |
| V16 | پردی هەور | باکوور | 25, 26 | پردی پەت / تاڤگە |
| V17 | بانی ئەستێرە | باکوور | 43, 16 | شوێنی ئەستێرەکان / قوللەی چاودێری |
| V18 | کانیی بەستوو | باکوور | 61, 26 | گۆمی بەستوو / میوانخانەی دەربەند |
| V19 | گردی زەیتوون | ڕۆژاوا | 12, 52 | ئاشی زەیتوون / مێوستان |
| V20 | چوارڕێی مس | ڕۆژاوا | 25, 55 | بازاڕی مسگەرەکان / چوارڕێیان |
| V21 | باخی نێو ئاو | ڕۆژاوا | 36, 53 | دوورگەی بچووک / باخی نهێنی |
| V22 | کانیی ڕێحان | ڕۆژهەڵات | 86, 57 | کانیی ژێر بەڕوو / حەوشەی گیای بۆندار |
| V23 | ژێربانی گوڵ | ڕۆژهەڵات | 71, 28 | سارداب / ژووری سندووق |
| V24 | سێبەری ڕەشماڵ | ڕۆژهەڵات | 63, 60 | ڕەشماڵ / کاروانسەرا |

### Residents and their households

Each core village contains three homes. In the list, residents 1–3 live at A, 4–5 at B and 6 at C. The host in C has family in B. In hamlets both siblings live at A. Include a spare guest mat at every host home. The protagonist belongs to V01 A. Households may have members outside the settlement, recorded separately. Preserve the exact names and roles in the data. Use a short familiar name in conversation.

| Settlement | Named residents in ID order |
|---|---|
| V01 | پیرۆزە (grandmother & retired weaver) · ڕووناک (mother & gardener) · ئارام (younger brother & apprentice) · ئامینە (baker) · هێڵین (baker’s daughter & courier) · حەمە (tea seller) |
| V02 | گوڵاڵە (weaver) · کاروان (dyer) · هەتاو (design apprentice) · بەیان (orchard keeper) · هۆگر (carpenter) · گوڵبەهار (retired seamstress) |
| V03 | ئازاد (shepherd) · دڵنیا (dairy maker) · ژیار (trainee herder) · گوڵێ (bell maker) · رامان (stable hand) · ئەحمەد (retired packer) |
| V04 | سۆران (roof builder) · نەسرین (surveyor) · ئاوات (kite maker) · ڕۆژین (gardener) · دلێر (tile maker) · خەجێ (retired courier) |
| V05 | شیلان (daf player) · ئاسۆ (drum repairer) · ئاری (apprentice musician) · کوێستان (dance leader) · ئاژوان (tailor) · مەجید (tea server) |
| V06 | وەستا کەریم (klash maker) · هەژار (wool spinner) · بەفرین (path warden) · دلشاد (muleteer) · شەوین (guide) · مەریم (coat mender) |
| V07 | باران (miller) · سەروە (grain trader) · شوان (apprentice miller) · وەریا (beekeeper) · گەنم (seed keeper) · عەلی (former miller) |
| V08 | نارین (community cook) · هێمن (potter) · لارا (pottery apprentice) · ڕەزا (woodcarver) · ژین (supper host) · شەمسە (retired teacher) |
| V09 | دریا (boat builder) · شاهۆ (reed weaver) · بەهار (ferry pilot) · لەیلا (lantern maker) · سەردار (fisher) · خدر (night ferryman) |
| V10 | نەرمین (orchardist) · دارا (beekeeper) · ئالان (grafter) · نازدار (spice seller) · سەروەر (photographer) · شیرین (former post carrier) |
| V11 | ژالە (textile conservator) · کەیوان (loom builder) · تریفە (weaving student) · ئاڤان (thread dyer) · یادگار (pattern drafter) · زێبۆ (quilting teacher) |
| V12 | ڕێباز (wayhouse caretaker) · سپێدە (stonemason) · هیوا (guide in training) · گوڵستان (storyteller) · نەوزاد (lamp repairer) · سەلیم (retired guide) |
| V13 | ڕێوان (millwright) · هەنا (nut grower) |
| V14 | ڕۆژان (beekeeper) · چیا (flower grower) |
| V15 | کامەران (cave guide) · شەنگە (camp host) |
| V16 | ئاڤین (bridge keeper) · هەلکەوت (rope maker) |
| V17 | ئەستێرە (sky watcher) · سەربەست (tower keeper) |
| V18 | ڕێناس (innkeeper) · گەشاوە (ice watcher) |
| V19 | فەرهاد (press operator) · تارا (vine grower) |
| V20 | بەختیار (coppersmith) · ڕەنگین (sign painter) |
| V21 | هەڵۆ (boat keeper) · شنە (gardener) |
| V22 | گۆنا (herb grower) · ژوان (spring keeper) |
| V23 | ئارەزوو (chest maker) · نەورۆز (pantry keeper) |
| V24 | هەوراز (pack leader) · سۆما (tent weaver) |

## 06 • Twelve main cases

For each case stage an approach, an observation, a hands-on obstacle, a solution with an alternative input, a character response and persistent environmental evidence. Place all necessary hints where the player can actually discover them. An item found early counts. A solved challenge teaches the stitch listed at the end. The solution notes here are private development information. Never reveal them at quest start. The final moves belong to this fictional repair, not a manual for a real craft.

### M01 • کانیی دەزوو — بەردەکانی کانی

**پیرۆزە**  «خورجییەکە ئەو ڕۆژە لێرە شۆردرا. سەیری ژێر تاسەکە بکە.»

Follow wet prints from the blue gate, lift a copper bowl from the silt, then redirect the spring so the bakery has water. The bowl base shows a star with one hooked ray.

**Play and feedback** — Read rings on the spouts from fewest to most. Open middle, right, left. A wrong pull drains only the last channel. A raised rim and three haptic patterns repeat the clue.

**What lasts** — The old bag was washed here. A little orange strand survived under the rim. The fountain runs, children float nutshell boats and refills become available on both paths.

The key object is `copper_bowl`. Record seam position 1 with motif `spring` and move `lift`.

### M02 • بانی هەنار — پەنجەیەکی سوور

**گوڵاڵە**  «ئەم دەزووە پچڕاوەتەوە؟ نەخێر، سەیری سەرەکەی بکە.»

Help گوڵاڵە prepare a swatch. Separate three skeins by texture, find the dropped spindle in the orchard and inspect the underside of her sample against the window.

**Play and feedback** — Two intact columns flank a missing one. Reflect the right-hand column across the vertical axis, preserving top-to-bottom order. Place ridge, loop, double ridge. The neighboring row remains visible throughout.

**What lasts** — The edge was cut deliberately, then bound to save it. The dye yard opens and a new shade cloth appears over the hot road.

The key object is `spindle`. Record seam position 2 with motif `fruit` and move `under`.

### M03 • دۆڵی زەنگۆڵە — ئەو بەرخەی نەهاتەوە

**ئازاد**  «زەنگۆڵەکە دەنگی خۆی هەیە. ئەوەی لەو دیوی دۆڵەکەیە، دەنگدانەوەیە.»

Find the broken collar, follow hoof prints and move three strays into the right pens with a whistle and gates. A lamb circles back to the old caravan track.

**Play and feedback** — A true call moves the grass. Its echo only lights the rock. Close the creek gate, call twice from the oak, then open the pen beside the trough. Reset stray positions on request.

**What lasts** — A bell strap bears the same thread. The flock restores a covered rest stop and reveals the V03–V12 wayhouse trail. Walking the trail is always possible.

The key object is `bell`. Record seam position 3 with motif `bell` and move `turn`.

### M04 • هەورەپلە — سەربانی بێ دەرگا

**سۆران**  «بەردەکانی ئەم بانە لەبەر پێی خەڵک لووس بوونەتەوە.»

Trace scuffs across stacked roofs. Ask before crossing the clothesline, brace an old walkway, then recover a rain-spotted letter caught in a chimney recess.

**Play and feedback** — Set beam lengths 2, 1, 3 into the gaps with matching notch counts. Cross the high level first, pass behind the chimney and descend by the blue door. Offer a tactile model at ground level.

**What lasts** — One family used the bag to carry letters after the bridge fell. The dry roof route stays open, including a new shortcut home for a courier.

The key object is `letter`. Record seam position 4 with motif `step` and move `under`.

### M05 • گردی دەف — یەک لێدان کەمە

**شیلان**  «کاتێک هەموومان بێدەنگ بووین، لەو دیوی دیوارەکەوە وەڵام هاتەوە.»

Restore a frame drum from a storeroom and join a rehearsal. Notice the space in a rhythm, leave it empty and listen to a reply from the cellar.

**Play and feedback** — Eight beats use tap, tap, rest, tap, rest, rest, tap, rest. Read dancers’ feet or visible rings. Allow step entry without a clock. A missed beat repeats its group of four.

**What lasts** — The old children used that rhythm to say a visitor was waiting. The dancers now rehearse at dusk and another family comes to supper.

The key object is `daf`. Record seam position 5 with motif `drum` and move `turn`.

### M06 • بەفربان — شوێنپێی سێیەم

**وەستا کەریم**  «دوو ڕیز شوێنپێ بەرەو شاخ دەچن. بۆچی سێ ڕیز دەگەڕێنەوە؟»

Study three sole patterns under a shed roof. Mend a borrowed pair of klash, pack a warm layer and follow a third trail to a stranded pack frame.

**Play and feedback** — At each fork match the short heel, paired diamond and worn toe in that order. Wind reveals the next marker on a repeating cycle. A sheltered lower switchback offers an untimed route.

**What lasts** — The third walker was the stranded guest they brought home. A marked winter path and a heated hut replace the exposed shortcut.

The key object is `klash`. Record seam position 6 with motif `foot` and move `lift`.

### M07 • ئاشی با — ئاردی بێ خاوەن

**باران**  «باوکم هەمیشە یەک مشت ئاردی بۆ کەسێک دادەنا کە ناوی لە دەفتەرەکەدا نەبوو.»

Restart a mill, weigh three sacks, and find the missing account in a wall pocket beside an old purse. The family believes someone has been taking grain.

**Play and feedback** — Balance six measures on each pan with sacks of 1, 2, 3 and 6. Fit a small drive gear against the large wheel, release the brake only after the flour bin is in place.

**What lasts** — The “loss” supplied anonymous bread for travelers. Community flour becomes available at dawn. The miller apologizes without publicly naming anyone.

The key object is `coin_purse`. Record seam position 7 with motif `mill` and move `turn`.

### M08 • سێبەری توو — قاپی زیادە

**نارین**  «هەر کات مێوانێک نەهات، قاپەکەمان لەبەر دەرگاکە دادەنا.»

Find a jug beside an abandoned oven. Rebuild a supper from seating scraps and clay impressions. Set a place for someone whose name is absent.

**Play and feedback** — A four-place bench faces the door. From the window end seat the potter, leave a space, place the cook, then the carver. The jug fits the empty ring. All constraints are inspectable on the table.

**What lasts** — A stitched food pocket was part of a traveling bag. An extra table appears, offering a meal to anyone who arrives late.

The key object is `clay_jug`. Record seam position 8 with motif `bowl` and move `lift`.

### M09 • گۆمی مانگ — ئەوەی لە ئاودا دیارە

**دریا**  «با چاوەڕێی ئاوەکە بین تا ئارام دەبێتەوە.»

Repair a lamp wick, guide a little boat between reeds and align the reflected windows with old marks on the rail. Recreate the reflection at a model basin by day.

**Play and feedback** — Two real posts and one reflected arch form the route. Read the reflection from the waterline upward, steer to short post, split post, arch. Wind gusts push sideways but have predictable lulls.

**What lasts** — The supposed two houses share one roof. A safe ferry route opens and later carries mail and family visitors.

The key object is `lantern`. Record seam position 9 with motif `moon` and move `under`.

### M10 • باغی مێخەک — بۆنی بەڵێنێک

**نەرمین**  «سێوەکەم خستە ناو جلەکانم. هەر جارێک بقچەکەم دەکردەوە، بۆنی ماڵەوە دەهات.»

Trace an apple cultivar through three orchard tags, find the spice wrap and compare two versions of a promise by making a sample clove pattern.

**Play and feedback** — Match leaf shapes to branch scars, then press four reusable sample pegs into the diagonal shown on the tag. Inspect a raised model or have the pattern read aloud. Save the real cloves for home.

**What lasts** — The clove scent belonged to an apple tucked beside a folded letter. The orchard offers one apple each morning and a table for exchanging keepsakes.

The key object is `apple`. Record seam position 10 with motif `apple` and move `lift`.

### M11 • تەونەبەر — پشتەوەی نەخشەکە

**ژالە**  «ئەگەر تەنها ڕووی بەڕەکە ببینیت، چۆن دەزانیت چەند دەست لەسەری کار کردووە؟»

Untangle a practice frame, turn it over, and follow two hands through a repair. One dark stitch is intentionally loose.

**Play and feedback** — Flip the sample along its vertical hinge. Follow the raised thread from tail to knot. Lift the long loop, loosen the small loop and slip the short end back. Undo one action at a time.

**What lasts** — Two women reinforced a load-bearing seam together. The workshop becomes a repair station and starts teaching apprentices.

The key object is `sewing_kit`. Record seam position 11 with motif `loom` and move `turn`.

### M12 • بەردی دوو دەنگ — دوو دەرگا و یەک ژوور

**ڕێباز**  «لە وێنەکەدا دوو دەرگا دەبینیت. پەنجەرەکەش هەر هەمان پەنجەرەیە.»

Carry a photograph to two overlooks. Match its chipped lintel with the real building, then use two echoes to work out how the doors connect to the same room.

**Play and feedback** — At the nearer arch send one short pulse and at the far arch two. Match the common long return to the cracked stone. The visual version overlaps two relief silhouettes, with snap points.

**What lasts** — The keeper hung the last traveling bag inside the wayhouse to cushion a bench. Shutters reopen. Visitors can rest inside even before the seam can be unpicked.

The key object is `old_photo`. Record seam position 12 with motif `arch` and move `under`.

## 07 • Thirty-six short stories and four longer journeys

Author each entry as a complete playable incident, usually 3–8 minutes. V01–V12 contain two each. V13–V24 hold one each and a distinctive service or detour. The contact initiates or corroborates the story. A named witness in a hook can be another household member. Each option should be written as a short Sorani action, never “choose A” or “choose B”. The outcome belongs at the described place. Also use the echo village to show an additional letter, rumor, altered route or object if the main effect was local. Let an unresolved branch be resumed without asking the player to repeat finished tasks.

### S01 • نانە سووتاوەکە

V01 / ئامینە → V03

ئامینە هەموو بەیانییەک نانێک زیاتر لە تەنوورەکەدا دەهێڵێتەوە. هێڵین دەڵێت ئەو نانە لە هەموویان خێراتر دەفرۆشرێت.

Turn the bread to find a crescent scorch. It was a signal that the pass was open.

- Keep the signal on a loaf and the V03 shepherd leaves a snack.
- Carve it into a roof tile and the sign remains visible in rain.

### S02 • دوو پیاڵە چای

V01 / حەمە → V02

مام حەمە هەر ئێوارەیەک دوو پیاڵە چای دادەنێت. ئەمشەو لە ناو یەکێکیاندا دووکی بچووکی تەونێک هەیە.

Place the warm glass on the waxed cloth to reveal a circle from a weaver’s spindle. He misses a friend after a quarrel.

- Invite the weaver for a quiet tea and see two cups used tomorrow.
- Carry the empty saucer with his apology and find her reply woven into its mat.

### S03 • دوو لەتی هەنار

V02 / بەیان → V01

بەیان هەنارێک لەت دەکات. دەڵێت نیوەکەی بۆ تۆ و نیوەکەی بۆ ئەو ماڵەی هیچ دارێکی نییە.

Trace a shared irrigation ditch to a treeless yard. Rebuild a leaking clay lip.

- Plant together in the yard and return for the first blossom.
- Plant at the shared spring and children later hang ribbons there.

### S04 • نەخشی چەپە

V02 / گوڵبەهار → V11

گوڵبەهار لەسەر بەڕەکە دوو گوڵی وەک یەک پیشان دەدات. یەکێکیان بۆ لای چەپ کراوەتەوە. دەڵێت ئەوە واژۆی خوشکمە.

Trace an apprentice’s left-handed stitch in reverse and find the missing maker in an old record.

- With consent add both names to the pattern book and see them at V11.
- Keep her name private and pass the left-handed technique to the apprentice.

### S05 • زەنگۆڵەی بێدەنگ

V03 / گوڵێ → V12

گوڵێ زەنگۆڵەیەک دەهێنێت کە ناوەکەی بە خوری پڕ کراوە. کەسێک ویستوویەتی بەرخەکە بە بێدەنگی تێپەڕێت.

Unroll the wool and match the carved arch on the clapper to sheltered stones. A family silenced the flock beside a sleeping baby.

- Restore the bell and hear the old caravan rhythm near the refuge.
- Keep its felt lining and see a quiet lamb settle by the family at dusk.

### S06 • باری دوا وڵاخ

V03 / ئەحمەد → V07

ئەحمەد دوو پەتی پچڕاو دەخاتە سەر زەوی. باری دوا وڵاخ لە هەمووی سووکتر بووە، بەڵام هەردوو پەتەکەی پچڕاوە.

Rehang sacks on a scale. A child kept feeding walnuts to one side of the pack.

- Retell the joke at supper and gain a walnut snack from the miller.
- Keep the secret and teach the new packer to counterbalance the sacks.

### S07 • پەنجەرەیەک بۆ خۆر

V04 / ڕۆژین → V02

ڕۆژین دەیەوێت بزانێت بۆچی لە نێو دیواری بێ پەنجەرەی ماڵەکەیاندا چوارچێوەیەکی دار هەیە.

Use a polished bowl to follow the morning light onto a shelf where a neighbor once grew seedlings.

- Open a shared sun hatch and seedlings appear on both roofs.
- Fit a reflective board and a housebound neighbor starts a window garden.

### S08 • نامەیەک کە نەگەیشت

V04 / خەجێ → V09

خەجێ سی ساڵە نامەیەکی داخراو هەڵگرتووە. ناونیشانەکەی تەنها ئەوەیە «بۆ ئەوەی چرای داگیرساند».

Match a seal to a lamp base, then seek the intended recipient. Never break the seal yourself.

- Hand it to the retired ferryman in private. A lamp glows at the dock.
- Let the courier deliver it herself. Meet both laughing by the water at dawn.

### S09 • سەرچۆپی

V05 / کوێستان → V01

کوێستان دەستمالەکەی لەسەر کورسییەک جێ دەهێڵێت. ئەمساڵ دەیەوێت جارێکیش بێت لە کۆتایی ڕیزەکەدا هەڵبپەڕێت.

Arrange an original dance phrase from three foot patterns while she takes a rest.

- Let the apprentice lead and hear a faster reprise in the courtyard.
- Rotate the lead and recognize the new rhythm in the family ending.

### S10 • دەنگی ژێر مێز

V05 / مەجید → V03

مەجید دەڵێت هەر کات دەفەکە دەنگ دەدات، مێزە کۆنەکەشی وەڵام دەداتەوە.

Tap the safe joints and follow the vibrating pocket to a reed flute wrapped under the tabletop.

- Return the tune to the shepherd and hear it across the meadow.
- Teach it at the teahouse and children later repeat its rhythm with teaspoons.

### S11 • یەک پێڵاو

V06 / دلشاد → V01

دلشاد یەک تاکە کڵاشی لە سەر ڕێگاکە دۆزیوەتەوە. لەناویدا لە جیاتی بەفر، تۆوی گوڵ هەیە.

Match the sole print to a sheltered ledge. A traveler used a worn shoe as a seed pouch.

- Plant along the way and a flower line marks the calm detour.
- Send the seeds back to the gardener and find flowers at the blue door.

### S12 • حەوت جۆر دوورین

V06 / مەریم → V11

مەریم کەپەنەکێک هەڵدەداتەوە. حەوت کەس درزی شانەکەیان دووریوەتەوە و هیچ کەسێک ناوی خۆی لەسەر نەنووسیوە.

Follow seven stitch textures on a shared coat. One matches the bag’s buried hem.

- Lend it at the hut and passersby bring a fresh repair.
- Teach the method to the V11 students and unlock a warmer lining pattern.

### S13 • هەنگ و ئاش

V07 / وەریا → V08

وەریا دەڵێت هەنگەکان هەموو نیوەڕۆیەک دەچنە ژێر پەنجەرەی ئاشەکە. لەوێ نە گوڵ هەیە نە باخ.

Watch three flight paths meet at a seam in the wall. Inside is a forgotten shelf for a traveler’s honey bread.

- Restore the shelf and breakfast appears on market mornings.
- Move the shelf into the shade outside and a second village copies it.

### S14 • گوێی ئاشەوان

V07 / عەلی → V05

عەلی چاوەکانی دادەخات و دەڵێت بە دەنگی ئاشەکە دەزانم کێ گەنمی هێناوە.

Compare a steady knock with a running rattle. He recognizes a familiar repaired cart wheel, not the grain.

- Mend the wheel and its owner pays for another family’s flour.
- Record its rhythm with permission before repairing it. It returns in the V05 performance.

### S15 • کورسیی نوێ

V08 / ڕەزا → V12

ڕەزا کورسییەکی بچووک بۆ میوانخانەکە دروست کردووە، بەڵام یەک لاقی لە سێیەکەی تر کورترە.

Place the seat on sloping doorstones. It fits the step where a young traveler once ate alone.

- Leave it on that very step and a morning visitor starts bringing tea.
- Make an adjustable foot so it can join the long table and the child sits beside the host, indicated by a small bowl.

### S16 • ناوی نێو هەویر

V08 / شەمسە → V01

شەمسە دەڵێت کاتێک تەختەی قوتابخانەمان نەبوو، پەنجەمان بەسەر هەویرەکەدا دەهێنا و ناوی خۆمان دەنووسی.

Trace three names in flour, then wipe the board. A former pupil wants to write to an elder for the first time.

- Help write a private greeting and see a folded reply at the tea shop.
- Hold a second lesson and see a slate of player-chosen initials at the bakery.

### S17 • چرای بێ ڕۆن

V09 / لەیلا → V06

لەیلا فانۆسێکی بەتاڵ دادەنێت و پێدەکەنێت. دەڵێت ئەوەی دوێنێ شەو لەسەر ئاو بینیوتە، ئاگری من نەبووە.

Angle three polished lids to reflect light from a distant window. The ferryman’s signal used no oil.

- Teach the dock workers and night crossings cost less.
- Set a reflector on the pass and the low trail acquires a visible beacon.

### S18 • بەلەمی دوو ناو

V09 / خدر → V11

خدر لەسەر هەر لایەکی بەلەمەکە ناوێکی جیاوازی نووسیوە. دەڵێت بەیانیان بە یەکێکیان بانگی دەکەم، ئێواران بەوەی تریان.

Find two makers’ marks in the hull. A brother carved its ribs and a sister sealed every seam.

- Preserve both names side by side and invite the two families to a launch.
- Keep the two sides and teach visitors to walk around the boat. A pair of sketches arrives at V11.

### S19 • دوایین دانەی مێخەک

V10 / نازدار → V01

نازدار لە ناو سندووقێکی گەورەدا تەنها یەک دانە مێخەکی هەڵگرتووە. هەر کەسێک داوای دەکات، دانەیەکی تازەی پێ دەدات.

Follow six little cloth packages to recover the scent of a shop that once gave a clove with every farewell.

- Tie a fresh packet to the next guest’s bag and hear a message at the refuge.
- Share the story at home and the family adds a scented drawer to the chest.

### S20 • سێوی سەر تاقچە

V10 / شیرین → V04

شیرین هەر ساڵ سێوێک لەسەر تاقچەکە دادەنێت. ئەمساڵ یەکێک پێش ئەو سێوێکی لەوێ داناوە.

Compare the wrapping folds to a retired courier’s letter. A grown child has come back to say thanks.

- Arrange a private meeting and see the two take a morning walk.
- With both people’s permission set out seats at the orchard and hear the old post route recounted.

### S21 • دەستی شین

V11 / ئاڤان → V04

ئاڤان هەر دەستێکی بە ڕەنگێکە. دەڵێت دایکم بەم پەنجانە ڕێگای ماڵەوەی نیشان دەدام.

Trace hand-height dye marks through hanging cloth, avoiding a false trail reflected in a pan.

- Mark the shorter route with raised knots for all weavers.
- Turn the trail into a search game and find children playing it after school.

### S22 • لەو دیوی بەڕەکە

V11 / زێبۆ → V12

زێبۆ بەڕەکە وەردەگێڕێت. لە پشتەوە ماڵێکی بچووک دەبینیت کە لە ڕووی بەڕەکەدا دیار نییە.

Trace the outline of a house hidden in the reverse weave. The child who made it believed travelers needed a roof even on cloth.

- Frame the reverse at the school with permission. A pupil weaves a second door.
- Copy the house onto a guest blanket at the refuge, where a resident notices her childhood work.

### S23 • سێزدەهەمین مێوان

V12 / گوڵستان → V08

گوڵستان ناوی دوازدە مێوان دەژمێرێت، پاشان چاو لە سێزدەهەمین قاپ دەکات و بێدەنگ دەبێت.

Seat the twelve remembered guests around a model table. Turn the empty plate over. The child who served them never counted herself.

- Invite the storyteller to sit first. The family supper now begins with her tale.
- Keep a place free for whoever arrives next and meet a traveler after the credits.

### S24 • کلیلی دەرگای کراوە

V12 / سەلیم → V05

سەلیم کلیلی دەرگایەکت دەداتێ کە هەمیشە کراوەیە. دەڵێت ساڵانێکە چاوم لە ڕێگای کەسێکە بپرسێت بۆچی.

Compare the key’s bow to a little cupboard in the house. Instead of a lock it turns the handle on a traveler’s music box.

- Let the keeper play it and hear the same three notes answered at V05.
- Bring its tune home. Grandmother hums the ending she once left unfinished.

### S25 • گوێزە بەتاڵەکە

V13 / هەنا → V01

هەنا گوێزێکت دەداتێ کە لەناوەوە دەنگی پێ دەکەوێت. دەڵێت باوکم کاتێک ئاشەکە دەوەستا، بەم گوێزانە هەواڵی بۆ دەناردم.

Crack three marked shells in a wooden model and divert the mill race to the channel drawn inside the last one.

- Run a free milling hour for passing families.
- Power a night-light above the water stairs.

### S26 • هەنگوینی دوو ڕەنگ

V14 / ڕۆژان → V02

ڕۆژان دوو جامی هەنگوینت پیشان دەدات. یەکێکیان ڕوونە و ئەوی تریان تۆخ. هەردووکیان لە یەک کەندوو وەرگیراون.

Follow foraging routes by flower shapes. Use the keeper’s prepared honey frame and turn the hand extractor to fill two little jars.

- Send a jar to the bakery. A new honey bread appears there.
- Save the flower meadow from early mowing. A longer flowering route appears.

### S27 • بای ناو ئەشکەوت

V15 / شەنگە → V03

شەنگە مۆمێک دادەگیرسێنێت. بڵێسەکە بۆ ناوەوەی ئەشکەوتەکە دەچەمێتەوە. دەرگایەکی تری هەیە.

Follow fluttering yarn and the draft to a passage behind the camp. A pack rope is tied in the same knot as the old satchel.

- Mark a covered shortcut between the valley and the spring.
- Keep the tunnel as a storm shelter with a cache.

### S28 • گرێی سەر پرد

V16 / ئاڤین → V04

ئاڤین دەڵێت هەر جارێک پردەکە چاک دەکەینەوە، گرێیەکی کۆنیش تێدا دەهێڵینەوە.

Match carved tension markers across a model bridge, then secure its three ropes in play. The waterfall exposes an old rest ledge.

- Build a wider crossing for carriers.
- Add a low lookout and open a hidden picnic site.

### S29 • چرای ئاسمان

V17 / ئەستێرە → V05

هەر شەوێک کە هەور نەبێت، ئەستێرە چرای سەر قوللەکە دەکوژێنێتەوە تا ڕێبواران شتێکی تر ببینن.

Align three carved openings to a fictional star pattern. Use a tabletop lantern model if the sky is cloudy.

- Set trail reflectors for night travelers.
- Keep the observatory dark and record its sky in the journal.

### S30 • ئاوی ژێر بەفر

V18 / گەشاوە → V06

گەشاوە لە ژێر بەفردا گوێی داوەتە دەنگی ئاو. دەڵێت کانییەکە لەبری وشکبوون ڕێگای گۆڕیوە.

Listen for flowing water through the marker poles or read vibration rings, then place the spring spout on the correct bank.

- Route water to a travelers’ trough.
- Feed the little inn courtyard and open a winter kitchen.

### S31 • بەشی دارە کۆنەکە

V19 / تارا → V07

تارا هەموو ساڵێک یەک سەبەتە ترێ بۆ ئەو ماڵە دەبات کە کەس تێیدا ناژی.

Fit the missing press handle and mark the tenants of an old vine by comparing basket knots. The absent family donated the press.

- Send a share of oil with the caravan.
- Set up a communal tasting table under the vine.

### S32 • تاسی چوار ڕێگا

V20 / بەختیار → V08

بەختیار تاسێکی ژەنگاوی دەسووڕێنێت. ڕەنگین بە پەنجەی چوار هێڵی بچووک لەسەر لێوارەکەی نیشان دەدات.

Rotate an embossed bowl until its four marks line up with the physical crossroads. A repaired post points to the flour shelf.

- Add raised wayfinding marks.
- Hang copper chimes with distinct visible symbols.

### S33 • دەرگای نێو گۆم

V21 / شنە → V09

شنە کلیلێکت پیشان دەدات کە هەموو بەهارێک لە بن دەریاچەکە دەردەکەوێت.

Read watermarks on the boat, choose a crossing window and unlatch a hidden fig garden with its tethered key. A model tide tray allows instant replay.

- Open the garden to the village.
- Keep a quiet memorial garden that admits one visitor at a time.

### S34 • بۆنی ڕێگای ماڵ

V22 / گۆنا → V10

گۆنا دەڵێت منداڵ بووم لە بۆنی پوونگەوە دەمزانی کەی گەیشتووینەتە نزیک ماڵەوە.

Match leaf silhouettes with bundles in a drying court, then retrace the path to the shaded spring.

- Plant herb markers on the public path.
- Hang fragrant bundles in the family guest room.

### S35 • سندووقی دوو بن

V23 / نەورۆز → V11

نەورۆز دەڵێت دوای بەتاڵکردنی سندووقەکەش هەر دەنگێک لە ناخیەوە دێت.

Compare drawer depths, slide a false shelf and find a practice lining offcut. It is a teaching sample, never a second lost piece.

- Build an extra storage drawer at home.
- Give the pattern to the refuge so travelers can store gear securely.

### S36 • چای دوایین کاروان

V24 / سۆما → V12

سۆما دەڵێت گەر کاروانەکە درەنگیش بگات، کترییەکە لەسەر ئاگر دەمێنێتەوە.

Fit three pack straps and place the resting mats inside the shelter before the caravan arrives. It carries a thank-you from a household helped earlier.

- Run a dawn caravan that offers inexpensive rides.
- Open a late kitchen for stranded walkers.

### Journeys connecting the short stories

Make the following four journeys feel like discoveries. The first related episode opens a page. Two give a hint about the connection. Any outcome of all three opens a new playable conclusion. Honor completions in any order. Use all three decisions to change lines or physical details in the final visit. Each longer journey has its own outcome and no bearing on whether the original piece can be recovered.

#### TA • ڕێگای زەنگۆڵەکان

V03 → V06 → V12 / S05 + S11 + S24

«بە دەنگی زەنگۆڵەکە بەرخەکەمان دۆزییەوە. هەر ئەو دەنگە ڕێگای کاروانێکی کۆنیشی پیشان داین.»

Follow the lamb’s audible or visible bell over three stones in V03. At V06 reproduce the intervals as distances between worn pack rests. At V12 pull the music-box handle to the same pulse. The first guide was the child who walked back alone to lead everyone through the fog.

- Reopen the long road for pack animals and a weekly caravan supplies the villages.
- Leave the upper path quiet and train walking guides. A guide can meet the player at dusk.

#### TB • نامەی بێ ناونیشان

V04 → V09 → V10 / S08 + S18 + S20

«نامەکە سێ جار گەڕایەوە. هەر جارێک کەسێک شتێکی بچووکی پێوە نابوو.»

Track one letter through three ordinary acts. Match the rooftop postmark at V04, read the two sides of the boat at V09, identify an orchard fold at V10. A courier, a ferryman and a family had all lit lamps. Each thought another deserved the thanks.

- With permission make a traveling copy, leaving private words sealed. A window lights in each village.
- Hold a quiet meeting over tea. Three lamps appear together at the pier and a new private letter arrives at home.

#### TC • نانێک بۆ سبەی

V07 → V01 → V08 / S13 + S01 + S15

«بەیانییەک چووم نانەکە ببەم، بینیم دوو نانیان لە شوێنی یەکەکە داناوە.»

Fit the flour shelf in V07, decipher the scorch at V01 and set a seat in V08. Follow one loaf back to the family that received it the preceding winter. They have been quietly making the next loaf.

- Start a rotating oven and see families trade days on the schedule.
- Keep a covered shelf filled anonymously. A traveler returns the favor during a future storm.

#### TD • دوو دەست و یەک دەزوو

V02 → V11 → V05 / S04 + S22 + S09

«کاتێک دەستم لەسەر گرێکەی دانا، زانیم کە ئەویش وەک من بە دەستی چەپ کاری کردووە.»

Copy a left-handed stitch at V02, turn the V11 child’s house upside down and mark silent beats at V05. The same child made a tiny door at every stop while two women mended the travel bag. She is now گوڵستان. Compare the old photo and her account only if already known.

- Invite her to add a new border at home. The ending shows the little open door.
- Teach the reverse stitch in the workshop and the next apprentice adds a window.

## 08 • People, schedules, family and shelter

Build **96 distinct named residents in 48 households**, plus the custom player. V01–V12 hold six residents each. V13–V24 are smaller settlements, each with a pair of siblings, two special landmarks, neighbors who visit by schedule, a side story and two connecting trails. Every resident has a permanent bed ID, one home, an occupation, a reason to be out today, a relationship, a favorite object and one detail that can be learned in conversation. Household, kinship and current location are separate. A relative may live next door. Nobody lives in a menu.

Use named anchors and time intervals. A baker starts work at 05:00. A shepherd leaves at 06:00 and returns near dusk. A weaver works in morning light and teaches at 15:00. A host is available later. For remaining residents use home 06:00–08:00, work 08:00–12:00, lunch 12:00–14:00, work or errands 14:00–18:00, family or tea 18:00–21:00, then sleep until 06:00. Rain moves work inside. Market days override work. Assign every resident one valid location at every minute including midnight. Offscreen schedules update in data. Never instantiate bars of portraits or crowds. A night arrival can knock, leave a message, use a guest mat or wait until a selected hour. A missed appointment offers another meeting.

Track trust from 0 to 5 with transparent reasons. A kept promise, an honest return or a useful task can raise it once. Repeating the same greeting cannot farm trust. Trust 1 reveals a personal detail, 2 permits borrowing, 3 offers a family supper or spare bed, 4 shares a personal account and 5 permits a workshop collaboration. Make apologies and restitution possible. Main evidence has a respectful fallback and cannot depend on maximizing trust. Different family members hold different opinions.

**Home in V01** has a personal bed, family kitchen, small garden, repairs bench, letter hook, private shelf and walnut chest. پیرۆزە remembers the cloth, ڕووناک tends the garden and cares about who gets to eat, ئارام wants to draw the trails you describe. Your neighbor هێڵین is the young courier. Each return updates at least one object and one line. Family dinner is optional and repeatable. It should produce a different conversation after a hard trip, a gift, a first discovery and every major milestone. Add a weekly visit from a friend made elsewhere. Give visits a physical sign such as a second coat at the door.

Sleep at home free, in a guest room by invitation, at an inn for 5 coins, on a public travelers’ mat for free or near a marked campsite with shelter and firewood. Show expected time, food, warmth, water, cost and next available meeting before confirming. Remember the last real sleeping place, bed ownership and stored goods. A shortcut to home may only be used after walking the trail once. Give the player meaningful home improvements, including spare bedding, a food shelf, a guest lamp and a new loom. Each must change one action and the visible room. A cat may adopt the doorstep after three different suppers. Following it occasionally reveals a shortcut. It never solves a required puzzle.

## 09 • Survival, money and the things you carry

Keep one quiet HUD. The player should see the stone road and hear water before seeing meters. A compact status cluster opens to show exact values and rate of change. Start in the standard setting with food 80, water 85, rest 90, warmth 85, all capped at 100. Grant 12 fictional coins, two breads, a full waterskin and the journal when leaving home for the first time. If the player already collected one, grant only what is missing. Start gear is separate from the mystery satchel.

- One game hour lasts about 75 active seconds in a settlement. Faster trails can advance time by authored segments using progress on the path. Never apply both real-time drain and travel cost to the same segment. A full ordinary day is about 30 active minutes. Pause time during dialogue, inventory, maps, puzzles, backgrounding and system interruptions. Wait and sleep advance the simulation explicitly.
- Per active hour lose 3 food, 4 water and 3 rest. Walking exposed paths costs another 2 rest per hour. Hot dry stretches add 2 water loss. Cold exposed paths cost 8 warmth per hour. A cloak reduces cold loss to 2. A fire or heated room gives 20 warmth per hour. A water serving restores 25. Use integer simulation minutes and carry fractional values across saves. Early daylight gives enough margin to visit a neighbor without shopping.
- Beds give 12 rest per sleeping hour, a basic mat 8 and a camp 7. Food and water drain during sleep at 1 per hour with a visible preview. Sleeping at home or a staffed shelter provides emergency water and bread if needed. No real-time absence penalty. At 25 provide a non-color warning. At 10 reduce sprint capacity, never ordinary movement. At zero allow a short visible opportunity to recover. Then a family brings the player to the nearest safe shelter. Move to morning or two hours later, whichever comes first. Set each depleted meter to at least 35. Lose at most 2 loose coins in the standard setting. Preserve all essential items, choices and solved steps. Do not create a second collapse before the player regains control.
- Difficulty options are «چیرۆک» with half need drain, no coin loss and early hints, «گەشت» with the values above and «ڕێگای سەخت» with 1.35 times the drain, richer weather and multi-stage expert versions of puzzles. Explain changes before selection and allow switching without restarting. Everyone can finish every story.
- Add clear dawn, midday, evening and night changes. Rotate spring rain, warm harvest days, autumn winds and higher winter snow. Use a short fictional calendar with a season every seven days. Keep old paths recognizable. A specific view or celebration can be revisited from the memory book without moving the calendar. No critical quest expires. Warn of weather, show at least one sheltered detour and let the player wait safely.
- Earn 6 coins plus bread by helping at the oven, 8 for sorting apples, 10 for a delivery between two villages, 12 for repairing a loom or 15 for guiding a flock on a difficult trail. These are playable jobs with small skill variations. Each family provides at most one paid shift per day. Barter is available. Use whole coins only. Buy at the listed price and sell ordinary goods at half price rounded down. Apply bounded discounts and reject arbitrage. Starting dinner, water and somewhere to sleep must be reachable on zero coins from any inhabited location.
- Every find labeled «هەڵیبگرە» goes into the player’s possession. A borrowed keepsake may be carried until returned. Use optional «داوای بکە» on owned objects before pickup. The world distinguishes scenery, a useful find, something on loan and a family heirloom. Display what will happen before a gift, sale, use or return. Record where and from whom an object was found. Even a returned item stays in the discovery album with its provenance and sketch.
- Give the player 16 ordinary slots and 12 kg, upgradeable to 24 slots and 18 kg by weaving an extra pocket. Use a weightless protected journal section for evidence, heirlooms and key items. It can always accept the main piece. For a full bag allow swap, stack, hold in place, mark for later or send to a host’s storage. Never discard automatically. All discovered loose items persist by instance ID. Store cargo, split stacks, pin favorites, compare, drink, equip, lend, return, give, sell and recover dropped items. A sleeping mat is not a deletion boundary.
- Double-tapping a pickup, reloading during a purchase, declining a gift or leaving during a repair must never duplicate a reward. Treat removal from the world, bag update, quest effect, coin change and event record as one checked transaction. Track item definitions separately from instances. A refreshed orchard has a new harvest ID. Story objects never respawn.
- Let bread and cheese form a traveling meal, walnuts and yogurt a quick bowl, pomegranate and water a drink. Cook dolma with a host using the family’s ingredients after a kitchen puzzle. Yogurt and dolma keep one game day, bread and cheese three, nuts keep indefinitely. Display freshness. A kitchen or cool cellar extends freshness. A spoiled item becomes compost with confirmation. Story items cannot spoil. Never consume the finale stock. Treat the fictional recipes as game rules.

### Inventory catalog

Use the following as the first balance pass. A price of 0 indicates a protected object or a wallet transfer, never a repeatable free shop sale. Food, supplies and ordinary inventory use the stats below. The game can add special goods from optional stories using original item symbols while preserving all 72 supplied art IDs.

| Key | Name | Group | Grams | Coins | Where to find it and how to use it |
|---|---|---|---:|---:|---|
| `kilim_piece` | پارچە ونبووەکە | story | 0 | 0 | Inside the reinforced base of the satchel. One original only. |
| `satchel` | خورجیی کۆن | story | 0 | 0 | Unhook from the wayhouse bench after identifying the seam. Travels with its own replacement lining. |
| `clove_apple` | سێوی مێخەک‌ڕێژکراو | story | 0 | 0 | Found dried in the family chest. Use a fresh apple to make a separate successor at the ending. |
| `brass_key` | کلیلی کۆن | story | 0 | 0 | Home window ledge. Opens the chest. The similar music-box key in S24 is a separate temporary instance. |
| `letter` | نامەی داخراو | story | 0 | 0 | V04 chimney recess. The sealed keepsake in S08 is a separate letter. |
| `bell` | زەنگۆڵە | evidence | 0 | 0 | V03 by the split oak. Ring or dampen during the herd puzzle. |
| `klash` | کڵاش | gear | 450 | 18 | V06 workbench after permission. Equipped reduces exposed-path fatigue. |
| `clay_jug` | گۆزە | tool | 700 | 5 | V08 by the oven. Holds three extra water servings. |
| `daf` | دەف | evidence | 0 | 0 | V05 storeroom with the musician’s approval. Return after rehearsal. |
| `shimshal` | شمشاڵ | evidence | 0 | 0 | V05 under the tea table. Learn an optional shepherd call in S10. |
| `spindle` | دووک | evidence | 0 | 0 | V02 fallen leaves. Wind a thread to see its twist. |
| `copper_bowl` | تاسی مسی | evidence | 0 | 0 | V01 spring. Tip to read markings and reflect light. |
| `bread` | نان | food | 180 | 3 | Bakery, oven shelf or trail cache. +26 food. |
| `walnuts` | گوێز | food | 80 | 2 | Walnut tree or pack stop. +12 food. |
| `yogurt` | ماست | food | 220 | 4 | Dairy or morning market. +15 food and +10 water. |
| `dolma` | دۆڵمە | food | 350 | 8 | Kitchen or guest dinner. +52 food and +10 rest. |
| `cheese` | پەنیر | food | 150 | 5 | V03 dairy and markets. +24 food. |
| `pomegranate` | هەنار | food | 290 | 3 | V02 orchard and markets. +10 food and +22 water. |
| `lantern` | فانۆس | gear | 510 | 14 | V09 dock or borrow at any shelter. Light shows scratches. Never required for basic visibility. |
| `rope` | پەت | tool | 480 | 6 | Shepherd hut or pack station. Secure a shorter crossing. A public route remains. |
| `coin_purse` | کیسەی پارە | money | 0 | 0 | An abandoned cache or a task reward. Transfer the exact coin amount once and keep the purse icon. |
| `journal` | دەفتەری گەشت | story | 0 | 0 | Bedside at home. Automatic copy under the journal tab. |
| `waterskin` | مەشکەی ئاو | gear | 300 | 6 | Family entrance or market. Holds four servings. Add 250 g for each full serving. |
| `cloak` | کەپەنەک | gear | 1300 | 20 | V06 hut or a loan at a shelter. Reduces cold loss by three quarters. |
| `apple` | سێو | food | 160 | 2 | V10 orchard or home. +12 food and +8 water. |
| `cloves` | مێخەک | supply | 30 | 3 | V10 spice shop. One packet contains twelve cloves. Family reserves finale materials. |
| `lamp_oil` | ڕۆنی فانۆس | supply | 220 | 3 | Markets or a marked shelter cache. Adds four hours of lantern fuel. |
| `sewing_kit` | دەرزی و دەزوو | tool | 70 | 5 | V11 workbench or home sewing tin. Repairs and reinforces. |
| `firewood` | داری سووتاندن | supply | 800 | 2 | Marked dry branches or yard pile. One bundle heats a camp for one rest. |
| `old_photo` | وێنەی کۆن | story | 0 | 0 | V12 overlook. In exploration use only its curled paper back. Reveal the picture in conversation. |
| `sickle` | داس | tool | 580 | 10 | V07 granary. Harvest ripe wheat on a marked strip and take a share. |
| `hoe` | کولەنگی بچووک | tool | 1100 | 11 | V02 orchard. Furrow two garden plots in a single work action. |
| `trowel` | بێڵچە | tool | 420 | 6 | V21 garden. Transplant seedlings or uncover a marked loose stone. |
| `watering_can` | ئاوپژێنی باخچە | tool | 760 | 8 | V01 yard. Water three beds with one trip. Draw water for garden use only. |
| `basket` | سەبەتە | gear | 380 | 8 | V22 herb court. Separate fresh produce into two extra produce-only stacks. One equipped basket maximum. |
| `seed_pouch` | تۆوی گەنم | supply | 130 | 2 | V07 mill. Plant in a prepared patch and harvest after three watered dawns. |
| `kettle` | کتری | tool | 620 | 9 | V24 campsite. Brew tea at a stove. Unlock a roadside conversation. |
| `tea_glass` | پیاڵەی چای | food | 180 | 2 | V05 teahouse. A shared glass adds 10 rest and 10 warmth once per serving. |
| `stockpot` | مەنجەڵ | tool | 1100 | 13 | V08 kitchen. Make soup or family-sized dolma at a hearth. |
| `saj` | ساج | tool | 1450 | 12 | V01 bakery. Bake flatbread at a camp or borrow a fixed one. |
| `mortar` | هاوەن | tool | 1300 | 8 | V10 spice stall. Grind dried mint with salt for a family recipe. |
| `rolling_pin` | تیرەی هەویر | tool | 240 | 4 | V08 oven. Roll dough with even pressure to improve yield. |
| `blanket` | بەتانی | gear | 1100 | 14 | V18 inn. Add two rest per hour on a camp mat or lend to a guest. |
| `tent_roll` | کەرەستەی چادر | gear | 1950 | 28 | V24 tent. Pitch at marked camps during rain. Pack and move it later. |
| `compass` | قیبلەنما | gear | 150 | 12 | V17 tower. Show bearing and a non-color off-route cue in fog. |
| `walking_staff` | گۆچان | gear | 430 | 7 | V03 pasture. Reduce the extra exposed-path rest cost from 2 to 1 when equipped. |
| `tinder_box` | سندووقچەی ئاگر | tool | 120 | 5 | V15 camp. Light a designated cold hearth with a bundle of wood. |
| `wool_socks` | گۆرەوی خوری | gear | 170 | 6 | V06 workshop. Delay cold warning by providing 8 temporary warmth once per rest. |
| `hammer` | چەکووش | tool | 650 | 9 | V04 carpenter. Seat pegs during bench and roof repairs. |
| `wood_saw` | مشار | tool | 730 | 11 | V13 mill yard. Cut a supplied workpiece into a pair of fitted boards. |
| `pegs` | بزمارە دارینەکان | supply | 180 | 2 | V16 crossing. Fasten a bridge plank or build a shelf. One bundle per repair. |
| `planks` | تەختەی دار | supply | 1200 | 4 | V04 workshop. Build a shelf, seat or a dry walkway. Stored materials can be delivered. |
| `wool` | خوری مەڕ | supply | 270 | 3 | V03 sheepfold. Spin or line a cloak. One washed bundle for each repair. |
| `shears` | مەقەستی خوری | tool | 380 | 8 | V11 loom court. Trim prepared fleece and cut fringe to a measured line. |
| `honey` | هەنگوین | food | 310 | 6 | V14 apiary. +18 food. Mix with bread at the bakery. |
| `bulgur` | ساوەر | supply | 220 | 3 | V13 watermill. Cook with lentils in the family pot. |
| `lentils` | نیسک | supply | 190 | 2 | V07 granary. Combine with bulgur and onion for a warm meal. |
| `grapes` | ترێ | food | 230 | 3 | V19 vineyard. +14 food and +12 water. Dry on a rack for a travel ration. |
| `mulberries` | تووی وشک | food | 100 | 3 | V08 mulberry table. +16 food. Keeps for the season. |
| `mint` | پوونگە | supply | 40 | 1 | V22 spring. Add to yogurt, tea or the kitchen drying rack. |
| `salt` | خوێ | supply | 100 | 1 | V20 trading table. Season a cooked dish. One small bag provides three pinches. |
| `olive_oil` | ڕۆنی زەیتوون | supply | 300 | 5 | V19 press. Cook eggs or onions. Distinct from lamp fuel. |
| `milk` | شیر | food | 310 | 3 | V03 dairy. +10 food and +12 water. Turn into yogurt in a host kitchen. |
| `eggs` | هێلکە | supply | 165 | 3 | V01 henhouse. Collect an allowed clutch and cook at the hearth. |
| `onion` | پیاز | supply | 160 | 1 | V13 garden. Cook with lentils or a share of eggs. |
| `tea_leaves` | چای وشک | supply | 60 | 2 | V10 stall. Brew two glasses with the kettle. |
| `fishing_rod` | قامیشی ماسیگرتن | tool | 430 | 9 | V09 dock. Recover a floating satchel strap or try an optional line-fishing game. |
| `fishing_net` | تۆڕی ماسیگرتن | tool | 690 | 10 | V21 jetty. Retrieve drifting supplies and remove debris from the reeds. |
| `oar` | پارۆ | tool | 950 | 8 | V09 boat shed. Reduce drifting in the boat puzzle. A loan is always available. |
| `whetstone` | بەردی تیژکەرەوە | tool | 420 | 4 | V20 coppersmith. Restore the condition of a harvesting or woodwork tool. |
| `wax` | مۆمی هەنگ | supply | 120 | 4 | V14 apiary. Waterproof a mail wrap or seal a boat patch. |
| `wool_sash` | پشتێن | gear | 240 | 9 | V11 weaver. Equip one extra non-consumable quick action, or give as a guest gift. |

### Where a tool becomes a story

Design combinations so the journey changes with what is in the bag. If the player finds a tool early, let them use it right away. Fixed workshop equivalents, shared supplies or a different path keep progress possible. Wear applies only to working tools. Give them 20 successful jobs before a tune-up, a visible warning at 3 and free basic repair at home. Failed attempts consume no supplies. Lock the quest’s last usable tool against loss until a replacement is offered.

| Activity | Requirements | Play and result |
|---|---|---|
| Bake for the road | Community flour, one water serving, rolling pin, saj | Roll three even passes, flip when the edge bubbles, earn two breads. The bakery’s flour share is daily. |
| Rain meal | Lentils, bulgur, onion, one serving of water, heated pot | Pick the simmer using steam, then share two servings or keep them. Each adds 38 food and 15 warmth. |
| Breakfast | Eggs, olive oil, hearth | Stir until the ring sets for 30 food. Breakfast with family adds a new line. |
| Make repairs | Hammer, board, pegs | Hold the board steady, line up holes and tap the pegs in order. A shelf adds four storage slots once. |
| A dry night | Tent roll, blanket, wood, fire kit | Choose a marked camp and set its tether points. Wind changes the sheltered side. A dry camp yields 9 rest per hour including the blanket. |
| The protected letter | Beeswax, cloth from a host, thread | Trace an edge seal. A letter delivered dry reveals a private reply after rain. |
| Better travel | Wool, spindle, sewing kit, loom station | Follow the correct over-under rhythm. Choose a bag pocket upgrade or a cold lining. The other upgrade remains available later. |

These are game interactions. Keep the crafts specific to these fictional households. Track cooked outputs as recipe instances with the dish, corresponding base icon and a distinct label. Permit kitchens to supply a missing essential tool for the duration of the activity. Never make the player haul a whole kitchen to a mountain pass.

## 10 • Stories, dialogue and learning

Give every story a curiosity, a physical action, a revelation the player can infer, and a later change. Use the 36 authored side stories in §07. Write the actual branching Sorani conversations in data. The supplied hooks are scenes to dramatize. Every choice needs an immediate line, a durable fact and a later callback in the right location. On return, show a physical sign that persists. No repeated acceptance or reward after replay. Keep conversations short and let people talk about their own lives instead of handing out objectives at first sight.

A good short scene is S01. Start with the smell of a loaf left too long, pause beside the oven, rotate the loaf and find the mark. Allow the player to ask the baker before reading the old route note. The exchange should sound like this.

| Speaker | Live line or choice |
|---|---|
| ئامینە | «دەستی لێ مەدە، ئەوە هێشتا نەسووتاوە!» |
| Player | «خۆ نانەکە ڕەش بووە، پوورە ئامینە.» |
| ئامینە | «وەریگێڕە. ئەو مانگە بچووکە دەبینیت؟» |
| Player | «ئەوە هەمان نیشانەی سەر بەردەکەی ڕێگای ئازادە.» |
| ئامینە | «بەفر کە دەتوایەوە، یەکەم نانم بۆ ئەو ڕێگایە بوو. شوانەکان دەیانزانی دەتوانن بگەڕێنەوە.» |
| Choice A | «با ئەم نانە بۆ ئازاد ببەم.» |
| Choice B | «با نیشانەکە لەسەر خشتێک بکەین تا باران نەیسڕێتەوە.» |
| ئازاد, A later | «نانەکەت هێنا. ئەمجارە من نانی ڕێگات بۆ ئامادە دەکەم.» |
| ئازاد, B later | «دوێنێ باران ڕێگاکەی شۆردەوە. مانگە بچووکەکەت هەر لەوێ بوو.» |

Add a personal book named «دەفتەری ڕەچەڵەک» with a contacts index, recipes, the reversible thread map, field sketches, remembered words and an album. Each landmark holds one optional observation unlocked by doing or noticing something. Example at the dye courtyard, turn the thread over and compare its wet tone with a dried sample. The entry records what ئاڤان showed the player and where. Distinguish family recollection, original fiction and sourced cultural information. Keep a source register for factual notes. If a fact is uncertain, make it an explicitly personal observation or leave it for review. Never invent historical quotations or flatten regional language and dress into one rule.

### Six memories from home

Trigger the six older Rechelek object memories inside this new story. Keep them optional, 30–60 seconds, each playable as a small object interaction. Use the supplied Sorani text where present, retaining the family voice and correcting only genuine slips. Each leaves a change at home. Skip safely, replay without re-awarding, and allow a text setting with no sound. The family chest contains the dried apple first, but only the new apple ritual resolves its memory.

| Object | New playable memory | What stays |
|---|---|---|
| کڵاش | Run a fingertip along the sole on the evening the grandfather prepares a pair for the first journey. | Shoe prints by the family threshold. |
| گۆزە | Tilt a jug to share three portions at a spring where neighbors once exchanged news. | A cool jug under the window. |
| دەف | Leave the missing silent beat in a family wedding rhythm. | A short original rhythm at gatherings. |
| بەڕە | Follow two hands’ paths as alternating threads, each with a different weave. | A little sampler on the wall. |
| شمشاڵ | Repeat an evening shepherd call using notes, raised symbols or haptics. | A distant answer at the end of the day. |
| سێوی مێخەک‌ڕێژکراو | Compare the dried keepsake with a newly decorated apple at the family table. | A fresh apple on the shelf and the old one in the chest. |

## 11 • Difficulty, discoveries and the finale

Offer a system of observation, experiment, consequence and retry. Teach gestures with an object reacting to touch. The first two tasks the player actually encounters introduce the moves, regardless of region. After three solved cases layer two clues together. After seven, combine weather, access and route preparation in advanced variants. Keep clues trustworthy. Wrong attempts should explain themselves through a visible change. Provide undo, restart step, a hint after two failed tries and an opt-in guided solution after four. Difficulty can change mid-task without losing progress. Any timing, sound or color dependence must have an alternative. Save the current stage when the phone locks.

### The wayhouse

The journal’s seam has four sides. Start at the loose orange tail, move clockwise along three knots on each side, following motif order by fixed position 1–12 in §06. Explain the system with one loose practice knot. `lift` means raise the long loop, `under` means pass the short end through the marked gap, `turn` means rotate the sample half a turn until the thread aligns. The next motif remains visible. The world map itself never rotates. Encode motifs using silhouette and labels. Do not require memorizing colors, a sequence of arbitrary passwords or twelve return trips. Save after every side. A mistake resets only the current move. Optional expert mode asks players to infer the last stitch of each side from the fabric before checking the journal.

After the last move, the double bottom opens along its repaired seam. Award **one and only one** `kilim_piece`. Show the orange tail physically lining up with the original edge. Use a prepared spare panel to reinforce the bag before the party leaves. The replacement material is provided by the keeper. If the player had guessed the correct bag earlier, acknowledge that. If they already know who drew the little house, let them send a personal invitation.

### The promise

At home, let all three women take turns speaking. Use the extra seats, lights, supper and music the player earned. The storyteller puts the first removable holding stitch through the family cloth with the two original weavers, honoring the promise under every ending. Lay out one fresh apple and twelve cloves. Each press lights a lantern on the reverse journal map in the actual order the player first solved the village cases. Each set of three brings back a short remembered line. A tap-to-place accessible mode and a quiet skip preserve the same ending state.

| Speaker | Line |
|---|---|
| گوڵستان | «من ئەو دەرگایەم چنی. تەنها یەک دەرگام بۆ کردبوو.» |
| پیرۆزە | «ئەی ئەو دووەمە؟» |
| گوڵستان | «تۆ پێت وتم، ئەگەر مێوانێک هات و یەکێکی تر ویستی بڕوات، با لەبەر دەرگا چاوەڕێی یەکدی نەکەن.» |
| گوڵبەهار | «ئەمجارە دەرزییەکە بدەنە دەستی خۆی.» |
| پیرۆزە | «{player_name} گیان، ئێستا تۆ بڵێ. لە کوێی دابنێین؟» |

Provide three choices with reversible previews and explicit confirmation. Preserve a save from before the decision.

- **«لە ماڵەوە»**. Finish sewing the star back into the kilim. It lies before the blue door at home. The repaired traveling bag receives a newly woven star. After the credits a guest arrives asking for the pattern.
- **«لە ماڵی دوو دەرگا»**. Mount the historic patch in a protective woven frame at the refuge. The family makes a matching square for the home rug. Visitors leave a fresh letter each market day. Find one from a family affected by a side choice.
- **«با گەشتەکە بەردەوام بێت»**. Set the star inside a removable pocket in the restored bag. A trusted courier takes it onward, and the player can visit its current host on the atlas. The home rug receives a new square carrying the player’s chosen motif. No duplicate original exists.

Every ending gets a closing breakfast echo unique to the earliest promise kept, a quiet Newroz gathering when chosen by the player, and a return to free exploration. Imply the gathering with footprints, linked scarves, music and a moving line of lantern light. Human art is still dialogue-only. Finish with the established family line «داپیرەم دەیگوت، هەندێک بەڵێن... بۆنیان هەیە.» then «چیرۆکەکانمان زیندوو دەکەینەوە» and the Rechelek logo. Let the player keep their house, unfinished stories and map after credits. No perfect-ending penalty for missing optional work.

## 12 • Visual direction and phone interaction

Treat the terrain as a miniature Kurdish landscape built in depth. Use real walkable three-dimensional ground with a consistent elevated near-orthographic camera. Start around 38 degrees down and a diagonal yaw near 35 degrees. Tune using actual narrow-phone screenshots. Compose a foreground branch or low wall, a clear playable middle and atmospheric mountain silhouettes behind. Aim for a hand-built diorama of stone, walnut wood, earth plaster and wool. Let the typed names and the clues carry the graphic detail.

Build paths, roof heights, stairs, occlusion, interiors, bridges and barriers in code or modular meshes. A door must lead to a real space. Connect navigation between levels with validated links. Use a low stair ramp for movement with visible steps above it. Only the surface under the active pointer should receive a tap. Test rooftops directly above courtyards. Fade obstructions between the camera and marker. Follow with damping, a small dead zone and modest look-ahead, never motion that makes a stationary tap miss. Avoid constant camera drift. No mandatory camera orbit. Hide only the near cutaway wall indoors. The marker must stay visible at every elevation.

Use `Art/03_Places` for the 48 atlas landmarks, location detail cards, visual reference and matching far scenery. At close range derive a real navigable layout from each picture. Add independent real lit doors, water, moving mill wheels, foliage, lamps, smoke and connected ground. A picture of a bridge cannot supply its collision. Place collectible objects at world coordinates with subtle sound or a thin glow within reach. Open the corresponding inventory PNG when found. Use no full-screen scene collage. Do not load every texture when the title starts. Scale each sprite by its visible bounds, preserve alpha and aspect ratio and keep linear filtering appropriate for slightly reduced art.

| Brand role | Color | Use |
|---|---|---|
| Thread | #F37205 | player knot, active stitch, selected option and focus |
| Charcoal | #111110 | readable dark type and night shadows |
| Warm paper | #F7F4ED | journal, subtitles and quiet daylight highlights |
| Walnut, pomegranate, sage | #5A3B26, #A8322D, #7E8C69 | environment and material accents |

Use dark text on orange buttons. Reserve the logo for the short splash and ending. Keep the orange highlight rare enough to find. Never bake Sorani lettering into images. Keep indoor lamps, grazing sunlight, night fireflies and fog economical on mobile. Produce different silhouettes, materials, food and sound for each region without treating one village as the template for all Kurdish life.

**Phone layout**. Android is the first build. Support an iOS export preset and a responsive test window for development. Use a portrait 9:16 reference, 1080 × 1920 artwork and scalable logical controls. Fit tall screens around 19.5:9 and 20:9, smaller phones, tablets, cutouts, gesture navigation and system font scaling. Never force keyboard, mouse, two simultaneous thumbs, precise long drags, device tilt or landscape rotation. Keep comfortable tap areas of at least 48 logical units, space adjacent actions and support left-handed placement. Keep important actions in the lower third. A dark outline, a label, texture and sound should communicate state even with color cues off.

- Tap a walkable point to travel, tap an object to approach its nearest valid interaction point, tap again to cancel movement. Offer hold-to-steer or an optional floating joystick. Swiping the journal must never start walking. On unreachable taps show a brief local reason and the nearest usable entrance. Do not teleport silently.
- The main view uses one expandable status cluster, a small map tab, one context action and a collapsible bag. Put the active goal in a single dismissible line. Near a contact show «قسە بکە» with their name. Near a pickup show «هەڵیبگرە» and its small icon. No permanent screen full of debug bars.
- The map remembers its zoom and selected route. The bag has grouped filters, long-press details mirrored by a visible details button, carry weight, protected evidence, freshness and estimated use. Android Back closes the highest overlay first, then opens pause. Warn only for an irreversible local action.
- Keep optional reduced motion, left-handed input, text scale 100–160%, strong contrast, captions, independent sound buses, disable vibration and puzzle assists. Respect silent play. Test at logical widths 320, 360, 393 and 430 with at least two aspect ratios. Use logical padding and safe areas. Test with keyboard up, interruption during a transaction and rapid repeated taps.
- Shape Sorani with the engine’s advanced text support. Use the included Rabar_038 for headings and actions and the slightly lighter Rabar_043 for dialogue and body text. Preserve the supplied font outlines and spacing. Use the paired face for missing glyphs. Do not search for, download or substitute other font families. Keep actual characters connected and never reverse strings. Verify ڕ، ڵ، ێ، ۆ، ە، ڤ, joining, punctuation, ZWNJ, wrapped choices, mixed-script player names and Kurdish digits. Mirror UI order, never geographic directions, weave clues or real-world left/right puzzles. Set all copy in local UTF-8 files. Use the bundled fonts for Latin text as well. Format displayed quantities as ١٢٣. Keep stable IDs ASCII internally.
- Names for actions include «گەڕانەوە»، «نەخشە»، «جانتا»، «خواردن»، «ئاو خواردنەوە»، «پشوو بدە»، «بخەوە»، «بیپارێزە»، «چاکی بکەرەوە»، «ڕێنمایی»، «لەسەر نەخشە نیشانی بدە» and «دواتر دەگەڕێمەوە». Use context-sensitive wording. A shop must show totals before spending.

**Sound**. Build separate ambience, music, effects, voice and interface buses. Start softly with a distant wind, a bowl touching stone, a loom, or a sheep bell. Use original short motifs for transitions. Blend over approximately two seconds. Duck music under speech. Captions and a clear visual cue replace every critical sound. The supplied MP3s cover the earlier Rechelek village, so reuse their individual tracks selectively. Loop only clean sections. No synthetic reading of names, online speech, mandatory headphones or duplicate layers of full mixes and their parts. Voice files can be added by line ID. Missing lines fall back to readable text with tap-to-advance. No cloud service is needed.

## 13 • Engineering contract

Keep an explicit boot path from a clean clone. Use small composable systems and data-driven scenes. If using a new project, organize the implementation approximately as follows.

```text
game/
  project.godot
  scenes/boot/   scenes/world/    scenes/shelter/  scenes/puzzles/
  scenes/ui/     scenes/dialogue/ scenes/home/     scenes/endings/
  scripts/world/ scripts/life/    scripts/story/   scripts/inventory/
  scripts/save/  scripts/phone/   scripts/ui/      scripts/audio/
  data/          i18n/ckb/        art/             audio/             fonts/
  tests/         tools/           export_presets.cfg
docs/
  BUILD.md  PROGRESS.md  QA.md  ASSETS.md  DECISIONS.md
```

- Keep immutable definitions separate from save instances. Build an importer that validates stable IDs, field types, assets, recipients, story references, bidirectional routes, home IDs, seam positions, exit anchors and cooked recipe outputs. Source tables are seeds. Map the listed speaker naturally to the conversation and expand the short English design facts into authored Sorani before shipping. Test the imported result, not just the input.
- Maintain a world clock, movement/pathfinding service, inventory ledger, story state machine, relationships, speaker overlay, audio mixer and save service with clear ownership. A dialogue view may request a transaction but never mutate the wallet directly. Use signals when something changes instead of polling every screen every frame. Evaluate nearby interactions spatially.
- Represent quest progression as facts and stable step IDs. Suggested states are unseen, heard, investigating, solved, witnessed and resolved. Allow investigation before a formal introduction. Model choice, consequence, one-time reward and replay separately. Each branch points to a valid next node or a declared close action. Implement an index for stories triggered on the next morning, first return, storm, completed craft or letter. A callback fires once even if several triggers coincide.
- Save the chosen name and gender key, locale, settings, zone, safe position, travel segment and direction, time, seasonal and weather seed, needs, wallet, inventory instances, unique pickups, placed objects, crops, repairs, trust, bed permissions, store inventories, quest facts, conversation node, puzzle step, known routes, discovered landmarks, queued callbacks, ending and current holder of the single original piece. Derive offscreen schedules instead of simulating 96 actors each frame.
- Keep three local profile slots, a rotating autosave and last verified backup per profile. Write to a new temporary file, parse and validate before replacing the active save. Maintain schema versions and tested migrations. Never silently overwrite an unknown newer schema. Save at safe actions, on backgrounding, at scene changes, after each irreversible interaction and at modest intervals. Restore to the last valid nav point with the same state. A crash on the final seam cannot award a second patch. A private local export/import is optional. No accounts, telemetry or private data upload.
- Stream the active cell and the next probable one. Unload distant assets, pool ambient details, batch static scenery, limit transparent overdraw and avoid heavy real-time effects. Keep a 30 fps battery option and a 60 fps target on suitable hardware. Measure worst frame times, texture usage, cold start and memory after repeated village changes. Use low, medium and high presets that preserve readable clues. Record device or emulator, build and actual numbers. Label all unmeasured targets honestly.
- Use the installed engine’s documented flags. Detect `godot4` or `godot` and verify the engine version. Example development commands for a project in `game/` after the runner exists follow. Adapt paths to a reused project. Keep build output outside imported assets. Never fabricate a successful command or use release credentials without authorization.

```sh
python3 tools/check_seed.py
godot --version
godot --headless --path game --import
godot --headless --path game --script res://tests/run_all.gd
godot --path game
mkdir -p builds
godot --headless --path game --export-debug "Android" ../builds/Rechelek-debug.apk
```

## 14 • Production order

1. **Boot and input.** Audit the existing files and run the seed checks when available. Implement the actual mobile title, name keyboard, two text choices, the home floor and moving knot, a pickup, the speaking-only dialogue view and save/reload. Check back navigation and alpha edges. Do not spend the first work session solely on planning or building a map.
2. **A complete short journey.** Make V01, V03 and V15 walkable together. Implement the first family scene, M01, M03, the baker’s S01, the quiet bell S05 and the draft in the cave S27, shelter, cooking, a purchase, two branches and a changed return home. Visit the refuge early. Test in both travel orders. Give the user a runnable checkpoint when possible and continue.
3. **Connected landscape.** Add all 24 settlements, 48 illustrated landmarks and 44 trails. Gate no region behind a menu level. Implement physical transitions, a return path, route estimation, day/night, weather, emergency assistance, invitations, offscreen schedules and household storage. Check a complete loop in each region.
4. **The mystery.** Implement every main challenge as a distinct interaction, all twelve stitch facts, the clue reversals, one true item, the reunion and three playable endings. Run the shortest valid route and a reverse case order. Test spending every loose coin before the ending.
5. **Life beyond the ending.** Complete the 36 optional stories, their four linked conclusions, kitchen and repair activities, the six family memories, knowledge notes, the whole inventory and callbacks. Keep each ending playable after the credits. Complete Sorani review, button focus, accessibility and audio.
6. **Performance and delivery.** Profile the heaviest weather, the busiest shop, the deepest inventory, opening and closing the map, resuming on a weak phone, each ending and repeated movement between regions. Fix verified issues. Produce a debug Android APK when the required toolchain exists and an iOS preset with exact untested requirements. Prepare the clean, runnable source ZIP and a short Sorani README. Never claim a phone build from a desktop screenshot.

## 15 • Completion tests and handoff

Maintain `docs/QA.md` with actual command, result, evidence, failure reason when blocked and retest outcome. A missing device or SDK is an explicitly untested case. Use automated tests for pure logic and manual or captured phone tests for touch, composition and readability. Include the cases below.

- [ ] Fresh offline install, name entry with «ڕۆژین», «ئارام», a mixed-script name and maximum length. Both character choices have equal access. The custom name survives a restart and appears correctly in family dialogue.
- [ ] No human art on title, selection, movement, atlas, silent choices, paused dialogue, memories without live speech or credits. One matching speaker at most on a spoken line. Reopen after suspension, switch speakers, skip and close. A person without an asset uses no substitute face.
- [ ] Validate exactly 72 base pickup records, 48 landmark keys, 18 speaker paintings, 24 settlements, 44 distinct two-way routes, 96 residents, 48 households, 12 main cases, 36 side stories, four linked conclusions, six family memories and three ending paths. Check all shipped references and all PNG transparency, not just counts.
- [ ] Walk all route directions, change route midway, enter a house, pass under and over a bridge, touch a roof above another floor, meet a host in rain, find a sleeping resident and recover from a failed approach. Check nav connectivity in all weather and all translations.
- [ ] All 12 cases are solvable in any visit order. Test all 4,096 subsets for the final permission rule, repeat acquisition, early wayhouse access, clue delivery after skipped speech and replay after resolution. Verify 11 cases never release the piece and the last case does. The original can occupy exactly one holder after recovery.
- [ ] Simulate an early rescue from exhaustion with zero money, a full bag, no lantern fuel, hunger at night, scheduled weather changes, free food, guest shelter, broken tool and a key item picked up before its giver. Verify no progress is lost and no permanent loop results.
- [ ] Verify sale and buyback math, full inventory, split/merge, freshness on reload, loans, a crop over midnight, no repeated paid shift, no free goods exploit and double tap during purchases. Restart immediately after trading, finishing a puzzle and confirming an ending. Test fallback to backup and a migrated profile.
- [ ] Play both outcomes for every optional story and linked arc. Test a story completed ahead of its lead-in and a later callback in a different village. Verify a visibly different supper, ending and postgame sign depending on choices. Check all three ending saves still allow exploration.
- [ ] Review picked-item art, at least one place per region, every portrait on a real dialogue panel, wrapped Sorani, keyboard, notches, maximum text, muted play, single-tap alternatives, memory pressure and offline relaunch. Check actual export size and installed launch where possible.
- [ ] Deliver source, build if available, repeatable commands, controls, content-editing notes, asset credits, tested devices, known limitations and a compact progress log. Leave real tasks unchecked until their actual tests pass. Never replace unimplemented regions with a completed checkbox.

**Start now.** Read the available files, report your first concrete implementation target in a single short paragraph in Sorani and start coding. Keep working toward a playable complete game. If resuming an existing implementation, run the last passing test first and move to the next unmet acceptance criterion without rebuilding working systems.
