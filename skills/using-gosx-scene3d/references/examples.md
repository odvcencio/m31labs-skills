# using-gosx-scene3d examples

Usage examples for one task each, not a checklist. On 2026-12-13 the scene compiled against GoSX v0.63.0 and v0.64.0 source, and the commands match `gosx help` for v0.64.0. The scene follows the Scene3D example in the GoSX README.

## A lit scene with shadows, a model, and post effects

```go
package app

import "m31labs.dev/gosx/scene"

func ProductScene() scene.Props {
    return scene.Props{
        Responsive: scene.Bool(true),
        Controls:   "orbit",
        Camera: scene.PerspectiveCamera{
            Position: scene.Vec3(0, 1.5, 5),
            FOV:      60,
        },
        Shadows: scene.Shadows{MaxPixels: scene.ShadowMaxPixels1024},
        PostFX: scene.PostFX{
            Effects: []scene.PostEffect{
                scene.Bloom{Threshold: 0.8, Strength: 0.5, Radius: 6, Scale: 0.25},
                scene.Tonemap{Mode: scene.TonemapACES, Exposure: 1.1},
            },
        },
        Graph: scene.NewGraph(
            scene.DirectionalLight{
                Color:      "#fff1d6",
                Intensity:  1.0,
                Direction:  scene.Vec3(0.3, -1, -0.5),
                CastShadow: true,
            },
            scene.Mesh{
                ID:            "orb",
                Geometry:      scene.SphereGeometry{Segments: 32},
                Material:      scene.StandardMaterial{Color: "#D4AF37", Roughness: 0.3, Metalness: 0.9},
                Position:      scene.Vec3(0, 0.5, 0),
                CastShadow:    true,
                ReceiveShadow: true,
            },
            scene.Model{Src: "/assets/ship.glb", Animation: "idle"},
        ),
    }
}
```

## CLI checks

```bash
gosx dev --scene-inspector my-scene          # dev server on :3000 with the Scene3D inspector
gosx assets plan public                      # inventory GLB, KTX2, HDR, and textures; plans only
gosx assets build public                     # optimize each GLB/glTF: weld, quantize, LOD chain, KTX2 textures
gosx assets execute public                   # materialize the planned variants, including IBL prefiltering
gosx scene check --golden baseline.png scene.json   # validate, cost, CPU render, compare to a baseline
gosx perf --budget perf-budget.json http://localhost:3000/scene
gosx visual --require-backend webgpu http://localhost:3000/scene
```

`gosx scene` reads SceneIR JSON files named `scene.json`, `*.scene.json`, or `*.sceneir.json`.

## Browser probe

The renderer writes its state to `data-gosx-scene3d-*` attributes on the mount. Paste this in the browser console:

```js
var m = document.querySelector("[data-gosx-scene3d-renderer]");
console.log({
  renderer: m && m.dataset.gosxScene3dRenderer,
  fallback: m && m.dataset.gosxScene3dRendererFallback,
  pointInstances: m && m.dataset.gosxScene3dWebgpuPointDrawInstances,
  lastError: m && m.dataset.gosxScene3dWebgpuLastError,
});
```

For a live panel instead, add `server.DevtoolsInspectorScriptTag()` to a development page, before the Scene3D feature chunk, and press Shift+D. The panel shows render FPS, backend, adaptive quality, node counts, draw calls, and camera state.
