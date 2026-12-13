# using-gosx-collaboration examples

Usage examples for one task each, not a checklist. On 2026-12-13 every example compiled against GoSX v0.63.0 and v0.64.0 source (fragments inside a wrapper function), and the CRDT round trip ran.

## A hub that validates and fans out an event

```go
package app

import (
    "encoding/json"

    "m31labs.dev/gosx/hub"
)

type update struct {
    Status string `json:"status"`
}

func WorkspaceHub() *hub.Hub {
    h := hub.New("workspace")
    h.On("update", func(ctx *hub.Context) {
        var msg update
        if err := json.Unmarshal(ctx.Data, &msg); err != nil {
            return
        }
        h.SetState("status", msg.Status)
        h.Broadcast("state", msg)
    })
    return h
}
```

Mount it in `main.go` after the app's auth middleware: `app.Mount("/hub/workspace", WorkspaceHub())`. `ctx.Client` identifies the sender.

## Bind hub events to a page signal

In a page handler or a route loader:

```go
ctx.Runtime().BindHub("workspace", "/hub/workspace", []hydrate.HubBinding{
    {Event: "state", Signal: "$workspaceState"},
})
```

`hydrate` is `m31labs.dev/gosx/hydrate`. Islands on the page read `$workspaceState` like any shared signal.

## A CRDT text document: edit, save, load, and sync

```go
package app

import (
    "m31labs.dev/gosx/crdt"
    crdtsync "m31labs.dev/gosx/crdt/sync"
)

func roundTrip() error {
    doc := crdt.NewDoc()
    text, err := doc.MakeText(crdt.Root, "body")
    if err != nil {
        return err
    }
    if _, _, err := doc.SpliceText(text, 0, 0, "hello"); err != nil {
        return err
    }
    if _, err := doc.Commit("type hello"); err != nil {
        return err
    }

    snapshot, err := doc.Save()
    if err != nil {
        return err
    }
    peer, err := crdt.Load(snapshot)
    if err != nil {
        return err
    }

    // One sync state per remote peer, kept for the life of the connection.
    toPeer := crdtsync.NewState()
    fromDoc := crdtsync.NewState()
    if msg, ok := doc.GenerateSyncMessage(toPeer); ok {
        if err := peer.ReceiveSyncMessage(fromDoc, msg); err != nil {
            return err
        }
    }
    return nil
}
```

To sync a document over an existing hub instead of your own transport, register it: `h.SyncDoc("notes", doc)`.
