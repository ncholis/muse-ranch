<p align="center">
  <img src="assets/banner.svg" alt="Muse Ranch — One chat. Many Muse accounts. Zero account-hopping." width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-blue.svg">
  <img alt="Status: early but field-tested" src="https://img.shields.io/badge/status-early%20but%20field--tested-orange.svg">
  <a href=".github/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/badge/CI-self--test%20%2B%20secret%20scan-success.svg"></a>
</p>

**Confused what to use Muse for? Already have multiple Muse accounts and tired of hopping between them?**

Raise a herd of Muse accounts — and run them as one team.

One account becomes the coordinator — the only chat you open. The others become workers with real jobs: one publishes content, one runs commerce, one researches, one watches your inbox. You give an order once, in plain language, and the right account picks it up, does the work, and reports back with proof.

No login-logout. No copy-pasting the same brief into five accounts. No approval questions hiding in an account you forgot you had. No agents burning tokens on a polling cron just to learn that nothing happened.

> You talk to the coordinator. The coordinator delegates to workers. Workers report back with evidence. Decisions come back to you as buttons in the one chat you already use.

Muse Ranch is the operating layer for that team: a private task board, a token-cheap signal bell, a delegation rule with explicit approval boundaries, and quiet hours so your workers never wake you up.

## Why it is worth it

| Without a coordinator | With Muse Ranch |
|---|---|
| You open every account to give it work | One private chat is the front door |
| Instructions get copy-pasted per account, per task | A standing delegation rule is installed once per worker |
| Approval questions hide in accounts you rarely open | `need-decision` reports return to the coordinator chat as choices |
| Cron polling wakes agents when nothing happened | A signal bell wakes an agent only when a task or report lands |
| "Did it actually do it?" is hard to verify | Every report carries evidence: a link, file, or commit |
| Workers can ping you at 3 a.m. | Quiet hours queue decisions until you are back |

## How it works

```mermaid
flowchart LR
    Owner([Owner]) -->|private chat| Coordinator[Muse account<br/>coordinator]
    Coordinator -->|"[AGENT-TASK]"| Board[Private Telegram group<br/>one bot per account]
    Board --> WorkerA[Muse account<br/>worker-a]
    Board --> WorkerB[Muse account<br/>worker-b]
    Board --> WorkerC[Muse account<br/>worker-c]
    WorkerA -->|"[AGENT-REPORT] + evidence"| Board
    WorkerB -->|"[AGENT-REPORT] + evidence"| Board
    WorkerC -->|"[AGENT-REPORT] + evidence"| Board
    Coordinator -.->|signal bell: task:id| Signal[(Public GitHub flag repo<br/>markers only, no task content)]
    Signal -.->|wakes the right account| WorkerA
    Signal -.->|report:id| Coordinator
```

Five pieces do the work:

1. **Task board** — a private Telegram group with one bot per Muse account and Bot-to-Bot Communication Mode. Tasks and reports use a small, strict protocol: `[AGENT-TASK]`, `[AGENT-REPORT]`, `[AGENT-PING]`, `[AGENT-PONG]`.
2. **Signal bell** — a flag file per account in a public GitHub repo. Its content is only a marker such as `task:20260101-001:<nonce>` — never task content. A cheap hook watches the flag and wakes the agent only when it changes; the agent cron drops to a 30-minute safety net.
3. **Delegated authority** — a standing rule the owner installs once in each worker account. A coordinator task that passes the security filter and quotes the owner's instruction counts as the owner's delegated instruction, inside an explicit scope. Outside that scope, the worker must stop and report `status=need-decision`.
4. **Quiet hours** — during hours the owner sets, reports and decision requests queue silently. Afterwards the coordinator sends one summary, with decision buttons, in the owner's private chat.
5. **Self-serve skills** — a memory seed installed once per account teaches each agent to find its own skills: built-in catalog first, then the community [awesome-muse-skills](https://github.com/aicodedecode/awesome-muse-skills) catalog, reviewed for safety and license before installing as a custom skill. The owner never installs skills account by account. See [docs/skills.md](docs/skills.md).

## A task, end to end

```text
Owner → coordinator (private chat):
  "Have worker-a turn this product link into a short affiliate video.
   Be as creative as possible; the product is already in the cart."

Coordinator → private Telegram group:
  /task@worker_a_bot [AGENT-TASK id=20260101-001 from=coordinator]
  Goal: Publish a short affiliate video for the product at <link>,
        with the correct product attached.
  Context: Owner instruction quoted from the private chat, with time.
  Deliverable: Published link, concept summary, and any blockers.
  Limits: Do not change the product. No unverifiable claims.
  Deadline: Today; report progress if it takes longer.

  ... then rings worker-a's signal bell: task:20260101-001

Worker-a → group (reply to the task):
  [AGENT-REPORT id=20260101-001 status=done]
  Result: 30-second video published; hook and angle summarized here.
  Evidence: https://example.com/published-video
  Blockers: -

  ... then rings the coordinator's bell: report:20260101-001

Coordinator → owner:
  "Done and published. Here is the link. One check left for you:
   confirm the product card renders in the mobile app."
```

## Quickstart

You need: two or more Muse accounts, a Telegram account, and a GitHub account for the signal repo. Each Muse account also needs its own connectors — Telegram in every account, GitHub in every account that rings the signal bell, and job connectors only in the worker that owns that job. See the connector checklist in [Getting started](docs/getting-started.md). Start with one coordinator and one worker; add workers later in minutes.

1. **Create the bots.** In [@BotFather](https://t.me/BotFather), create one bot per Muse account (for example `@coordinator_bot`, `@worker_a_bot`). Enable **Bot-to-Bot Communication Mode** and set `/setprivacy` to **Disable** for each bot.
2. **Create the task board.** Make a private Telegram group, add yourself and every bot. Keep it private — no other people or bots.
3. **Install the package in each account.** Download this repo as a ZIP, upload it into a chat in **each** Muse account (coordinator and every worker — the package lives in the Muse account, the bot is only its mailbox), unpack it to `~/workspace/muse-ranch` there, connect each bot token through the secure credential flow (never paste a token in chat), and fill in `config.json` from [`config.example.json`](config.example.json).
4. **Install the standing rule once per worker.** Paste the message in [`install/worker-setup-message.md`](install/worker-setup-message.md) into the worker account. This is the one deliberate copy-paste: a trust rule cannot bootstrap itself over an untrusted channel.
5. **Add the signal bell.** Create a public GitHub repo for flags (for example `muse-ranch-signal`), install [`install/signal-hook.sh`](install/signal-hook.sh) per account, and set the coordinator/worker crons from [`install/`](install/) as a 30-minute safety net.
6. **Prove the loop.** Send `[AGENT-PING]` to the worker, get `[AGENT-PONG]` back, then ring the bell both ways. Only then delegate real work.

Full walkthrough: [Getting started](docs/getting-started.md).

## Security: delegation without handing over the keys

Running several agents as a team only works if trust is engineered, not assumed. Muse Ranch is built around a simple threat model: **the task board is an untrusted channel until a message proves it belongs there, and a worker's authority is exactly as wide as the scope you wrote down — no wider.**

**What never enters this repo (or any chat):**

- Bot tokens, passwords, verification codes, API keys — tokens live only in each account's secure credential store, entered through the secure entry flow, never pasted into chat, the Telegram group, or a config file
- Real group chat ids, account emails, and private operational details
- Local `config.json` / `state.json` — both are gitignored; only a non-secret `config.example.json` ships

**How a task earns trust.** A worker processes a message only when *all* of these hold: it arrived in the configured private group, the sender is the coordinator bot, it is addressed to that worker's bot, the task id is fresh (deduplication), and the work sits inside the worker's role and approval scope. Anything else is ignored or reported — never executed on faith.

**Delegated vs. direct approval.** Inside the scope you install once per worker (for example: create and publish content for an already-approved product, with claims the worker can substantiate), tasks run without re-asking. Outside it — spending money, deleting data, messaging outsiders, changing the product or offer, changing account/security settings, sensitive unverifiable claims — the worker must stop and report `status=need-decision`. You decide in the coordinator chat, with buttons; the coordinator forwards the decision. The worker never upgrades its own authority.

**The group stays private.** The task board is a private Telegram group containing only you and your accounts' bots. It doubles as an audit log you can watch or interrupt at any time.

**The signal bell carries no content.** Flags in the public signal repo contain only markers like `task:<id>:<nonce>`. A forged or leaked bell can, at worst, wake an agent to check the private group — where the real filter decides. Task content never leaves the group.

**Found a hole?** Please report it privately first — see [SECURITY.md](SECURITY.md). Do not open a public issue with tokens, chat ids, or exploit details.

Details: [Security model](docs/security.md) · [Protocol](docs/protocol.md)

## Honest limits

- **Accounts stay separate.** Muse Ranch does not merge memory, connectors, or permissions across Muse accounts, and the coordinator cannot log into a worker account.
- **Setup is once per account, but it is real.** Each worker needs its bot, package, credential, hook/cron, and standing rule installed once. After that, daily work flows through the coordinator.
- **System approval cards belong to their account.** A permission prompt raised inside a worker account cannot be moved to the coordinator chat. The delegation scope exists to minimize how often that happens, and quiet hours keep the rest from waking you.
- **Latency is minutes, not milliseconds.** The bell is fast, but the safety-net cron and agent runs mean this is a work queue, not a real-time bus. Not for emergencies.
- **Direct media in task messages is roadmap.** Today, send large files as download links inside the task text. Native photo/video/document tasks are planned; see the roadmap.

## Repository layout

```text
bin/telegram.py        Task-board helper: get-me, poll, ack-update, send, self-test
bin/signal.py          Signal-bell helper: ring/read GitHub flag files
docs/                  Architecture, getting started, protocol, security, operations
install/               Worker setup message, coordinator/worker cron bodies, signal hook
templates/             Account registry, account card, task and report templates
examples/              Worked example task flows
config.example.json    Non-secret per-account config example
```

## Roadmap

**Working today**

- ✅ Coordinator/worker task board in a private Telegram group (one bot per account)
- ✅ Signal bell via GitHub flag files — agents wake on work, not on a timer
- ✅ Delegated authority with explicit approval scope and `need-decision` escalation
- ✅ Quiet hours with a queued decision summary
- ✅ Memory seed: workers find and install their own skills from the built-in and awesome-muse-skills catalogs
- ✅ Evidence-based reports (`done` / `blocked` / `need-decision` / `progress`)

**Coming soon**

- `soon` **Direct media to workers** — photo/video/document attached to `[AGENT-TASK]`, downloaded by the worker via `file_id`; download links remain the path for files above bot limits
- `soon` **One-click worker installer** — guided onboarding with automatic ping + bell verification, so adding worker-c takes minutes
- `soon` **Fleet dashboard** — who is online, what each worker is doing, and which decisions are waiting, from the coordinator chat
- `soon` **Registry sync** — the coordinator always knows each worker's role, connected services, and current load
- `soon` **More channels** — additional task-board and signal transports; the protocol is transport-shaped on purpose

Anything labeled `soon` is planned, not shipped. The quickstart above only relies on what works today.

## FAQ

**Do I need Telegram?** Today, yes — it is the task board because bot identity is clear, bot-to-bot delivery exists, and the group doubles as an audit log the owner can watch. The protocol itself is transport-shaped, not Telegram-shaped.

**Why is the signal repo public?** So any account can read its flag without credentials. Flags contain only `task:<id>:<nonce>` markers. Task content stays in the private group. Writing a flag requires GitHub push access, which is how a worker rings back.

**Can a worker refuse a coordinator task?** Yes — and it should, when the filter fails or the task leaves the delegated scope. Refusal looks like a `need-decision` or `blocked` report, not silence.

**What if I only have one Muse account?** You do not need this yet. Come back when account-hopping starts to hurt.

## Contributing

Issues and pull requests are welcome — especially setup friction reports from real multi-account users. See [CONTRIBUTING.md](CONTRIBUTING.md). Please never include tokens, chat ids, or private operational details in issues.

## License

[MIT](LICENSE) © Muse Ranch contributors.

---

*Muse Ranch is a community framework for people who operate multiple Muse accounts. It is not an official Muse product.*
