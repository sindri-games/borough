# Borough

Draw a street and a town grows along it. A small, pointless, satisfying toy
for phones and desktops, made with the
[Sindri](https://github.com/vardirhq/sindri-engine) engine.

Drag on the island to lay a street. Houses, gardens, bridges, squares and
clock towers follow from where the streets run. Tap a home to make it taller,
rub anything out with Erase, and take back up to sixty strokes with Undo. The
town is saved as you go.

| | Touch | Mouse and keys |
| --- | --- | --- |
| Draw, erase or tap | one finger | left button |
| Move | two fingers | middle button, WASD |
| Zoom | pinch | wheel, R and F |
| Turn | twist, or Look and one finger | right button, Q and E |
| Tools | buttons | 1, 2, 3; Z undoes, N is night, M is sound |

Play it in a browser at <https://vardirhq.github.io/borough/> once `main` has
deployed (WebGPU: a recent Chrome, Edge or Safari).

## Working on it

Borough builds against the Sindri commit in `.sindri-engine`. From a checkout
of `vardirhq/sindri-engine` at that commit, next to this one:

```bash
cargo build -p sindri-cli -p decay-lsp
../sindri-engine/target/debug/sindri project check
../sindri-engine/target/debug/decay-lsp --check .
tests/play.sh ../sindri-engine/target/debug/sindri
```

`node tools/island.mjs` bakes the island and `python3 tools/sounds.py` makes
the sounds. `AGENTS.md` explains how a town grows and how to change it.

The city builder this used to be is in the repository's history.
