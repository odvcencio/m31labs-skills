---
name: using-gosx-simulation
description: |
  Covers GoSX simulation and game packages: `sim` server-authoritative tick
  loops with snapshots, replay, and spectators; the `game` runtime and game
  kit; `physics`; `room` multiplayer rooms; `netplay` rollback netcode; `det`
  deterministic math with `gosx detlint`; and `field` volumetric data. Load it
  when a task builds a game, a fixed-step simulation, multiplayer state,
  physics, replay, or a streamed vector field in a GoSX app.
---

# Using GoSX simulation

## When to reach for these packages

Load this skill when state evolves over fixed ticks: games, scientific or physical simulations, dashboards fed by a loop, replays, or multiplayer play. Use an island for small UI state, and Scene3D alone for a scene that does not evolve.

## What the packages are

| Need | Package | Note |
| --- | --- | --- |
| Server-authoritative ticks over a hub, snapshots, replay, spectators | `sim`: `sim.New`, `sim.Runner`, `sim.Simulation` | `sim.New` and `sim.Runner` are server-only; code that also builds for the browser imports `sim/simcore` for the contract |
| Loop phases, ECS-style state, input actions, assets, audio, Scene3D config | `game`: `game.New(game.Config{...})` | Mount it on a page with `serve.Mount(rt, target, fallback)` from `game/serve` |
| Input, state flow, loading gate, settings, camera, menus, replay | Game kit: `game/actions`, `game/flow`, `game/boot`, `game/settings`, `game/camera`, `game/kitui`, `game/replay`; save slots live in `game` itself | Each package works alone; see GoSX `docs/game-kit.md` |
| Rigid bodies, colliders, raycasts, CCD, a character controller | `physics`: `physics.NewWorld` | Also `physics/tile2d`, `physics/verlet`, `physics/particles2d` |
| Online rooms with bots and client prediction | `room` on the server, `game/netsync` in the client | GoSX `docs/rooms.md` |
| Two-player rollback netcode | `netplay`; a WebRTC transport in the nested module `netplay/webrtc` | GoSX `docs/netplay.md` |
| The same bits on wasm, amd64, and arm64 | `det`, `det/parity`; `gosx detlint` checks packages marked `//gosx:deterministic` | GoSX `docs/deterministic-simulation.md` |
| 3D vector fields, operators, quantization, hub streaming | `field`: `field.FromFunc`, `Quantize`, `PublishField`, `SubscribeField` | Quantization shrinks a field by 32/BitWidth |

These packages are experimental in GoSX `docs/STABILITY.md`. `CHANGELOG.md` lists each breaking change with a migration note.

## Quick start

A simulation implements four methods; a `sim.Runner` drives it on a hub:

```go
type Match struct{ Frame int }

func (m *Match) Tick(inputs map[string]sim.Input) { m.Frame++ }
func (m *Match) Snapshot() []byte                  { b, _ := json.Marshal(m); return b }
func (m *Match) Restore(snapshot []byte)           { _ = json.Unmarshal(snapshot, m) }
func (m *Match) State() []byte                     { return m.Snapshot() }
```

## Rules

- `Snapshot` and `Restore` must round-trip the whole simulation state, because rollback, replay, and spectators depend on them. Test a round trip and a replay for the behaviour you change.
- `Tick` receives inputs in a map, which Go iterates in random order. Use `sim.SortedPlayerIDs` or `sim.EachInput` when order can change the result.
- Keep authoritative state on the server when fairness, replay, or spectators matter. Clients send inputs and render the state they receive.
- Decide the tick rate, the input handling, and the bandwidth budget up front. Quantize a field before you stream it.

## When NOT to use

- Forms, CRUD pages, and dashboards with no loop.
- A static Scene3D viewer: it needs no physics.
- Browser builds: do not import the `sim` server types into js/wasm code; use `sim/simcore`.

## Going deeper

- `references/examples.md`: read when wiring a runner, a field, or a game runtime on a page.
- `using-gosx-scene3d` for the visual layer; `using-gosx-collaboration` for hubs outside a game loop.
- GoSX guides, section "Games and simulation" of `docs/README.md`: game feel, input buffer, replay, team AI, audio, static game export with `gosx export`, and the OpenGame adapter.
