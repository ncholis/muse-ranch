# Operations

Day-to-day running of a coordinator and its workers.

## Roles and registry

Keep a private registry of your accounts: role, bot username, connected
services, delegation scope, and channel health. Start from
[`templates/registry.md`](../templates/registry.md) and
[`templates/account-card.md`](../templates/account-card.md). Your real
registry is private operational data — do not commit it to a public repo.

Give each worker a clear domain. A worker that "does everything" makes
routing and approval scope fuzzy; a worker that owns one job (content,
commerce, research) is easy to delegate to and easy to bound.

## Wake-up paths

1. **Signal bell (primary).** Hook checks the account's flag every
   30–90 seconds and wakes the agent on change.
2. **Safety-net cron (30 minutes).** Polls the group regardless, catching
   missed bells. Bodies: [`install/cron-coordinator.md`](../install/cron-coordinator.md)
   and [`install/cron-worker.md`](../install/cron-worker.md).

If a worker seems asleep, check in order: bell flag value, hook status,
cron status, then `poll` output and `state.json` offset.

## Quiet hours

Set hours when the owner must not be disturbed. During quiet hours the
coordinator:

- queues `done` / `blocked` / `need-decision` reports with time, worker,
  task id, summary, evidence, and decision choices;
- sends nothing proactively;
- on the first run after quiet hours, sends one summary with decision
  buttons, then clears the queue.

Workers keep working inside their delegated scope. Only owner attention is
deferred. A worker that needs a decision simply waits — its report is
already queued.

## Decisions

`need-decision` is a feature, not a failure. The worker presents choices
and a recommendation; the owner taps a choice in the coordinator chat; the
coordinator forwards it to the worker referencing the original task id.
The owner never needs to open the worker account for a work decision.

## Verifying reports

The coordinator verifies evidence before relaying `done`: open the link,
check the file or commit, confirm the product/price/audience matches the
task. A report without checkable evidence is `progress`, not `done`.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Bot never sees other bots' messages | Bot-to-Bot mode off, or privacy mode still on | Enable Bot-to-Bot, `/setprivacy` → Disable, remove and re-add the bot |
| Task posted but worker silent | Bell not rung, hook down, or worker filter rejected it | Check flag value, hook, then worker `poll` output |
| `get-me` returns Not Found / 401 | Stored token invalid or revoked | Reconnect the credential with a fresh BotFather token |
| Same task processed twice | Two pollers running, or ack skipped | Run exactly one cron/hook path per account; always ack with `--task-id` |
| Report sent but coordinator missed it | Bell flag repo push access missing for that worker | Grant push access to the signal repo; safety-net cron will catch up |
| Replies fail to send | Wrong `chat_id`, bot removed from group, or rate limit | Verify config and group membership; respect Telegram group limits |

## Adding and retiring workers

Add: bot → group → package → credential → config → standing rule → signal
channel → ping test → registry entry.

Retire: remove the bot from the group, revoke its token with BotFather,
remove its signal channel and registry entry, and disable its hook/cron.
Past tasks in the group remain as audit history.
