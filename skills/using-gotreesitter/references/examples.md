# gotreesitter examples

Read the example for the task you are implementing. Each one is a complete `main` package; the expected output is quoted above it. The examples follow gotreesitter `main`. With v0.59.0, the release that `@latest` installs, all of them compile except the `golang.HighlightQuery()` call in the concurrency example; pass `grammars.DetectLanguageByName("go").HighlightQuery` there instead. If another name does not resolve in your version, check the [API guide](https://github.com/odvcencio/gotreesitter/blob/main/docs/api-guide.md).

## Incremental reparse after an edit

Shows: an `InputEdit` with points, `Tree.Edit` before the reparse, the reuse profile, and both kinds of changed range. A rename keeps the tree shape, so only the text ranges report it. Output includes `reused subtrees: true`, `syntax changes: []` and `text changes: [{19 26 {2 5} {2 12}}]`.

```go
package main

import (
	"bytes"
	"fmt"
	"log"

	"github.com/odvcencio/gotreesitter"
	golang "github.com/odvcencio/gotreesitter/grammars/go"
)

// pointAt returns the row and byte column of off in src.
func pointAt(src []byte, off uint32) gotreesitter.Point {
	row := uint32(bytes.Count(src[:off], []byte("\n")))
	col := off
	if i := bytes.LastIndexByte(src[:off], '\n'); i >= 0 {
		col = off - uint32(i) - 1
	}
	return gotreesitter.Point{Row: row, Column: col}
}

// replace edits oldSrc[start:end] to text and returns the new source and edit.
func replace(oldSrc []byte, start, end uint32, text string) ([]byte, gotreesitter.InputEdit) {
	newSrc := append(append(append([]byte{}, oldSrc[:start]...), text...), oldSrc[end:]...)
	newEnd := start + uint32(len(text))
	return newSrc, gotreesitter.InputEdit{
		StartByte: start, OldEndByte: end, NewEndByte: newEnd,
		StartPoint: pointAt(oldSrc, start), OldEndPoint: pointAt(oldSrc, end), NewEndPoint: pointAt(newSrc, newEnd),
	}
}

func main() {
	lang := golang.Language()
	parser := gotreesitter.NewParser(lang)
	src := []byte("package main\n\nfunc f() { g(1) }\n")
	oldTree, err := parser.Parse(src)
	if err != nil {
		log.Fatal(err)
	}
	defer oldTree.Release()

	start := uint32(bytes.Index(src, []byte("f()")))
	newSrc, edit := replace(src, start, start+1, "renamed")
	oldTree.Edit(edit) // edit the old tree before reparsing

	newTree, prof, err := parser.ParseIncrementalProfiled(newSrc, oldTree)
	if err != nil {
		log.Fatal(err)
	}
	defer newTree.Release() // release both trees once each
	if prof.ReuseUnsupported {
		fmt.Println("fresh reparse:", prof.ReuseUnsupportedReason)
	} else {
		fmt.Println("reused subtrees:", prof.ReusedSubtrees > 0)
	}
	// Syntax changes plus text changes (a rename keeps the tree shape).
	fmt.Println("syntax changes:", gotreesitter.DiffChangedRanges(oldTree, newTree))
	fmt.Println("text changes:", oldTree.ChangedRanges())
	fmt.Println(newTree.RootNode().SExpr(lang))
}
```

## Parsing on several goroutines

Shows: one shared `ParserPool` and one shared `*Query`, with a `QueryCursor` and a `Highlighter` per goroutine. Output: `[[A B] [C]]`.

```go
package main

import (
	"fmt"
	"log"
	"sync"

	"github.com/odvcencio/gotreesitter"
	golang "github.com/odvcencio/gotreesitter/grammars/go"
)

func main() {
	lang := golang.Language()
	pool := gotreesitter.NewParserPool(lang) // safe to share; a Parser is not
	query, err := gotreesitter.NewQuery(`(function_declaration name: (identifier) @fn)`, lang)
	if err != nil { // compile once, share for execution
		log.Fatal(err)
	}
	files := [][]byte{
		[]byte("package a\n\nfunc A() {}\nfunc B() {}\n"),
		[]byte("package b\n\nfunc C() {}\n"),
	}
	var wg sync.WaitGroup
	out := make([][]string, len(files))
	for i, src := range files {
		wg.Add(1)
		go func(i int, src []byte) {
			defer wg.Done()
			tree, err := pool.Parse(src)
			if err != nil {
				return
			}
			defer tree.Release()
			cur := query.Exec(tree.RootNode(), lang, src) // one cursor per goroutine
			for {
				m, ok := cur.NextMatch()
				if !ok {
					break
				}
				for _, c := range m.Captures {
					out[i] = append(out[i], c.Text(src)) // Text honors #strip!/#offset!
				}
			}
			// A Highlighter or Tagger owns one Parser: make one per goroutine.
			hl, err := gotreesitter.NewHighlighter(lang, golang.HighlightQuery())
			if err == nil {
				_ = hl.Highlight(src)
			}
		}(i, src)
	}
	wg.Wait()
	fmt.Println(out)
}
```

## Language detection, tags and outlines

Shows: a nil check on `DetectLanguage`, `ResolveTagsQuery`, then `Tagger.TagTree` and an `Outliner` with owner rules on a tree that is already parsed. Output includes `definition.method Add`, `reference.call helper` and `method Add owner="Registry"`.

```go
package main

import (
	"fmt"
	"log"

	"github.com/odvcencio/gotreesitter"
	"github.com/odvcencio/gotreesitter/grammars"
)

func main() {
	entry := grammars.DetectLanguage("server.go")
	if entry == nil {
		log.Fatal("unsupported file type")
	}
	lang := entry.Language()
	// entry.TagsQuery is empty for every built-in grammar; resolve it instead.
	tagsQuery := grammars.ResolveTagsQuery(*entry)
	if tagsQuery == "" {
		log.Fatalf("%s has no tags query", entry.Name)
	}
	src := []byte("package demo\n\ntype Registry struct{}\n\nfunc (r *Registry) Add(name string) { helper() }\n")
	tree, err := entry.Parse(src)
	if err != nil {
		log.Fatal(err)
	}
	defer tree.Release()

	tagger, err := gotreesitter.NewTagger(lang, tagsQuery)
	if err != nil {
		log.Fatal(err)
	}
	for _, t := range tagger.TagTree(tree) { // reuse the parsed tree
		fmt.Println(t.Kind, t.Name)
	}

	outliner, err := gotreesitter.NewOutliner(lang, tagsQuery,
		gotreesitter.WithOutlineOwnerRules(grammars.OutlineOwnerRules(*entry)))
	if err != nil {
		log.Fatal(err)
	}
	symbols, report := outliner.OutlineTree(tree)
	for _, s := range symbols {
		fmt.Printf("%s %s owner=%q\n", s.Kind, s.Name, s.Owner)
	}
	fmt.Printf("kinds: %v omitted: %d declined: %q\n", outliner.DefinitionKinds(), report.Omitted(), report.DeclineReason)
}
```

## Bounded parses and early stops

Shows: a work limit with `ParseStrict`, `errors.Is` and `errors.As`, then `ParseContext` with a deadline that has already passed. Output: `stopped: iteration_limit root bytes: 0` and `context: false context deadline exceeded`.

```go
package main

import (
	"context"
	"errors"
	"fmt"
	"log"
	"strings"
	"time"

	"github.com/odvcencio/gotreesitter"
	"github.com/odvcencio/gotreesitter/grammars"
)

func main() {
	big := []byte("package main\n\n" + strings.Repeat("func f() { a := 1; _ = a }\n", 2000))
	lang := grammars.GoLanguage()

	p := gotreesitter.NewParser(lang)
	p.SetParseWorkLimits(gotreesitter.ParseWorkLimits{IterationLimit: 1000})
	tree, err := p.ParseStrict(big)
	var stop *gotreesitter.ParseStoppedEarlyError
	if tree != nil && errors.Is(err, gotreesitter.ErrParseStoppedEarly) && errors.As(err, &stop) {
		fmt.Println("stopped:", stop.Reason, "root bytes:", tree.RootNode().EndByte())
	}
	if tree != nil {
		tree.Release() // release even when an error comes with the tree
	}

	entry := grammars.DetectLanguageByName("go")
	if entry == nil {
		log.Fatal("go registry entry not found")
	}
	ctx, cancel := context.WithTimeout(context.Background(), time.Nanosecond)
	defer cancel()
	time.Sleep(time.Millisecond)
	t2, err := entry.ParseContext(ctx, big) // ctx must be non-nil
	fmt.Println("context:", t2 != nil, err)
	if t2 != nil {
		t2.Release()
	}
}
```
