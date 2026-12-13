# Example: delegate a content task

A worked example of the full loop. Names, links, and products are
illustrative.

## Owner → coordinator (private chat)

> Have worker-a turn this product link into a short affiliate video.
> Be as creative as possible; the product is already in the cart.

## Coordinator → task board

```text
/task@worker_a_bot [AGENT-TASK id=20260101-001 from=coordinator]
Goal: Publish a short affiliate video for the product at
      https://example.com/product, with the correct product attached.
Context: Owner instruction from the private chat, 2026-01-01 09:00 local:
         "Be as creative as possible; the product is already in the cart."
Deliverable: Published link, one-paragraph concept summary, blockers.
Limits: Do not change the product. No claims you cannot substantiate.
        If the cart product does not match the link, report need-decision.
Deadline: Today; report progress if it takes longer.
```

Then the coordinator rings worker-a's bell: `task:20260101-001`.

## Worker-a → task board (reply to the task)

```text
[AGENT-REPORT id=20260101-001 status=done]
Result: 30-second video published. Hook: the problem in the first
        3 seconds; demo in the middle; cart call-to-action at the end.
Evidence: https://example.com/published-video
Blockers: Product card confirmed in the publish form; mobile app
          rendering still needs an owner check.
```

Then worker-a rings the coordinator's bell: `report:20260101-001`.

## Coordinator → owner

> Done and published — here is the link. One check left for you: confirm
> the product card renders in the mobile app.

Note what did not happen: the owner never opened worker-a's account, never
re-pasted the brief, and was only asked for the one check only they can do.
