# Listing a remote MCP server: verified channels and requirements

<!-- docs:marker:mcp-directories -->

A practical map of where a **remote** MCP server can be listed, what each channel costs,
and what it actually requires. Useful to anyone publishing an MCP server, whether or not
they use any particular execution platform.

Every entry below was checked by hand on **2026-11-24**. Directory policies change
without notice — re-verify before you spend an afternoon on a submission.

## Decide local or remote first

This single fact determines which lists will accept you, and it is the most common reason
a pull request is closed without comment.

- **Local / stdio server** — runs as a process on the user's machine, configured by a
  command in the client config.
- **Remote server** — reached over HTTP (Streamable HTTP or SSE), configured by a URL,
  usually with authentication.

Some large lists are explicitly stdio-scoped and reject remote entries. Others accept both
but render them in separate sections. Do not submit a remote URL to a stdio-only list and
hope; check the contributing guide first.

## Verified channels

| Channel | Cost | Accepts remote | What it actually requires |
| --- | --- | --- | --- |
| `mcpservers.org` | Free | Yes | Web form: remote endpoint URL, category, display name, contact. Published review window is up to 2 weeks. Submission is not publication — check back. |
| `mcpserver.ever.works` | Free tier exists | Yes | Account required. The form has three steps and a plan selection; the free tier advertises 5–7 business days review and appears in search results. You cannot complete it signed out. |
| `mcp.so` | Paid form | Yes | Paid listing form ($39). A free request can be left on the `chatmcp/mcpso` submission issue, with no review commitment. |
| `mcpmarket.com` | Paid | Yes | Paid listing. |
| Official MCP Registry | Free | Yes | `server.json` published through `mcp-publisher` (or the registry API). Machine-readable; this is the source many aggregators ingest. |
| `mcpHQ/awesome-mcp-servers` | Free | Yes | Pull request **plus** regeneration. The repo keeps a JSON source of truth under `data/`; editing `README.md` alone is rejected because the README, `llms.txt`, and `llms-full.txt` are generated. |
| `punkpeye/awesome-remote-mcp-servers` | Free | Yes (remote only) | Pull request, remote entries only. |
| `Sagargupta16/awesome-mcp-servers` | Free | Yes | Pull request. Has a validator that enforces an 80-character description limit — run it before pushing. |
| `YuzeHao2023/Awesome-MCP-Servers` | Free | Yes | Pull request into the Aggregators category. |

## Channels that will not take a remote server, or charge for it

Recorded so the next person does not repeat the attempt:

- **`punkpeye/awesome-mcp-servers`** — stdio/local scope. Remote servers belong in the
  sibling remote list above.
- **`wong2/awesome-mcp-servers`** — the repository directs contributors away from pull
  requests to a web form. The form-backed destination is the `mcpservers.org` channel.
- **`mcpserver.directory`** — responds `402 Payment Required` on the submit path.
- **`mcplist.top`, `mcpindex.net`, `awesome-mcp-servers.com`** — unreachable at check time.
- **`mcpservers.dev`** — parked domain; `/submit` redirects to a lander, not a directory.

A note on "already listed": before submitting anywhere, search the destination for your
name. Several aggregators build from the official registry and may already carry you — see
the verification section, since an entry that exists is not necessarily an entry that
works.

## What a listing must contain

Every channel above wants the same six things. Prepare them once.

1. **Display name** — the product name, not the repo name.
2. **One-line description** — under 80 characters if you intend to submit to
   `Sagargupta16/awesome-mcp-servers`, and under 150 for most web forms. Write the
   version that fits the smallest limit and reuse it.
3. **Remote endpoint URL** — the actual MCP endpoint, not the marketing site.
4. **Transport** — Streamable HTTP or SSE. Say which; clients differ.
5. **Authentication model** — API key in a header, OAuth, or none. Directory reviewers ask
   because "how does a user authenticate" is the top support question a listing generates.
6. **Category and a contact address.**

The description is where listings fail review. Name the *tasks* the server performs, not
the architecture. "Run image, audio, and video jobs with receipts" tells a reader what to
do with it; "AI-powered orchestration layer" does not.

## Verify the listing — separately from submitting it

Submitting, being accepted, being published, and being *discoverable* are four different
events. Track them separately, or you will report a submission as a result.

**1. The endpoint works before you list it.**

```bash
curl -sS -o /dev/null -w '%{http_code}\n' https://your-host.example/mcp
```

A 401 or 405 is a healthy answer from an authenticated MCP endpoint; a 404 usually means
the path is wrong and every listing you submitted carries a broken URL.

**2. The published page exists.** Re-fetch the listing URL after the published review
window. Do not assume acceptance.

**3. AI crawlers are allowed.** If your goal is agent discovery rather than human
discovery, confirm the listing host and your own site permit the crawlers you care about:

```bash
curl -sS https://your-host.example/robots.txt
curl -sS https://your-host.example/llms.txt
```

`llms.txt` at the site root is how many agent toolchains find a machine-readable index.
If it is missing, the directory entry is the only signal a crawler will get.

**4. The unbranded query finds you.** Search for the task, not the product — "remote MCP
server for DNS lookup" rather than your name. Ranking for your own brand is not
discovery.

## What we could not verify

Stated plainly, because a confident claim we did not check is worse than a gap:

- Actual median review times. Only the *published* windows were recorded.
- Whether any specific aggregator has picked up any specific registry entry.
- Pricing behind account walls, where the checkout total is not shown before sign-in.
- Search ranking effects of any channel. There is no evidence here that a listing improves
  retrieval; that requires measuring after an indexing interval.

## If you only do three things

1. Publish to the **official registry** — it is machine-readable and other indexes ingest
   it.
2. Submit to **one free human-curated list** whose scope actually matches your transport.
3. **Verify the endpoint and the published page** afterwards, and record both URLs and the
   date. A submission with no publication evidence is a plan, not a result.

---

*Compiled and verified by the Hydracept team on 2026-11-24 while publishing Hydracept's
own remote MCP endpoint. Hydracept is one of the servers in this space; no ranking or
comparison of servers appears here, and none of the entries above are paid placements.
Corrections welcome — directory policies change faster than documentation does.*
