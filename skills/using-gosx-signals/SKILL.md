---
name: using-gosx-signals
description: |
  Covers the GoSX `signal` package: `signal.New`, `Get`, `Set`, `Update`,
  `NewWithEqual`, `Derive` computed values, `Watch` effects, `Batch`, and
  shared `$` signals declared with `signal.NewShared`. Load it when a task adds
  reactive state to an island or an engine, or shares state between islands.
---

# GoSX signals

`signal.Signal[T]` owns mutable reactive state. `Derive` tracks reads to compute values; `Watch` runs effects with disposal; `Batch` coalesces notifications until the outermost batch returns.

- Use `New`, `Get`, `Set`, and `Update` for state; `NewWithEqual` for custom equality.
- Prefer derived values to duplicated state. Dispose what you create with its owner: `Effect.Dispose()` for `Watch`, `Computed.Stop()` for `Derive`, and the function that `Subscribe` returns.
- Bind island text and attributes declaratively instead of mutating DOM through effects.
- Declare state that several islands or engines share with `signal.NewShared("name", initial)` (alias `signal.Shared`); the browser signal is `$name`. In native Go each call creates a new, independent signal, so shared signals never carry state between requests.
- Do not write signals from another goroutine while a `Batch` is open; the batch queue does not guard that case.

## When NOT to use
Request-local values without subscriptions need ordinary Go variables. Signals are not persistence or a cross-request storage model. Island code still obeys the restricted VM contract.

Read [signal examples](references/examples.md) for construction and batching. Use `using-gosx-islands` when browser execution constraints matter.
