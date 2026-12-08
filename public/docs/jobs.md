# Durable Jobs & Receipts

Use jobs for generation that may take longer than one HTTP request. Submit once, check progress when you need to, and download the result when it is ready. Project history also lets agents recover from failures and reuse prior outputs without making a human copy a job ID out of Studio.

Eligible **text** jobs also use [deferred processing](../deferred-processing/): Hydracept waits for the cheaper latency-tolerant provider tier and prices those calls at 50% of standard token rates. Eligible OpenAI Responses [pins](../pinned-execution/) keep the exactness path (standard processing, one logical model execution) unless you set `processing: "deferred"`. Check `features.deferredProcessing` on the capability descriptor. Invoke and stream stay on standard processing.

## Submit

```http
POST /v1/capabilities/{key}/jobs
Authorization: Bearer <HYDRACEPT_API_KEY>
Content-Type: application/json
```

Include:

- `context` — product, project, environment
- `input` — capability-specific payload
- `execution` — `executionPreference`, `billingMode` (`byok` | `managed`). **Omit `quoteId`** unless the job input is byte-for-byte the sealed quote
- `idempotencyKey` — optional; the API mints one if missing
- `execution.executionConstraints.maxDurationSeconds` — optional **activity** deadline in seconds after the job starts (not queue wait). Durable text, including `text.general.fast.v1`, uses the shared ceiling (default and max 7200s). That ceiling stays above the provider HTTP wait (600s standard read, 900s deferred). Queue wait uses a separate deadline. A job that never starts fails with `QueueTimeout`. A job that exceeds the provider deadline with no output and no reported tokens fails with `ExecutionTimeout`; usage is zero and a new idempotency key is safe. If partial output was already published and usage was not reported, the job stays open and a `job.progress` event says provider usage is unknown. `timeoutSeconds` is accepted as an alias for the execution deadline.

Example for `image.generate.v1` (BYOK):

```bash
curl -sS -X POST \
  -H "Authorization: Bearer $HYDRACEPT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "context": {
      "productId": "my-product",
      "projectId": "cpr_...",
      "environment": "development"
    },
    "input": { "prompt": "cute slime icon" },
    "execution": {
      "executionPreference": "automatic",
      "billingMode": "byok"
    },
    "idempotencyKey": "demo-1"
  }' \
  https://api.hydracept.com/v1/capabilities/image.generate.v1/jobs
```

Managed inference (wallet-funded) can omit `quoteId` — the API seals a retail quote at admission:

```json
"execution": {
  "executionPreference": "automatic",
  "billingMode": "managed"
}
```

See [Billing](../billing/) for wallet top-up, [Deferred processing](../deferred-processing/) for the 50% durable-text discount, and [Capabilities](../capabilities/) for `billingModes` discovery (omitted on domain and CPU capabilities).

## Stream invoke (SSE)

Stream invoke publishes token-level events on the execution SSE path (not durable job lifecycle history):

```http
GET /v1/executions/{executionId}/events
Authorization: Bearer <HYDRACEPT_API_KEY>
Accept: text/event-stream
```

Durable job lifecycle cursors remain on `GET /v1/jobs/{jobId}/events`. Clients **0.5.0+** target the execution path; older `GET /v1/invocations/{id}/events` callers receive **410** `LEGACY_ROUTE_REMOVED`. See [Migrating to 0.5.0](../migrating-0.5.0/).

## Stream speech audio (`audio.voice.speak.v1`)

`POST /v1/capabilities/audio.voice.speak.v1/stream` is the low-latency sibling of a durable job for the same capability. It runs the same admission, quote, wallet hold, and route-approval checks, then returns the recording as a chunked `audio/mpeg` response instead of storing a job artifact.

The lifecycle maps onto the job flow above:

1. **Submit** the text once to the stream route. Hydracept admits one execution and returns its id in `X-Hydracept-Execution-Id`.
2. **Read the response body** as it arrives. The body *is* the audio; there is no artifact download step. Write it straight to a file or pass the chunks onward.
3. **Read the execution status** with `GET /v1/executions/{executionId}/speech-status`. Once the body has started, the HTTP status has already been sent, so terminal outcome and settlement state are reported here rather than by the stream response.
4. **Fetch the receipt** with `GET /v1/jobs/{executionId}/receipt`. A dropped connection stops delivery, not provider billing: settle from the receipt instead of assuming a canceled playback was free.

```bash
curl -N -X POST 'https://api.hydracept.com/v1/capabilities/audio.voice.speak.v1/stream' \
  -H "Authorization: Bearer $HYDRACEPT_API_KEY" \
  -H 'Content-Type: application/json' \
  --data '{
    "projectId": "cpr_...",
    "environment": "development",
    "dataClassification": "Internal",
    "text": "Synthetic penguin test.",
    "idempotencyKey": "speak-demo-1"
  }' \
  --output voice.mp3 \
  --dump-header voice.headers
```

`X-Hydracept-Execution-Id` in `voice.headers` is the `executionId` for the status and receipt calls. `outputMediaType` accepts `audio/mpeg` (the default) and `audio/mp3`. Omit `voiceId` to use the managed default voice; pass a `modelId` from the capability descriptor to select another executable model. `maxCostUsd` bounds the authorized spend for the call. Responses are `Cache-Control: no-store`: no audio or text is retained.

Use `audio.voice.generate.v1` instead when you need a durable, retained artifact, variants, or the standard job poll and download flow. To cap spend per player, send top-level `endUserId` and configure a project policy; see [End-user spend budgets](../end-user-budgets/).

## Find project jobs

The project-scoped history route is the public discovery surface for agents and product tooling:

```http
GET /v1/projects/{projectId}/jobs?outcome=failed&limit=10
Authorization: Bearer <HYDRACEPT_API_KEY>
```

Supported filters are:

- `status` — any public job status such as `failed`, `succeeded`, `needs_attention`, or `canceled`
- `capabilityKey` — for example `image.generate.v1`
- `outcome=failed` — convenience filter for failed jobs
- `outcome=reusable` — succeeded jobs with at least one output artifact
- `selected=true` — jobs with an explicitly selected variant
- `limit` and `cursor` — keyset pagination

List items contain job metadata such as `jobId`, status, capability, timestamps, `artifactCount`, `errorCode`, `selectedArtifactId`, and `receiptId` when available.

**The list is deliberately prompt-free.** It never returns prompt text, request snapshots, or error messages. This lets an agent scan failures and reusable outputs without ingesting the content of every previous request. Request content is exposed only when the caller intentionally inspects one job.

MCP:

- `hydracept_jobs_find(intent="failed")`
- `hydracept_jobs_find(intent="reusable", capability_key="image.generate.v1")`

Python: `list_project_jobs(...)` / `find_project_jobs(...)` from the `hydracept` package. The ordinary `GET /v1/jobs` list remains the bearer-principal convenience view.

## Inspect one job

```http
GET /v1/jobs/{jobId}
Authorization: Bearer <HYDRACEPT_API_KEY>
```

The canonical job resource already contains the information needed to inspect or re-run a job: status, `error`, diagnostics, artifacts, `receiptId`, and `requestSnapshot` when available. There is no separate `/inspect` HTTP resource.

The prompt that was executed is `requestSnapshot.input.prompt`. Durable text jobs do not keep a separate input payload; Hydracept fills that field from the admitted prompt record when one was kept. A snapshot that only lists capability, product, environment, and idempotency key means no prompt record was kept (hashes-only retention, metadata-only prompt memory, or a deleted document payload).

For coding agents, MCP `hydracept_job_inspect(job_id)` composes that job read with the sealed receipt summary and returns `executedPrompt`, a reuse candidate, and a single `nextAction`. Python exposes `inspect_job(client, job_id)` for the same purpose. Find and inspect use the workspace-bound project.

If a failed job is retried, copy the canonical snapshot input but use a **new** `idempotencyKey`. On `QUOTE_MISMATCH`, also omit the stale execution `quoteId` / `estimateId` before resubmitting.

For a successful job, prefer an explicit `selectedArtifactId`. If no explicit selection exists, inspect may identify the primary or first usable artifact, but it reports that distinction rather than pretending the artifact was human-selected.

## Poll

```http
GET /v1/jobs/{jobId}
Authorization: Bearer <HYDRACEPT_API_KEY>
```

Jobs move through `queued` and `running` before reaching a terminal status: `succeeded`, `failed`, or `canceled`. A job can also be `awaiting_approval`, `canceling`, or `needs_attention`; handle those states according to your workflow.

Job payloads include `nextAction` (`poll`, `download_artifacts`, `retry_new`, `present_approval`, `inspect_error`, or `stop`), `retry` (`sameKey`, `newKeySafe`), and `pollAfterSeconds`. If `nextAction` is `poll`, wait that many seconds and `GET` again. Do not busy-loop. A client poll timeout is not a Hydracept failure: keep `GET /v1/jobs/{jobId}` or `POST` the **same** `idempotencyKey` while status is `queued` or `running`. Minting a new key starts a second job. Same key plus the same payload always returns the existing job, including after `failed`. `409` is only for a different payload on that key. Follow `nextAction`: mint a new key only when it is `retry_new` (`retry.newKeySafe: true`). If the code is `TRANSPORT_AMBIGUOUS`, `newKeySafe` is false — do not start a second provider attempt.

Once a known ID is lost, use project history rather than asking a human to recover it manually.

Jobs may include a `variantSet` when the capability accepts `variantCount` in input (image and audio generation). Each variant is a separate artifact with `variantIndex` on the job payload. `variantSet` reports `requestedCount`, `completedCount`, `failedCount`, and `selectedArtifactId`.

## Partial output during a job

`readerDelivery` publishes partial text from one durable text job before the receipt is sealed. It is not streaming invoke, and a completion callback that runs once with the finished output is not this contract. Any client can poll it. Synchronous invoke rejects it.

```json
{ "readerDelivery": { "boundary": "paragraph" } }
```

Use it only on a durable `text.*` job, with no `responseSchema` and no tools. Hydracept makes one provider call on the route you selected. It does not switch models to enable this. Discover support before submit: `GET /v1/capabilities/{key}/execution-targets` and read `readerDelivery` on each target. `features.readerDelivery` names the providers that can publish during the call, states that the opt-in stays on standard processing, and states that the selected route is not changed.

While the call runs, the job appends `job.reader_text` events. Concatenate `payload.text` in `payload.sequence` order. That concatenation is the sealed output. A later cleanup does not rewrite text already published. If the sealed body would differ, the job fails and the published events stay as stored.

`provisional` is always true. It means the span is published output, not the sealed result. Do not treat a partial event as the finished job output.

Replay:

```http
GET /v1/jobs/{jobId}/events?type=job.reader_text&cursor={lastCursor}
Authorization: Bearer <HYDRACEPT_API_KEY>
```

- Events are ordered by ascending event id.
- `cursor` is exclusive: the response contains events whose id is greater than `cursor`.
- `nextCursor` is set only when another page remains. Persist the last event's `cursor` yourself; Hydracept does not store your position.
- The same cursor is the same event. Ignore a cursor you have already applied.
- `payload.sequence` is the 1-based index for this job. A gap, or the same sequence on a new cursor, means the stream is not usable. Do not append that event.

After any `job.reader_text` event is stored, a retry of that job does not start another provider call. The published output stays. If the original call cannot be continued, the job fails with `TRANSPORT_AMBIGUOUS` and `retry.newKeySafe` is false.

If the provider call ends without reporting usage, the failure receipt records provider cost as unknown (`providerCost.status` `unknown`, amount null). That is not a zero-cost success.

This path uses standard token rates. Deferred processing does not publish partial output. Compare one call with two calls on the same model and the same pricing lane. Compare deferred completion with standard partial output separately: that second comparison is the price of earlier access. `features.readerDelivery` records `processingTier: standard` and `deferredDiscountApplies: false`. The job receipt's `pricing.providerCost` is the measured spend when usage was reported.

## Select a variant

When a job produced multiple variants, pick the one your pipeline should treat as the primary output:

```http
POST /v1/jobs/{jobId}/variants/select
Authorization: Bearer <HYDRACEPT_API_KEY>
Content-Type: application/json
```

```json
{ "artifactId": "art_..." }
```

The job’s `selectedArtifactId` and artifact `selected` flags update immediately. Download the chosen artifact with `GET /v1/jobs/{jobId}/artifacts/{artifactId}`.

Example for `audio.sfx.generate.v1` with two variants:

```bash
curl -sS -X POST \
  -H "Authorization: Bearer $HYDRACEPT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "context": {
      "productId": "my-product",
      "projectId": "cpr_...",
      "environment": "development"
    },
    "input": {
      "prompt": "metal button click",
      "durationMs": 500,
      "variantCount": 2
    },
    "execution": { "executionPreference": "automatic" },
    "idempotencyKey": "sfx-variants-1"
  }' \
  https://api.hydracept.com/v1/capabilities/audio.sfx.generate.v1/jobs
```

Optional control routes (when enabled for your plan):

- `POST /v1/jobs/{jobId}/cancel`
- `POST /v1/jobs/{jobId}/approve`
- `POST /v1/jobs/{jobId}/reject`

## Artifact / output

Succeeded jobs expose outputs and artifacts on the job resource. Download individual artifacts with:

```http
GET /v1/jobs/{jobId}/artifacts/{artifactId}
Authorization: Bearer <HYDRACEPT_API_KEY>
```

Public receipts emit SHA-256 as hex. Older jobs may still advertise `sha256:<hex>` — compare the hex digest only. `HydraceptWorkspace.jobs.run(..., download_dir=...)` (CLI 0.3.1+) strips the prefix. Audio artifacts default to Ogg (`filename` ends in `.ogg`); set `outputFormatPreference` (for example `mp3_44100_128`) to receive MP3 (`audio/mpeg`, `.mp3`). The artifact `mediaType` and filename match the returned format.

## Receipt

```http
GET /v1/jobs/{jobId}/receipt
Authorization: Bearer <HYDRACEPT_API_KEY>
```

Receipts include the request, provider, model, cost, retries, and resulting artifacts. Funding and billing mode on the receipt come from admission evidence. Missing evidence stays `unknown` — do not display that as BYOK or managed trial. Use receipts to review a result, debug a failed run, or keep a record for your team. Related receipts can be grouped into a [run manifest](../provenance/); a stable pin can be emitted as an [AI lockfile](../provenance/).

Every receipt carries a `seal`:

```json
"seal": {
  "algorithm": "Ed25519",
  "keyId": "ed25519-<public-key-fingerprint>",
  "publicKey": "<base64url Ed25519 public key>",
  "receiptHash": "<sha256 of the canonical receipt without seal>",
  "signature": "<base64url Ed25519 signature>",
  "signedAt": "2026-10-24T12:00:05Z"
}
```

`receiptHash` is SHA-256 over canonical JSON with sorted keys and no `seal` member. `signature` signs the same bytes. Fetch `GET /v1/public/receipts/verification-key` and confirm `seal.keyId` and `seal.publicKey` match before verifying, so a receipt from an untrusted channel cannot substitute its own key. `pricing.providerCost.status` distinguishes `measured` provider usage from `estimated` usage priced on a pinned schedule when the provider omits per-request usage.

## Finished-job webhooks (delivery endpoints)

Polling `GET /v1/jobs/{jobId}` is always valid. When you prefer push delivery, subscribe a project-scoped HTTPS endpoint to signed job events instead.

```http
POST /v1/delivery-endpoints
Authorization: Bearer <HYDRACEPT_API_KEY>
Content-Type: application/json
```

```json
{
  "url": "https://receiver.example/hooks/hydracept",
  "secret": "write-only HMAC secret, at least 16 characters",
  "eventTypes": ["job.status_changed"],
  "enabled": true
}
```

- **Manage:** `GET /v1/delivery-endpoints`, `PATCH /v1/delivery-endpoints/{endpointId}`, `POST /v1/delivery-endpoints/{endpointId}/disable`
- **Event types:** `job.accepted`, `job.status_changed`, `job.progress`, `job.reader_text`. An empty `eventTypes` list means all of them.
- **Finished-job filter:** subscribe to `job.status_changed` and treat a terminal `data.current` as completion. `data.source` is `execution` or `workflow`:
  - **execution** (text and other execution-backed jobs): `Succeeded`, `Failed`, `Cancelled`, `Rejected`, `Expired`
  - **workflow** (image/audio/visual and other workflow jobs): `completed`, `failed_terminal`, `cancelled`, plus `failed_retryable`, `blocked_budget`, `blocked_provider`, and `blocked_dependency` (those last four map to public `failed`; visual jobs can end in `failed_retryable` when a worker drains)
  - `failed_retryable` is not always final: Hydracept may re-dispatch (visual_dispatch sweep) and emit another `job.status_changed`. Confirm with `GET /v1/jobs/{jobId}` rather than treating the first terminal event as the end of the job.
  - Read `GET /v1/jobs/{jobId}` for the public job status (`succeeded` / `failed` / `canceled` / …). Do not assume webhook `current` uses the same spelling as the public status.
- **Signature:** HMAC-SHA256 over `{timestamp}.{rawBody}`. Headers: `X-Hydracept-Timestamp`, `X-Hydracept-Signature: v1=<hex>`, and `X-Hydracept-Event-Id` (same value as body `eventId`; treat it as the idempotency key). Replay window is 300 seconds.
- **Delivery log / replay:** `GET /v1/deliveries`, `POST /v1/deliveries/{deliveryId}/replay`. Failed attempts retry with exponential backoff and become dead letters after the configured attempt limit; replay re-sends the same `eventId`.
- **Artifacts:** download with `GET /v1/jobs/{jobId}/artifacts/{artifactId}` after the terminal event — the webhook does not embed artifact bytes.

The same contract is published under `asyncJobs.finishedJobWebhooks` on `GET /v1/agent-context`.

## Sheet & Slice (image.generate.v1)

For cohesive asset packs (sprite cycles, icon families, pose sheets), submit a job with the `sheet` input. See [Image production](../image-production/) for the full contract and a 4×4 sword-swing example.

## Full contract

[https://hydracept.com/openapi/hydracept-v1.json](https://hydracept.com/openapi/hydracept-v1.json)

## Related

- [Execution provenance](../provenance/)
- [Pinned Execution](../pinned-execution/)
- [Capabilities](../capabilities/)
- [Billing & plans](../billing/)
