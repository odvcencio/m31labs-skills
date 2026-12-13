---
name: using-gosx-actions
description: |
  Covers GoSX server actions: `func(ctx *action.Context) error` handlers
  registered in `page.server.go`, form and JSON input, field validation,
  `route.FormState` for strict form components, redirects with a message, and
  the CSRF token field. Load it when a task adds or changes a form post, a
  mutation handler, validation errors, or a POST-redirect-GET flow in a GoSX app.
---

# GoSX actions

Actions are server mutations: `func(ctx *action.Context) error`. Register named handlers through `route.FileActions` in `page.server.go`; file-routed pages expose `__actions/<name>` endpoints.

- Use `ctx.FormData` for forms and `ctx.Payload` for JSON.
- Validate on the server. Report errors with `ctx.ValidationFailure(message, fieldErrors)` or `return action.Validation(message, fieldErrors, values)`, success with `ctx.Success(message, data)`, and a redirect with `ctx.Redirect`, `ctx.RedirectWithMessage`, or `ctx.RedirectBackWithMessage`.
- Browser posts need `sessions.Middleware` and then `sessions.Protect` mounted (see `using-gosx-server-features`) and the token in a `csrf_token` field; fetch or JSON callers send the `X-CSRF-Token` header. Authorization stays in the handler.
- In the page's `Load`, return `ctx.FormState("name")` inside the page props. A strict component reads `ActionURL`, `CSRFToken`, `Values`, `FieldErrors`, `Message`, and `Flash` from it, so a POST-redirect-GET cycle restores submitted values and errors.

## When NOT to use
GET data belongs in loaders. Local-only client state belongs in an island. A caller outside a page or form flow needs an API route: `app.API("POST /api/subscribe", handler)`.

Read [registration and form examples](references/examples.md) when wiring an action. Verify both accepted input and validation failure for the changed flow.
