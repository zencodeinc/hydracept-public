---
name: hydracept-moderation
description: >
  Screen user content through Hydracept with a provider-neutral classifier that
  returns category flags and scores — evidence for your own policy decision, not a
  substitute for it. Covers text moderation and conversation-level content review.
---

# Hydracept Moderation

Use this skill when content must be **classified for policy risk** before you act on it:
a comment queue, a chat turn, a user-submitted profile, a generated draft.

## What this returns, and what it does not

The classifier returns evidence: a `flagged` signal plus per-category flags and scores,
recorded in a receipt. It does **not** enforce a policy, block a user, delete content, or
decide an outcome. **The caller owns the policy decision.** A `flagged: true` result is a
signal that your rules may care about — it is not a Hydracept block, and treating it as
one hands your product's policy to a third-party model.

Two consequences worth internalizing:

- **You choose the model, or rather, you don't.** Managed execution uses a sealed route;
  the model is recorded in the response (`model`) and is not selectable per request. Do
  not build policy that depends on one model's quirks persisting.
- **`flagged: null` is not approval.** `null` means no classification was produced. It is
  never an implicit pass. Handle `null` explicitly — typically as "undetermined, retry or
  route to review" — rather than letting it fall through a truthiness check and land on
  the allow path.

## Two capabilities

| Caller needs | Capability | Input | Returns |
| --- | --- | --- | --- |
| Screen a single piece of text | `text.moderate.v1` | `text` (required, 1–20000 chars) | `flagged`, `categories`, `provider`, `model` |
| Review a conversation or message list | `moderation.content.v1` | `messages` | conversation-level classification |

### Single text screen

```json
{
  "input": {
    "text": "User comment text goes here."
  },
  "execution": { "executionPreference": "automatic" },
  "idempotencyKey": "<uuid-v4>"
}
```

```bash
python -m hydracept run text.moderate.v1 --input-file request.json --json
```

`input` is strict — `additionalProperties: false`. Send exactly `text`. Do not attach
your tenant id, user id, or policy name to the input body; those belong to your own audit
trail, and the request will be rejected.

The response carries `schemaVersion: "text.moderate.v1"`, so you can branch on version
rather than guessing the shape:

```json
{
  "schemaVersion": "text.moderate.v1",
  "flagged": true,
  "categories": {
    "harassment": { "flagged": true, "score": 0.82 },
    "violence": { "flagged": false, "score": 0.03 }
  },
  "provider": "<provider>",
  "model": "<model>"
}
```

`categories` is an open map — providers differ in which categories they emit. Read the
categories you care about by name and treat a missing category as "not reported", not as
"clean". Relying on a category that only some providers return produces silent gaps.

### Conversation review

`moderation.content.v1` takes `input.messages` and judges the exchange as a whole. Use it
when intent only becomes clear across turns — a prompt-injection attempt assembled over
several messages, or an escalating exchange — rather than for individual comment
triage, where `text.moderate.v1` is cheaper and more precise.

## Building a policy on top of scores

Scores are continuous; your thresholds are the policy. Two rules that prevent most
mistakes:

1. **Set thresholds per category, not one global cutoff.** A 0.3 on `violence` and a 0.3
   on `spam` mean very different things.
2. **Log the score alongside the decision.** A flag without the score cannot be
   reviewed, tuned, or defended later. When the classifier changes, the score is the only
   evidence you have about why an old decision was made.

Do not relabel the result as a policy verdict in user-facing copy. "Blocked for violating
our rules" is your decision; "the moderation API flagged it" shifts accountability to a
model that never had your rules.

## Batching, cost, and idempotency

- Moderation is token-priced and does not offer a per-request quote. Set
  `execution.executionConstraints.maxCostUsd` explicitly.
- For a queue, run one job per item and reuse an `idempotencyKey` per item so a retry
  after a network error does not re-bill the same text.
- Respect the 20000-character input limit. Chunk longer documents deliberately; a
  truncated article can score clean while the offending passage was cut off.

## Verify before reporting success

- Confirm the job reached `succeeded`; a submitted job is not a classification.
- Handle `flagged: null` explicitly before any allow/deny branch.
- Treat missing categories as unreported, never as clean.
- Keep the receipt: it records provider and model, which is what makes the decision
  auditable later.
