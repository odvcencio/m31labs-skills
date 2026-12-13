# using-gosx-server-features examples

Usage examples for one task each, not a checklist. On 2026-12-13 both examples compiled against GoSX v0.63.0 and v0.64.0 source (the streaming fragment inside a page handler).

Session and CSRF middleware:

```go
package main

import (
    "log"
    "os"

    "m31labs.dev/gosx/server"
    "m31labs.dev/gosx/session"
)

func main() {
    app := server.New()
    sessions, err := session.New(os.Getenv("SESSION_SECRET"), session.Options{
        AllowInsecure: os.Getenv("GOSX_ENV") == "development",
    })
    if err != nil {
        log.Fatal(err)
    }
    app.Use(sessions.Middleware)
    app.Use(sessions.Protect)
    log.Fatal(app.ListenAndServe(":8080"))
}
```

Streaming shape:

```go
region := ctx.Defer(
    gosx.El("p", gosx.Text("Loading")),
    func() (gosx.Node, error) {
        return gosx.El("p", gosx.Text("Loaded")), nil
    },
)
```
