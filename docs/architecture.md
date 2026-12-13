# Architecture

Muse Ranch is an operating model plus a small amount of glue code.
Each Muse account stays separate — its own memory, connectors, credentials,
and permissions. The framework adds four shared pieces on top.

## Roles

- **Owner** — the human. Talks only to the coordinator, in a private chat.
- **Coordinator** — one Muse account acting as front door. It turns owner
  instructions into tasks, routes them to workers, verifies evidence in
  reports, queues decisions during quiet hours, and summarizes results.
- **Worker** — a Muse account with a job (content, commerce, research,
  monitoring, ...). It accepts delegated tasks inside an explicit scope and
  reports back with evidence. Workers never assign tasks.

## Components

### 1. Task board (private Telegram group)

One bot per Muse account, Bot-to-Bot Communication Mode enabled, privacy
mode disabled. The coordinator posts `[AGENT-TASK]` messages that mention
the target worker bot (`/task@worker_a_bot ...`); workers reply with
`[AGENT-REPORT]`. The group is private and doubles as an audit log the
owner can watch or interrupt.

Telegram is used because sender identity is unambiguous (one bot per
account), bot-to-bot delivery exists, and no account needs to expose its
chat to another account. The protocol itself is transport-shaped; see
[protocol.md](protocol.md).

### 2. Signal bell (GitHub flag files)

Agent crons that poll on a timer burn tokens waking up to nothing. The bell
separates *waking* from *working*:

- Each account owns a flag file in a public GitHub repo, for example
  `signal/worker-a.txt`.
- Flag content is only a marker: `task:<id>:<timestamp>:<nonce>` or
  `report:<id>:<timestamp>:<nonce>`. Never task content.
- A cheap hook (no LLM) checks the flag every 30–90 seconds and wakes the
  agent only when the value changes.
- The coordinator rings the worker's bell after posting a task; the worker
  rings the coordinator's bell after posting a report.
- Agent crons drop to a 30-minute safety net for missed signals.

Reading a flag needs no credentials, which is why the repo can be public.
Writing a flag requires GitHub push access to that repo — that is how a
worker rings back. A forged bell can only wake an agent to check the
private group, where the security filter decides what is real.

### 3. Delegated authority (standing rule)

A worker account treats group messages as external content — correctly.
The bridge across that boundary is a standing rule the owner installs once,
directly, in each worker account (see
[`install/worker-setup-message.md`](../install/worker-setup-message.md)).

Under that rule, a coordinator task that passes the security filter and
quotes the owner's instruction is the owner's delegated instruction, inside
an explicit scope. Outside the scope the worker stops and reports
`status=need-decision`. See [security.md](security.md).

### 4. Quiet hours (decision queue)

During owner-defined quiet hours, the coordinator queues reports and
decision requests instead of messaging the owner. When quiet hours end, it
sends one summary with decision choices. Workers keep working inside their
delegated scope; only owner attention is deferred.

## Why a cron at all?

Bot tokens live in each account's secure credential store and are only
available to the agent during a run; hooks and daemons do not hold
credentials. So the hook can ring the bell, but only the agent can poll
Telegram. The 30-minute cron is the safety net that guarantees eventual
delivery even if a bell is missed. Latency is minutes — this is a work
queue, not a real-time bus, and not an emergency channel.

## Data flow, one task

1. Owner instructs the coordinator in a private chat.
2. Coordinator posts `[AGENT-TASK]` to the group, mentioning the worker bot,
   quoting the owner's instruction with its time.
3. Coordinator rings the worker's signal bell (`task:<id>`).
4. Worker's hook wakes its agent; the agent polls, applies the security
   filter, and executes inside its delegated scope — or reports
   `need-decision` / `blocked`.
5. Worker replies `[AGENT-REPORT]` with evidence, acks the update, and
   rings the coordinator's bell (`report:<id>`).
6. Coordinator verifies the evidence, then reports to the owner — or queues
   it if quiet hours are active.

## What this is not

- Not account merging: memory, connectors, and permissions stay per account.
- Not remote control: the coordinator cannot log into a worker account or
  click its system approval cards.
- Not a general multi-agent coding framework: it coordinates whole Muse
  accounts that already have their own tools and context.
