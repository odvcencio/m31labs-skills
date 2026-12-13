---
name: using-canopy
description: |
  Explains Canopy, a structural code analysis CLI and MCP server built on
  gotreesitter. Load when the user needs symbol references, callers or callees,
  change impact (blast radius), dead code, hotspots, complexity or module
  boundary checks, a review report for changed files, AST-boundary chunks for
  RAG, or a Canopy MCP server for agents.
---

# Using Canopy

## When to reach for Canopy

Reach for Canopy before manually reading a large codebase when structure matters. Use it ahead of plain grep for questions like "where is this symbol used", "what calls this function", "what breaks if I change this", "which functions are dead", "where are the hotspots", or "does this package cross a boundary".

Use plain `rg` for literal text and small-file lookup. Use Canopy when symbol identity, AST shape, imports, call edges, complexity, generated-code filtering, or multi-language indexing changes the answer.

## What Canopy is

Canopy is a structural code analysis toolkit powered by gotreesitter. It indexes source into language-aware symbols, references, imports, call graphs, and quality signals across many languages. Its CLI is the primary interface, and `canopy mcp` exposes the same ideas to AI agents as MCP tools.

## Quick start

Install the CLI, then build an index in the target repository:

```bash
go install m31labs.dev/canopy/cmd/canopy@latest
canopy index build .
canopy index stats
```

Then choose the command by question. `refs`, `calls` and `impact` take the symbol first and the path second; `search symbols` takes the path first and filters with flags:

```bash
canopy search refs ParseConfig .                 # where it is used
canopy search symbols ./pkg --name 'Parse.*'     # definitions by name
canopy graph calls EvaluateRules .               # what it calls
canopy graph calls --reverse EvaluateRules .     # who calls it
canopy graph impact EvaluateRules .              # blast radius of a change
canopy graph impact --diff HEAD~1                # blast radius of a diff
canopy graph dead ./pkg                          # callables with no callers
canopy analyze hotspot .
canopy analyze check --max-cyclomatic 30         # CI gate; non-zero exit on violations
canopy analyze review --base origin/main .       # report for changed files; --base is required
```

For unfamiliar flags, ask the installed binary:

```bash
canopy --help
canopy search refs --help
canopy graph impact --help
canopy analyze review --help
```

## When NOT to use Canopy

Do not use Canopy as a replacement for tests. It can tell you likely impact, callers, boundaries, and risk, but it does not prove runtime behavior.

Do not use structural output blindly on generated code unless generated code is the target. Canopy excludes generated files by default; use `--include-generated` only when you mean it.

Do not run repo-wide analysis when a scoped path answers the question faster. Prefer `./pkg/foo`, `path/to/file.go:Symbol`, or command filters on large repositories.

Do not use write-capable MCP or transform commands unless the user has asked for code changes and you have reviewed the intended edit.

## Going deeper

- `canopy index`: build, inspect, diff, export, validate structural indexes.
- `canopy search`: refs, symbols, imports, raw tree-sitter queries, structural grep, focused context, and (v0.19.0 or later) semantic search.
- `canopy graph`: calls, impact, dead code, dependencies, fan-in, drift, test maps.
- `canopy analyze`: check, review, complexity, coupling, duplication, hotspot, boundaries, reachability, risk, smells, report.
- `canopy transform`: structural renames (`refactor`, a dry run unless you pass `--write`) and AST-boundary chunks (`chunk`).
- `canopy mcp --root .`: expose structural tools to agents; add `--allow-writes` only for trusted mutation workflows.
- Public source: [odvcencio/canopy](https://github.com/odvcencio/canopy)
- Latest release: [Canopy releases/latest](https://github.com/odvcencio/canopy/releases/latest)
