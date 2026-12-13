---
name: using-gosx
description: |
  Orients an agent in GoSX, the Go web platform that renders `.gsx` pages on
  the server and adds islands, engines, hubs, and Scene3D only where a page
  needs them. Load it to start a GoSX app, to choose between the five GoSX
  primitives (server, action, island, engine, hub), or to find the focused
  `using-gosx-*` skill for a task. A task that already names one covered
  subsystem needs only that focused skill.
---

# Using GoSX

## When to reach for GoSX

Load this skill when a task starts a GoSX app, adds GoSX to a Go server, or must decide which GoSX primitive a feature needs. A project uses GoSX when its `go.mod` requires `m31labs.dev/gosx` or it contains `.gsx` files.

## What GoSX is

GoSX renders Go-authored pages on the server and ships browser code only where a page asks for it. Choose the smallest primitive that does the job:

| Need | Primitive | Browser cost |
| --- | --- | --- |
| Static content or request data | Server component | None |
| A mutation or form post | Action | None |
| A small reactive DOM area | Island (runs in a restricted WASM VM) | Shared VM plus a small program |
| Canvas, WebGL, WebGPU, or background compute | Engine (Scene3D is the built-in 3D engine) | A WASM or JS bundle |
| Presence, fanout, or shared realtime state | Hub | A WebSocket |

The module path is `m31labs.dev/gosx`. GoSX is pre-1.0, so read its `CHANGELOG.md` before you upgrade; each breaking change there has a migration note.

## Quick start

```bash
go install m31labs.dev/gosx/cmd/gosx@latest
gosx init my-app
cd my-app
go run .
```

In an existing project, install the CLI version that matches the `m31labs.dev/gosx` version in `go.mod`. The CLI stops on a mismatch and prints the install command.

## Load the focused skill

| Task | Skill |
| --- | --- |
| `.gsx` syntax, props, slots, the Node API, scoped CSS | `using-gosx-components` |
| `app/` file routes, layouts, params, `page.server.go`, metadata | `using-gosx-routing` |
| Form posts, mutation handlers, validation, `route.FormState` | `using-gosx-actions` |
| `signal.Signal`, `Derive`, `Watch`, `Batch`, shared `$` signals | `using-gosx-signals` |
| `//gosx:island`, hydration, the island expression subset | `using-gosx-islands` |
| Sessions, auth, CSRF middleware, caching, streaming, media, i18n | `using-gosx-server-features` |
| The `gosx` CLI: dev, build, export, deploy check, perf, size, desktop packaging | `using-gosx-build` |
| Scene3D scenes, GLB models, WebGPU and WebGL, `gosx scene` | `using-gosx-scene3d` |
| Fixed-step simulation, games, physics, rooms, netplay, fields | `using-gosx-simulation` |
| Hubs, CRDT documents, presence, document sync | `using-gosx-collaboration` |
| gosx-native, the editor module, gosx-admin, the CMS packages | `using-gosx-ecosystem` |

Load one skill for the work at hand. Add another only when the change crosses into its area.

No focused skill covers these areas yet. Read the GoSX docs instead:

- Engines (`engine.Config`, `ctx.Engine`, `engine/wasm`, `build.goWASM` in `gosx.config.json`): README section "Engines", `docs/engine-worker.md`, `docs/browser-services.md`.
- Markdown, MDX, and Markdown++ collections (`content`): README section "Server Features".
- Browser controllers, page commands, and workbench controls: `docs/controllers.md`, `docs/commands.md`, `docs/workbench.md`.
- Telemetry, apps embedded in iframes, and the MCP server (`webmcp`): `docs/telemetry-activities.md`, `docs/embedded-apps.md`, the `webmcp` package doc.

## When NOT to use GoSX

- The project needs the React or npm ecosystem as its main design constraint.
- A page is static: keep it a server component, with no island, engine, or hub.
- An ordinary form needs an action, not an engine, a hub, or Scene3D.
- The optional modules (gosx-native, the editor, gosx-admin, the CMS packages) are opt-in. Do not add them to an ordinary web app.

## Going deeper

- `references/examples.md`: read when you wire a server without the scaffold.
- GoSX guides by topic: https://github.com/odvcencio/gosx/blob/main/docs/README.md. The package map is `docs/packages.md`; stability tiers are in `docs/STABILITY.md`.
