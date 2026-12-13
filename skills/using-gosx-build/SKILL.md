---
name: using-gosx-build
description: |
  Covers the `gosx` command-line tool: `gosx init` scaffolds, the hot-reload
  dev server, checking and formatting `.gsx`, production builds and how they
  choose a WASM runtime (TinyGo, prebuilt, or standard Go), `gosx.config.json`
  build settings, static export, `gosx deploy check`, performance and size
  budgets, visual regression, and desktop packaging (offline bundle, MSIX).
  Load it when a task runs or configures a `gosx` command.
---

# Using the GoSX CLI

## When to reach for the CLI

Use `gosx` instead of guessing generated file names, runtime assets, or flags. The installed binary documents itself: `gosx help` lists the commands, and `gosx help <command>` or `gosx <command> --help` prints the flags for that version.

## What the CLI does

| Job | Command |
| --- | --- |
| Scaffold an app | `gosx init my-app` (add `--template docs` or `--template scene3d`) |
| Develop with hot reload on port 3000 | `gosx dev my-app` |
| Parse, validate, and type-check one file | `gosx check app/page.gsx` |
| Format source | `gosx fmt app` |
| Show the generated Go or the rendered HTML | `gosx compile app/page.gsx`, `gosx render app/page.gsx` |
| Production build into `dist/` | `gosx build my-app` |
| Validate `dist/` before upload, offline | `gosx deploy check dist` |
| Static bundle in `dist/static/`, no Go server | `gosx export my-app` (`--zip` writes one archive) |
| Profile pages and enforce budgets | `gosx perf --budget perf-budget.json <url>` |
| Report shipped bytes per runtime chunk | `gosx size dist` |
| Compare pixels with a baseline | `gosx visual <url>` (`--update` writes the baseline) |
| Run in a native desktop window, or package | `gosx desktop dev my-app`; `gosx build --offline`, `--msix`, `--sign` |

Facts that a first build often misses:

- `gosx build` builds for production by default. `--dev` selects development assets; `--prod` is accepted and does nothing.
- `gosx dev` always uses standard Go WASM. A production build uses TinyGo when it is on `PATH`. Without TinyGo, a project pinned to a released GoSX version downloads a checksum-verified prebuilt runtime; a project on unreleased GoSX source falls back to standard Go WASM, which is larger, and prints one warning. `GOSX_RUNTIME_MODE=tinygo` or `prebuilt` forces the choice, and `auto` is the default. `gosx build --offline` also turns off that download; a cached, verified runtime still works.
- Build settings live in `gosx.config.json`: `build.goWASM` (engine modules), `build.runtime.exclude` and `build.runtime.sourceMaps` (feature chunks and source maps), `build.prerender.enabled`, and `build.bundle.allow` (immutable data files to ship).
- Install the CLI version that matches the `m31labs.dev/gosx` version in `go.mod`. The version guard stops a mismatched build and prints the matching `go install` command.
- `gosx export` fails when a page cannot be static, for example a page with actions, route parameters, or a private or cookie-setting response. Set `"prerender": false` in that page's `route.config.json`, or serve the app from a Go server.

## Quick start

```bash
gosx check app/page.gsx
gosx build .
gosx deploy check dist
```

## When NOT to use

- Do not hand-edit files under `dist/` or generated runtime bundles. Change the source and rebuild.
- Do not run browser or performance suites for a change that touches only prose.
- Do not refresh a visual baseline (`gosx visual --update`) to make a check pass. Look at the rendered page first, and update the baseline only for an intended visual change, because a refreshed baseline hides any regression it absorbs.
- Native iOS or Android output comes from `gsxnative`; see `using-gosx-ecosystem`.
- Do not fork app code for desktop. Treat the desktop host as another target unless the app needs the native bridge.

## Going deeper

- `references/examples.md`: read for perf, size, budget, and visual command lines.
- Before you finish a change that adds or changes islands, engines, hubs, Scene3D, or managed media, run `gosx perf` and `gosx size` against the project's budgets, because those add shipped bytes and main-thread work. GoSX README section "Performance Budgets" lists the budget metrics.
- GoSX docs: `docs/static-game.md` (export options), `docs/desktop-code-signing.md` (MSIX signing), `docs/ci-gates.md`.
