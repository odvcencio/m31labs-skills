---
name: using-mll
description: |
  Explains how to read, write, validate, hash and sign MLL binary ML artifacts
  with the Go module `m31labs.dev/mll`: sealed inference artifacts,
  weights-only bundles, training checkpoints, tensor sections, BLAKE3 section
  digests, content hashes and Ed25519 signatures. Load when a task opens or
  produces `.mllb` or `.mll` files, inspects an artifact, or checks artifact
  integrity. For compiling `.eos` programs into `.mll` plans, load using-manta.
---

# Using MLL

## When to reach for MLL

Use MLL when an ML artifact needs deterministic binary packaging: tensor declarations, raw tensor bytes, entry points, memory hints, optimizer state, signatures, sealed content hashes, weights-only bundles, or checkpoint saves.

Use MLL as the artifact container underneath Eos or other model/runtime systems, not as a model execution runtime by itself.

## What MLL is

MLL is a sectioned binary interchange format and Go module for ML artifacts. Files have a fixed header, a section directory, BLAKE3 section digests, canonical ordering for sealed artifacts, reproducible content hashes, profile validation, and optional Ed25519 signatures.

Eos writes its `.mll` execution plans in this container format (with an `XMTA` extension section); the mll test vectors use the `.mllb` extension. Both are read with `mll.ReadFile`.

## Quick start

```bash
go get m31labs.dev/mll
```

Import it as `m31labs.dev/mll`.

From a checkout of the mll repository, inspect an artifact (section digests are verified by default; `-verify-digests=false` skips that): `go run ./cmd/mll inspect model.mllb`

```go
r, err := mll.ReadFile("model.mllb", mll.WithDigestVerification())
if err != nil {
	return err
}
if err := r.Validate(); err != nil {
	return err
}
body, ok := r.Section(mll.TagTNSR)
if ok {
	tensors, err := mll.ReadTnsrSection(body)
	if err != nil {
		return err
	}
	_ = tensors
}
```

Build a simple sealed artifact:

```go
artifact := mll.NewSealedArtifact("tiny_embed")
artifact.AddDim("D", 384)
weights := make([]byte, 384*4)
if err := artifact.AddTensor("token_embedding", mll.DTypeF32, []uint64{384}, weights); err != nil {
	return err
}
data, contentHash, err := artifact.Marshal()
if err != nil {
	return err
}
fmt.Printf("%d bytes, content hash %x\n", len(data), contentHash)
```

## When NOT to use MLL

Do not use MLL as a general archive format: it holds a fixed set of ML section types, and the v1 reader rejects compressed or external sections. Use tar or zip for arbitrary files. Do not skip digest verification when loading artifacts across a trust boundary. Do not mutate sealed artifacts in place; write a new artifact and compare content hashes.

Do not put runtime semantics in MLL that belong in Eos or another executor.

## Going deeper

Sections of the mll README ([odvcencio/mll](https://github.com/odvcencio/mll)):

- "Profiles": read before you choose sealed, checkpoint or weights-only.
- "Test Vectors": read when you check compatibility with another reader or writer.
- "Current Boundaries": read before you rely on signatures, `KRNL` payloads or quantized tensor sizes.
- `go run ./cmd/mll inspect <file>` (in a checkout): use for header, directory, digest and validation checks.
