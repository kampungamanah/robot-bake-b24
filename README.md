# Robot Bake — 1 proud robot, 1 lopsided loaf, 18 flour clusters, 5 sparkles

[![make.fun](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/kampungamanah/robot-bake-b24/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/kampungamanah/robot-bake-b24/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

A single deterministic picture, drawn entirely by code: a tiny, earnest
kitchen robot — flour on its chef hat, its cheek, its arms and its apron —
proudly holding up a sourdough loaf that rose magnificently on one side
and gave up completely on the other.

## The joke, in one glance

The loaf is the whole gag. Its left side is a huge, tall, golden dome
with three pale score slashes, a crack and one proud bubble; its right
side is a flat puddle of dough with a single sad score mark, drooping
over the edge of the tray. Between them a smooth slope falls away like a
ski jump. The robot could not be prouder: chin up, eyes shining toward
the tall side, rosy cheek lights glowing, steam curling off the crust
into a little heart. The comedy is the gap between the robot's pride and
the loaf's shape — and it reads at thumbnail size, because every shape
is big, outlined in warm brown, and staged against a quiet kitchen.

## What is in the scene

- **The robot**: a round cream head with a dark face screen, big glossy
  eyes glancing at the tall side of the loaf, raised brows, a wide grin,
  orange ear discs, and a tilted three-puff chef hat.
- **The flour**: 18 hand-placed flour clusters — on the hat, one cheek,
  both arms, the apron, the tray hands, the floor and drifting in the
  air — plus a flour sack with a spill on the counter.
- **The loaf**: tall scored dome, convex slope, collapsed flat side, a
  wavy droop over the tray rim, flour dusting and a base shadow.
- **The kitchen**: an arched window with morning sun, hills and red
  curtains slanting light across the room; hanging pans; a shelf of
  jars; a wooden counter; a rolling pin; heart-shaped steam and 5 gold
  sparkles for the ta-da moment.

## How it is made

`main.py` is pure Python standard library. It renders into an RGB pixel
buffer with hand-rolled primitives — ellipses, gradient-shaded forms,
rounded rectangles, polygons, thick lines, arcs and alpha blends — then
encodes the PNG itself with `zlib` and `struct`. No image assets, no
third-party packages, no randomness: every run produces the identical
1024×1024 picture.

The scene was built in passes: a first render, a visual review, then
fixes for the loaf's silhouette (flattened base, convex slope, raised
collapsed side), the steam heart's placement clear of the face, window
hills clipped inside their frame, and arms re-routed so the tray grip
reads clearly. The final picture was checked full-size and as a small
thumbnail.

## Run it

```sh
python3 -P -s main.py
```

Writes `/output/entry.png` (and `output/entry.png` beside the script):
1024×1024, well under the 1 MiB cap, mode 0644, in a few seconds.

## License

MIT — see [LICENSE](LICENSE).
