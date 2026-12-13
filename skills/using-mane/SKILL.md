---
name: using-mane
description: |
  Explains how to install, run and integrate Mane, a pure-Go terminal code
  editor: opening files and folders, keyboard shortcuts, LSP actions and
  server overrides, gotreesitter syntax highlighting, the TUI-in-browser and
  Monaco web modes, and the MCP tools and resources that let an agent read and
  edit editor buffers. Load when a task mentions Mane or needs an
  agent-visible terminal editor; for repository-wide code analysis, use
  Canopy instead.
---

# Using Mane

## When to reach for Mane

Use Mane when a terminal-native code editor or AI-visible editing surface is needed: local coding in a TUI, LSP actions, multi-tab editing, web-accessible modes, or MCP tools that expose editor buffers and syntax resources to agents.

Use Canopy for repository-wide code intelligence. Use Mane for editing buffers and editor actions.

## What Mane is

Mane is a terminal text editor and code workspace in pure Go. It uses gotreesitter for syntax highlighting and incremental parsing, exposes LSP-powered actions, supports TUI-in-browser and Monaco companion modes, and provides MCP editor tools/resources.

## Quick start

```bash
go install github.com/odvcencio/mane@latest
mane .
mane path/to/file.go
```

Useful modes:

```bash
mane -web :8080 .
mane -webui :8080 .
mane -mcp /tmp/mane.sock .
```

Key actions include `Ctrl+S` save, `Ctrl+P` open file, `Ctrl+F` find, `Ctrl+Shift+P` command palette, `F12` definition, `Shift+F12` references, `F2` rename, and `Ctrl+.` code actions.

## When NOT to use Mane

Do not use Mane as a library for parsing or structural analysis; use gotreesitter or Canopy directly. Do not expect the Monaco `-webui` companion surface to have full parity with the terminal UI.

Use the MCP write tools (`mane_write_buffer`, `mane_apply_edit`, `mane_run_command`) only when the user asked for edits, because they change the buffers the user is looking at. Read the target buffer first with `mane_read_buffer`.

## Going deeper

- Public source: [odvcencio/mane](https://github.com/odvcencio/mane)
- Mane README "Features": read for supported editor capabilities, including the MCP extensions.
- MCP tools: `mane_open_file`, `mane_read_buffer`, `mane_write_buffer`, `mane_apply_edit`, `mane_search`, `mane_go_to_line`, `mane_get_diagnostics`, `mane_run_command`. Resources: `mane://file/{path}`, `mane://syntax-tree/{path}`, `mane://symbols/{path}`, `mane://diagnostics/{path}`.
- LSP server overrides: Mane reads the first of `$MANE_LSP_CONFIG`, `<project>/.mane-lsp.json`, or `mane/lsp.json` in the user config folder (`~/.config` on Linux). The file maps a language ID to a server, for example `{"go": {"command": "gopls"}}`.
