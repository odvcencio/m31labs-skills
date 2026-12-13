---
name: using-gosx-routing
description: |
  Covers GoSX file routing under `app/`: `page.gsx`, `layout.gsx`,
  `not-found.gsx`, `error.gsx`, dynamic and catch-all segments, route groups,
  `page.server.go` modules (`Load`, `Metadata`, `Actions`, `Bindings`,
  `Render`), `route.config.json`, and wiring the router into `main.go`. Load it
  when a task adds or moves a page, loads data for a page, or sets page
  metadata or redirects.
---

# GoSX routing

File routes live under `app/`: `page.gsx` (or `index.gsx`), `layout.gsx` (renders the child at `<Slot />`), `not-found.gsx`, `error.gsx`, and a sibling `page.server.go`. A folder in parentheses, such as `(marketing)`, groups routes without adding a URL segment, and `route.config.json` sets inherited cache and header policy. Server modules supply `Load`, `Metadata`, `Render`, `Actions`, and `Bindings` through `route.RegisterFileModuleHere`.

- Keep request/database loading in server modules, outside `.gsx` presentation.
- In `main.go`, call `route.NewRouter()`, `router.AddDir(appDir, route.FileRoutesOptions{})`, and `router.BuildChecked()`, then `app.Mount("/", handler)`; check each error. A `page.server.go` registers itself in `init`, so its package must be imported: the scaffold blank-imports every route package from one `modules` package. A module that is never imported silently does nothing.
- Name a one-segment parameter `[slug]` or `_slug`, and a catch-all `[...path]` or `__path`; read it with `ctx.Param("slug")` in Go or `params.slug` in a legacy page. A Go import path cannot contain `[`, `]`, `(` or `)`, so Go cannot import a `page.server.go` from a bracket folder or from anywhere under a `(group)` folder: use the underscore form for a parameter folder that holds one, and keep `page.server.go` files out of route groups. Go's `./...` pattern skips folders whose names start with `_`, so name those packages explicitly in `go test` and `go vet`, for example `go test ./app/blog/_slug`.
- Choose cache policies explicitly. Keep personalized or sensitive responses private or no-store; revalidate public caches as the app requires.
- Make each page work as plain server-rendered HTML first, because the navigation runtime is an enhancement. `app.EnableNavigation()` adds soft transitions for same-origin links and forms; `data-gosx-native` opts a link or form out.

## When NOT to use
Do not build a manual router where file routing suffices, or use a catch-all when a specific route fits. Mutations belong in actions.

Read [route module examples](references/examples.md) for initial wiring. Load `using-gosx-actions` only when changing mutation handling.
