# using-gosx-simulation examples

Usage examples for one task each, not a checklist. On 2026-12-13 every example compiled against GoSX v0.63.0 and v0.64.0 source (fragments inside a wrapper function).

## A server-authoritative match on a hub

`sim.New` and `sim.Runner` do not build for js/wasm, so keep this file server-only.

```go
//go:build !js || !wasm

package app

import (
    "encoding/json"

    "m31labs.dev/gosx/hub"
    "m31labs.dev/gosx/sim"
)

type Match struct {
    Frame int `json:"frame"`
}

func (m *Match) Tick(inputs map[string]sim.Input) {
    for _, id := range sim.SortedPlayerIDs(inputs) {
        _ = inputs[id] // apply each player's input in a stable order
    }
    m.Frame++
}

func (m *Match) Snapshot() []byte {
    b, _ := json.Marshal(m)
    return b
}

func (m *Match) Restore(snapshot []byte) {
    _ = json.Unmarshal(snapshot, m)
}

func (m *Match) State() []byte { return m.Snapshot() }

// StartMatch returns the hub to mount, for example app.Mount("/hub/match", h).
func StartMatch() (*hub.Hub, *sim.Runner) {
    h := hub.New("match")
    runner := sim.New(h, &Match{}, sim.Options{TickRate: 60, StateEncoding: sim.StateEncodingJSON})
    runner.RegisterHandlers()
    runner.Start()
    return h, runner
}
```

Also implement `RestoreSnapshot(snapshot []byte) error` (the `sim.CheckedRestorer` interface) when a bad snapshot must be reported instead of ignored.

## A quantized vector field

```go
bounds := field.AABB{Min: [3]float32{-1, -1, -1}, Max: [3]float32{1, 1, 1}}
wind := field.FromFunc([3]int{32, 32, 32}, 3, bounds, func(x, y, z float32) []float32 {
    return []float32{-y, x, 0}
})
quantized := wind.Quantize(field.QuantizeOptions{BitWidth: 6})
decoded := quantized.Decompress()
```

`field.FromFuncChecked` returns an error instead of hiding it. Stream a field to subscribers with `field.PublishField(h, "wind", wind, field.QuantizeOptions{BitWidth: 6})`.

## A game runtime on a page

```go
rt := game.New(game.Config{
    Profile: game.ScientificProfile(),
    Scene: func(gc *game.Context) scene.Props {
        return scene.Props{
            Graph: scene.NewGraph(scene.Mesh{
                ID:       "sample",
                Geometry: scene.SphereGeometry{Radius: 1},
                Material: scene.StandardMaterial{Color: "#77c6ff"},
            }),
        }
    },
})
node := serve.Mount(rt, ctx, gosx.Text("Loading simulation")) // serve is m31labs.dev/gosx/game/serve
```

Here `ctx` is the page's `*server.Context` or `*route.RouteContext`; both satisfy `serve.EngineMount`.
