---
name: hydracept-quote-and-run
description: >-
  Find, quote and run a Hydracept text, reasoning, structured-data, classification
  or translation capability as a durable job with a receipt. Use when the user asks
  to run, price or compare AI text work through Hydracept.
license: MIT
---

# Quote and run a Hydracept capability

Hydracept runs a **capability** (a stable key such as `text.general.fast.v1`) as a
durable job and seals a receipt for it. This plugin signs in with OAuth. Never ask for
or paste an API key.

## Workflow

1. Call `hydracept_status` once to confirm the session is signed in and the workspace is ready.
2. Pick the capability.
   - Know what you want in words: `resolve_capability` with the plain-language intent. It ranks matches and spends nothing.
   - Browsing: `hydracept_capabilities` lists, finds or describes capabilities.
   - Copy the key exactly as returned. Do not guess keys or provider model names.
3. Price it: `hydracept_quote_capability` returns a retail price preview. It does not reserve or charge funds. Show the user the price and the capability before going on.
4. Run it after the user has seen the quote.
   - Short text work that returns in one call: `hydracept_run`.
   - Longer or batch work: `hydracept_submit_job`, then poll `hydracept_job_status` and wait for the `pollAfterSeconds` it returns. Eligible durable text jobs may use deferred processing at 50% of standard token rates; say so when the capability descriptor lists it.
   - Use a fresh idempotency key per new request and reuse it only when retrying the same request.
5. When the job is terminal, call `hydracept_get_receipt` and report the status, the cost, and the provider and model the receipt records.

## Choosing the shape of the answer

| The user needs | Capability family |
| --- | --- |
| Prose, answers, rewrites | `text.general.*`, `text.creative.*` |
| Hard reasoning | `text.reasoning.*` |
| JSON that matches a schema, rankings, verdicts | `text.structured.*`, `decision.evaluate.v1` |
| Labels or categories | `text.classification.*` |
| Translation | the translation capability that `resolve_capability` returns |

## Providers

Managed runs use models operated by OpenAI (the default), Anthropic, Google, DeepSeek, Mistral AI, xAI and Xiaomi as fallbacks, and Z.AI or Meta only when the user pins that provider. If the user connected their own provider key (BYOK), the request goes to the provider that issued that key. Say which provider ran a job; the receipt records it.

## Do not

- Do not run before the user has seen a quote.
- Do not present a quote as a charge or a charge as a quote.
- Do not claim image, video, audio or 3D generation. This connector has none.
- Do not retry a failed job with the same input silently. Read the error code first (see the `hydracept-jobs-and-receipts` skill).
