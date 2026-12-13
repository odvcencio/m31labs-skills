---
name: using-fluffyui
description: |
  Explains how to build Go terminal UIs with FluffyUI (`m31labs.dev/fluffyui`):
  the `fluffy` app API, widgets, flex and grid layout, FSS stylesheets,
  reactive `state` signals, accessibility metadata, the `fluffy` scaffolding
  CLI, the web backend, and exposing an app to AI agents over MCP or the JSONL
  agent server. Load when a task builds or changes a Go TUI, mentions
  FluffyUI, FSS or the `fluffy` CLI, or needs an agent to read or drive a
  terminal UI.
---

# Using FluffyUI

## When to reach for FluffyUI

Use FluffyUI for Go programs whose main surface is a persistent terminal UI: widget-heavy apps, dashboards, editors, forms, and tools that an agent should be able to read and drive. It can also serve the same UI in a browser over WebSocket.

Use GoSX for web application UIs. Use FluffyUI when the primary surface is a terminal, or a terminal UI shown in a browser.

## What FluffyUI is

A Go TUI framework. The `fluffy` package builds and runs an app around a root widget. Around it are a widget catalog (`widgets`), flex and grid layout, FSS (a CSS-like stylesheet language with hot reload), reactive state (`state.NewSignal`, `state.NewComputed`), accessibility metadata on every widget (`accessibility.Accessible`) with optional text-to-speech, canvas and GPU rendering, a WebSocket web backend, and two agent interfaces: an MCP server (`agent/mcp`) and a JSONL agent server (`agent`).

## Quick start

```bash
go get m31labs.dev/fluffyui@latest
```

Smallest app:

```go
package main

import (
	"fmt"
	"os"

	"m31labs.dev/fluffyui/fluffy"
)

func main() {
	root := fluffy.VStack(
		fluffy.Label("Hello, FluffyUI!"),
		fluffy.PrimaryButton("Click me", func() {}),
	)
	if err := fluffy.Run(root); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
```

For custom wiring (backend, keymaps, lifecycle hooks), build the app with `fluffy.NewApp(fluffy.WithRoot(root))` and call `app.Run(ctx)`. `Run` takes a `context.Context`.

Scaffold a project. Put the flags before the app name: the CLI uses Go's `flag` package, which stops at the first argument that is not a flag, so `fluffy create my-app --template full` silently uses the default `minimal` template.

```bash
go install m31labs.dev/fluffyui/cmd/fluffy@latest
fluffy create --template full my-app
cd my-app && go run .
```

Templates: `minimal`, `full`, `game`, `dashboard`, `form`, `data-viewer`. Use `fluffy dev -- go run .` for hot reload, and `fluffy doctor` to check what the current terminal supports.

To let AI agents read and control the app over MCP, link the MCP server with a blank import and enable it:

```go
import (
	"m31labs.dev/fluffyui/fluffy"
	_ "m31labs.dev/fluffyui/agent/mcp" // registers the MCP server
)

err := fluffy.Run(root, fluffy.WithMCP("/tmp/fluffyui.sock"))
```

`WithMCP` takes a Unix socket path; an empty path means `/tmp/fluffyui.sock`. Without the blank import, the app fails to start with "mcp support not linked (import agent/mcp)". The `FLUFFY_MCP` environment variable (`stdio`, `unix://<path>` or `sse://<host:port>`) enables MCP without a code change, as long as the program links `agent/mcp`. Agents do not receive raw screen text unless you allow it with `runtime.MCPOptions.AllowText` or `FLUFFY_MCP_ALLOW_TEXT=1`.

For scripted automation that does not use MCP, `agent.NewServer(agent.ServerOptions{Addr: "tcp:127.0.0.1:7777", App: app})` serves a JSONL protocol; `docs/agent.md` describes it.

## When NOT to use FluffyUI

- A plain CLI with no persistent interface: use the standard `flag` package or a small CLI library.
- A normal web app: use GoSX.
- Assuming graphics support: terminals differ in colour depth, mouse support and image protocols (Kitty, Sixel). Run `fluffy doctor` in the target terminal and keep a text fallback.
- Custom widgets without accessibility metadata: implement `accessibility.Accessible` (role, label, state and value), because screen readers, text-to-speech and the agent tools find and describe widgets through it.

## Going deeper

Docs in the FluffyUI repository ([odvcencio/FluffyUI](https://github.com/odvcencio/FluffyUI)):

- `docs/getting-started.md`: read for the first app, inline mode and app options.
- `docs/widgets/overview.md`: read when you choose widgets.
- `docs/theming.md`: read before you write FSS.
- `docs/agent.md` and `docs/tutorials/04-ai-agent-integration.md`: read before you expose an app to agents.
- `docs/integration-guide.md`: read for custom event loops or for embedding widgets in another program.
- `docs/testing.md`: read for headless tests with the simulation backend.
