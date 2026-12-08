# Security policy

## Reporting a vulnerability

Email **admin@hydracept.com** with a description of the issue, the affected surface
(API, hosted MCP endpoint, Python/TypeScript/.NET client, Unity package, or website),
and steps to reproduce. Please do not open a public GitHub issue for a suspected
vulnerability, and do not include live API keys or other secrets in the report.

We aim to acknowledge reports within 3 business days and to keep you informed while
we investigate and fix the issue. Please give us a reasonable chance to release a fix
before disclosing the issue publicly.

## Scope

- `https://api.hydracept.com`, including the hosted MCP endpoints (`/mcp`, `/mcp/claude`,
  `/mcp/vscode`, `/mcp/openai`, `/mcp/antigravity`)
- `https://hydracept.com`, `https://app.hydracept.com`, `https://docs.hydracept.com`
- The public clients and packages in this repository (PyPI `hydracept`, npm `@hydracept/sdk`,
  NuGet `Hydracept.Client`, `com.hydracept.unity`)

Testing must not access other customers' data, run paid jobs on accounts you do not own,
or degrade the service for others.

## Supported versions

Security fixes land in the latest published release of each client. Upgrade with
`pip install -U hydracept` (or your package manager's equivalent).
