# using-gosx-routing examples

Usage examples for one task each, not a checklist. On 2026-12-13 the Go examples compiled against GoSX v0.63.0 and v0.64.0 source, and the `_slug` layout served `/blog/<slug>` in a test server.

File layout:

```text
app/
  layout.gsx
  page.gsx
  page.server.go
  blog/
    _slug/            # one-segment parameter; [slug] also works for a folder without Go files
      page.gsx
      page.server.go
```

Server module:

```go
package app

import (
    "log"

    "m31labs.dev/gosx/route"
    "m31labs.dev/gosx/server"
)

func init() {
    err := route.RegisterFileModuleHere(route.FileModuleOptions{
        Load: func(ctx *route.RouteContext, page route.FilePage) (any, error) {
            return map[string]string{"greeting": "Hello from the server"}, nil
        },
        Metadata: func(ctx *route.RouteContext, page route.FilePage, data any) (server.Metadata, error) {
            return server.Metadata{Title: server.Title{Absolute: "Home"}}, nil
        },
    })
    if err != nil {
        log.Fatal(err)
    }
}
```

Register routes from `main.go`:

```go
router := route.NewRouter()
if err := router.AddDir(appDir, route.FileRoutesOptions{}); err != nil {
    log.Fatal(err)
}
handler, err := router.BuildChecked()
if err != nil {
    log.Fatal(err)
}
app.Mount("/", handler)
```

Blank-import each route package that has a `page.server.go`, for example `import _ "example.com/my-app/app/blog/_slug"`, or list them all in one `modules` package as `gosx init` does.
