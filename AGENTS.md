# AGENTS.md

Guidance for coding agents working on Borough. Read it before changing
anything. The repository's files and the pinned engine are authoritative over
anything remembered from earlier sessions.

## What this is

Borough is a toy for phones and desks, made with the Sindri engine: you draw
streets on an empty island and a town grows along them. It is meant to be
satisfying and pointless, like Townscaper. There is no money, no goal and no
way to lose, and nothing should be added that asks the player to manage
anything. What matters is that the town the streets grow looks good whatever
is drawn, and that every touch answers at once with a pop and a sound.

An earlier Borough was a city builder. It is in this repository's history,
before the commit that replaced it.

It is an **external project**: nothing in the engine depends on it. CI builds
the engine's tools at the commit in `.sindri-engine` and checks, plays and
exports the game against them. A gap in the engine is fixed in
`vardirhq/sindri-engine`, as a general capability, and then the pin is bumped
here in its own pull request.

## Layout

- `assets/scripts/town.decay` is the game: the hand, undo and saving, the
  plan, and every house, roof, street, bridge, garden and tree. It holds the
  shared `state Game`.
- `assets/scripts/shore.decay` builds the ground and the sea, `camera.decay`
  moves the view, `sky.decay` is day and night, `hud.decay` the buttons.
- `assets/scripts/island.decay` is the island's cells, corners and
  neighbours. **Never edit it by hand**: `node tools/island.mjs` writes it and
  CI fails when it is stale. A new island moves every saved town's cells, so
  it needs a new save key.
- `assets/sounds` comes from `python3 tools/sounds.py`.
- `assets/borough.scene` and `assets/ui/borough.weave` are edited by hand.
- There are no models or textures. Everything is built with `Mesh` as the game
  runs, one mesh a cell, in flat colours.

## How a town grows

`plan` reads only three things about each cell: whether it is street, how far
a tap has raised it, and whether it was cleared. Everything else is worked out
from those and `chance`, which is a hash of the cell. So the same streets
always give the same town, and undo and saves are one character a cell. Keep
it that way: no `Random`, and nothing that depends on the order streets were
drawn in.

A script may spend 1,000,000 instructions a frame, and a frame that spends
more stops half way. So the plan is staged, one stage a frame, and building is
a few cells a frame. Never walk all the cells for each of several cells; look
near one with `near` or the `ward` grid. `tests/play/whole-island.steps` is
the worst case and `dense.steps` the most homes. Play both after touching the
plan.

A cell is rebuilt when `look`, or a neighbour's, changes. Anything new that
changes how a cell is drawn must be part of `look`.

Cells are spawned as children of the town, because `Scene.restart` leaves
anything a script spawned on its own standing.

## Prove it

- `sindri project check` and `decay-lsp --check .`, then
  `tests/play.sh path/to/sindri`. Add a `tests/play/<name>.steps` for anything
  a player can do. `click:` takes an entity id.
- Then look at the pictures, by day and by night, at `1280x720`, `390x844` and
  `844x390`. How it looks is the point, and no check sees it.
- In a play run the save lives in memory; key `L` opens the scene again from
  it. A reopened town must look exactly as it did.
- Key names are checked only when the key is read: a name the engine does not
  know fails the script every frame at runtime, not in the checker.

## The interface

- Read `sindri capabilities weave-guide` before writing Weave; it is close to
  CSS but not the same.
- The `.hud` root must declare no shape, text or image: an element anchors to
  the outermost ancestor that declares an anchor, so a root with a shape pins
  everything to the middle of the screen.
- Keep it to a few buttons. The island is the interface.

## Engine pin

`.sindri-engine` holds one commit of `vardirhq/sindri-engine`. Bump it in a
pull request of its own, after the engine change it needs has merged, and fix
what the new engine breaks in the same pull request.

## Learn the shapes from the engine, never from memory

Sindri is not in your training data the way older engines are, and a guess
is usually a field the engine silently ignores. Ask the binary, which answers
for the engine you are building against:

```bash
sindri capabilities                 # what can be asked
sindri capabilities components      # every component: fields, defaults, meanings
sindri capabilities scene           # JSON Schema for a .scene (prefab: .prefab)
sindri capabilities decay           # the script API, with types
sindri capabilities decay-language  # the language itself
sindri capabilities weave           # every style property
sindri capabilities decay-guide     # how to write Decay, with examples: read before the first script
sindri capabilities weave-guide     # how to write Weave: selectors, cascade, layout, animation
```

`.sindri/scene.schema.json` and `.sindri/prefab.schema.json` are the same
schemas, so an editor validates scenes as you write them. After upgrading
Sindri, write them again with `sindri capabilities scene >
.sindri/scene.schema.json` (and `prefab`).

## Find your way without reading everything

Scenes are long files. Ask about them instead of reading them whole:

```bash
sindri project overview                       # scenes, prefabs, scripts, components in use
sindri scene outline --scene main             # a scene as a tree, one line an entity
sindri entity find --component sindri.sprite  # or --name, --script, --prefab, --scene
sindri entity show --id player                # one entity exactly as written
sindri asset uses --asset textures/hero.png   # everything naming a file, before moving it
```

## Write Decay and Weave against the engine

```bash
sindri script api Physics                     # one name in the API, with its members
sindri script check --file draft.decay        # compile a draft against this project
sindri style match --selector ".hud .button"  # what a selector reaches
sindri style show --id score                  # why an element looks as it does
```

## Check, then look

After every change:

```bash
sindri project check --format json
```

reads every scene, prefab, script and stylesheet as a run does and reports
each problem with a stable `code`, its file, and its line or entity. Fix all
errors before going on; `ok` is false while any remain.

A clean check is not a working game. Play it and look:

```bash
sindri play run --steps "wait:1 hold:D wait:0.5 release:D shot:moved" --track player --format json
sindri render capture --out shot.png --steps "wait:1"
```

`play run` plays headless at a fixed 60 steps a second with scripted input
(`sindri help` lists the steps) and reports the shared board, where each
`--track`ed entity ended up, and what scripts printed and failed, by frame.
`shot` steps and `render capture` write pictures: open them and check that
what you meant is on the screen.

## Keep

- Entity ids stable: scripts, parents and prefab overrides name entities by
  them.
- `editor` blocks as they are; they are the editor's, and runtimes ignore
  them.
- Scenes in their canonical form: the editor writes them back byte for byte,
  so your diffs and its saves do not fight.

## Without a shell

`sindri mcp install` registers it with your agent (`--client claude`,
`claude-desktop`, `cursor`, `vscode` or `codex`). `sindri mcp` serves the
same commands as read-only MCP tools
(`project_check`, `play_run`, `capture`, `capabilities`), answering with the
same JSON and with pictures inline.
