# using-gosx examples

Usage examples for one task each, not a checklist. On 2026-12-13 the server example compiled against GoSX v0.63.0 and v0.64.0 source.

Scaffold and run an app:

```bash
gosx init my-app
cd my-app
go run .
```

Or start from a minimal server:

```go
package main

import (
    "log"

    "m31labs.dev/gosx"
    "m31labs.dev/gosx/server"
)

func main() {
    app := server.New()
    app.Page("/", func(ctx *server.Context) gosx.Node {
        return gosx.El("h1", gosx.Text("Hello from GoSX"))
    })
    log.Fatal(app.ListenAndServe(":8080"))
}
```
