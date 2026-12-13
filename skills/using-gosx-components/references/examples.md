# Current typed component examples

The flagship example from the GoSX README. GoSX's test `TestREADMEFlagshipGSXExampleCompilesAndTypeChecks` compiles and type-checks it. Read it for strict component and island syntax.

```gsx
package app

import "m31labs.dev/gosx/signal"

type GreetingProps struct {
    Name string
}

// Strict typed server component: renders to HTML, zero JavaScript.
component Greeting(props: GreetingProps) {
    return <div class="greeting">
        <h1>Hello, {props.Name}!</h1>
        <p>Welcome to GoSX.</p>
    </div>
}

component WelcomePage() {
    return <main><Greeting name="GoSX" /></main>
}

type CounterProps struct {
    Initial int
}

// Strict islands keep the same typed component boundary, then hydrate the
// supported signal/handler subset in the shared browser VM.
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

`component` supplies the Node return type; keep the explicit return. Props may be declared in the `.gsx` file or as a named struct in a sibling `.go` file of the same package.
