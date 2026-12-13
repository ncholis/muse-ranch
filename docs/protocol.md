# Protocol

The protocol is intentionally small: four markers, one task shape, one
report shape. Anything without a marker is ignored.

## Markers

| Marker | Sender | Meaning |
|---|---|---|
| `[AGENT-TASK id=<id> from=coordinator]` | Coordinator only | Delegated work for one worker |
| `[AGENT-REPORT id=<id> status=<status>]` | Worker | Progress or outcome for a task |
| `[AGENT-PING id=<id>]` | Coordinator | Connectivity test |
| `[AGENT-PONG id=<id>]` | Worker | Ping reply, same id |

Task ids are unique and stable, for example `20260101-001` or
`content-20260101-001`. Workers deduplicate on id: a task id that was
already processed is never executed twice.

## Task shape

The command mention is required so the target bot receives the message:

```text
/task@worker_a_bot [AGENT-TASK id=20260101-001 from=coordinator]
Goal: <the end result, in one or two sentences>
Context: <only the facts needed; quote the owner's instruction and its time>
Deliverable: <what the report must contain: link, file, commit, numbers>
Limits: <what must not happen without direct owner approval>
Deadline: <time with timezone, or "not urgent">
```

Rules for the coordinator:

- Quote the owner's instruction (with time) so the worker can see the
  delegation chain.
- Send only the context the worker needs. No secrets, ever.
- One task, one worker, one id. Split multi-worker work into separate tasks.

## Report shape

Workers reply directly to the task message:

```text
[AGENT-REPORT id=20260101-001 status=done]
Result: <summary of what was done>
Evidence: <link, file, or commit the coordinator can verify>
Blockers: <"-" if none>
```

Statuses:

- `progress` — work is underway; use sparingly.
- `done` — finished, with evidence. The coordinator verifies the evidence
  before telling the owner it is done.
- `blocked` — cannot proceed; say exactly what is missing.
- `need-decision` — outside the delegated scope; present the choices and a
  recommendation. The owner decides in the coordinator chat and the
  coordinator forwards the decision as a follow-up task or reply.

At most one terminal report (`done`, `blocked`, or `need-decision`) per
task.

## Signal markers

Bells carry markers only:

```text
task:<task-id>:<timestamp>:<nonce>
report:<task-id>:<timestamp>:<nonce>
```

The nonce makes every ring a new value even for repeated ids. A bell never
contains task content, links, or secrets.

## Anti-loop rules

- Workers never send `[AGENT-TASK]`. Only the coordinator assigns work.
- Messages without a protocol marker are ignored silently.
- A worker processes at most 3 tasks per run; the rest wait for the next
  wake-up.
- Every handled update is acked so it is not processed again. Updates that
  fail the security filter are acked without a reply.
- After reporting, the worker rings the coordinator's bell; after
  assigning, the coordinator rings the worker's bell.

## Media today, and `soon`

Today, attach files to a task as download links in the task text. Be aware
that anyone holding such a link may be able to open it, depending on the
storage you use — never link secrets.

`soon`: native photo/video/document tasks, where the media rides on the
`[AGENT-TASK]` message and the worker downloads it by `file_id`, with
download links kept for files above bot limits. This is planned, not
shipped; do not build workflows that assume it exists.
