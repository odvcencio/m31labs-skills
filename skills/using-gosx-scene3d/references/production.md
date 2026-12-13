# Scene3D production and debugging

Read the section that matches the surface you changed or the failure you see. These are working practices from GoSX scene work, not a checklist; scale the checks to the risk of the change.

## Work from the scene contract

1. Write down what the user must see: subject, camera framing, lighting, interaction, density, level of detail, and the fallback when WebGPU is missing.
2. Build the typed Go scene with stable IDs, explicit materials, bounded counts, and a clear owner for every generated asset.
3. Keep UI chrome in the DOM unless it needs depth, picking, or a position in the scene.
4. Put heavy static geometry in GLB files and keep live SceneIR updates small.
5. Compare with a known-good reference when one exists: the live site, an earlier screenshot, a deployed GLB, a saved `gosx scene check` baseline, or an earlier commit.
6. Check the served page and the served assets, not only the source. Browser caches, GLB query strings, and preview assets can hide stale data.

## Structure first, atmosphere second

Separate the layers a user must recognize (the product silhouette, paths, regions, terrain, field lines, cutaways) from the layers that add mood (fog, haze, glow sprites, background particles, dust). Tune the structural layers first; atmosphere should support the shape, not hide a broken one.

When you iterate on a scene that already works, keep the role of each working layer. Measure a layer before you replace it: a short script that reads the served GLB's nodes, accessors, `extras`, counts, opacities, sizes, and bounds is faster and more reliable than judging screenshots. Do not delete a subtle haze or low-resolution proxy layer because it looks simple; such layers often supply scale and depth cues.

Put effects that belong to the world in the scene, not in a screen overlay: glow or line meshes for arcs and trails, point clouds for dust and sparks, instanced meshes for repeated bodies. An overlay has no parallax, occlusion, or depth, so it reads as detached.

## Point clouds and particles

- For a form that must stay readable, sample deterministically or stratify by feature, radius, path position, or cluster. Fully random sampling plus strong noise leaves empty bands and lopsided density.
- Bound scatter and noise relative to the local scale of the feature.
- Model a void, cutaway, or dark centre on purpose, with an occluder, an alpha layer, or a depth mask, instead of relying on opacity falloff.
- Avoid focus-style or sprite-style points in GLB content unless you have checked that both backends draw them: a style that looks right in one backend can render as squares or wireframes in the other.
- Treat backend point-size caps as part of the visual contract. To make points read stronger under a cap, tune count, opacity, size spread, contrast, depth, and clustering before you raise the maximum sprite size.
- Use compute particles (`ComputeParticles`) for motion, not to carry the shape. Anchor the form in stable geometry, stagger phases, vary lifetimes and sizes, and tune rate and lifetime together so the loop cadence does not show.
- Keep particle systems pooled and bounded. For one-time debris or impacts, use a one-shot burst instead of a loop with a very low rate (see GoSX `docs/scene3d-particle-bursts.md`).

Check that each intended path, sector, or cluster has samples; that the first, middle, and last decoded positions are non-zero and plausible; and that preview assets keep the silhouette of the full asset.

## GLB models

Check the whole path when a model renders wrong:

1. The source scene data has the expected transforms, counts, colours, materials, and animation metadata.
2. The encoded GLB has the expected node transforms, `extras`, accessors, and buffer ranges.
3. The browser loader decodes the same data.
4. Instantiation keeps scale, translation, IDs, and geometry.
5. The final frame has the expected draw entries and instance counts.

A wrong image does not prove a backend is broken; shared normalization, model instantiation, stale cache keys, and render-bundle creation fail as often. When an app serves generated GLB files, change the asset version or bucket key after any change to composition, transforms, material extras, counts, or buffers, and confirm the rendered HTML references the new URL. The runtime glTF loader rejects Draco compression with a named error; it decodes `EXT_meshopt_compression`, which `gosx assets build --meshopt` writes.

## WebGPU and WebGL differ

The two backends render the same SceneIR. When they disagree:

1. Inspect the shared scene data first: normalized models, transforms, positions, colours, counts, material extras, camera, and LOD choice.
2. Then inspect backend state: depth convention, blend mode, depth write and test, point-size attenuation, sprite caps, and the fallback reason the mount reports.
3. Do not tune opacity, size, lighting, or bloom until positions and transforms are proven correct; additive or translucent layers can hide missing geometry.

## Debugging loop

1. Read the `data-gosx-scene3d-*` attributes on the mount (see the probe in `examples.md`) or open the Shift+D dev inspector.
2. Hard-refresh and confirm the new bootstrap bundle and assets are served.
3. Load the same page under WebGPU and under WebGL (`gosx visual --require-backend webgpu` or `webgl`).
4. If the browser disagrees with the source, parse the served GLB, or render the SceneIR on the CPU with `gosx scene render --out frame.png scene.json`.
5. Remove temporary diagnostics before you finish.

For visual sign-off, capture desktop and mobile viewports. Check that the canvas is not blank, is framed as intended, animates or responds when it should, and does not overlap UI text.

## Tests worth adding

- Layer inventory: required layers or nodes exist in the full and the preview assets.
- Cache versioning: generated asset paths change when their content changes.
- Budgets: full and preview counts stay within the intended ranges.
- Geometry: important layers have non-zero positions and plausible bounds.
- Distribution: every intended sector, path, cluster, or LOD band stays populated.
- A `gosx scene check --golden` baseline for scenes that must not drift.

## Before you call it done

- Rebuild with `gosx build` if the change touches generated assets, and restart the server if it serves them.
- Hard-refresh and inspect the real served page, with the full asset as well as any preview.
- Remove temporary diagnostics.
