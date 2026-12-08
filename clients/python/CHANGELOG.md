# Changelog

## 0.5.7 (unreleased)

- Typed job-error guidance now covers the end-user budget error codes (`EndUserBudgetExhausted`, `EndUserBudgetRequired`, `EndUserBudgetPaused`, `EndUserBudgetUnconfigured`, `InvalidEndUserId`). Each returns a terminal, non-retryable resolution instead of the generic "no specific resolution recorded" text. The client table mirrors `JOB_ERROR_TAXONOMY` in the contracts package.

## 0.5.6 (unreleased)

- The packaged `hydracept` agent skill now describes audio output format accurately: audio artifacts default to Ogg (`audio/ogg`, `.ogg`), and `outputFormatPreference` (for example `mp3_44100_128`) requests another supported format with a matching `mediaType` and filename. Previously the skill claimed this applied only to `audio.sfx.generate.v1`. (Folded from unpublished workspace 0.5.5 / #709 — 0.5.5 was never published to PyPI.)

## 0.5.4 (unreleased)

- `hydracept keys create --print-env` prints `HYDRACEPT_API_KEY`, `HYDRACEPT_PROJECT`, `HYDRACEPT_ENVIRONMENT`, and `HYDRACEPT_API_URL` for one-time server setup. The secret goes to stdout and a warning goes to stderr. `--print-env` cannot be combined with `--json` or `--configure`.
- `hydracept keys verify --json` checks the effective credential context through the typed `/v1/diagnostics/session` contract. It makes no provider calls and reserves no spend. The key is read from `HYDRACEPT_API_KEY` or stdin, never from a command-line argument.

## 0.5.3 (unreleased)

- MCP discovery profiles: stdio defaults to **full**; **compact** is opt-in (`HYDRACEPT_MCP_TOOL_PROFILE=compact` or `--tool-profile compact`).
- **Hosted:** **`POST /mcp/compact`** lists eleven `hydracept_*` tools. **`POST /mcp`** and **`POST /mcp/full`** keep **main-compatible** `tools/list` names and input schemas (38 tools; `resolve_capability`, `request_capability_quote`, `get_capability_request_quote` stay listed; matching `hydracept_*` names are `tools/call` aliases only). Descriptions may improve; schemas are locked to main `9a40f495`.
- **MCP:** compact adds `hydracept_jobs_find` and `hydracept_cancel_job`. The readiness tool is `hydracept_workspace_status` on compact; full surfaces keep the compatible `hydracept_status` list name, and the new name works on `tools/call`. Cancellation is explicit only, reports accepted/terminal state, and never promises upstream work stopped or that cost was refunded.
- Vendored MCP tool documentation (`hydracept.mcp.tool_documentation*`) synced with contracts; stdio full profile keeps main-compatible listed names for the commission-quote tools.
- Selection benchmark (local, not CI): `python scripts/run_mcp_tool_selection_benchmark.py` with `MCP_SELECTION_BENCHMARK_API_KEY`.

## 0.5.2 — 2026-10-07 (released)

- Public job error taxonomy: `ProviderCredentialUnavailable` when a stored BYOK credential cannot be decrypted, or when no BYOK credential is bound for the candidate provider. Re-register the key for that provider. BYOK does not fall back to platform keys.
- Invoke results include `selectedCandidateId`, `servedCandidateId`, `credentialMode`, and `credentialSource`. `servedCandidateId` is `provider:model:capability` for the client that ran, using the model that client posted. A dated snapshot echoed by the provider does not replace it. `credentialSource` is `customer` or `platform` from the key that was resolved. Replays of the same idempotency key return those stored values.
- Package keywords, the stdio MCP server, and the bundled `hydracept` skill lead with the execution plane. `resolve_capability` takes the user's words. `estimate_capability` is no longer registered as an MCP tool.
- PyPI README includes a copy-paste `HydraceptClient` discovery sample; wheel/sdist include `LICENSE`.
- `HydraceptClient` omits the `Authorization` header when the token is empty or omitted.

## 0.5.1 — 2026-10-05 (released)

- `hydracept init` no longer uploads provider API keys unless you pass `--adopt-keys` (or confirm per provider on a TTY). `--yes` does not imply adoption; discovered keys are reported in JSON under `providers.discovered`.
- `HydraceptClient.invoke_capability` sends a unique `idempotencyKey` by default (matching job submit behavior).
- OpenAI text execution targets advertise **`pinned-responses`** (pinned inference wire label) instead of public **`responses`** ingress; DeepSeek pinned pins still use wire label `responses` against chat-completions adapters.

## 0.5.0 — 2026-10-02 (released)

**Breaking:** Legacy HTTP routes `POST /v1/invocations`, `POST /v1/jobs`, and invocation lifecycle GETs return **410 Gone**. Use `POST /v1/capabilities/{key}/invoke|jobs` and `GET /v1/jobs/{jobId}` (+ receipt/cancel). Stream SSE helper renamed to `iter_execution_stream_events` targeting `GET /v1/executions/{executionId}/events`.

## 0.4.6 — folded into 0.5.0 (2026-09-28, never published)

- Unreleased on PyPI; changes shipped in **0.5.0** (`hydracept init` email hints, `hydracept_job_inspect` `executedPrompt`, and related MCP/CLI polish).

## 0.4.5 — 2026-09-28 (released)

- Provider cost accounting is now explicit and auditable. `providerCostUsd` is Hydracept's **actual provider COGS** (what it paid/consumed), not the retail price basis: it is `null` when unknown, never `0`, and is accompanied by `pricing.providerCost` with `basis`/`status` (and a pinned `priceScheduleId` for usage-priced cost). The upstream retail price basis moved to the new `providerPriceBasisUsd` / `providerCostBasis: "provider-cogs"`. An estimate is never promoted to actual cost, and a failure no longer implies `$0`.
- PyPI README carries the Official MCP Registry ownership line (`mcp-name: com.hydracept/hydracept`, matching `hydracept-plugin` `mcp-registry/server.json`); package metadata adds classifiers and project URLs (docs, public source, issues, hosted MCP, registry manifest)
- `connections adopt --from-env-file` resolves absolute paths outside the project root instead of looking up a bare filename under `--project-root`
- `setup-grant create` prints the issued token when not using `--json`

## 0.4.3 — 2026-09-22 (released)

- Platform-owned structured output budget. Callers no longer need to compute `maxOutputTokens`: the runtime derives an explicit cap from the chosen model's limits and the context window, with a per-schema floor, and enforces the response schema on the transport where the provider supports it. A provider length stop is classified `OutputLimitReached` (terminal, not repaired), and per-attempt `finish_reason` plus provider diagnostics are retained
- The public catalog no longer advertises a durable-job token budget
- The deployed hosted MCP now accepts `input` as an alias for `body` on `hydracept_quote_capability`, `estimate_capability`, `hydracept_invoke`, `hydracept_run`, and `hydracept_submit_job`, matching the stdio client. Passing both is a typed `INVALID_ARGUMENT`, so a mis-shaped envelope can no longer be reported as a capability-schema error
- stdio `estimate_capability` and `hydracept_submit_job` accept the same `input` alias (stdio `run`/`invoke`/`quote` had it in 0.4.2)
- A terminal-successful stdio `hydracept_run` is slim: leading fields (`status`, `typedOutput`/`artifacts`, `pricing`, `jobId`, `receiptId`, `nextAction`) without the App `interaction`/`presentation` envelope. The sealed receipt and full provenance stay on `hydracept_get_receipt` / `hydracept_job_inspect`, and the App still attaches on non-terminal jobs, human gates, and `hydracept_ui_*`
- `clients/python` version bumped to 0.4.3 so the release-identity gate can distinguish this release from the published 0.4.2

## 0.4.2 — 2026-09-18 (released)

- MCP `hydracept_run`, `hydracept_invoke`, and `hydracept_quote_capability` accept `input` as an alias for `body`. Passing both is a typed `INVALID_ARGUMENT`; neither is silently ignored
- `{"input": {...}}` is accepted as the capability input by `run`/`quote`/MCP, and an unknown field (for example `query` for `domain.search.v1`) fails with `UNKNOWN_INPUT_FIELD` naming the allowed set instead of surfacing a misleading missing-required error
- `capabilities find` and resolve matches carry a server-projected `runHint` (cli/sdk/mcp, `requiredInputFields`, and a structured `--input-file` variant), so discovery never suggests `run text.translate.v1 --prompt "..."` without the mandatory `--target-locale`
- `run`/`quote`/`estimate` accept repeatable `--set key=value` for simple schema properties (for example `--set width=816 --set height=816`), so arbitrary capability inputs no longer require a JSON file
- `hydracept_status` fails with a typed tool error through the shared call path instead of collapsing into an opaque SDK error
- `version --json` mirrors `apiRevision`/`apiRevisionState`/`agentPack` at the top level and gains `--refresh` to fetch the live API revision from the same authority `doctor` uses, so full provenance no longer requires a second command
- `clients/python` version bumped to 0.4.2 so the release-identity gate can distinguish this release from the published 0.4.1

## 0.4.1 — 2026-09-18 (released)

- `python -m hydracept smoke text` probes a synchronous text capability (default `text.translate.v1`): it invokes through the same public coercion path as `run`, then requires a terminal status, non-empty output, and — when a receipt is retrievable — valid receipt pricing. Previously only `image.generate.v1` had any smoke coverage, so a total text failure was invisible to a consumer with the public CLI
- `doctor` reports `public_text_capabilities` from the live catalog and names `python -m hydracept smoke text` as the runtime probe (non-fatal; text execution is not a default readiness spend)
- `clients/python` version bumped to 0.4.1 so the release-identity gate can distinguish this unreleased change from the published 0.4.0

## 0.4.0 — 2026-09-17 (released)

**Breaking pricing-contract change — the "retail price" concept is removed.** ADR-022 defines four money truths, and this release names them exactly. `retailPriceUsd`/`retailUsd`/`retailCharge` never existed as a Hydracept concept: the customer-visible provider number is the upstream **price basis** the managed charge is computed from, and Hydracept's own procurement cost (`ProviderUsage.actual_cost`) is private and admin-only.

- Run-result and receipt pricing now expose `customerChargeUsd` (what the customer was charged, 0 when covered) with `chargeState` (`covered`/`charged`/`byok`/`unsettled`) and `billingMode`; `providerCostUsd` (upstream price basis, `providerCostBasis: "upstream-price-basis"`); `estimatedProviderCostUsd` and `estimatedCustomerChargeUsd` (provider basis + Hydracept fee). Nothing is named a retail or list price, and Hydracept's procurement cost is never a customer cost field
- Removed from consumer payloads: `retailPriceUsd`, `retailUsd`, `retailCharge`, and the promotion of `providerUsage.actual_cost` into `providerCostUsd`. `pricing.charge.customerCharge` keeps Hydracept's own decomposition (`upstreamMicros` + `hydraceptFeeMicros` = `customerTotalMicros`) so the 6% managed fee is visible
- A receipt-less job's bare `actualCost` is no longer dropped: it is preserved as `legacyActualCostUsd`
- **Coordinated release required:** `clients/typescript` and `clients/csharp` run-result pricing types changed shape, and the deployed hosted MCP emits the new pricing too. The Python client, both SDKs, and the API must ship together; the `hydracept.run-result.v1` id is unchanged, so an old SDK reading a new payload will see null pricing
- `clients/python` version bumped to 0.4.0 so the release-identity gate (`assert_pypi_release.py --must-not-exist`) can pass
- `run --out` is now a hard contract: on success bytes appear at the path, or the run fails with a typed error. Text results write text, `.json` paths write the `hydracept.run-result.v1` envelope, and a non-terminal or persistence-disabled run reports `outputNote` instead of silently no-opping. One helper owns that message for both CLI and MCP
- Capability-descriptor enrichment is server-owned. `GET /v1/capabilities/{key}` returns `execution.mode`, `pricing.requiresInput`/`estimateAvailable`/`managed`/`byok`, `canvasFloor`, `nextAction` (CLI/SDK/MCP + `exampleInput`), and a `descriptorProjection` marker; the CLI and both MCP servers render it verbatim, so there is no CLI-only enrichment to drift. The projection is idempotent, and `canvasFloor` is derived from the descriptor's own `constraints`
- `hydracept.cli.describe_contract` is removed, and the client no longer re-derives execution mode (it reads `execution.mode`)
- `capabilities quote`/`estimate` accept the same ergonomic flags as `run` (`--prompt`, `--target-locale`) and run the same input coercion; MCP `hydracept_quote_capability` does too
- Commission quotes for capability requests: `capability-request quote <id>` reads the human-paid commission quote, and MCP exposes `get_capability_request_quote`. These are implementation quotes (humans pay); the id is never a valid `execution.quoteId`
- Missing required input (for example `input.prompt`) is reported as `InvalidInput` with `details.missingInputFields` and a concrete `--prompt` next action instead of a bare 422
- Unknown capability keys are no longer reported as `WORKSPACE_CAPABILITY_DISABLED`; they return `UNKNOWN_CAPABILITY` (404, with `nearestMatches` and no Connections recovery). `nearestMatches` and the 404 shape are computed against the caller-visible key set, so an anonymous caller cannot discover capabilities hidden from launch marketing
- `consumer-check` skips generated/scratch/vendor paths (`.hydracept`, caches, `node_modules`, build output) and tags each violation `[code|documentation]` with its line; matched files are line-scanned only for probes that matched the whole text
- `domain.search.v1 --prompt "example.com"` maps to the structured `domain` input, with explicit quick-input discovery guidance in `capabilities find`
- MCP artifact download honors `out`, `output_path`, and `outputPath` consistently and rejects conflicting destinations
- Top-level `hydracept quote` aliases `hydracept capabilities quote`
- Version provenance distinguishes an unfetched API revision (`null`, `not_fetched`) from an unavailable API
- Functional stale MCP runtimes are shown once as "reload available" instead of repeated warning-shaped failures
- Image sizing guidance distinguishes the 816×816 minimum canvas from larger model-native defaults

## 0.3.23 — 2026-09-14

- Same-key job submit returns the existing job after a client poll timeout; do not mint a new idempotency key unless `retry.newKeySafe` says so

## 0.3.22 — 2026-09-14

- MCP workspace resolution attests runtime once per process and caches the resolved checkout (fewer Windows `mcp-runtime.json` locks)
- MCP tools accept `capability`, `capability_key`, and `capabilityKey` interchangeably
- `version --json` and doctor/agent-status include unified `packageProvenance` + workspace consumer versions
- `docs.hydracept.com/llms.txt` mirror ships with site build (same content as hydracept.com/llms.txt)

## 0.3.21 — 2026-09-14

- `text.translate.v1 --prompt` maps to `targetLocale` + `items` (`--target-locale` or `locale:text` prefix); bare prompt fails with recovery guidance instead of empty output
- Empty `typedOutput.items` on translation is surfaced as `EmptyStructuredOutput`, not silent success
- Default `run` prints translation/text previews for non-artifact capabilities
- Image `run --prompt` notes the 816×816 canvas floor before submission
- Windows MCP runtime attestation retries transient `mcp-runtime.json` file locks

## 0.3.20 — 2026-09-13

- Default `run` prints human-readable status, `pricing.summary`, and artifact paths; `--json` unchanged
- `capabilities describe` surfaces `canvasFloor` for image capabilities, deferred job latency notes, and `--prompt` CLI hints
- `hydracept.run-result.v1` pricing includes a one-line `summary` for covered vs customer-funded charges
- `llms.txt` documents Windows/PowerShell `--input-file`, customer-charge semantics, and the 816×816 image canvas floor

## 0.3.19 — 2026-09-12

- `hydracept.run-result.v1` pricing leads with `customerCharge.customerTotalMicros` (what this customer was charged)
- `jobs receipt` and MCP receipt summaries expose the same customer-charge block; estimated/retail fields stay labeled separately
- Stale stdio MCP is a warning with reload/CLI guidance, not a catastrophic doctor failure
- Installed client, running MCP, API revision, and agent-pack versions are independently observable
- `run --out` and MCP `out` preserve the requested filename for generated artifacts and sync results
- `init --apply` with an existing API key binds the checkout to that key's project instead of creating a mismatched new project

## 0.3.18 — 2026-09-11

- Native Typer `funding` status (no Click Option mix-in); pin `typer<0.26`
- Empty MCP catalog browse uses `GET /v1/capabilities?view=summary`
- Receipt printers lead with `pricing.charge.customerCharge` (customer owed)
- App presentation stays `mount_requested` until the host acknowledges mount
- Default `mcp bind` no longer rewrites user-level Cursor MCP files

## 0.3.17 — 2026-09-11

- MCP status no longer NameErrors on `AGENT_PACK_VERSION`
- Invalid registrar TLDs return `UnsupportedTld` instead of a retryable registrar outage
- Rejected checkout credentials recover by minting a new key or restarting bootstrap instead of reusing a dead `secrets.json`
- Empty public catalogs fail closed as `CatalogUnavailable`
- Stale or PID-reused stdio MCP leases are detected instead of reporting a live workspace

## 0.3.16 — 2026-09-10

- Public client identity advances past the 0.3.15 PyPI cut so post-release receipt, sentinel, and discovery fixes are no longer labeled as an already-published version
- Receipts distinguish retail `price` from owed `customerCharge` and actual `customerDebit`; Hydracept-covered executions report `$0` owed
- Capability resolve accepts natural paraphrases for transparent icons/sprites instead of overfitting to a single PNG phrase
- Transient 5xx responses and MCP tool errors carry `retryable`, `nextAction`, and `retryAfterSeconds`

## 0.3.15 — 2026-09-09

- `run --input-file` accepts PowerShell UTF-8 BOM and UTF-16 JSON files
- `capabilities describe` keeps quote metadata and includes `nextAction.exampleInput` so a request.json can be built without reverse-engineering
- `quote`, `estimate`, `invoke`, and `jobs submit` accept `--input-file`

## 0.3.14 — 2026-09-09

- Consumer-truth projection: workspace verification capabilities, doctor/checkout authority, and funding provenance no longer masquerade as entitlement or trial balances
- Capability resolve attaches retail pricing only when the descriptor has a complete retail contract; domain quote metadata no longer crashes discovery
- `hydracept run --body` / `--input-file` reads structured JSON on Windows/PowerShell without inline quoting
- Python client remains the 0.3.14 surface of this release (TypeScript/dotnet stay 0.3.5)

## 0.3.13 — 2026-09-09

- `funding status` and `doctor --json` now distinguish customer-visible managed credit, the active trial bucket, and execution-available funding (including operator grants)
- Customer-visible `$0` is no longer labeled aggregate/trial credit, and trial remaining is no longer aliased to the customer balance
- Python client remains the 0.3.13 surface of this release (TypeScript/dotnet stay 0.3.5)

## 0.3.12 — 2026-09-08

- Consumer-contract convergence: missing receipt funding evidence no longer displays as managed trial or BYOK
- Smoke wait and funding projection are evidence-based; unknown stays unknown
- Python client remains the 0.3.12 surface of this release (TypeScript/dotnet stay 0.3.5)

## 0.3.11 — 2026-09-08

- Expired `~/.hydracept/session.json` no longer blocks `gh`/`gcloud` init; init discards it and completes from local identity
- A unique folder name creates the project in the home/last-used organization when several orgs exist, instead of opening a browser

## 0.3.10 — 2026-09-07

- `init` completes from an existing `gh` or `gcloud` user login without a browser when the project choice is unambiguous
- GitHub detection reads `gh api user` JSON instead of `--jq`, and retries local identity on reused bootstrap sessions
- Connect panel auto-opens the activation URL and polls until ready; the connect page auto-submits when org + suggested name are known
- Skip asking for a project name when the folder name is already known

## 0.3.9 — 2026-09-04

- Public wheel no longer imports private `hydracept_contracts`; the MCP surface catalog is vendored in the client
- Unattended `init --apply --yes --json` binds or creates when local context is unambiguous; browser `project.connect` only when it is not
- Corrupt `.hydracept/project.json` returns `corrupt_local_binding` instead of being overwritten and auto-created
- Empty org catalogs no longer treat a local `projectId` as inaccessible
- Unique project-name match does not bind a project in the wrong GitHub org
- `present_and_yield` App lifecycle: present `ui://hydracept/app.html` and stop the turn

## 0.3.8 — 2026-09-03

- MCP interaction panel: complete seven-surface contract (connect, launch, connection, preflight, progress, review, promote)
- Fix job progress cancel/receipt/refresh, terminal states, secret-field handling, quoted preflight cost, and image terminal routing
- `hydracept_interaction_surface` hydrates full contracts on poll, run, and submit
- `image.edit.v1` OpenAI images.edit capability; native transparent output for gpt-image-2 edit and sheets
- Downstream provider prompt limits published instead of Hydracept schema caps

## 0.3.7 — 2026-09-02

- Hydracept MCP App panel (`ui://hydracept/app.html`) with seven semantic surfaces over one App
- `hydracept_interaction_surface` remounts the panel; form elicitation remains the fallback

## 0.3.5 — prior public cut

See PyPI release history for earlier notes.
