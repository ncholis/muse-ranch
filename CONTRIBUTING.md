# Contributing

Thanks for helping make multi-account Muse setups less painful. The most
valuable contributions right now come from people actually running more
than one Muse account.

## Especially welcome

- **Setup friction reports** — where did getting-started lose you? What did
  your coordinator/worker do that the docs did not predict?
- **Protocol and security review** — holes in the acceptance filter,
  delegation scope, or anti-loop rules.
- **Transports** — alternative task boards or signal bells that keep the
  same protocol and security properties.
- **Docs and examples** — real (anonymized) task flows, troubleshooting
  entries, clearer wording.

## Ground rules

- **No secrets, ever.** No tokens, chat ids, emails, private registries, or
  real task content in issues, PRs, commits, or screenshots. Use generic
  names: `coordinator`, `worker-a`, `worker-b`, `owner`.
- **Honesty about status.** Planned features are labeled `soon` and never
  described as shipped. If it is not verified end to end, say so.
- **Security changes need a threat note.** If your change touches the
  filter, delegation scope, or bell, explain what attack it does or does
  not stop.
- **Keep the protocol small.** New markers or statuses need a concrete use
  case that the current four markers cannot express.

## Development

```bash
python3 bin/telegram.py self-test   # offline protocol tests
python3 -m py_compile bin/telegram.py bin/signal.py
```

CI runs the self-test plus a secret-pattern scan on every push and pull
request. Live commands (`get-me`, `poll`, `send`, `ring`) need a Muse
environment with the credential connector and are not exercised in CI.

## Pull requests

- One topic per PR; describe the problem before the solution.
- Update docs in the same PR as behavior changes.
- Link the issue you are addressing, if any.
