# Errors

Failed API calls return an HTTP status code and a JSON **public error envelope** with `code`, `message`, `requestId`, and `retryable` (plus optional recovery fields such as `nextAction`). Older SDKs also accept nested `detail` objects on some capability routes; new responses use the top-level envelope.

401 responses include a `WWW-Authenticate` header. Common stable codes include `UNAUTHENTICATED`, `FORBIDDEN`, `NOT_FOUND`, `CAPABILITY_NOT_FOUND`, `UNKNOWN_CAPABILITY`, `METHOD_NOT_ALLOWED`, and `VALIDATION_ERROR`.

A **job that was successfully admitted and later failed is different**: `GET /v1/jobs/{jobId}` returns the job resource with terminal status `failed` and `error: {code, message}`. Do not confuse an HTTP request error with the error recorded on a durable job.

## Typical statuses

| Status | Meaning |
|--------|---------|
| `400` | Invalid request / policy rejection |
| `401` | Missing or invalid Hydracept API key / session |
| `402` | Funding required, budget prevent-mode block, or managed wallet insufficient |
| `403` | Your API key, project, or environment is not allowed to make this request |
| `404` | Capability, job, or resource not found |
| `410` | Resource gone (expired session or retired endpoint). Legacy runtime routes return `LEGACY_ROUTE_REMOVED` with a `use` migration hint. |
| `409` | Conflict (including idempotency conflicts) |
| `422` | Request validation failed |
| `429` | Rate limited |
| `503` | Provider unavailable |

## Structured capability errors

When an endpoint returns a structured capability error, its body has this shape:

```json
{
  "detail": {
    "code": "BudgetExceeded",
    "message": "Budget exceeded for principal:usr_example (estimated $0.0500, $0.0000 of $5.0000 remaining this UTC day)",
    "details": {
      "scope": "principal:usr_example",
      "enforcement": "prevent",
      "estimatedCost": 0.05,
      "available": 0.0,
      "ceiling": 5.0
    }
  }
}
```

`BudgetExceeded` is returned only when a project or caller has opted into **prevent** mode. Default is no enforcement: spend ceilings are accounting, not a refuse gate. Opt in with `budget.enforcement` / `executionConstraints.budgetEnforcement` (`warn` or `prevent`) plus ceilings, or your project budget policy enforcement setting in Studio.

| Mode | Admission |
|------|-----------|
| `off` (default) | Call proceeds. No 402. |
| `warn` | Call proceeds. Result/job includes `warnings` with scope, remaining, and ceiling. |
| `prevent` | HTTP 402 `BudgetExceeded` with the scope and remaining USD. |

Setting `maxCostUsd` / `maximumEstimatedCost` on a request without an explicit mode is caller opt-in to **prevent** for that call.

### Per-end-user budgets

A project can cap spending per `endUserId` (a customer's own player) on a `daily`, `monthly` or `lifetime` (UTC) window. How to configure the policy: [End-user spend budgets](../end-user-budgets/). Send the identifier as `endUserId` on any invoke, job, `/stream` or quote request. The refusal codes are distinct from `BudgetExceeded`, so a client can tell "this player is out of budget" from "this call costs too much":

| Code | HTTP | Meaning |
|------|------|---------|
| `EndUserBudgetExhausted` | `402` | The tightest applicable window has no headroom for this request's sealed maximum. |
| `EndUserBudgetRequired` | `402` | The project enforces per-user budgets, or the API key is `required`-mode, and no `endUserId` was supplied. |
| `EndUserBudgetPaused` | `409` | The budget or its project policy is paused/blocked. |
| `EndUserBudgetUnconfigured` | `422` | A budget write set no ceiling and the policy set none to inherit. |
| `InvalidEndUserId` | `422` | Identifier failed `^[A-Za-z0-9._:-]{1,128}$` (email addresses are refused), or a pinned API key named a different user. |

No policy means no cap, which is the default. `pricing.endUserBudget` on a quote previews the binding window and headroom without reserving anything; receipts carry counters (`budgetId`, `windowKind`, `remainingMicros`, `absorbedMicros`) but never the raw identifier.

`code` is the stable Hydracept error code. `message` is a human-readable explanation. Capability admission errors may still nest extra fields under `detail` for backward compatibility.

### Unknown or conflicting execution fields

Hydracept never acknowledges an execution request while silently discarding part of the caller’s execution intent. Unknown fields on the invoke/job envelope, `execution`, `executionConstraints`, or `sampling` return `422` instead of being ignored. Capability `input` is still validated by that capability’s schema.

```json
{
  "detail": {
    "code": "UNKNOWN_EXECUTION_FIELD",
    "path": "execution.executionConstraints.modelPin",
    "message": "Unknown execution field 'modelPin'. Did you mean 'preferredModel'?",
    "didYouMean": "preferredModel",
    "supported": [
      "preferredModel",
      "providerPin",
      "autoSelect",
      "maxCostUsd",
      "budgetEnforcement"
    ],
    "retryable": false
  }
}
```

Sending the same execution constraint both at the envelope root (`preferredModel`) and under `execution.executionConstraints` with different values returns `CONFLICTING_EXECUTION_CONSTRAINT`. Hydracept does not pick a winner.

### Prompt overflow

Semantic prompt fields that exceed `inputConstraints` return `422` with `PromptTooLong`. Hydracept does not trim the prompt and continue.

```json
{
  "detail": {
    "code": "PromptTooLong",
    "message": "Prompt is 947 characters; model.generate.3d.v1 accepts at most 800.",
    "field": "input.prompt",
    "actualCharacters": 947,
    "maxCharacters": 800,
    "retryable": false
  }
}
```

Discover the limit from `GET /v1/capabilities/{key}` → `inputConstraints` before submit. See [Capabilities](../capabilities/#prompt-limits).

Handle the HTTP status first. When `detail.code` is present, use that Hydracept value rather than provider-native error strings.

Admission failures from invoke/jobs may return `{code, message, details}` at the top level (not wrapped in `detail`). MCP tools surface `code`, `connectUrl` / `upgradeUrl`, and `nextAction` when present.

| Code | What to do |
|------|------------|
| `USE_JOBS` | POST `/v1/capabilities/{key}/jobs` (`submit` in the error body) |
| `USE_INVOKE` | POST `/v1/capabilities/{key}/invoke` |
| `CONNECTION_REQUIRED` | Open `details.connectUrl` (or `connectUrl`) so a human connects BYOK |
| `EXTERNAL_ACTIONS_DISABLED` | Open `details.upgradeUrl` (Studio billing) |
| `QUOTE_MISMATCH` | Omit `execution.quoteId` and submit with a new `idempotencyKey` |
| `billing_managed_usage_exhausted` | Open `upgradeUrl` or connect BYOK |

### Managed inference

| Code | Meaning |
|------|---------|
| `funding_required` | Managed first-use allowance used, ineligible, or per-job trial ceiling hit. `details.fundingOptions` is `managed` and/or `byok`. The capability is still ready; additional execution needs funding or a provider connection. |
| `billing_managed_usage_exhausted` | Legacy alias for the same funding boundary (`details.legacyCode`). Prefer `funding_required`. Wallet balance too low for the authorized estimate. |
| `billing_not_configured` | Stripe / billing not enabled for this environment |

Quotes and capability discovery do not consume managed first-use capacity. When trial capacity is exhausted, Hydracept does not silently charge an unrelated payment method.

When `billingModes` is omitted, the capability is not inference-priced (domain, DNS, and CPU processing). When `billingModes.managed.available` is `false`, use BYOK or choose another capability — do not rely on submit errors for discovery.

## Terminal job errors

A durable job may be admitted successfully and fail later. Read the job itself:

```http
GET /v1/jobs/{jobId}
```

```json
{
  "jobId": "wfr_...",
  "status": "failed",
  "error": {
    "code": "PROVIDER_ERROR",
    "message": "The provider could not complete the job"
  },
  "nextAction": "inspect_error"
}
```

For automation, branch on `error.code`; `error.message` is explanatory text. Do not parse provider-native strings to infer a stable class.

If the user says “the last job failed” and the ID is no longer in context, do not ask them to retrieve it manually. Use the prompt-free project history first:

```text
hydracept_jobs_find(intent="failed")
→ hydracept_job_inspect(job_id)
```

or `GET /v1/projects/{projectId}/jobs?outcome=failed`. The list exposes only `errorCode`, never the full error message or request prompt. `hydracept_job_inspect` intentionally reads one job and bundles its `error`, diagnostics, request snapshot, and receipt summary.

A retry is a new execution attempt: copy the inspected request input, remove the old `idempotencyKey`, and submit with a new one. On `QUOTE_MISMATCH`, also omit stale `execution.quoteId` / `estimateId`.

## Idempotency

Durable job submits accept `idempotencyKey` (minted if omitted). Replaying the same key with the same payload returns the existing `jobId` for queued, running, succeeded, and failed jobs — a client poll timeout is not a Hydracept failure. `409 IdempotencyConflict` is only for a **different** normalized payload on that key; those bodies include `jobId`. Follow the job's `nextAction` / `retry.newKeySafe` before minting a new key. `TRANSPORT_AMBIGUOUS` is never new-key-safe.

`409` with `detail.code` `QUOTE_MISMATCH` means a previously sealed `quoteId` no longer matches the job body. Omit `execution.quoteId` and submit with a **new** `idempotencyKey`.

## Legacy route removal (410)

Hydracept **0.5.0** removed legacy runtime routes (`POST /v1/invocations`, legacy `POST /v1/jobs`, invocation lifecycle GETs, and `GET /v1/invocations/{id}/events`). Callers on older clients receive:

```json
{
  "code": "LEGACY_ROUTE_REMOVED",
  "message": "GET /v1/invocations/{id}/events was removed. Stream tokens on the execution SSE path.",
  "use": "GET /v1/executions/fex_01234567890123456789012345/events",
  "retryable": false
}
```

Upgrade to **hydracept / @hydracept/sdk / Hydracept.Client 0.5.0+** and follow [Migrating to 0.5.0](../migrating-0.5.0/).

## Related

- [Rate limits & quotas](../rate-limits/)
- [Durable Jobs & Receipts](../jobs/)
- Public OpenAPI: [https://hydracept.com/openapi/hydracept-v1.json](https://hydracept.com/openapi/hydracept-v1.json)
