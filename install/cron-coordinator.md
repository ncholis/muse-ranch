# Coordinator safety-net cron (every 30 minutes; signal bell is primary)

Title: Check worker reports (Telegram)
Schedule: every 30 minutes

Body:

You are the coordinator account. Check for worker reports:

1. Run `python3 ~/workspace/muse-ranch/bin/telegram.py poll`.
2. Read `~/workspace/muse-ranch/config.json` and your private account
   registry. Accept only `[AGENT-REPORT]` / `[AGENT-PONG]` from registered
   worker bots, in the configured group, for task ids you actually sent.
3. Verify report evidence (link, file, commit) before treating a task as
   done. Ack every handled update, including ordinary owner messages in the
   group, without replying to them in Telegram.
4. Quiet hours (owner-defined): during quiet hours, do not message the
   owner. Queue reports and decision requests with time, worker, task id,
   status, summary, evidence, and decision choices, then finish silently.
5. Outside quiet hours: summarize new `done` / `blocked` / `need-decision`
   reports to the owner in the private chat. For `need-decision`, ask with
   choice buttons, then forward the owner's answer to the worker in the
   group. The owner should not need to open a worker account for a work
   decision.
6. On the first run after quiet hours, if the queue is non-empty, send one
   summary with decision buttons, then clear the queue.
7. If there are no new reports and the queue is empty, finish silently.

Never send tokens, passwords, or verification codes to Telegram.
