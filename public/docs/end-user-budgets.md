# End-user spend budgets

A project can cap spending for each of *your* end users — a player, a character session, or any other opaque id you already have. Hydracept does not authenticate the identifier, resolve it to a person, or send it to a provider.

This is a **server-side** cap, enforced at admission from the sealed retail maximum. Tags, `externalRef`, and metadata are still correlation only; they do not stop spend.

There is no Studio UI for this yet. Configure the policy and inspect counters over HTTP with a Hydracept API key (or a signed-in Studio session) that can access the project. These management routes are not in the public OpenAPI / SDK codegen; the invocation field `endUserId` is.

## Default: no cap

If a project has never configured a policy, or the policy has no ceilings, Hydracept does not cap per end user. Calls work exactly as they did before.

Once a policy is **active** with at least one ceiling:

- `endUserId` is required on each billed call unless you set `requireEndUserId` to `false` on that project.
- Thresholds (50 / 80 / 95 / 100 by default) count **spent plus reserved**, not spent alone.
- A request that would exceed any window is refused. BYOK overage is stopped and recorded; it is not allowed to run on.

## Identifier

`endUserId` must match `^[A-Za-z0-9._:-]{1,128}$`. Email addresses are refused. Scope the id to your project (for example `player:42` or `vesper_user_8f21c`). The same string is what you send on later calls.

## Set the project policy

Replace `PROJECT_ID` and use a project-scoped API key. Ceilings are integer micros (1e-6 USD). Omit a window, or set it to `null`, to leave that window unenforced.

```bash
curl -sS -X PUT "https://api.hydracept.com/v1/projects/PROJECT_ID/end-user-budget-policy" \
  -H "Authorization: Bearer $HYDRACEPT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Default player cap",
    "status": "active",
    "enforcement": "prevent",
    "requireEndUserId": true,
    "ceilings": {
      "lifetimeMicros": 500000
    },
    "windowTimezone": "UTC",
    "thresholdPcts": [50, 80, 95, 100],
    "maxSessionMicros": null
  }'
```

That example is a lifetime cap of **US$0.50** per end user, with no daily or monthly window. `enforcement` is `prevent` (refuse), `warn` (admit and warn), `shadow` (record only), or `off`. `maxSessionMicros` is an optional extra ceiling on one session; omit it or set it to `null` to leave sessions uncapped beyond the windows.

Every `PUT` updates the project's one policy row, so switching between `active` and `inactive` does not create new policies. Read the current policy (an inactive policy is returned with its id and `"status": "inactive"`; only an active policy is enforced):

```bash
curl -sS "https://api.hydracept.com/v1/projects/PROJECT_ID/end-user-budget-policy" \
  -H "Authorization: Bearer $HYDRACEPT_API_KEY"
```

## Optional per-user overrides

```bash
curl -sS -X PUT "https://api.hydracept.com/v1/projects/PROJECT_ID/end-user-budgets/player_42" \
  -H "Authorization: Bearer $HYDRACEPT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "active",
    "ceilings": { "lifetimeMicros": 250000 }
  }'
```

Omitted ceilings inherit the project policy. `DELETE` the same path to remove the override and revert the user to the policy default. The response is exactly what a following `GET` returns, with `"overrideRemoved": true`. A user with no spend history is removed completely (`"budgetRowDeleted": true`). A user with spend history keeps their counters, now under the policy. `POST .../reset` clears a window counter; it is not a refund.

`GET /v1/projects/{projectId}/end-user-budgets/{endUserId}` returns effective ceilings and live `spentMicros` / `reservedMicros` / `remainingMicros`. Related: `/holds` and `/events`.

## Send `endUserId` on work

Add `endUserId` as a **top-level** field on invoke, job, and quote bodies (next to `context` / `input`, not inside `tags`), and on `audio.voice.speak.v1/stream`. Example on a durable voice job:

```bash
curl -sS -X POST "https://api.hydracept.com/v1/capabilities/audio.voice.generate.v1/jobs" \
  -H "Authorization: Bearer $HYDRACEPT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "idempotencyKey": "player-42-line-001",
    "endUserId": "player_42",
    "context": { "projectId": "PROJECT_ID", "environment": "development" },
    "input": {
      "text": "Sample line.",
      "voiceId": "VOICE_ID"
    },
    "execution": {
      "executionConstraints": { "maxCostUsd": 0.05, "budgetEnforcement": "prevent" }
    }
  }'
```

The same field on a speak stream:

```bash
curl -sS -N -X POST "https://api.hydracept.com/v1/capabilities/audio.voice.speak.v1/stream" \
  -H "Authorization: Bearer $HYDRACEPT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "projectId": "PROJECT_ID",
    "environment": "development",
    "text": "Sample line.",
    "voiceId": "VOICE_ID",
    "idempotencyKey": "player-42-line-001",
    "endUserId": "player_42",
    "maxCostUsd": 0.05
  }'
```

When you create an API key from a signed-in Studio session (`POST /v1/api-keys`), you can optionally set `endUserBudget` to `{ "mode": "pass_through" | "pinned" | "required", "endUserId": "..." }`. `pinned` always attributes to one user; `required` always requires the field. Key creation is session-auth, not API-key auth.

Call billed work and the budget management routes from **your server**, never from a game client. Keep the Hydracept API key off the device.

## When a cap is hit

Refusal codes are distinct from a per-call `BudgetExceeded` / `maxCostUsd` miss. See [Errors](../errors/) for the full table. In short:

| Code | HTTP | Meaning |
|------|------|---------|
| `EndUserBudgetExhausted` | `402` | Spent plus reserved would exceed the tightest window. |
| `EndUserBudgetRequired` | `402` | The policy requires `endUserId` and none was supplied. |
| `EndUserBudgetPaused` | `409` | The budget or policy is paused or blocked. |
| `InvalidEndUserId` | `422` | The identifier failed the pattern, or a pinned key named a different user. |

**Mid-session on the realtime speak WebSocket**, a cap reached while audio is streaming sends

```json
{"type": "error", "code": "end_user_budget_exhausted", "reason": "budget_exhausted", "httpStatus": 402}
```

then a `settled` frame (`executionId`, `status`, `receiptId`, `providerCostMicros`), and the socket closes with code **4402**. Branch on `reason` or the close code. Audio already delivered is billed. A cap that is already exhausted when the session starts is refused before any audio, with a typed `error` frame carrying `code: "EndUserBudgetExhausted"` and `httpStatus: 402`, and close code 1008.

Quotes can preview the binding in `pricing.endUserBudget` without reserving funds. Receipts carry counters (`budgetId`, `windowKind`, `remainingMicros`, `absorbedMicros`) but **do not include the raw `endUserId`** unless the project opts in.

## Related

- [Billing & plans](../billing/)
- [Errors](../errors/)
- [Conversational products](../conversational-products/)
