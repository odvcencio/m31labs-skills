---
name: using-ferrous-wheel
description: |
  Explains how to write, run, build, format and lint Ferrous Wheel `.fw`
  source, a Rust-inspired superset of Go that transpiles to standard Go:
  zero-boilerplate scripts, enums with `match`, `derive`, `impl`,
  `Result`/`Option`, and the `ferrous-wheel` CLI and language server. Load
  when a task touches `.fw` files or the `ferrous-wheel` command, or when you
  review Go generated from `.fw`. Not for repositories that use plain Go only.
---

# Using Ferrous Wheel

## When to reach for Ferrous Wheel

Use Ferrous Wheel where a project already writes `.fw`, or where the user asks for it: build, benchmark and packaging scripts that would otherwise be shell or Python glue, and Go code that benefits from sum types (including generic enums), `derive` and `impl`, pattern matching, expression-oriented helpers, `Result`/`Option`, pipelines, concurrency helpers or low-level memory primitives while the output stays ordinary Go. Eos, for example, keeps its workflow scripts in `.fw`.

## What Ferrous Wheel is

A `.fw` to Go transpiler built on gotreesitter's `grammargen`. It emits standard Go with no runtime library and no cgo. In script mode you leave out `package main` and `func main()`, and common standard-library packages are imported automatically. The `ferrous-wheel` CLI runs, builds, emits, formats, lints, tests and packages `.fw` source, and serves a language server.

## Quick start

Install a pinned release (Go 1.25.0 or newer; the module path is `m31labs.dev/ferrous-wheel`):

```bash
go install m31labs.dev/ferrous-wheel/cmd/ferrous-wheel@v0.9.1
ferrous-wheel version
```

Common commands:

```bash
ferrous-wheel run myfile.fw -- arg1 arg2    # transpile, compile (cached) and run in the current directory
ferrous-wheel emit myfile.fw                # print the generated Go
ferrous-wheel build myfile.fw -o dist/myapp
ferrous-wheel fmt -w myfile.fw              # use fmt --check in CI
ferrous-wheel lint myfile.fw ./scripts
ferrous-wheel test ./pkg -v                 # .fw and *_test.fw files through go test
ferrous-wheel lsp
```

`run`, `emit` and `build` lint the source first and stop on a lint error. Run `lint` on its own to see every diagnostic and transpile warning without running anything.

A script needs no package clause, imports or `main`:

```fw
#!/usr/bin/env ferrous-wheel

let raw = os.ReadFile("go.mod")?
let lines = strings.Split(strings.TrimSpace(string(raw)), "\n")
fmt.Println(f"go.mod has {len(lines)} lines")
```

An enum with payloads and a `match` expression:

```fw
enum Shape {
    Circle(float64),
    Rect(float64, float64)
}

fn describe(shape Shape) string => match shape {
    Circle(r)  => f"circle ({r:.1f})"
    Rect(w, h) => f"rect {w}x{h}"
}

func main() {
    fmt.Println(describe(Circle(5.0)))
    fmt.Println(describe(Rect(3.0, 4.0)))
}
```

## When NOT to use Ferrous Wheel

- A repository that expects plain Go: do not introduce `.fw` unless the user or the project already chose Ferrous Wheel.
- Editing generated Go: the `.fw` file is the source of truth. Change it, then run `emit` or `build` again.
- `derive Stringer` on an enum, as of v0.9.1: the generated `String()` formats its own receiver with `%v`, which calls `String()` again and recurses until the stack overflows. Write the `String()` method by hand, or describe the value with `match`.

## Going deeper

Sections of the Ferrous Wheel README ([odvcencio/ferrous-wheel](https://github.com/odvcencio/ferrous-wheel)):

- "Usage": read for every command and flag, including `package`, `verify`, `eval` and `cache`.
- "Scripting": read before you write a script (shebangs, command templates, `flags!`, auto-imports).
- "Type system", "Pattern matching" and "Low-level memory": read for `enum`, `derive`, `impl`, `Result`, `Option`, `match` and the memory primitives.
- "VS Code extension": read for editor setup.
