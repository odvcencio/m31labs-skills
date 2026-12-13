---
name: using-gosx-collaboration
description: |
  Covers GoSX realtime shared state: `hub` WebSocket channels (typed events,
  broadcast, presence, per-connection state), binding hub events to page
  signals, `crdt` conflict-free documents with the `crdt/sync` protocol, and
  the hub's built-in CRDT document sync. Load it when a task adds live
  updates, presence, collaborative editing, or conflict-free merging to a
  GoSX app.
---

# Using GoSX collaboration

## When to reach for it

Load this skill when several clients, browser tabs, or agents must see the same state while it changes. A one-shot mutation needs an action or an API route instead; see `using-gosx-actions`.

## What the layers are

| Layer | API | Use it for |
| --- | --- | --- |
| Transport | `m31labs.dev/gosx/hub`: `hub.New`, `h.On`, `h.Broadcast`, `h.BroadcastWhere`, `h.Send`, `h.Presence()`, `h.GetState`, `h.SetState` | WebSocket client lifecycle, typed events, fanout, presence, shared hub state |
| Page binding | `ctx.Runtime().BindHub(name, path, bindings)` with `hydrate.HubBinding` | Route hub events into shared `$` signals on a page, with no app JavaScript |
| Document | `m31labs.dev/gosx/crdt`: `crdt.NewDoc`, `MakeText`, `SpliceText`, `Put`, `Commit`, `Save`, `crdt.Load` | Conflict-free maps, lists, and text |
| Sync | `m31labs.dev/gosx/crdt/sync` (package `sync`, imported as `crdtsync`): `crdtsync.NewState`, `doc.GenerateSyncMessage`, `doc.ReceiveSyncMessage` | Send each peer only the changes it lacks |
| Hub plus document | `h.SyncDoc(name, doc)` | Binary CRDT sync over an existing hub |

Server-authoritative game loops over a hub (`sim`, `room`) belong to `using-gosx-simulation`.

## Quick start

```go
h := hub.New("workspace")
h.On("update", func(ctx *hub.Context) {
    h.Broadcast("state", map[string]string{"status": "updated"})
})
app.Mount("/hub/workspace", h) // *hub.Hub is an http.Handler
```

## Rules

- Authorize the WebSocket upgrade as well as the messages. Put the hub behind your auth middleware, or call `h.ServeHTTPWithMetadata` with an identity you have already checked. Check permissions again in each handler that changes shared state, because a connected client can send any event name.
- Hub state lives in process memory. Persist anything that must survive a restart; `doc.Save()` and `crdt.Load` give a byte snapshot of a CRDT document.
- Sync messages carry committed changes only, so call `doc.Commit(message)` after local edits and before `GenerateSyncMessage`. `Save` commits pending edits itself.
- Keep one `crdtsync.State` per remote peer for the life of that connection.
- Test the synchronization behaviour you changed, such as a reconnect, two concurrent edits, or a save and load round trip.

## When NOT to use

- A single mutation, or a server-owned form where the last write may win: use an action.
- Presence or chat fanout alone: a hub without a CRDT is enough.
- Semantic search over shared findings: GoSX v0.60.0 removed the `workspace` and `vecdb` packages. Use a separate search service.

## Going deeper

- `references/examples.md`: read when wiring a hub, a page binding, or a CRDT document.
- GoSX README sections "Hubs" (including the `BindHubDocument` textarea binding) and "Collaboration: CRDT"; `docs/hub-observers.md`, `docs/hub-snapshots.md`, `docs/cross-frame-signals.md`.
