# Getting started

Start with **one coordinator and one worker**. Prove the loop end to end,
then add workers — each new account is one bot, one package install, and
one standing rule.

You need:

- Two or more Muse accounts
- A Telegram account
- A GitHub account (for the public signal-flag repo)
- About 30–45 minutes for the first pair, less for each worker after that

### Connectors each Muse account needs

Connectors do not carry over between Muse accounts. Set these up **in
every account** that needs them:

| Connector | Coordinator | Each worker | Why |
|---|---|---|---|
| Telegram (custom connector `custom.telegram`) | Required | Required | Poll and post on the private task board with that account's own bot token |
| GitHub | Required | Required if the worker rings the bell back | Push signal-flag files to the public signal repo |
| Job connectors (email, commerce, social, files, etc.) | Only if the coordinator does that job | Only in the worker that owns that job | A worker can only use accounts connected inside its own Muse account |

For GitHub, connecting the account is not enough: in the GitHub App
installation settings, select the signal repository **and press Save**.
A selected-but-unsaved repository still returns `403 Resource not
accessible by integration` when an agent tries to push a signal flag.
Grant the app read/write access to code for that repository, and verify
with a test ring before delegating real work.

No connector needs to be bought for Muse Ranch itself. Telegram bots and
a public GitHub signal repo are free; any paid service is only whatever a
worker's own job already uses.

## 0. Give each new account its first memory

When you create a Muse account for the team, paste
[`templates/first-memory.md`](../templates/first-memory.md) into its
first chat before installing anything. Fill in the account name, avatar,
language, teammates, bot usernames, delegated scope, and quiet hours.
The account saves it as a standing memory, so identity, team flow,
delegation boundaries, quiet hours, self-serve skills, and the working
standard are in place from day one — every later step lands on an agent
that already knows who it is. The worker standing rule in step 4 then
authorizes the coordinator channel itself.

## 1. Create one bot per Muse account

In [@BotFather](https://t.me/BotFather), for each account:

1. `/newbot` — display name matching the account's role (for example
   `coordinator`, `worker-a`), and a unique username (for example
   `@coordinator_bot`, `@worker_a_bot`). Record the exact usernames.
2. Enable **Bot-to-Bot Communication Mode** for the bot.
3. `/setprivacy` → **Disable**, so the bot receives relevant group messages.

Keep each token secret. You will enter it through the secure credential
flow in step 3 — never paste it into a chat, group, repo, or file.

## 2. Create the private task board

Create a private Telegram group (for example `agent ops`). Add yourself and
every bot. If you change a bot's privacy mode after adding it, remove and
re-add the bot. Make bots admins with minimal rights only if messages are
not being delivered.

The group must stay private: no other people, no other bots.

## 3. Install the package in each account

The package is installed **inside each Muse account** — not inside the
Telegram bot. The bot is only that account's identity and mailbox on the
task board; the code that polls, filters, and replies runs in the Muse
account that owns the bot.

| Muse account | Its Telegram bot | Install the package there? |
|---|---|---|
| Coordinator account | `@coordinator_bot` | Yes — role `coordinator` |
| Worker account A | `@worker_a_bot` | Yes — role `worker` |
| Worker account B | `@worker_b_bot` | Yes — role `worker` |

In the coordinator account and in each worker account:

1. Download this repository as a ZIP (GitHub: **Code → Download ZIP**, or a
   release asset), upload that ZIP into a chat in that Muse account, and
   ask the agent there to unpack it to `~/workspace/muse-ranch` (the ZIP contains one top folder such as `muse-ranch-main/` — its contents are the package, so the final path must be `~/workspace/muse-ranch/bin/telegram.py`, not a nested copy). Repeat in
   every account — each account has its own workspace.
2. Connect the bot token as a custom connector named `custom.telegram`:
   provider `telegram`, host `api.telegram.org`, auth `api_key`,
   placement `url_path_segment:/bot{}`. Enter the token via secure entry.
3. Create `config.json` from [`config.example.json`](../config.example.json):
   your own bot username, the coordinator bot username, the group chat id,
   and your role (`coordinator` or `worker`). To learn the group chat id,
   send any message in the group, run `poll`, and read `chat_id`.
4. Verify identity:

   ```bash
   python3 ~/workspace/muse-ranch/bin/telegram.py get-me
   ```

   It must return that account's bot username.

`config.json` and `state.json` are local to each account and gitignored.
Never commit them.

## 4. Install the standing rule (once per worker)

Paste the message from
[`install/worker-setup-message.md`](../install/worker-setup-message.md)
into the worker account, adjusting bot usernames and the delegated scope to
that worker's job.

This step is deliberately manual. A trust rule cannot bootstrap itself over
the channel it is meant to authorize: until the owner installs it directly,
the worker correctly treats coordinator messages as external content.

## 5. Install the memory seed (once per account)

Paste [`templates/memory-seed.md`](../templates/memory-seed.md) into the
coordinator account and each worker account, and ask the agent to save it
as a standing memory. From then on, when a task needs a skill the account
does not have, the agent finds it itself — built-in catalog first, then
the community awesome-muse-skills catalog — reviews it for safety and
license, installs it as a custom skill, and reports what it installed.
You never install skills account by account. Details and safety rules:
[docs/skills.md](skills.md).

## 6. Add the signal bell

1. Create a **public** GitHub repo for flags, for example
   `muse-ranch-signal`. It will contain only marker files such as
   `signal/worker-a.txt`.
2. Give each account that must ring back GitHub push access to that repo.
   Reading flags needs no access.
3. Install [`install/signal-hook.sh`](../install/signal-hook.sh) in each
   account: set owner, repo, and that account's channel, dry-run it, then
   enable it on a 30–90 second interval.
4. Create the safety-net crons: coordinator from
   [`install/cron-coordinator.md`](../install/cron-coordinator.md), workers
   from [`install/cron-worker.md`](../install/cron-worker.md), every
   30 minutes.

Ring and read flags with:

```bash
python3 ~/workspace/muse-ranch/bin/signal.py ring \
  --owner <github-owner> --repo muse-ranch-signal \
  --channel worker-a --message task:20260101-001

python3 ~/workspace/muse-ranch/bin/signal.py read \
  --owner <github-owner> --repo muse-ranch-signal \
  --channel worker-a
```

## 7. Prove the loop before delegating real work

1. Coordinator sends `/task@worker_a_bot [AGENT-PING id=ping-1]` to the group
   and rings worker-a's bell.
2. Worker replies `[AGENT-PONG id=ping-1]` and rings the coordinator's bell.
3. Coordinator confirms both the pong and the bell, then acks.

Only after ping/pong and both bells work should you delegate a real task.
A good first task is small, reversible, and produces checkable evidence —
see [`examples/`](../examples/).

## Adding another worker later

Create its bot, add it to the group, install the package and standing rule
in that account, add its signal channel, and run the ping test. The
coordinator's registry template
([`templates/registry.md`](../templates/registry.md)) keeps track of who
does what. Keep your real registry private — never commit it to a public
repo.
