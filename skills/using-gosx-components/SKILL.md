---
name: using-gosx-components
description: |
  Covers GoSX components: the strict `component Name(props: Type)` form in
  `.gsx` files, props and spreads, children and named slots, the Go Node API
  (`El`, `Text`, `Attrs`, `Fragment`, `RawHTML`, and the compiler-free `markup`
  package), and sidecar or scoped CSS. Load it when a task writes, reviews, or
  converts `.gsx` markup or builds nodes from Go.
---

# GoSX components

Declare `.gsx` components with `component Name(props: Type) { ... }` and an explicit `return`; `component` supplies the `Node` result type. Declare `Type` as a struct in the same `.gsx` file or in a sibling `.go` file of the same package, so a route loader and its view can share one type. The older `func Name(props any) Node` form still compiles, but `gosx check` warns on it and GoSX removes it before v1.0; do not write new code in it. Markup compiles through GoSX's grammar and IR. From Go, build nodes with `gosx.El`, `gosx.Text`, `gosx.Attrs`, `gosx.Attr`, and `gosx.Fragment`. In code that builds for js/wasm, import `m31labs.dev/gosx/markup` instead of the root package, because the root package links the `.gsx` compiler.

- Keep request loading and business logic outside markup.
- Reuse the project's props and slot conventions; a layout renders its child at `<Slot />`. For CSS, sidecar `page.css` and `layout.css` files are injected automatically, `css.ScopeCSS` scopes component CSS with `:where()` selectors, the four layers are `global`, `layout`, `page`, and `runtime`, and `:global()` escapes scoping.
- Keep components server-rendered unless they need browser interaction. Before adding `//gosx:island`, use `using-gosx-islands` for its VM constraints.
- Validate the changed source with `gosx check path/to/component.gsx`; use `gosx fmt` and `gosx render` when formatting or rendered output is relevant.

## When NOT to use
Do not put database work into templates or make static components islands. Never pass untrusted content to `RawHTML` without the host's sanitization policy.

Read [component examples](references/examples.md) when syntax or direct Node construction is unfamiliar. Use `using-gosx-routing` only for route placement/loaders and `using-gosx-signals` only for reactive state.
