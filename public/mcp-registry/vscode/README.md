# Hydracept for VS Code / GitHub Copilot

Registry name: `com.hydracept/vscode`. Remote Streamable HTTP endpoint: `https://api.hydracept.com/mcp/vscode`.

This connector uses OAuth (dynamic client registration and PKCE S256); no API key or static Authorization header. It advertises 11 compact lifecycle tools for text, reasoning, translation, structured execution, domains, quotes, durable jobs and receipts. It does not generate images, video, audio or 3D.

## First connection

In VS Code with Copilot enabled, run **MCP: Add Server**, choose HTTP, enter the endpoint above, name the server `hydracept`, and select the desired configuration destination. Start or enable the server, follow the browser sign-in using your Hydracept account, authorize the connection, and return to Copilot Chat. Ask:

> Use Hydracept's hydracept_capabilities tool with query set to "translate a short paragraph into French". Show me the matching capability. Do not execute a job.

This is a read-only discovery call, not a billable generation. Approve the tool call if prompted. The [main README](../../../README.md#vs-code--github-copilot-mcp-oauth) contains copy-paste configurations, the complete tool list and troubleshooting.

## Why a separate entry?

The general registry entry `com.hydracept/hydracept` advertises `https://api.hydracept.com/mcp/claude` (OAuth, 21 directory-safe tools including additional specialists), plus a PyPI stdio package. The VS Code connector instead exposes the compact 11-tool discovery contract under its own OAuth protected-resource identity. Both use the same execution backend; their MCP discovery and connection contracts differ. The broader API-key surface at `/mcp` or `/mcp/full` is neither of these OAuth endpoints.

See [setup](https://hydracept.com/vscode/) and [the general registry manifest](../server.json).
