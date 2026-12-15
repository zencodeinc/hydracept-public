---
name: hydracept-jobs-and-receipts
description: >-
  Find, inspect, cancel and audit earlier Hydracept jobs, read sealed receipts and
  download artifacts. Use when the user asks what a job did, why it failed, what it
  cost, or wants to reuse or retry earlier work.
license: MIT
---

# Jobs and receipts

These tools read the project bound to the signed-in workspace. They never ask the user
for a job id: look it up.

## Find a job

`hydracept_jobs_find` with `intent`:

- `recent` for what just ran
- `failed` for what went wrong
- `reusable` (optionally with a capability key) for a prior good result

The list never includes prompt text. Pick one job, then inspect it.

## Inspect

- `hydracept_job_inspect` returns the job, its error and diagnostics. `executedPrompt` is the prompt that ran. It is null when Hydracept did not keep that record, which is a retention setting, not a failure.
- `hydracept_job_status` reads the current state once and returns `pollAfterSeconds` while a job is running.
- `hydracept_get_receipt` returns the sealed receipt for a finished job: provider, model, cost and outcome. Report those values as recorded.
- `hydracept_download_artifact` returns download metadata and a content hash. The hosted connector does not write local files.

## Cancel

`hydracept_cancel_job` requests cancellation and returns accepted or the terminal state. It does not promise that upstream work stopped or that a refund will follow. Tell the user that.

## Retry safely

1. Read `error.code` and the diagnostics from `hydracept_job_inspect`. Do not guess from provider strings.
2. Fix the input, then quote again with `hydracept_quote_capability`.
3. Submit with a new idempotency key. On `QUOTE_MISMATCH`, drop the stale quote id and quote again.

## Do not

- Do not call a job finished until its status is terminal and a receipt exists.
- Do not describe a cancelled job as refunded.
- Do not reuse an old artifact as the answer to a new request without telling the user it is from an earlier job.
