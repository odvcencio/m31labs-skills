---
name: using-gosx-server-features
description: |
  Covers GoSX server-side web features: cookie sessions and flashes, CSRF
  middleware, auth (OAuth, magic links, WebAuthn, roles), cache headers, ISR
  and tag revalidation, streaming with `ctx.Defer` and `ctx.Suspense`, soft
  navigation, managed image, font, video, and motion helpers, text layout,
  middleware, and i18n. Load it when a task touches request policy, trust,
  caching, or media delivery in a GoSX app.
---

# GoSX server features

Keep trust and request policy in GoSX's server/session/auth/route/action packages. Enhance pages selectively.

| Concern | API |
| --- | --- |
| Sessions, flashes, CSRF | `session.New(secret, session.Options{})`, `sessions.Middleware`, `sessions.Protect`, `session.AddFlash` |
| Auth | `auth.New(sessions, auth.Options{})`, `authn.Require`, `authn.RequireRole`, `auth.GitHubProvider`, `auth.GoogleProvider`, `auth.NewMagicLinks`, `auth.NewWebAuthn` |
| Caching | `ctx.CacheStatic`, `ctx.CacheRevalidate`, `ctx.CacheData`, `ctx.CachePublic`, `ctx.CachePrivate`, `ctx.NoStore`, `ctx.CacheTag`; `app.EnableISR()`, `app.RevalidateTag`; in actions, `ctx.InvalidateTags` |
| Streaming | `ctx.Defer(fallback, resolve)`, `ctx.Suspense(fallback, resolve)` |
| Navigation | `app.EnableNavigation()` |
| Media and text | `server.Image`, `server.Font`, `server.Video` or `ctx.Video`, `server.Motion` or `ctx.Motion`, `server.TextBlock` |
| Request policy | `app.Use`, `app.UseEdge`, `app.UseI18n`, `app.Redirect`, `app.Rewrite` |

`sessions` is the `*session.Manager` that `session.New` returns, `authn` is the `*auth.Manager` that `auth.New` returns, and `ctx` is the page's `*server.Context` or `*route.RouteContext` (an `*action.Context` in actions).

- Enforce authentication, authorization, and CSRF on the server. Register `sessions.Middleware` before `sessions.Protect`, because `Protect` answers 500 without it. Forms send the token in the `csrf_token` field and fetch or JSON callers send the `X-CSRF-Token` header. Anonymous browser posts pass on an origin check; once a session exists, the token is required.
- Read the session secret from the environment, never from source. `session.New` rejects a secret shorter than 16 bytes and sets the `Secure` cookie flag unless `AllowInsecure` is true; set `AllowInsecure` only for local plain-HTTP development.
- Keep personalized or sensitive responses out of public caches. Match ETags, tags, ISR, and invalidation to data ownership.
- Use `ctx.Defer` for genuinely slow regions; preserve usable fallback content.
- Use managed image/font/video/motion helpers when their capabilities are needed.

## When NOT to use
Browser checks cannot establish trust. Streaming adds no value to trivial content. Native HTML video is sufficient unless the app needs managed fallback, subtitles, synchronization, or shared signals.

Read [middleware and streaming examples](references/examples.md) when wiring those features. Inspect the relevant package source for the specific auth, cache, or media API.
