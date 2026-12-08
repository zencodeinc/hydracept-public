# Changelog

## 0.5.7 (unreleased)

- Version aligned with the Python client 0.5.7. No TypeScript SDK API changes in this release.

## 0.5.6 (unreleased)

- Version aligned with the Python client 0.5.6. No TypeScript SDK API changes in this release.

## 0.5.4 (unreleased)

- Version aligned with the Python client 0.5.4. No TypeScript SDK API changes in this release.

## 0.5.3 (unreleased)

- Version aligned with the Python client 0.5.3. No TypeScript SDK API changes in this release.

## 0.5.2 (unreleased)

- README samples type-check under `tsc --strict` without extra generics; runtime helpers default to public job/pinned response shapes.
- Package includes `LICENSE`.

## 0.5.1 — 2026-10-05 (released)

- `invokeCapability` supplies a unique `idempotencyKey` when the caller body omits one (matches Python 0.5.1).

## 0.5.0 — 2026-10-02

**Breaking:** Removed legacy runtime helpers (`runtime.invoke`, `runtime.submitJob`, `runtime.getInvocation`, `runtime.cancelInvocation`, `runtime.getReceipt`). Use `invokeCapability`, `submitCapabilityJob`, and unified job routes (`getJob`, `cancelJob`, `getJobReceipt`). Stream token SSE moved from `GET /v1/invocations/{id}/events` to `GET /v1/executions/{id}/events` (`iterExecutionStreamEvents`, `runtime.streamExecutionEvents`).

## 0.4.5 — 2026-09-28 (released)

- Align npm `@hydracept/sdk` with the 0.4.5 public client constellation (provider cost accounting fields, MCP registry metadata parity with PyPI).

## 0.3.5 — 2026-09-04

- Align public SDK release with Hydracept 0.3.9 constellation (init auto-bind, vendored MCP surface catalog)

## 0.3.4 — 2026-09-03

- Align public SDK release with Hydracept 0.3.8 constellation (MCP interaction surfaces, image.edit.v1, deferred processing docs)
- Job/receipt helpers stay on `hydracept.run-result.v1`; stale quoteId omission unchanged from 0.3.1

## 0.3.3 — 2026-08-26

- Public product shape: `run`, `context`, `doctor --fix`, `jobs recover`, `funding`
- `hydracept.run-result.v1` façade across CLI / SDK / MCP
- Server-authoritative `maxCost` admission; `FundingRequired` machine error

## 0.3.2 — 2026-08-26

- Ship with the 0.3.2 public-install constellation (receipt `pricing.charge`, first-success smoke)

## 0.3.1 — 2026-08-26

- Job downloads compare receipt SHA-256 as hex (`sha256:<hex>` prefix is stripped)
- High-level submit omits stale `execution.quoteId` / `estimateId`
- Audio downloads add `.ogg` when the receipt has no filename

## 0.2.3 — 2026-08-13

- Pinned Execution: `createPinnedInference`, `getPinnedReceipt`, `listPinnedReceipts`
- Provenance: `createRunManifest`, `getRunManifest`, `verifyRunManifest`, `getLockfile`, `verifyLockfile`

## 0.2.2 — 2026-08-12

- Typed panel definition list response: `{ definitions: PanelDefinitionView[] }`
- Typed `createPanelSession` → `PanelSessionCreated`
- Exported `PanelDefinitionView`, `PanelDefinitionListResponse`, `PanelSessionCreated`

## 0.2.1

Prior release.
