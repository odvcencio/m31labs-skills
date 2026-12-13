---
name: using-graft
description: |
  Explains Graft, a structural version control system built on gotreesitter
  that diffs and merges by entity (function, type, import block) and adds
  multi-agent coordination. Load when a repository already uses Graft or the
  user asks about Graft: entity-level diffs, merges or blame, coordination
  sessions and work claims, Graft modules, Orchard remotes, or Graft MCP and
  coordd.
---

# Using Graft

Status: In M31 Labs projects, Graft is suspended (since 2026-09-23): Git is the source of truth, and agents commit and coordinate with Git and Buckley, not Graft. This skill explains Graft so you can read a Graft repository or answer questions about it; run Graft commands only when the user explicitly asks. The product itself is pre-1.0 (v0.13.2, December 2026).

## When to reach for Graft

Graft is designed for cases where line-level Git is too coarse: independent edits in the same file, import-block merges, structural review, entity blame, agent coordination, work claims, shared plans, or governed command execution tied to version control.

Graft's coordination commands work alongside Git: `graft coord check` reports conflicting claims before a commit, and `graft coord publish` records a commit made with Git or another tool in the coordination feed. Do not start Graft coordination in an M31 Labs repository unless the user asks for it.

## What Graft is

Graft is structural version control powered by gotreesitter. It decomposes source files into entities such as imports, declarations, methods, classes, and interstitial text, then diffs and merges by entity identity instead of line ranges. It also provides a coordination runtime for humans and agents.

## Quick start

```bash
go install github.com/odvcencio/graft/cmd/graft@latest
graft init myproject            # also creates .git/ unless you pass --no-git
cd myproject
printf 'package main\n\nfunc main() {}\n' > main.go
graft add main.go
graft commit -m "initial commit"
```

Coordination workflow (only when the user asks for Graft coordination):

```bash
graft workon --as cedar
graft coord check
graft coord
graft workon --done --as cedar
```

Structural inspection:

```bash
graft diff --entity
graft diff --review
graft blame path/to/file.go          # every entity in the file, with its key
graft blame --entity 'path/to/file.go::decl:function_declaration::Name:0'
```

## When NOT to use Graft

In M31 Labs repositories, do not use Graft for version control, commits or coordination while it is suspended, unless the user explicitly asks. Elsewhere, do not replace a repository's normal Git workflow unless the user asks for Graft. Do not ignore coordination conflicts that mention files or entities you are about to edit. Do not treat stale reclaim suggestions as required code changes; they are coordination metadata unless they block your work.

Do not use structural merge as proof of semantic correctness. Run the relevant tests after merges.

## Going deeper

- Public source: [odvcencio/graft](https://github.com/odvcencio/graft)
- `graft workflows`: read for step-by-step guides to common Graft workflows.
- `graft diff --help`: Read for entity and review modes.
- `graft coord --help`: Read for shared plans, notes, tasks, and checks.
- `graft mcp --help`: Read when exposing Graft to an AI host.
