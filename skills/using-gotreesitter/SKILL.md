---
name: using-gotreesitter
description: |
  Explains how to use gotreesitter, a pure-Go (no cgo) tree-sitter runtime,
  from Go code. Load when Go code needs to parse source into syntax trees, run
  tree-sitter queries, highlight code, extract tags or file outlines, detect a
  file's language, or reparse incrementally after edits without a C toolchain.
  Not for changing gotreesitter's own engine or grammars.
---

# Using gotreesitter

gotreesitter parses source code into tree-sitter syntax trees in pure Go. It loads the same parse tables as the C runtime and aims for the same trees, so programs cross-compile without cgo. Install it with `go get github.com/odvcencio/gotreesitter@latest`. In December 2026 that installs v0.59.0, while this skill follows `main` (the v1.0 line). Where `main` has an API that v0.59.0 lacks, the text says so.

## When to reach for it

Use it when Go code needs syntax trees: code intelligence, editors, linters, highlighters, symbol outlines, structural search and rewrite, or incremental reparsing as a user types. Choose it over cgo bindings when a C compiler is unwanted: cross-compiling, WASM, or static binaries.

## Smallest correct parse

```go
package main

import (
	"fmt"
	"log"

	"github.com/odvcencio/gotreesitter"
	golang "github.com/odvcencio/gotreesitter/grammars/go"
)

func main() {
	lang := golang.Language()
	parser := gotreesitter.NewParser(lang) // one Parser per goroutine
	src := []byte("package main\n\nfunc main() { x := }\n")

	tree, err := parser.Parse(src)
	if err != nil { // setup failure: tree is nil
		log.Fatal(err)
	}
	defer tree.Release() // nodes from this tree are invalid after Release

	if tree.ParseStoppedEarly() { // timeout, cancel, memory or work limit
		log.Fatalf("stopped early: %s (root is an empty ERROR node)", tree.ParseStopReason())
	}
	root := tree.RootNode()
	fmt.Println(root.SExpr(lang)) // fmt.Println(root) prints a struct, not the tree
	fmt.Println("syntax errors:", root.HasError())
}
```

## Rules

1. **Import only the grammars you need.** For one known language, import its standalone package `github.com/odvcencio/gotreesitter/grammars/<name>`, which has `Language()`. On `main` it also has `HighlightQuery()` and `TagsQuery()`; v0.59.0 has neither, and v1.0.0-rc.2 has only `HighlightQuery()`. With v0.59.0, read the queries from the registry entry instead (`entry.HighlightQuery`, `grammars.ResolveTagsQuery(*entry)`). The Go grammar's package is named `golang`. Import `grammars` only to detect languages at run time: it links every grammar (206 in v0.59.0), including four copyleft ones (caddy, disassembly and jq under GPL-3.0, nim under MPL-2.0). Building with `-tags gotreesitter_no_copyleft` removes those four from the registry, but their compiled tables still ship in the binary, tagged or not; read the [grammar licensing](https://github.com/odvcencio/gotreesitter/blob/main/docs/licensing.md) page before you ship.
2. **Check all three failure channels.**
   - `err != nil` with a nil tree: setup failed, the engine declined the request, or a parse panic was recovered.
   - `err == nil` and `tree.ParseStoppedEarly()`: a timeout, cancellation, memory budget or work limit stopped the parse, and the root is an empty `ERROR` node. An accepted prefix (`accepted_prefix`) or an early end of a token source (`token_source_eof`) also counts as an early stop, but that tree keeps the syntax parsed before the stop. To get this as an error, call `ParseStrict` and test `errors.Is(err, gotreesitter.ErrParseStoppedEarly)`; `errors.As` into `*gotreesitter.ParseStoppedEarlyError` gives its `Reason`.
   - Syntax errors inside a complete tree: `tree.RootNode().HasError()`.
3. **Release every non-nil tree once,** including a tree that comes back with an error, and a `*BoundTree` from `grammars.ParseFile`. Do not keep a `*Node` after its tree is released, and recreate a `TreeCursor` after its tree is released, edited or replaced by a reparse: stale reads return wrong data without a panic. `ParseIncremental` with no edit returns the same `*Tree` with an extra handle, so release both variables.
4. **Share only what is safe to share.** `Parser`, `QueryCursor`, `Highlighter`, `Tagger`, `InjectionParser` and `Rewriter` are not safe for concurrent use: make one per goroutine, or parse through `gotreesitter.NewParserPool(lang)`, which is safe to share. A `*Query` may be shared for execution with one cursor per goroutine; call `DisableCapture` and `DisablePattern` before you share it. An `Outliner` is safe to share. A `Tree` allows concurrent reads but not concurrent `Edit` or `Release`; `Tree.Copy` gives an independent tree. `grammars.ParseFilePooled` is safe for concurrent use.
5. **Edit the old tree before an incremental reparse.** Describe each change with a `gotreesitter.InputEdit`: byte offsets plus `gotreesitter.Point{Row, Column}` (byte column) for the start, the old end and the new end. Call `oldTree.Edit(edit)`, then `parser.ParseIncremental(newSrc, oldTree)`. A missing or wrong edit, configured work limits, a caller `TokenSource`, an uncertified custom grammar, an unregistered custom external scanner, or an old tree parsed from UTF-16 still gives a correct tree, but by a fresh parse. `ParseIncrementalProfiled` then sets `ReuseUnsupported`. Its `ReuseUnsupportedReason` names the cause only for configured work limits (`configured_work_limits`), a length-changing edit without `Tree.Edit` (`missing_edit_for_length_change`) and changed included ranges (`included_ranges_changed`); other causes give a generic reason such as `ccore_fresh` (v0.59.0 has more reason strings), so treat the string as diagnostic text, not a complete list.
6. **Changed ranges take two calls.** `gotreesitter.DiffChangedRanges(oldTree, newTree)` reports syntax changes only, so a rename that keeps the tree shape returns nothing. Add `oldTree.ChangedRanges()` (the edited text ranges) when anything reads source text, such as query predicates.
7. **Language detection can return nil.** `grammars.DetectLanguage(filename)`, `DetectLanguageByName(name)` and `DetectLanguageByShebang(firstLine)` return nil for unknown input. `grammars.ParseFile(filename, src)` returns an error for an unsupported file type, and on success a `*gotreesitter.BoundTree` that carries the language and source.
8. **Resolve tags with `grammars.ResolveTagsQuery(*entry)`.** `entry.TagsQuery` is empty for the built-in grammars, and `NewTagger` accepts an empty query and returns zero tags without an error. An empty string from `ResolveTagsQuery` means the language has no tags. Highlight queries are in `entry.HighlightQuery`. For outlines, call `gotreesitter.NewOutliner(lang, tagsQuery, gotreesitter.WithOutlineOwnerRules(grammars.OutlineOwnerRules(*entry)))` and check `Outliner.DefinitionKinds()` and `OutlineReport.DeclineReason`. `Tagger.TagTree` and `Outliner.OutlineTree` reuse a tree you already parsed.
9. **Node methods need the language or the source.** `Node.Type`, `ChildByFieldName`, `FieldNameForChild` and `SExpr` take the `*Language`; `Node.Text` takes the source. `BoundTree` binds both (`NodeType`, `NodeText`, `ChildByField`). For query captures, use `QueryCapture.Text(src)`: it honours `#strip!` and `#offset!`, and `capture.Node.Text(src)` does not.
10. **Capture order differs from C.** `QueryCursor.NextCapture` returns captures in match order, not sorted by position as the C runtime does. Sort by `QueryCapture.ByteRange()` yourself when order matters; it honours `#offset!`.
11. **Pass a real context.** `LangEntry.ParseContext` and `LangEntry.ParseStrict` panic on a nil `context.Context`. A context that is already done returns `(nil, ctx.Err())`.
12. **Work limits are opt-in.** In `ParseWorkLimits{IterationLimit, NodeLimit}` a zero field means no cap; set a positive value with `Parser.SetParseWorkLimits` to bound work. Setting any positive limit turns incremental reuse off (reason `configured_work_limits`).

## Instead of the common mistakes

| Mistake | Do this instead |
|---|---|
| `fmt.Println(tree.RootNode())` | `fmt.Println(tree.RootNode().SExpr(lang))` |
| `NewTagger(lang, entry.TagsQuery)` | `NewTagger(lang, grammars.ResolveTagsQuery(*entry))`, and stop if the query is `""` |
| Treating an empty `ERROR` root as an empty file | Check `tree.ParseStoppedEarly()`, or parse with `ParseStrict` |
| One `Parser`, `Highlighter` or `Tagger` used by several goroutines | `NewParserPool(lang)`, or one instance per goroutine |
| `ParseIncremental` without `Tree.Edit` | Call `oldTree.Edit(edit)` first |
| `go run ./cmd/tsquery` from your own module | `go run github.com/odvcencio/gotreesitter/cmd/tsquery@<version> -input q.scm -lang go -output q.go -package queries` (on `main`, pass exactly one of `-lang`, `-blob` or `-no-validate`; v0.59.0 has `-lang` only) |
| Importing `grammars` for one language | Import `grammars/<name>` |

## When not to use gotreesitter

- Literal text search: use `rg` or `grep`.
- Repository-wide symbol, caller or impact questions: use a code-intelligence tool built on gotreesitter, such as Canopy.
- Go-only analysis that needs types: use `go/parser` with `go/types`, or `golang.org/x/tools/go/packages`. gotreesitter gives syntax, not types.
- Changing gotreesitter itself (engine, grammars, scanners): follow the repository's [AGENTS.md](https://github.com/odvcencio/gotreesitter/blob/main/AGENTS.md). Do not hand-edit generated grammar blobs. Code that only calls gotreesitter does not need that file's Docker, parity or benchmark workflow.

## Going deeper

- [references/examples.md](references/examples.md): read when you write incremental reparsing, concurrent parsing, tags or outlines, or bounded parses. Each example is a complete program.
- [API guide](https://github.com/odvcencio/gotreesitter/blob/main/docs/api-guide.md): strict parsing, queries, typed query code generation, injections, rewriting, incremental reparsing, UTF-16, cursors, highlighting, tagging and outlines.
- [v1 migration guide](https://github.com/odvcencio/gotreesitter/blob/main/docs/v1-migration.md): read when you upgrade from v0.59.0 to v1.0.
- [Adding a language without forking](https://github.com/odvcencio/gotreesitter/blob/main/docs/authoring-languages.md): read when you need a grammar that is not built in; it covers `grammargen` and `gotreesitter.LoadLanguage`.
- [Build tags and environment variables](https://github.com/odvcencio/gotreesitter/blob/main/docs/build-tags.md), the [query feature matrix](https://github.com/odvcencio/gotreesitter/blob/main/docs/languages.md#query-api) and [grammar licensing](https://github.com/odvcencio/gotreesitter/blob/main/docs/licensing.md).
