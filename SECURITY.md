# Security policy

## Reporting a vulnerability

Please report security issues **privately first**, using GitHub's private
vulnerability reporting for this repository (Security tab → "Report a
vulnerability") if it is enabled. If it is not, open a minimal public issue
that says only that you have a security report and how maintainers can reach
you — **without** exploit details.

Never include any of the following in an issue, pull request, or report:

- Bot tokens, passwords, verification codes, or API keys
- Real Telegram group chat ids or account emails
- Private task content, registries, or operational details from a real setup

If a token may have leaked, revoke it with BotFather immediately and issue
a new one; do not wait for a fix here.

## Scope

In scope: the helpers in `bin/`, the protocol and security filter in
`docs/`, the install templates, and anything that could let an unauthorized
party inject tasks into a worker, widen a worker's delegated scope, or leak
secrets through the task board or signal bell.

Out of scope: vulnerabilities in Telegram, GitHub, or Muse itself (report
those to the respective vendors), and misconfiguration of a private setup
that contradicts the documented security model — though documentation fixes
that prevent such misconfiguration are very welcome.

## Supported versions

This is an early project. Security fixes land on the latest `main`; there
are no maintained release branches yet.
