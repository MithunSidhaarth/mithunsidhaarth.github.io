# MithunOS v3: handoff

Live: https://mithunsidhaarth.in (GitHub Pages, branch `main`). Working branch: `v3`, merged by pull request. Old site: `/v2/`.

## The idea (keep this)
- Goal: Awwwards Site of the Day. Black and red terminal world that looks shot on camera, never like a game or a slideshow.
- One person sits on a chair in black water. Seven worlds change in front of him: hero letters, flooded city (Products), TV wall (Projects), red doorway (Writings), root-tangled CRTs (Contributions), greenhouse (Skills), bus stop (Contact).
- One red cursor block travels through everything: loader, hero, every transition, essays.
- Everything relates, reacts to the pointer, and is lit by its own scene. 4K, small details exact.

## Mithun's rules
- He must look like a real boy with attitude, straight back, lit by the scene. Not a "free fire character". Clean heavy hoodie, not crumpled. Size and place as now.
- Transitions must be cinematic, never PPT style. The corridor must never lag.
- No doorbell or intercom idea. Leave the socials row as it is.
- Phone must look as good as desktop. Plain, true sentences taken from the projects. No invented numbers.
- Push live as pieces finish, and show pictures.

## Files in /v3/
- `corridor.js`, `cor/`: loading corridor. Real time on strong GPUs; on weak ones it plays `walk4k.mp4` (AV1) or `walk.mp4` (H.264).
- `gl.js`: raw WebGL2 engine (light layers, water, particles, post). `sets.js`: camera and screen positions. `rooms.js`: products, projects, skills and demos; its top comment shows how to add one with a single `P(...)` line.
- `app.js`: scroll, transitions, `alive()` (head, breath, ripples), Contact finale. `pages.js`/`pages.css`: project stories and essay reader. `sound.js`, `snd/`: sound.
- `img/`: 4K plates. `img/m/`: lighter plates. `img/fig/`: close-ups of him. `img/head/`: 25 head angles per scene. `img/tall/`: upright phone views.
- `/essays` live under `/v3/essays/`. `/quick/`: 20-second page.

- Small behaviours in `app.js`: `NAP` (lights go out after 20 idle seconds), `left()`/`again()` (after the Contact ending), `VB` (the word beside the pointer), tab title when hidden. `404.html` uses `/v3/lost/`.

## Source and tools in /handoff/
- `build_site.py` turned a source folder (same files, with `img/` paths instead of `/v3/img/`) into this repo, and `ship.sh VERSION "message"` published it. Their paths point at the old workspace, so change them first. You can also edit `/v3/` directly and raise every `?v=` number in `index.html`.
- `render/`: Blender scene scripts (`s_*.py`), `head_web.py`, `person_web.py`, `tall_web.py`, `bakein.py`. `boy/`: the figure. `corridor/`: film script. `sound/`: sound synthesis. `tests/`: Playwright checks (`t9.py` is navigation).
- Not in the repo: the raw EXR renders and downloaded 3D assets. The scripts need those assets again to re-render.

## Left to do, in order
1. Done: his head turns in all seven scenes.
2. Done: the chair goes empty when the bus lights hit, on desktop and phone.
3. Done: timed on an Intel UHD laptop at 1280x960. Standing still 11 ms a frame; scene changes 31 ms at full sharpness, so they draw at 60 to 80 percent (`moveK` in `gl.js`). The plate layers are the main remaining cost; compressed textures would be the next big gain.
4. Listen to every sound and balance it. It has only been measured, never heard.
5. Test on a real phone, in Safari, and on the NVIDIA card.
6. Reduce first-load weight, add private analytics, then submit to Awwwards.

## Questions only Mithun can answer
- Provenant: exactly which parts were his, and how did the team place?
- Nirvah: the resume says donor matching was built; the repo says location matching was not. Which is right?
- Is "just one more day..." fine on a site recruiters read? Should the two newer essays be added?
- Is it fine that the Contact finale turns "The Bus Never Came Again" into "The Bus Came"?

## Nirvah repo (not started, nothing changed)
Nine commits (`6c316ef` to `e5901c8`, the last nine on `main`) need new messages, and `backend/db/nirvah.sqlite`, `-wal` and `-shm` must leave the last commit and history (add `*.sqlite*` to `.gitignore`). No code uses them. It needs a force push, so keep a backup first.

## Credits
Sneakers: "Materials Variants Shoe" by Shopify, CC BY 4.0 (modified). Body: MakeHuman, CC0. Keep `/v3/CREDITS.txt`.
