# using-gosx-signals examples

Read only for the operation being implemented. These are usage examples, not a required command checklist. Check the installed API/CLI when versions differ.

Use signals directly in Go:

```go
package app

import "m31labs.dev/gosx/signal"

func CounterState() (*signal.Signal[int], *signal.Computed[int]) {
    count := signal.New(0)
    doubled := signal.Derive(func() int {
        return count.Get() * 2
    })
    count.Update(func(n int) int {
        return n + 1
    })
    return count, doubled
}
```

Batch related writes:

```go
signal.Batch(func() {
    firstName.Set("Ada")
    lastName.Set("Lovelace")
})
```

In `.gsx` islands, declare state inside the island component and bind it into text, attributes, and handlers.
