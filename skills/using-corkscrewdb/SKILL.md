---
name: using-corkscrewdb
description: |
  Explains how to build with CorkScrewDB (`m31labs.dev/corkscrewdb`), a pure-Go
  versioned vector database: collections with text or vector input, dense,
  sparse and hybrid search, metadata filters, per-ID version history and
  point-in-time views, TurboQuant flat and HNSW indexes, embedding providers,
  gRPC remote mode, federation, shards, rebalancing and replication. Load when
  a Go task needs embedded or networked vector search or retrieval memory, or
  touches CorkScrewDB code or the `corkscrewdb` server.
---

# Using CorkScrewDB

## When to reach for CorkScrewDB

Use CorkScrewDB when a Go application needs embedded or distributed vector search with version history: text-in and vector-in collection APIs, metadata filters, point-in-time reads, HLC history, quantized indexes, shard routing, gRPC access, or replication.

Typical uses: agent memory (the repository ships an HTTP memory service in `cmd/memory`), retrieval stores, and local-first vector state. Eos models can act as the embedding provider.

## What CorkScrewDB is

CorkScrewDB is a pure-Go versioned vector database. It stores collection entries with append-only WAL persistence, snapshots, embedding-space enforcement, TurboQuant-backed flat and HNSW search, HLC versioning, and optional gRPC federation.

It also supports sparse vectors and hybrid `SearchMulti` (RRF or weighted fusion). `Open` without `WithProvider(...)` uses the bundled default embedder; pass your own provider when retrieval quality matters. The provider choice is saved in `manifest.json`.

## Quick start

```go
package main

import (
	"fmt"
	"log"

	"m31labs.dev/corkscrewdb"
)

func main() {
	db, err := corkscrewdb.Open("./example.csdb")
	if err != nil {
		log.Fatal(err)
	}
	defer db.Close()

	coll := db.Collection("documents", corkscrewdb.WithBitWidth(2))
	err = coll.Put("doc-1", corkscrewdb.Entry{
		Text:     "the auth module uses WebAuthn passkeys",
		Metadata: map[string]string{"source": "review"},
	})
	if err != nil {
		log.Fatal(err)
	}

	results, err := coll.Search("passkeys", 5, corkscrewdb.Filter("source", "review"))
	if err != nil {
		log.Fatal(err)
	}
	for _, result := range results {
		fmt.Println(result.ID, result.Score, result.Text)
	}
}
```

Remote access uses the same collection API:

```go
db, err := corkscrewdb.Connect("127.0.0.1:4040", corkscrewdb.WithToken("agent-token-xxx"))
```

## When NOT to use CorkScrewDB

Do not use CorkScrewDB as a relational database. Do not reopen a persisted database with a different embedding provider or dimensionality: `Open` returns an embedding config mismatch error, because vectors from two embedding spaces cannot be compared. To change providers, create a new database and re-embed the text.

Do not assume quantized search is exact nearest-neighbor search. It is optimized for compact retrieval and should be evaluated against the quality target.

## Going deeper

Sections of the CorkScrewDB README ([odvcencio/corkscrewdb](https://github.com/odvcencio/corkscrewdb)):

- README "Remote Mode": Read before exposing or connecting over gRPC.
- README "Embedded Federation" and "Rebalancing": Read before shard or replication work.
- `cmd/memory`: Read when building agent-memory HTTP surfaces.
- README "Server Binary" and `cmd/corkscrewdb`: read before you run CorkScrewDB as a standalone gRPC server (`-data`, `-addr`, `-token`).
