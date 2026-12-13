---
name: using-gosx-ecosystem
description: |
  Covers the optional modules around core GoSX: gosx-native (SwiftUI and
  Jetpack Compose source generated from `.gsx`), the `m31labs.dev/gosx/editor`
  Markdown++ editor module, gosx-admin block catalogs and admin primitives,
  and the CMS block packages that moved from gosx-cms to gosx-studio. Load it
  when a task targets iOS or Android, mounts an in-app Markdown editor, builds
  an admin block editor, or asks whether one of these modules belongs in an app.
---

# Using the GoSX ecosystem

## When to reach for these modules

Add a module only when the app needs its product surface. Routing, actions, islands, hubs, engines, and Scene3D are core GoSX and need none of them.

## What each module is

| Module | Import path | What it gives you | Check first |
| --- | --- | --- | --- |
| gosx-native | `m31labs.dev/gosx-native`, CLI `gsxnative` | Lowers `.gsx` through a shared NIR and emits SwiftUI and Compose source, app shells, and typed route, data, and action clients | Its README section "Production Readiness Gaps" (semantic lowering, provider auth adapters, store upload, Scene3D render parity) |
| Editor | `m31labs.dev/gosx/editor`, a module with its own `go.mod` | A server-rendered Markdown++ editor shell plus browser assets for preview, autosave, outline, gallery, and stats | The app owns the preview endpoint and the Markdown++ renderer |
| gosx-admin | `m31labs.dev/gosx-admin` | Generic admin primitives: `blockstudio` (block catalogs, persisted order, form models, a browser runtime) and newer packages such as `calendar` and `workbench` | Keep app-specific CMS schemas out of it |
| CMS blocks | `m31labs.dev/gosx-studio/cms/...` | Opinionated content patterns, such as `cms/blocks.HomeCatalog`, built on gosx-admin | `m31labs.dev/gosx-cms` is frozen at its final tag v0.2.1 since 2026-07-06; its README maps each old path to the gosx-studio path |

## Quick start

Generate native sources without Xcode or Gradle, from a gosx-native checkout:

```bash
go install ./cmd/gsxnative     # puts gsxnative on PATH
gsxnative init ../MyApp --name MyApp --module com.example.myapp
cd ../MyApp
gsxnative build all --codegen-only
```

## When NOT to use

- Responsive web output: use core GoSX, not gosx-native.
- One-off CRUD pages: a route plus actions is simpler than gosx-admin.
- Markdown++ rendering: the editor module draws an editing shell, not rendered output. Render with GoSX's `content` package, or with mdpp directly when you need lower-level control.
- Do not promise a production-ready native app until you have read the gosx-native readiness gaps.

## Going deeper

- `references/examples.md`: read when mounting the editor, building block forms, or running the gsxnative dev loop.
- gosx-native README: the full `gsxnative` command list (`init`, `build`, `emit`, `check`, `dev`, `devices`, `store-plan`, `scene-conform`).
- The editor's `README.md` in the GoSX repo; the gosx-admin `README.md`; the gosx-cms `README.md` for the import-path map.
