# Model schema

```json
{
  "title": "Shop",
  "summary": "Two or three sentences: what the system does and its shape.",
  "level": 3,
  "layers": ["Client", "API", "Services", "Data", "External"],
  "nodes": [
    {"id": "web", "name": "Web app", "layer": "Client", "kind": "client", "level": 0,
     "summary": "One sentence.", "paths": ["web/"]},
    {"id": "api", "name": "API server", "layer": "API", "kind": "service", "level": 0,
     "summary": "...", "paths": ["api/"]},
    {"id": "auth", "name": "Auth middleware", "parent": "api", "kind": "module", "level": 1,
     "summary": "...", "notes": ["Tokens expire after 15 minutes"], "refs": ["api/auth.py:12"]}
  ],
  "edges": [
    {"from": "api", "to": "db", "label": "SQL", "level": 0}
  ],
  "journeys": [
    {"id": "checkout", "name": "Checkout", "summary": "A signed-in user pays.",
     "steps": [
       {"from": "web", "to": "api", "text": "POST /orders", "level": 0, "ref": "web/cart.ts:40"},
       {"from": "auth", "to": "web", "text": "401, client signs in again", "type": "error",
        "when": "token expired", "level": 2, "ref": "api/auth.py:31"}
     ]}
  ],
  "ignored": [{"path": "assets/", "reason": "images"}]
}
```

## Fields

- `level` (top): the level you explored to. The viewer lets the reader step down from it.
- `layers`: columns, left to right, from caller to callee.
- `nodes[].kind`: `client`, `service`, `module`, `datastore`, `queue`, `job`, `external`.
- `nodes[].parent`: draws the node inside another. Children inherit the layer.
- `nodes[].paths`: files or folders (trailing `/`) or globs this node owns. Together with `ignored` they must cover every file.
- `refs` / `ref`: `path` or `path:line`, relative to the repo root.
- `edges`: standing connections that no journey shows. Optional.
- `steps[]`: in order. `from` and `to` may be the same node for internal work.
- `steps[].type`: `happy` (default), `error`, `edge`, `fallback`, `retry`, `ratelimit`, `timeout`, `cache`, `async`.
- `steps[].when`: the condition that takes this branch. Give it on every non-happy step. State numbers from the code: "3 attempts, 1s doubling".

## Levels

Point steps at the deepest node you know. At lower levels the viewer moves the arrow up to the visible parent.

| Item | `level` |
| --- | --- |
| Components, main happy steps | 0 |
| Modules, finer happy steps | 1 |
| `error`, `fallback` | 2 |
| `edge`, `retry`, `ratelimit`, `timeout`, `cache` | 3 |

One journey per user goal or trigger, six at most. Failure branches go in the journey they interrupt, right after the step that can fail.
