---
name: using-gosx-islands
description: |
  Covers GoSX islands: the `//gosx:island` directive, the island expression
  subset, event handlers, composition with pure-view components, and why an
  island fails to compile or hydrate. Load it when a task makes part of a page
  interactive in the browser or debugs an island.
---

# GoSX islands

An island compiles interactive `.gsx` into bytecode for the browser's WASM VM. Keep surrounding content server-rendered.

- Add `//gosx:island` only to components requiring browser interaction.
- Stay inside the island expression subset: literals, props, signal reads, arithmetic, comparisons, boolean logic, string methods, conditionals, handler calls, and list operations (`.filter`, `.map`, `.find`, `.slice`, `append(items.Get(), x)`). Goroutines, channels, and arbitrary Go are compile errors. GoSX `docs/expressions.md` and `docs/expression-support-matrix.md` list the exact subset.
- Bind state declaratively; let the VM patch DOM text and attributes.
- An island may use same-file pure-view components; GoSX inlines them into one island program, up to 32 levels deep. Keep state and handlers in the parent island. A root island takes no call-site children or named slots.
- Declare page-wide state with `signal.NewShared("name", initial)`; the browser signal is `$name`, and every island and engine that reads it updates together. Avoid many tiny islands that copy coupled state.
- Run `gosx check` on the changed component (`gosx compile` shows the generated Go). When an island does not hydrate, read `dist/export.json`, which records what each prerendered route shipped, and `dist/build.json`, the runtime asset manifest; `gosx size dist` reports the runtime chunks.

## When NOT to use
Arbitrary Go, goroutines, channels, filesystem access, and server-only calls do not run inside islands. Never send secrets or database credentials to the client. Use an engine for heavy sustained computation.

Read [island examples](references/examples.md) when implementing the directive or shared state. Use `using-gosx-signals` for dependency/effect behavior.
