# Rendered 3D

For scenes that are huge, impossible or too expensive to build. Marks: [S] numbers are in `sources.md`, [T] our own tests, [J] judgment.

Renders often look fake because they are too clean, too even and too sharp. [S4]
- Real-world size for everything, small rounded edges on everything: sharp edges don't exist and don't catch light. [S4]
- **Shape before color.** Make everything satin silver, add three long strip lights and turn the object. Where a highlight wobbles or breaks for no reason, the shape is wrong. Car studios do this with clay. [masters]
- Roughness, color and surface vary across each material. One even color kills realism. [S4] One roughness everywhere reads as plastic. [T]
- One clear light direction, bounced light on, and areas allowed to fall dark. [S4]
- Stand things on a real floor, table or wall. A plain white background is for catalogs. [S4]
- A real lens, light blur where a camera would have it, a touch of softness. [S4]
- Cloth needs folds with a cause: gravity, an edge, a hand. [J]
- Render big, look at 100 percent, repair, render again. Say that it is a render. [J]

## What two strict judges taught us [T]
Our first finished renders were ranked high for light and idea, and still called renders with more than 90 percent certainty. The reasons, and what helped:

1. **The hero object gets the most modeling time.** A hammer pressed from a flat outline looked like clay. Built from its real parts (face, neck, cheek, claw, handle through the head), it became a hammer. List the real parts before you start.
2. **Wear sits where use puts it.** Specks and scratches spread evenly by noise are the clearest giveaway. Rust runs down from screws, shine sits where hands and blows land, dirt collects in corners. Paint it there.
3. **Things must really connect.** An even gap around the hammer, water that meets the glass, cloth that gives way under the bowl. Ask: what holds this up, and what happened where they touch?
4. **Holes need depth.** Put the light and the camera on opposite sides, so one inner edge is sunlit. Pure black shapes look like stickers.
5. **Things break in big plates, not in even teeth.** A few large pieces, one thin layer behind, and crumbs on the table.
6. **One wrong detail exposes the whole picture.** If you can't make it convincing, take it out.
7. **A familiar thing next to the strange one.** Adding a book to the return slot made the tools clear in one look.

8. **Use scanned surfaces.** Patterns made by the computer were the ceiling. With photographed scans of plaster, linen, oak and steel, at their real size, both judges put the two pictures first and second, above six prize-voted photos. Free for any use (CC0): [Poly Haven](https://polyhaven.com/textures).
9. **Sun through water draws light.** A glass that throws a solid black shadow is wrong. Calculate the light pattern or photograph it.
10. **Let light into the holes, keep shadows off the words, one rule for all labels.** Small order mistakes are noticed as fast as fake surfaces.
11. **Finish like a camera:** a touch of softness, a little glow around the brightest parts, fine grain. If you see it, it's too much.

**Where it stands.** Scores went from 6 and 6, to 7 and 6.5, to 8 and 8 with the same kind of judge. Both judges still recognized the renders, by tiny contact errors and no longer by the light or the look. So check every place where two things meet, at 200 percent, last of all. And always say that it is a render.

**The level to reach.** The third practice picture, a grand staircase where only the first two steps are worn, was accepted by the person who asked for it. What it had that its sketch didn't: one hard light on the part that matters and darkness for the rest, a hero material built for real (hundreds of thousands of carpet fibers, not a red surface), wear only where feet go, and four faults found at 100 percent and repaired before anyone saw it. Use it as the bar.

## The toolbox

`tools/` holds the parts that took longest to get right. Blender is free; ask before installing it or downloading materials.

| File | What it does |
|---|---|
| `scene.py` | Empty scene, real camera, lights, materials, text, scanned surfaces with `scan()`, and fast merged boxes and rods |
| `parts.py` | Grass, worn carpet, drifts of confetti, a sign made of lamps, old gold. `patches()` makes anything uneven in a natural way |
| `lamps.py` | Turns words into lamps for the sign |
| `finish.py` | The camera finish, with `--night` for glowing lamps |
| `get_material.py` | Fetches scanned surfaces from Poly Haven |
| `demo.py` | All parts in one frame. Run it first to see that everything works |

```
Blender -b -P demo.py -- out.png 0.6 40      (file, size, samples)
python3 finish.py out.png done.png
```
You need Blender, and Python with two free packages: `python3 -m pip install numpy pillow`. On a recent Mac the demo takes under a minute. Look at size 0.5, finish at 1.35.

- Scanned surfaces: set the folder first, for example `export ART_MATERIALS=/path/to/materials`. Without it the tools look in `~/art-materials`. Look on the computer for a folder you already have before you download again. `scan(t, b, 'rough_linen', .5)` puts one on a material. **Don't finish a picture without scans;** plain computer surfaces look like it.
- `reset()` comes first; it empties everything. `flush()` comes before `save()`.
- Everything is in real meters. If a thing is the wrong size, light and blur go wrong too.
- Thousands of small things: one mesh from arrays (`fast`), never one object each.
- Don't let every picture use the same parts. Known parts save time for the hero object, which is always built new.

## You need a person, but you can't shoot one

A person in 3D looks like a doll. Show the trace or the shadow instead: a silhouette on a lit blind, drawn flat and blurred a little (more blur for what is further from the blind), with one clear gesture, like a head resting on a hand. Keep hair and hands simple, thin strands turn into horns. Hide lamps you add from reflections, or they show up as pale squares in the glass.

## Beds, blankets, rooms from above

- Straight from above turns a room into a pattern, so give every bed another cloth and let the floor be the thing that is missing. Check that each object is recognized from that side: slippers, pillows and suitcases are, bottles and lamps are not.
- Real cloth over the mattress, larger than its start size (it buckles), pushed by a little wind in the first half second. Flat blankets look like a store.
- Count people and things: as many slippers as guests.
- Keep the cloth under the words dark and quiet, then the words need no bar.
