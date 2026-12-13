# using-gosx-islands examples

Usage examples for one task each, not a checklist. On 2026-12-13 the `.gsx` examples passed `gosx check --types` (v0.64.0; the attribute line inside a wrapper island) and the Go fragment compiled against v0.63.0 and v0.64.0 source. For a server component next to an island, see `using-gosx-components/references/examples.md`.

## A strict island

This is the island half of the GoSX README flagship example; GoSX's test `TestREADMEFlagshipGSXExampleCompilesAndTypeChecks` compiles and type-checks the full example.

```gsx
package app

import "m31labs.dev/gosx/signal"

type CounterProps struct {
    Initial int
}

//gosx:island
component Counter(props: CounterProps) {
    count := signal.New(props.Initial)
    increment := func() { count.Set(count.Get() + 1) }
    decrement := func() { count.Set(count.Get() - 1) }

    return <div class="counter">
        <button onClick={decrement}>-</button>
        <span>{count.Get()}</span>
        <button onClick={increment}>+</button>
    </div>
}
```

## Page-wide shared state

```go
selection := signal.NewShared("selection", "") // the browser signal is $selection
selection.Set("tile-1")
```

Every island on the page that reads `$selection` updates when one of them sets it. In native Go each call creates a new signal, so a shared signal carries nothing between requests.

## Omit an attribute conditionally

```gsx
<a href="/docs" aria-current={props.Active ? "page" : nil}>Docs</a>
```

The attribute is left out when the condition is false, and the browser VM updates it as island state changes.
