# Borough

A small city builder for phones and desktops, made with the
[Sindri](https://github.com/vardirhq/sindri-engine) engine.

Choose **Grow a riverside village** to start with a working mill,
utilities and a main street. Choose a region card to start small or revisit
its saved town. The starter village uses the River Valley save slot.
Its mill spans four tiles, the market runs along two street frontages, and
a deep garden extends behind the house on the western side of the block.

The illustrated map faces north. Pick Roads, Homes, Shops, Works or Parks
from the bottom bar, drag a plan, then press Build to confirm the cost.
Drag a road at least two tiles in each direction to preview a corner.
**Flip bend** switches between the two routes before you spend anything.
Use two fingers to pan and pinch to zoom, or use WASD and Q/E. The town
hall button brings the camera back to town. Choose
Council in Settings to let planners propose projects.

Lay roads, zone land for homes, shops and works, and watch the borough grow
where it is wanted. Bring power and water, open clinics, schools, police and
fire stations, plant parks and trees: a happier borough draws more neighbours
and grows taller. It is a calm builder: nothing is lost, the borough levels
up from hamlet to big city as it grows, and goals suggest what to try next.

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

The generator packages illustrations from `assets/textures/atlas` with the
road, water and street models. To rebuild the catalogue and scenes, run

```bash
python3 tools/buildings.py   # every model and prefab, from the palette
python3 tools/scene.py       # the game, review and stress scenes
python3 -m unittest discover -s tests
```

`docs/plan.md` is the design and the order of work; `AGENTS.md` is the guide
for coding agents; `docs/working-with-sindri.md` is a report on what building
Borough with Sindri has been like.
