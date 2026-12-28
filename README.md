# Hydracept

Hydracept is an execution control plane for software and AI agents that need external capabilities—text, reasoning, image, audio, video, 3D, domains, and compute—through one API with discovery, quotes, durable jobs, artifacts, receipts, budgets, and BYOK. Games and media are common examples; a headline workflow is AI game assets from Cursor, Claude Code, or another connected agent into Unity ([workflow overview](https://hydracept.com/agent-game-assets)).

**Pricing (summary):** Free plan ($0/mo) for individuals; paid plans add capacity. BYOK at 0% Hydracept fee; managed inference is provider cost + 6% service fee (actual usage, no per-call minimum). Eligible durable text jobs can use deferred processing at 50% of standard token rates. Details: [hydracept.com/pricing](https://hydracept.com/pricing) and [Billing docs](https://docs.hydracept.com/billing/).

## Install

| Surface | Command |
|--------|---------|
| Python CLI & SDK | `pip install -U hydracept` |
| TypeScript | `npm install @hydracept/sdk` |
| .NET | `dotnet add package Hydracept.Client` |
| Unity | `com.hydracept.unity` on [OpenUPM](https://openupm.com/packages/com.hydracept.unity/) or via Git URL — see [Unity integration](https://docs.hydracept.com/unity-integration/) |

Public HTTP API: `https://api.hydracept.com` · OpenAPI: [hydracept-v1.json](https://hydracept.com/openapi/hydracept-v1.json) · Agent context: `GET https://api.hydracept.com/v1/agent-context`

## Bootstrap

```bash
pip install -U hydracept
python -m hydracept init --apply --yes --json
python -m hydracept doctor
```

Studio (browser): [app.hydracept.com/login](https://app.hydracept.com/login). For CI or headless use, set `HYDRACEPT_API_KEY` and run the same init command with `--ci` when you need setup grants. Workspace files live under `.hydracept/` — see [Authentication](https://docs.hydracept.com/authentication/).

## Minimal example

One-shot image generation (composes init when the workspace can be bootstrapped):

```bash
python -m hydracept run image.generate.v1 --prompt "transparent 1024x1024 blue slime icon" --json
```

Python SDK (after init binds the workspace):

```python
from hydracept.client import HydraceptClient

client = HydraceptClient.from_workspace()
job = client.submit_capability_job(
    "image.generate.v1",
    {
        "input": {"prompt": "cute slime icon, flat game art"},
        "execution": {"executionPreference": "automatic"},
        "idempotencyKey": "demo-1",
    },
)
finished = client.wait_for_job(job["jobId"])
receipt = client.get_job_receipt(job["jobId"])
```

Discover capabilities live (do not hard-code keys from this README):

```bash
python -m hydracept capabilities find "generate an image"
curl -sS -H "Authorization: Bearer $HYDRACEPT_API_KEY" https://api.hydracept.com/v1/capabilities
```

More examples: [public/examples/](https://github.com/zencodeinc/hydracept-public/tree/main/public/examples).

## VS Code / GitHub Copilot MCP (OAuth)

The **`com.hydracept/vscode`** registry entry is the hosted VS Code connector. It uses **Streamable HTTP** at `https://api.hydracept.com/mcp/vscode`, with browser OAuth sign-in (dynamic client registration and PKCE S256). No CLI, Python installation, API key, or static Authorization header is needed.

### Connect and make a first tool call

1. Open a project folder in VS Code with GitHub Copilot enabled and signed in. Select Copilot in Chat.
2. Open the Command Palette and run **MCP: Add Server**. Choose HTTP, enter `https://api.hydracept.com/mcp/vscode`, and name the server `hydracept`. Choose your intended user or workspace configuration (for the current Copilot harness, **Global → Copilot Global** is the personal configuration).
3. Review the server trust prompt and start or enable the server in **Chat: Open Customizations → MCP Servers** (or **MCP: List Servers**). When prompted, sign in to Hydracept in your browser with GitHub or Google, complete onboarding if needed, select the intended workspace if prompted, and authorize the connection. Return to VS Code. Do not paste a Hydracept API key into this OAuth connection.
4. In Copilot Chat, ask: **“Use Hydracept's `hydracept_capabilities` tool with `query` set to `translate a short paragraph into French`. Show me the matching capability. Do not execute a job.”** Enable the Hydracept tools if needed and approve the discovery call if VS Code asks. A successful tool response returns a capability recommendation or matching descriptor from Hydracept. This discovery call does not run inference or submit a billable job. For a second read-only check, ask Copilot to call `hydracept_workspace_status` with no arguments and report whether the workspace is connected.

If you prefer configuration files, the current Copilot harness uses the following in your personal `~/.copilot/mcp-config.json` (or workspace-root `.mcp.json` where supported). Merge this server into an existing configuration rather than replacing unrelated servers:

```json
{
  "mcpServers": {
    "hydracept": {
      "type": "http",
      "url": "https://api.hydracept.com/mcp/vscode",
      "tools": ["*"]
    }
  }
}
```

For editor-managed VS Code `.vscode/mcp.json` configurations, the equivalent example uses the `servers` key instead:

```json
{
  "servers": {
    "hydracept": {
      "type": "http",
      "url": "https://api.hydracept.com/mcp/vscode"
    }
  }
}
```

If sign-in or tool discovery fails, verify the exact URL (not `/mcp` or `/mcp/claude`), check the server status/output, and reconnect using the same Hydracept account. Your organization may restrict MCP access. See the [VS Code MCP setup guide](https://code.visualstudio.com/docs/agent-customization/mcp-servers) and [Hydracept VS Code setup](https://hydracept.com/vscode/).

### Tools exposed by the VS Code connector

| Tool | What it does |
|---|---|
| `hydracept_workspace_status` | Check authentication and workspace readiness |
| `hydracept_resolve_capability` | Resolve a natural-language intent |
| `hydracept_capabilities` | List, search, or describe capabilities |
| `hydracept_quote_capability` | Preview execution price without charging |
| `hydracept_run` | Run a supported capability |
| `hydracept_submit_job` | Submit a durable job |
| `hydracept_job_status` | Poll job progress |
| `hydracept_jobs_find` | Find earlier jobs |
| `hydracept_cancel_job` | Request cancellation |
| `hydracept_get_receipt` | Retrieve a job receipt |
| `hydracept_download_artifact` | Retrieve a job artifact |

This compact connector covers text, reasoning, translation, structured execution and domain capabilities. It does not perform image, video, audio or 3D generation. Execution may use your configured provider credentials or managed billing; obtain a quote first and approve paid work.

### How the registry entries differ

All surfaces share the Hydracept execution backend, but the remote MCP contracts differ, not just their IDE configuration.

| Registry entry / surface | Endpoint and authentication | Tool discovery |
|---|---|---|
| `com.hydracept/vscode` | `/mcp/vscode` · OAuth | Compact 11-tool lifecycle; `hydracept_*` names; directory-safe capabilities |
| `com.hydracept/hydracept` | `/mcp/claude` · OAuth; also offers PyPI stdio | Hosted directory-safe 21-tool surface, with additional specialist/provenance/project-operation tools and different discovery names |
| API-key hosted / full specialist surface | `/mcp` or `/mcp/full` · Hydracept API key | Broader catalog including image, audio, video and 3D; `/mcp/full` lists all specialists |

The VS Code surface has its own OAuth protected-resource identity and compact tool-discovery contract. Existing older VS Code tool names remain callable for compatibility, but new clients should use the 11 advertised tool names above. It is not a separate model or execution infrastructure. The general listing's PyPI stdio package and API-key hosted endpoint are different connection methods; neither is required for this VS Code setup.

Registry manifest: [`public/mcp-registry/vscode/server.json`](https://github.com/zencodeinc/hydracept-public/blob/main/public/mcp-registry/vscode/server.json).

## Connect an agent

| Host | How to connect |
|------|----------------|
| Claude (claude.ai directory) | [Hydracept in the Claude Directory](https://claude.ai/directory/49286001-5f9c-48ff-9edc-116aac81ef04) — hosted `https://api.hydracept.com/mcp/claude` with OAuth sign-in ([setup](https://hydracept.com/claude/)) |
| VS Code / GitHub Copilot | `com.hydracept/vscode` — `https://api.hydracept.com/mcp/vscode` with OAuth sign-in (see [VS Code / GitHub Copilot MCP](#vs-code--github-copilot-mcp-oauth) above) |
| ChatGPT / Codex | `https://api.hydracept.com/mcp/openai` with OAuth sign-in ([setup](https://hydracept.com/openai/)) |
| Antigravity | `https://api.hydracept.com/mcp/antigravity` with OAuth sign-in; until the marketplace listing is live, install from [`public/agents/antigravity`](https://github.com/zencodeinc/hydracept-public/tree/main/public/agents/antigravity) ([setup](https://hydracept.com/antigravity/)) |
| Cursor / Claude Code | stdio MCP or the plugin (see below) |
| Full hosted MCP (`com.hydracept/hydracept-full`) | `https://api.hydracept.com/mcp` with a bearer `HYDRACEPT_API_KEY`; includes image, audio, video, and 3D |

The OAuth connectors reject Hydracept API keys. Cursor / Grok Build marketplace listings are not live yet.

### MCP (Cursor & Claude Code)

In a project checkout, stdio MCP is the default after init:

```bash
python -m hydracept init --apply --yes --json   # binds MCP to workspace secrets; reload MCP if prompted
python -m hydracept mcp serve                   # stdio server
python -m hydracept agents install --auto       # Cursor / Claude Code plugin + hooks
```

- **Plugin & install links:** [hydracept.com/plugin](https://hydracept.com/plugin)
- **Hosted MCP (no repo checkout):** `https://api.hydracept.com/mcp` with bearer `HYDRACEPT_API_KEY`
- **General MCP Registry entry:** `com.hydracept/hydracept` uses OAuth at `https://api.hydracept.com/mcp/claude` and also offers PyPI stdio. The API-key endpoint above is not the registry remote.
- **Tool profile:** stdio lists all specialist tools (`full`, the default). Set `HYDRACEPT_MCP_TOOL_PROFILE=compact` (or `mcp serve --tool-profile compact`) for the eleven lifecycle tools when an agent only needs resolve → quote → run → receipt. Hosted `/mcp` defaults to compact; `/mcp/full` lists every specialist.

Do not paste workspace API keys into IDE plugin config when stdio bind is available. Full agent guide: [Coding Agents](https://docs.hydracept.com/agents/).

## Documentation

| Topic | Link |
|-------|------|
| Docs home | [docs.hydracept.com](https://docs.hydracept.com/) |
| Quick start (detailed) | [Quick Start](https://docs.hydracept.com/) |
| Capabilities & jobs | [Capabilities](https://docs.hydracept.com/capabilities/), [Jobs & receipts](https://docs.hydracept.com/jobs/) |
| Image production | [Image production](https://docs.hydracept.com/image-production/) |
| Unity | [Unity integration](https://docs.hydracept.com/unity-integration/) |
| BYOK & billing | [Connections / BYOK](https://docs.hydracept.com/connections/), [Billing](https://docs.hydracept.com/billing/) |
| LLM-oriented summary | [hydracept.com/llms.txt](https://hydracept.com/llms.txt) |
| Product manifest | [/.well-known/hydracept.json](https://hydracept.com/.well-known/hydracept.json) |

## Repository layout

- `clients/python` — PyPI package `hydracept` (CLI, SDK, local MCP)
- `clients/typescript` — npm `@hydracept/sdk`
- `clients/csharp` — NuGet `Hydracept.Client`
- `packages/unity` — Unity Editor package
- `public/docs` — source for [docs.hydracept.com](https://docs.hydracept.com/) (Quick Start content; this root README is the GitHub front door)

## Security

Report vulnerabilities privately to admin@hydracept.com — see [SECURITY.md](SECURITY.md).

## License

MIT — see [LICENSE](./LICENSE). Package metadata on PyPI, npm, and NuGet also lists MIT.
