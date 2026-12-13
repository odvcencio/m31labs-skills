# using-gosx-ecosystem examples

Usage examples for one task each, not a checklist. On 2026-12-13 the Go fragments compiled, inside a wrapper function, against GoSX v0.64.0 source and local gosx-admin and gosx-studio checkouts. `app` is your `*server.App`, `ctx` is the page's `*route.RouteContext` (only it has `ActionPath`), and `post`, `token`, and `savedBlocks` come from your own handler.

## gosx-native: scaffold and regenerate sources

```bash
# Run these from a gosx-native checkout.
go install ./cmd/gsxnative           # puts gsxnative on PATH
gsxnative init ../MyApp --name MyApp --module com.example.myapp
cd ../MyApp
gsxnative build all --codegen-only   # regenerate SwiftUI and Compose sources; skip Xcode and Gradle
gsxnative dev all --once             # one regeneration pass, for scripts and CI
```

## Editor: mount the assets once, render per request

```go
import "m31labs.dev/gosx/editor"

app.Mount("/editor/", http.StripPrefix("/editor/", editor.AssetHandler()))

ed := editor.New("post-editor", editor.Options{
    Content:     post.Content,
    Title:       post.Title,
    FormAction:  ctx.ActionPath("update"),
    AutoSaveURL: ctx.ActionPath("autosave"),
    PreviewURL:  ctx.ActionPath("preview"),
    CSRFToken:   token,
})
return ed.Render()
```

The preview action receives `content` and returns JSON with an `html` string.

## Block catalogs: normalize the saved order, then build form models

```go
import (
    "m31labs.dev/gosx-admin/blockstudio"
    "m31labs.dev/gosx-studio/cms/blocks"
)

catalog := blocks.HomeCatalog()
enabled := blockstudio.Normalize(savedBlocks, catalog) // savedBlocks is []blockstudio.BlockInput
formBlocks := blockstudio.FormBlocks(enabled, catalog, blockstudio.FormOptions{Prefix: "home"})
```

`blockstudio.RuntimeHandler()` serves the block-list browser script. `blockstudio.InputsFromBlocks` turns normalized blocks back into inputs for storage.
