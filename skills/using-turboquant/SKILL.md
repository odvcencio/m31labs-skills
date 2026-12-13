---
name: using-turboquant
description: |
  Explains how to compress float32 vectors with TurboQuant
  (`m31labs.dev/turboquant`): choosing between the MSE `Quantizer` and the
  inner-product `IPQuantizer`, scoring quantized corpora, prepared-query
  search, quantized KV-cache pages, the experimental WebGPU and CUDA scorers,
  and quantizer serialization. Load when a task quantizes embeddings or KV
  caches, picks a bit width, or stores quantized vectors that must decode the
  same way later.
---

# Using TurboQuant

## When to reach for TurboQuant

Use TurboQuant when vectors need compact storage and approximate reconstruction or approximate inner products are acceptable: retrieval indexes, KV-cache compression, local-model memory, browser scoring through WebGPU, or CUDA top-k. CorkScrewDB and Eos use it for their quantized vectors.

Pick the quantizer by what you do with the score:

| Need | Use | Why |
| --- | --- | --- |
| Rank a corpus (top-k, recall@k) within a fixed storage budget | `Quantizer` with `InnerProduct` | At equal bytes per vector, the repo's recall test (`TestMSERankingBeatsIPRankingAtEqualBits`: dims 64, 384 and 1024; 2-4 bits; synthetic clustered data) fails if the MSE quantizer's recall@1 or recall@10 falls below that of `IPQuantizer`. |
| Scores on an absolute scale, such as attention logits or calibrated thresholds | `IPQuantizer` with `InnerProduct` | Its estimate is unbiased: `E[InnerProduct(Quantize(x), y)] = <x, y>` for any `x`. |
| Prepared-query scoring, or the WebGPU and CUDA scorers | `IPQuantizer` | `PrepareQuery`, `InnerProductPrepared` and `NewGPUPreparedScorer` exist only on `IPQuantizer`. |
| Reconstruct vectors | `Quantizer` with `Dequantize` | It minimizes reconstruction error. |

## What TurboQuant is

A pure-Go implementation of the TurboQuant algorithm (arXiv 2504.19874). It rotates each vector (structured Walsh-Hadamard rounds by default), quantizes each coordinate with a Lloyd-Max codebook at 1-8 bits, and keeps the vector's L2 norm. `IPQuantizer` spends one of its bits on a 1-bit QJL residual that removes inner-product bias. Quantizers are safe for concurrent use after construction and also run on `js/wasm`.

## Quick start

```bash
go get m31labs.dev/turboquant@latest
```

Ranking and reconstruction with the MSE quantizer (import `m31labs.dev/turboquant`; `vec` and `queryVec` are `[]float32` values of length 384):

```go
q := turboquant.NewWithSeed(384, 4, 42) // same dim, bits and seed give identical output
packed, norm := q.Quantize(vec)
score := q.InnerProduct(packed, norm, queryVec) // no full dequantization

recovered := q.Dequantize(packed) // unit-norm approximation
for i := range recovered {
	recovered[i] *= norm
}
```

Unbiased scores with a prepared query:

```go
ipq := turboquant.NewIPWithSeed(384, 3, 42) // 2 MSE bits + 1 QJL bit
qx := ipq.Quantize(vec)
pq := ipq.PrepareQuery(queryVec) // prepare once, then score many vectors
score := ipq.InnerProductPrepared(qx, pq)
```

Keep the quantizer with the data. `New` and `NewIP` choose a random seed, so a quantizer built again in another process cannot decode or score vectors stored earlier. Use a `...WithSeed` constructor, or store the output of `turboquant.MarshalQuantizer(q)` or `turboquant.MarshalIPQuantizer(ipq)` next to the vectors. For readers outside Go, use `MarshalPortableQuantizer` or `MarshalPortableIPQuantizer`, which embed the rotation and the codebook.

## When NOT to use TurboQuant

- Exact reconstruction or exact nearest-neighbour ranking is required: keep the float32 vectors, or rerank candidates against them.
- Comparing bit widths: hold the dimension, method, seed and scoring mode constant, or the comparison does not mean anything.
- Loading payloads written with v0.1.x compact serialization: v0.2.1 changed every codebook, so those payloads now decode silently wrong. Quantize the source vectors again. Payloads whose quantizer was saved with portable serialization embed their centroids and are unaffected.
- Expecting a GPU everywhere: the WebGPU scorer runs only on `js/wasm` and needs an IP bit width of 2, 3 or 5; other platforms return `ErrGPUBackendUnavailable`. The CUDA scorer is experimental, needs `linux/amd64` with cgo and `-tags cuda`, and still selects top-k on the CPU.
- Passing unchecked external input: constructors and the quantize and score methods panic on an invalid dimension, bit width or slice length. Check external input first with `ValidateVector`, `ValidatePacked`, `ValidateIPQuantized` or `ValidatePreparedQuery`.

## Going deeper

Sections of the TurboQuant README ([odvcencio/turboquant](https://github.com/odvcencio/turboquant)):

- "Choosing an estimator for ranking vs. absolute scores": read before you choose a quantizer for search.
- "Quantized KV cache pages": read for transformer KV-cache work (`KVCachePage`, `TransformerLayerKVCache`, `TransformerModelKVCache`).
- "Experimental WebGPU scorer" and "Experimental native CUDA scorer": read before you use a GPU path.
- "Portable quantizer specs and index buffers": read for custom storage layouts or readers outside Go.
- "Bit-width guide": read when you choose a bit width.
- `CHANGELOG.md`, section v0.2.1: read before you load vectors written by an older release.
