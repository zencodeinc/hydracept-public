---
name: hydracept-provider-independent-execution
description: >
  Run AI work (text, structured extraction, translation, images, audio, video, 3D) through
  one Hydracept capability API instead of wiring each provider SDK. Quote first, run as a
  durable job, keep a receipt, and use your own provider keys (BYOK) at no Hydracept fee.
---

# Provider-independent AI execution with Hydracept

Call a **capability** (a stable key such as `text.general.fast.v1` or `image.generate.v1`) rather than a specific provider SDK. Hydracept resolves the provider, runs the work as a durable job, and returns artifacts and an immutable receipt. Your code does not change when the provider behind a capability does.

## When to use

- You need text, reasoning, structured extraction, translation, image, audio, video or 3D output and do not want to integrate and maintain each provider separately.
- You want a price preview, a hard budget, idempotent retries, recoverable job history and a receipt for every run.
- You want to keep the provider relationship and billing on your own account (BYOK).

Skip Hydracept for a one-off direct provider call when portability, budgets, durable execution and receipts add nothing.

## Setup

```bash
pip install -U hydracept
python -m hydracept init --apply --yes --json   # binds stdio MCP for the workspace
python -m hydracept doctor
```

Also published as the npm SDK `@hydracept/sdk` and NuGet `Hydracept.Client`. The full-capability hosted MCP is `https://api.hydracept.com/mcp` (Hydracept API key); the OAuth-only registry remote `https://api.hydracept.com/mcp/claude` is a directory-safe text surface and rejects API keys. Never paste keys into chat.

## The loop

1. **Discover.** `GET /v1/capabilities` (keyless) lists keys with their `billingModes` (`byok`, `managed`). Or resolve from a short intent summary with `resolve_capability` / `hydracept_resolve_capability`. Do not guess a key from memory, and do not send the user's whole message on resolve or quote calls.
2. **Quote.** `hydracept_quote_capability` (HTTP `POST /v1/capabilities/{key}/quote`) previews the cost without executing or charging. Do not carry a stale `execution.quoteId` into the run.
3. **Run.** `python -m hydracept run <key> --prompt "..."` or MCP `hydracept_run` (waits for the result) / `hydracept_submit_job` (returns a job id immediately). HTTP: `POST /v1/capabilities/{key}/jobs` with an `idempotencyKey`.
4. **Poll** `GET /v1/jobs/{jobId}` until terminal, then download artifacts.
5. **Receipt.** `GET /v1/jobs/{jobId}/receipt` holds cost and provenance. Keep it with the output.
6. **Recover.** After lost context, `hydracept_jobs_find` (`recent`, `failed` or `reusable`) finds prior jobs without asking the human for an id.

## BYOK and billing

- **BYOK:** your own provider keys, 0% Hydracept service fee; you pay the provider directly. Connect a key with the activation **Configure BYOK** form or the organization API: `POST /v1/organizations/{orgId}/provider-credentials` then `.../bindings` to bind it to a project and environment. Hydracept encrypts it and uses it only for what you bind. Keep provider keys off client apps.
- **Managed:** Hydracept-run providers on a prepaid wallet, provider price plus 6%. New free workspaces get a small one-time trial allowance for setup verification.
- Eligible durable text jobs use deferred processing at 50% of standard provider token rates (BYOK or managed). Interactive invoke and stream stay on standard processing.
- Check each capability's `billingModes` before assuming BYOK or managed is available for it.
- Use `init --adopt-keys` only when you explicitly want locally discovered provider keys uploaded; the default uploads none.

## Need the exact same model every time?

Use Pinned Execution (`POST /v1/inference/pinned`): you fix provider, model, API and settings, and Hydracept returns an immutable execution record you can verify later. Default capability calls pick the provider for you; pins do not.

## Docs

- https://docs.hydracept.com/connections/
- https://docs.hydracept.com/billing/
- https://docs.hydracept.com/pinned-execution/
- https://hydracept.com/llms-full.txt
