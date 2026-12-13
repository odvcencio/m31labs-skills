---
name: using-mdpp
description: |
  Explains mdpp (Markdown++), a grammar-backed Markdown toolchain with a CLI,
  a Go package and a language server. Load when the user wants to lint, format,
  parse or render Markdown with mdpp, check how GitHub reads a Markdown file,
  embed Markdown parsing or HTML rendering in Go, export PDF from Markdown, or
  set up Markdown diagnostics in an editor or CI.
---

# Using mdpp

## When to reach for mdpp

Reach for mdpp when Markdown correctness matters: nested lists, tables, footnotes, math, frontmatter, directives (admonitions), diagrams, reference links, or a published artifact. Use it instead of regex edits, which can break code fences, escaped punctuation, reference labels or HTML attributes.

A generic Markdown library is enough for simple rendering where diagnostics, formatting, source ranges and editor features do not matter.

## What mdpp is

mdpp is a Markdown++ stack built on one grammar (through gotreesitter). The parser, formatter, linter, HTML renderer, language server (`mdpp-lsp`) and VS Code extension share one syntax tree with byte ranges. Files stay plain, readable Markdown. The `gfm` profile turns every Markdown++ extension off, so you can check a file as GitHub-flavoured Markdown.

## Quick start

Install the CLI and the language server:

```bash
go install m31labs.dev/mdpp/cmd/mdpp@latest
go install m31labs.dev/mdpp/cmd/mdpp-lsp@latest
```

Common commands:

```bash
mdpp lint README.md                       # diagnostics
mdpp lint --format github README.md       # annotations for GitHub Actions
mdpp fmt --check README.md                # fail when the file is not formatted
mdpp fmt --write README.md                # format in place
mdpp render README.md -o README.html      # HTML
mdpp render --format slides deck.md -o deck.html
mdpp parse --json README.md               # syntax tree as JSON
mdpp lint --profile gfm README.md         # read the file as GitHub does (v0.6.0 or later)
```

`mdpp fmt` with no flag writes the formatted document to stdout. `--write`, `--check` and `--diff` are mutually exclusive. `fmt` and `lint` exit with 0 when clean, 1 when they report findings, and 2 for a usage or I/O error.

Use the Go package to embed parsing and rendering:

```go
package main

import (
	"fmt"

	"m31labs.dev/mdpp"
)

func main() {
	fmt.Println(mdpp.RenderString("# Hello\n\nSome *Markdown++*.\n"))
}
```

PDF export is a separate module, `m31labs.dev/mdpp/pdf` (`pdf.Render(doc, pdf.Options{...})`), so HTML-only programs do not pull in browser dependencies. The CLI has no PDF output; `mdpp render --format pdf` exits with an error.

## Rendering untrusted input

The default render mode is safe: raw HTML is escaped, and `javascript:`, `vbscript:` and `file:` URLs get an empty `href` or `src`. For documents from untrusted authors, keep the default. To let untrusted authors use some raw HTML, set both `RenderOptions.UnsafeHTML` and `RenderOptions.Sanitize`; `Sanitize` then filters that HTML through an allow-list. Use `RenderOptions.UnsafeHTML` (CLI `--unsafe-html`) without `Sanitize` only for content from trusted authors.

## When NOT to use mdpp

- Plain CommonMark or GFM already does the job. Do not add Markdown++ syntax, such as directives or math, that the reader's renderer cannot show; check with `--profile gfm`.
- The question is about prose quality. The formatter fixes structure, not wording.

## Going deeper

- [mdpp README](https://github.com/odvcencio/mdpp#readme): read for the Go API (`Parse`, `ParseContext`, `RenderOptions`), directive syntax, source ranges, rendering safety and PDF options.
- `mdpp <command> --help`: read for every flag, such as `lint --fix`, `lint --rules` and `render --math`.
- VS Code extension: `m31labs.markdown-plus-plus` ([source](https://github.com/odvcencio/mdpp-vscode)).
