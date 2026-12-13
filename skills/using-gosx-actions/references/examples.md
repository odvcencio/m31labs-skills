# using-gosx-actions examples

Usage examples for one task each, not a checklist. On 2026-12-13 the Go code compiled against GoSX v0.63.0 and v0.64.0 source, the page passed `gosx check --types` (v0.64.0), and the two files together served the form, a validation failure, and a success in a test server. The pattern follows the page that `gosx init` scaffolds.

## Register an action and expose its form state (`app/page.server.go`)

```go
package app

import (
    "log"
    "strings"

    "m31labs.dev/gosx/action"
    "m31labs.dev/gosx/route"
    "m31labs.dev/gosx/session"
)

type PageData struct {
    Subscribe route.FormState
}

func init() {
    err := route.RegisterFileModuleHere(route.FileModuleOptions{
        Load: func(ctx *route.RouteContext, page route.FilePage) (any, error) {
            return PageData{Subscribe: ctx.FormState("subscribe")}, nil
        },
        Actions: route.FileActions{
            "subscribe": func(ctx *action.Context) error {
                email := strings.TrimSpace(ctx.FormData["email"])
                if email == "" {
                    ctx.ValidationFailure("Email is required.", map[string]string{
                        "email": "Please enter an email address.",
                    })
                    return nil
                }
                session.AddFlash(ctx.Request, "notice", "Subscribed.")
                return ctx.Success("Subscribed.", map[string]string{"email": email})
            },
        },
    })
    if err != nil {
        log.Fatal(err)
    }
}
```

`ctx.FormState("subscribe")` fills the action URL, the CSRF token, the submitted values, the field errors, the result message, and the session flashes. It reads state without creating a session.

## Render the form in a strict component (`app/page.gsx`)

```gsx
package app

import "m31labs.dev/gosx/route"

type PageProps struct {
    Subscribe route.FormState
}

component Page(props: PageProps) {
    return <form method="post" action={props.Subscribe.ActionURL} data-gosx-managed>
        <input type="hidden" name="csrf_token" value={props.Subscribe.CSRFToken} />
        <input name="email" type="email" value={props.Subscribe.Values["email"]} />
        <p role="alert">{props.Subscribe.FieldErrors["email"]}</p>
        <p role="status">{props.Subscribe.Message}</p>
        <p>{props.Subscribe.Flash["notice"]}</p>
        <button type="submit">Subscribe</button>
    </form>
}
```

- `data-gosx-managed` submits without a page reload when the GoSX runtime is on the page. Without the runtime, the same markup posts as an ordinary browser form.
- Absent map keys read as `""`, so the first GET renders empty fields.
- For a mutating file action, `gosx check` reports a missing `csrf_token` field when it can prove the form lacks one.

## Redirect after success

Add a second action to the same `route.FileActions` map:

```go
"save": func(ctx *action.Context) error {
    // Validate and store the settings first.
    ctx.RedirectBackWithMessage("/settings", "Saved.")
    return nil
},
```

`RedirectBackWithMessage` prefers a valid `__gosx_return_to` form field, then the root-relative fallback. Use `ctx.RedirectWithMessage(url, message)` to choose a different destination.
