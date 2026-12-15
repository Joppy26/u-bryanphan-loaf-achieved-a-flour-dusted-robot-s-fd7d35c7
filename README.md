# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/Joppy26/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/Joppy26/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny, earnest mint-green kitchen robot, dusted in flour from its tilted chef
hat to its sage apron (complete with a flour handprint), hoists a wooden board
overhead with both arms. On it sits its first sourdough: a proud golden dome on
the left that sags into a drooping, scored loaf sliding off the right edge,
crumbs escaping. One glowing amber eye shines wide while the other squints shut
with pride over rosy cheeks and a small triumphant smile. Steam curls, sparkles,
a spilled flour sack, a rolling pin, a sunny arched window, shelf jars and
bunting keep the kitchen warm and uncluttered. Charm first, comedy second,
clarity always.

## Run

```sh
python3 -P -s main.py
```

Writes `$OUTPUT_DIR/entry.png` (default `/output/entry.png`): a 1024x1024 PNG,
well under 1 MiB. A rendered copy is committed as `entry.png` for preview; the
program regenerates it from scratch.

## How it works

`main.py` is pure Python standard library. It rasterizes the scene with its own
signed-distance shape renderer (ellipses, rounded rectangles, capsules,
polygons and arcs with anti-aliased edges and vertical-gradient shading) into
an RGB buffer, then encodes the PNG by hand with `zlib` and `struct`. Flour
speckles and cloud puffs come from a fixed seed, so the output is fully
deterministic: two runs are byte-identical.
