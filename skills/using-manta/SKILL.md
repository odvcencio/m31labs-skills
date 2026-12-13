---
name: using-manta
description: |
  Explains how to write, compile, inspect and run Eos (formerly Manta) GPU
  programs: `.eos` source compiled into portable `.mll` execution plans for
  embedding, reranking, retrieval scoring and decode-time inference. Load when
  a task mentions Eos or Manta, `.eos` or `.manta` files, the `eos` or `manta`
  CLI, the `m31labs.dev/eos` module, or packaging model compute as a `.mll`
  artifact. For the `.mll` container format alone, load using-mll instead.
---

# Using Eos (formerly Manta)

Manta was renamed Eos on 2026-06-02. The CLI is now `eos`, source files end in `.eos`, environment variables use the `EOS_` prefix, and the Go module is `m31labs.dev/eos`. This skill keeps its old name so that existing links to it keep working. When you meet a `manta` command, a `.manta` file or a `MANTA_*` variable, use the Eos form instead.

## When to reach for Eos

Use Eos when model-facing compute should be written once and shipped as a portable artifact: embedding, reranking, retrieval-time scoring, decode-time inference, KV-cache operations, or quantized tensor paths that CorkScrewDB, Mirage or another Go program loads.

Reach for it when `.mll` artifacts, backend-neutral schedules, or TurboQuant-native layouts matter more than a program written for one backend in CUDA or Metal.

## What Eos is

Eos is an inference-first GPU language and runtime stack in Go. A `.eos` file declares `param` weights, `kernel` compute regions and `pipeline` entrypoints over typed tensors such as `f16[T, D]`. The compiler builds HIR and LIR from the source and writes a `.mll` file: an MLL container that carries kernels, entrypoints, buffers, schedules and metadata. The runtime loads that plan on CUDA, Metal, Vulkan, DirectML or WebGPU; where a backend has no device path yet, it runs a host fallback.

## Quick start

Install the CLI:

```bash
go install m31labs.dev/eos/cmd/eos@latest
```

On Linux, the default cgo build compiles the CUDA backend against the CUDA toolkit in `/usr/local/cuda`. Without the toolkit, install with `CGO_ENABLED=0 go install m31labs.dev/eos/cmd/eos@latest`; that binary has no CUDA backend (`eos backends` lists `cuda` as not compiled).

Write `embed.eos`:

```eos
param token_embedding: f16[V, D] @weight("weights/token_embedding")
param projection: f16[D, E] @weight("weights/projection")

kernel l2_normalize(x: f16[T, E]) -> f16[T, E] {
    return normalize(x)
}

pipeline embed(tokens: i32[T]) -> f16[T, E] {
    let hidden = gather(token_embedding, tokens)
    let projected = @matmul(hidden, projection)
    return l2_normalize(projected)
}
```

Compile, inspect and run it:

```bash
eos compile embed.eos embed.mll
eos inspect embed.mll
eos run embed.mll embed
```

`eos run` feeds stub inputs to the named entrypoint and prints the backend it used. It proves that the artifact loads and executes; it is not a real inference call.

Look inside the compiler output:

```bash
eos compile --bundle bundle/ embed.eos embed.mll
eos graph --format dot embed.eos > graph.dot
eos kernels --backend webgpu --out kernels/ embed.mll
```

Built-in demos: `eos demo tiny_embed`, `eos demo tiny_decode`, `eos demo tiny_score`, `eos demo tiny_rerank`, `eos demo tiny_select`.

Run `eos` with no arguments to list every subcommand. Besides the compiler commands above, the CLI covers embedding (`eos embed`), reranking (`eos rerank`), model download (`eos pull`, `eos models`), serving (`eos serve`), training (`eos train-embed`) and evaluation (`eos eval-retrieval`).

## When NOT to use Eos

- General-purpose GPU kernels with no model or artifact boundary: write them for the target backend directly.
- Promising device execution on a particular backend: some backends still run through the host fallback. Run `eos doctor` and `eos backends --json` on the target machine, and report the backend that `eos run` printed.
- Quoting quality: training scoreboards are internal progress, not product guarantees. Cite the gate, metrics file and commit of the exact candidate under discussion.
- Reading or writing the `.mll` container without compiling `.eos` source: use the `m31labs.dev/mll` module (see using-mll).

## Going deeper

These paths are in the Eos repository ([odvcencio/eos](https://github.com/odvcencio/eos)):

- `README.md`, section "Language": read for declarations, tensor types, `kv_cache`, and schedule hints.
- `docs/inspection.md`: read before you use `--bundle`, `eos graph` or `eos kernels`.
- `docs/production-embedding.md`: read for the production embedding candidate flow.
- `docs/benchmarks.md`: read before you quote a benchmark or scoreboard.
- `docs/local-long-context-embedder-wedge.md`: read for the long-context embedding target.
