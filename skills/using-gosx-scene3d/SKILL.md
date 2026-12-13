---
name: using-gosx-scene3d
description: |
  Covers GoSX Scene3D, the built-in 3D engine: typed `scene.Props` graphs,
  meshes, materials (including Selena shaders), lights, shadows, cameras and
  picking, glTF and GLB models, post-processing, WebGPU-to-WebGL-to-canvas
  fallback, server-driven scene diffs, asset planning, and the browser-free
  `gosx scene` checks. Load it when a task builds, debugs, or tunes a 3D scene
  in a GoSX app.
---

# Using GoSX Scene3D

## When to reach for Scene3D

Use Scene3D for a 3D surface inside a GoSX page: a product viewer, a spatial dashboard, a simulation view, game visuals, or a GLB model. Write a custom engine (`engine.Config`) only when a typed scene graph is the wrong model for the job.

## What Scene3D is

You describe a scene as typed Go values in `m31labs.dev/gosx/scene`, and GoSX lowers them to SceneIR, a versioned JSON contract. In the browser a WebGPU or a WebGL2 renderer draws it, each fetched only when used, with canvas as the last fallback. The server sends a fidelity verdict per backend, so a backend that cannot draw the scene faithfully is skipped. `scene/preview` renders the same SceneIR to PNG in pure Go, with no browser or GPU. There is no three.js and no JavaScript scene graph.

GoSX `docs/scene3d-v1-support.md` defines the stable boundary; features outside it may change between releases.

## Quick start

```go
import "m31labs.dev/gosx/scene"

props := scene.Props{
    Responsive: scene.Bool(true),
    Controls:   "orbit",
    Camera:     scene.PerspectiveCamera{Position: scene.Vec3(0, 1.5, 5), FOV: 60},
    Graph: scene.NewGraph(
        scene.DirectionalLight{Color: "#fff1d6", Intensity: 1, Direction: scene.Vec3(0.3, -1, -0.5)},
        scene.Mesh{
            Geometry: scene.SphereGeometry{Segments: 32},
            Material: scene.StandardMaterial{Color: "#D4AF37", Roughness: 0.3, Metalness: 0.9},
        },
    ),
}
```

`gosx init my-scene --template scene3d` scaffolds a working scene app.

## Rules

- Give nodes stable IDs, explicit materials, and bounded counts. Put heavy static geometry in GLB files. Send live changes as `scene.DiffCommands(prev.SceneIR(), next.SceneIR())` over a hub, not as a new page.
- Keep capability fallback. Require WebGPU (`scene.RequireWebGPU`) only when the scene cannot work without it.
- Run `gosx assets plan` and a `gosx perf` budget before you ship large GLB, texture, HDR, or animation files, because they set load time and frame time.
- Prove positions, transforms, and the served asset version before you tune opacity, glow, or bloom.
- Before you choose effects or material techniques, check the repository's own visual contracts (style guides, baseline images, scene tests), because they take precedence over general taste.
- Verify the served page, not only the Go source: desktop and mobile viewports, WebGPU and WebGL, and the full asset as well as any preview asset.

## When NOT to use Scene3D

- Decorative effects that CSS can do.
- Ordinary 2D UI or charts that the DOM can draw.
- A static model viewer needs no simulation loop or physics. Load `using-gosx-simulation` only when state evolves over ticks.

## Going deeper

- `references/examples.md`: read for a fuller scene, the CLI checks, and the browser probe.
- `references/production.md`: read when a scene renders wrong, differs between WebGPU and WebGL, or ships GLB, point-cloud, or particle content.
- GoSX guides, section "Scene3D" of `docs/README.md`: Selena materials, shadows, image quality, terrain, crowds, text, timelines, readiness, graphics recovery, and model preparation.
