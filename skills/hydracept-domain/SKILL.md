---
name: hydracept-domain
description: >
  Check domain availability and compare first-year, renewal, and transfer pricing
  before buying, through Hydracept. Lookup only — it does not register domains or
  create DNS records, and this skill is explicit about that boundary.
---

# Hydracept Domain

Use this skill when the question is **"is this name free, and what does it cost?"** It
answers that and stops there.

## The boundary, stated first

`domain.search.v1` is a **lookup**, not a purchase or a DNS change. It returns
availability and pricing. It cannot:

- register or transfer a domain,
- create, edit, or delete DNS records,
- point a domain at a host, or
- renew an existing registration.

Registration and DNS are separate registrar steps that happen **after** a lookup
succeeds. Do not tell a user their site is live, their records are set, or their domain is
theirs because a search returned `available: true`. An available name is an unclaimed
name, nothing more.

## Two capabilities

| Caller needs | Capability | Input | Returns |
| --- | --- | --- | --- |
| Is this name taken? What does it cost? | `domain.search.v1` | `domain` (required) | `available`, `firstYearPriceUsd`, `renewalPriceUsd`, `transferPriceUsd` |
| What do TLDs cost by default? | `domain.pricing.v1` | `tlds` (optional) | default registration/renewal/transfer prices per TLD |

### Availability and price for one name

```json
{
  "input": { "domain": "example.com" },
  "execution": { "executionPreference": "automatic" },
  "idempotencyKey": "<uuid-v4>"
}
```

```bash
python -m hydracept run domain.search.v1 --input-file request.json --json
```

The response is shaped like:

```json
{
  "domain": "example.com",
  "available": true,
  "firstYearPriceUsd": 11.5,
  "renewalPriceUsd": 14.9,
  "transferPriceUsd": 11.5,
  "credentialSource": "platform"
}
```

Fields can be absent. `priceUsd` is a single price when the source does not distinguish
first-year from renewal. Read `firstYearPriceUsd` and `renewalPriceUsd` when present;
fall back to `priceUsd` only when they are not.

### TLD price list before you search

Call `domain.pricing.v1` first when the user is choosing between TLDs rather than
checking one name. Pass `tlds` to narrow the list:

```json
{
  "input": { "tlds": ["com", "io", "dev", "app"] },
  "execution": { "executionPreference": "automatic" },
  "idempotencyKey": "<uuid-v4>"
}
```

```bash
python -m hydracept run domain.pricing.v1 --input-file request.json --json
```

The input is optional — an empty body lists defaults. Because the price table is large,
prefer a narrowed `tlds` list over dumping every TLD into a conversation.

## Bring your own registrar account when price must match yours

`credentialSource` selects whose registrar account is queried:

- `platform` (default) — Hydracept's account. Convenient, but prices and availability are
  as Hydracept's registrar reports them, which may differ from a user's own registrar.
- `customer` — the caller's linked registrar credential. Use this when the quoted price
  must be the price the user will actually pay at their own registrar, or when the user's
  registrar has access to TLDs the platform account does not.

State which source produced a price. A `platform` price is not the user's contract price.

## Cost and quoting

Neither domain capability supports a quote (`pricing.quote.supported: false` on
`domain.pricing.v1`), and both are billable. Set an explicit ceiling in
`execution.executionConstraints.maxCostUsd` rather than relying on a default, and prefer
one batched `tlds` call over many single searches when exploring several TLDs.

## Verify before reporting success

- Confirm the job reached `succeeded`; a submitted job is not a lookup result.
- Report `available` as observed at the time of the call. Availability is volatile — a
  name can be registered between search and purchase. Say "available as of this check",
  not "available".
- Distinguish the three prices. Quoting a renewal price as the purchase price is the most
  common error; the first year is often promotional.
- If `available` is `false`, do not present prices as though they were offers.
- Never describe a registration, DNS change, or hosting setup as done. Nothing in this
  skill performs them.
