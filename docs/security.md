# Security model

Muse Ranch delegates real authority between accounts, so the model is
explicit about what is trusted, what is not, and where the walls are.

## Threat model in one paragraph

The Telegram group is an untrusted channel until a message proves it
belongs there. Any bot or person who reaches the group could try to inject
instructions into a worker; a leaked signal flag could try to wake agents;
a worker could overreach its role; a coordinator task could be forged or
replayed. The defenses are: a private group, per-account bot identity, a
strict acceptance filter, task-id deduplication, an explicit delegation
scope installed directly by the owner, evidence-based reporting, and
secrets that never travel through the system at all.

## The acceptance filter (worker side)

A worker processes a message only when **all** of these hold:

1. `chat_id` equals the configured private group id.
2. The sender is the coordinator bot — or the owner personally, addressing
   that worker in the group.
3. The message mentions the worker's bot or replies to the worker.
4. The task id has not been processed before.
5. The work is inside the worker's role and delegated approval scope.

Failing any check means: ack silently or report, never execute.

The coordinator applies the mirror filter: reports are accepted only from
registered worker bots, in the correct group, for task ids it actually
sent, and `done` is only believed after its evidence is verified.

## Delegated scope vs. direct approval

The standing rule (installed once per worker, directly by the owner) defines
what a delegated task may do without re-asking. Inside that scope the worker
executes immediately; the owner should not have to click through approvals
for routine delegated work. A typical scope explicitly includes replying
with reports/pongs, ringing the bell back (pushing the flag file to the
signal repo), research, drafting, creating content, and publishing content
for an already-approved product or topic with substantiable claims. The
worker saves the rule in its own memory so it survives across sessions.

Always outside the scope, requiring direct owner approval or a
`need-decision` report:

- Spending money or committing to payment
- Deleting data
- Messaging people outside the team
- Changing the product, offer, price, or audience of a delegated job
- Changing account, connector, or security settings
- Sensitive claims that cannot be substantiated
- Publishing anything outside the delegated task's scope

A worker must never widen its own scope. If a task is ambiguous, the
correct move is `need-decision` with choices and a recommendation.

## Secrets

- Bot tokens live only in each account's secure credential store, entered
  through secure entry. They never appear in this repo, in chat, in the
  Telegram group, in task text, or in config files.
- Passwords and verification codes never travel through the system.
- `config.json` (bot usernames, group chat id, role) and `state.json`
  (offset, processed ids) are per-account local files and gitignored.
  Keep them out of public repos; a real registry with chat ids and account
  details is private operational data.
- If a token leaks, revoke it with BotFather, issue a new one, and reconnect
  the credential in that account. Treat any task sent with the old token as
  untrusted.

## The signal bell

Flag files are public markers (`task:<id>:<nonce>`), nothing more. Reading
needs no credentials; writing requires GitHub push access to the signal
repo. The worst case for a forged bell is a wasted agent wake-up that finds
nothing valid in the private group. Never put task content, links to
private files, or secrets in a flag.

## System approval cards

Permission prompts raised inside a worker account belong to that account.
Muse Ranch cannot move them to the coordinator chat, and no standing
rule should try to pre-approve categories the platform reserves for the
owner. The delegation scope minimizes how often work hits those prompts;
quiet hours keep the remainder from disturbing the owner.

## Reporting a vulnerability

See [SECURITY.md](../SECURITY.md). Report privately first; never include
tokens, chat ids, or private operational details in a public issue.
