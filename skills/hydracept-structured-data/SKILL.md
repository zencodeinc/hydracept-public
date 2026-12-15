---
name: hydracept-structured-data
description: >
  Turn unstructured text into validated JSON, rank or shortlist candidates, and
  adjudicate disputed cases through Hydracept — schema-bound structured extraction,
  generation, ranking, adjudication, and state decisions as durable receipted jobs.
---

# Hydracept Structured Data

Use this skill when the deliverable is **typed data**, not prose: a filled-in schema, a
ranked list, or a verdict on a contested case. Pick the capability from the shape of the
answer the caller needs, not from a provider name.

## Route the request

| Caller needs | Capability | Required input | Output |
| --- | --- | --- | --- |
| Fields pulled out of a document | `text.structured.extraction.v1` | `document`, `schema` | JSON matching `schema` |
| A new typed object from a description | `text.structured.generation.v1` | `messages` | JSON object |
| Candidates ordered by a criterion | `text.structured.ranking.v1` | `messages` | ordered list with reasons |
| A decision between competing claims | `text.structured.adjudication.v1` | `messages` | verdict plus rationale |
| Yes/no answers about a known state | `decision.evaluate.v1` | `state`, `questions` | typed answers per question |

Resolve when the wording is ambiguous (`python -m hydracept capabilities find "<words>"`,
or MCP `resolve_capability`). A request for "a summary" is not this skill — use the text
capabilities for prose.

## Extraction is schema-bound

`text.structured.extraction.v1` accepts a JSON Schema and returns data conforming to it.
The schema is the contract; the model does not invent fields.

```json
{
  "input": {
    "document": "Invoice 4471 from Northwind Traders, due 2026-12-01, total 1840.00 USD.",
    "schema": {
      "type": "object",
      "properties": {
        "invoiceNumber": { "type": "string" },
        "vendor": { "type": "string" },
        "dueDate": { "type": "string" },
        "total": { "type": "number" },
        "currency": { "type": "string" }
      },
      "required": ["invoiceNumber", "vendor", "total"],
      "additionalProperties": false
    }
  },
  "execution": {
    "executionPreference": "automatic",
    "executionConstraints": { "maxCostUsd": 0.03 }
  },
  "idempotencyKey": "<uuid-v4>"
}
```

```bash
python -m hydracept run text.structured.extraction.v1 --input-file request.json --json
```

Schema design notes that change the result:

- **Set `additionalProperties: false`.** Open schemas invite extra keys that break strict
  downstream parsers.
- **Only mark genuinely guaranteed fields `required`.** A field that is absent from some
  documents should be optional, or the job will be forced to fabricate it.
- **Prefer explicit `type` and `enum`** over free-form strings for status, currency, and
  category fields. Enums are what make the output comparable across documents.
- **Dates**: request `string` with a stated format in the property description (ISO 8601).
  Do not ask for a `date`-like type the schema does not define.

## Ranking and adjudication return ordered/decided output

`text.structured.ranking.v1` and `text.structured.adjudication.v1` both take
`input.messages`. State the criterion explicitly in the system message — "rank by
delivery risk, cheapest first" produces a different order than "rank by margin". Give the
candidates as a numbered list inside the message so the returned order maps to inputs.

For adjudication, name the deciding rule and the evidence standard. A verdict without a
stated rule is an opinion; the capability will return one either way, so the rule is what
makes the output defensible.

## State decisions are cheap and boolean-shaped

`decision.evaluate.v1` takes a `state` plus a map of named questions:

```json
{
  "input": {
    "state": { "cartTotal": 42.5, "items": 3, "couponApplied": false },
    "questions": {
      "eligibleForFreeShipping": {
        "type": "boolean",
        "instructions": "True when cartTotal is at least 40."
      }
    }
  },
  "execution": {
    "executionPreference": "automatic",
    "executionConstraints": { "maxCostUsd": 0.01 }
  },
  "idempotencyKey": "<uuid-v4>"
}
```

Keep `state` small and already computed. Do not send raw database dumps and ask the model
to do arithmetic that belongs in code; this capability answers questions about a state, it
is not a calculation engine.

## Cost and waiting

- These capabilities are token-priced. Quote with your real body when cost matters:
  `hydracept_quote_capability` (`POST /v1/capabilities/{key}/quote`), then set
  `execution.executionConstraints.maxCostUsd` at or above the quoted maximum.
- `maxCostUsd` is server-enforced at admission. A ceiling below the sealed price fails
  before any work starts — that is a guardrail, not a retry prompt.
- Reuse one `idempotencyKey` per logical request; do not mint a new one to retry, or you
  will pay twice.

## Verify before reporting success

- Confirm the job reached `succeeded`; a submitted job is not a result.
- Validate the returned object against the schema you sent before handing it downstream.
  A job can succeed and still return an object your consumer will reject.
- Report `null` or missing optional fields honestly; do not fill gaps with plausible values.
- Keep the receipt with the artifact — it carries the cost and the provider provenance.
