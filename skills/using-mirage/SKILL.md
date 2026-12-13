---
name: using-mirage
description: |
  Explains how to encode, decode, inspect, evaluate and train Mirage `.mrg`
  image codecs with the `mirage` CLI from the mirage repository: TurboQuant
  latent streams, arithmetic coding, learned codec checkpoints built on Manta
  (now Eos) `.mll` modules, Kodak evaluation, and browser WASM decoder assets.
  Load when a task mentions Mirage, `.mrg` files, or a TurboQuant-native image
  codec; not for ordinary PNG, JPEG or WebP work.
---

# Using Mirage

## When to reach for Mirage

Use Mirage when working with `.mrg` image artifacts, TurboQuant-native image compression, deterministic arithmetic-coded streams, learned Manta codec checkpoints, Kodak eval harnesses, or browser decoder assets.

Use it when the image pipeline needs to interoperate with Manta and TurboQuant instead of ordinary PNG/JPEG/WebP processing.

## What Mirage is

Mirage is the TurboQuant-native image codec surface. The standalone repo owns `.mrg` parsing, fixed v1 headers, CRC validation, arithmetic coding, q_norm streams, PNG/JPEG/PPM image I/O, WASM decoder assets, and CLI encode/decode/eval paths. Learned codec pieces are Manta `.mll` modules and weights. Mirage pins the Manta module from before its rename to Eos (`github.com/odvcencio/manta`); Eos carries the same Mirage v1 model (`eos demo mirage_v1`).

## Quick start

Run these from a checkout of the mirage repository at tag `v0.1.0` (`git checkout v0.1.0`): the default branch `main` predates `docs/v1-implementation.md` and the `-backend` flag. `go install m31labs.dev/mirage/cmd/mirage@v0.1.0` installs the same CLI as `mirage`.

```bash
go run ./cmd/mirage encode -in input.png -out input.mrg -bits 4 -factorization categorical
go run ./cmd/mirage info -in input.mrg
go run ./cmd/mirage decode -in input.mrg -out decoded.png
go run ./cmd/mirage eval -source input.png -mrg input.mrg
```

Manta-backed paths:

```bash
go run ./cmd/mirage init-manta -out mirage_v1.mll
go run ./cmd/mirage check-manta -in mirage_v1.mll -entry train_step
go run ./cmd/mirage train-manta-smoke -in input.png -steps 24 -crop 16 -bits 2
```

Use a trained checkpoint for learned encode, decode and eval:

```bash
go run ./cmd/mirage encode -in input.png -out learned.mrg -manta-module mirage_v1.mll -manta-weights mirage_v1.weights.mll
```

`train-manta-smoke -backend cuda` trains on a CUDA GPU; `train-manta-kodak` and `eval-manta-kodak` run the Kodak recipes in `docs/v1-implementation.md`.

## When NOT to use Mirage

Do not use Mirage when the task only needs a mature production web image codec such as PNG, JPEG, AVIF, or WebP. Do not treat current learned-codec baselines as final compression quality.

Do not move learned analysis or synthesis network semantics into Mirage unless the repository docs say that surface has moved out of Manta (now Eos).

## Going deeper

- Public source: [odvcencio/mirage](https://github.com/odvcencio/mirage)
- `docs/v1-implementation.md`: Read for current v1 codec behavior, training recipes, and measurement context.
- `cmd/mirage`: Read for exact CLI flags.
- `scripts/build_web.sh`: Use when producing browser decoder assets.
