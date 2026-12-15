# Hydracept for Antigravity

Hydracept runs AI work as quoted, durable jobs and gives every job a sealed receipt. This
plugin connects Antigravity to the Hydracept connector over remote Streamable HTTP with
**OAuth browser sign-in**. It bundles the MCP server, two skills and one always-on rule.

## Install

From the Antigravity Marketplace, once listed: open **Customizations → Marketplace**,
install **Hydracept**, and sign in to Hydracept in the browser when Antigravity asks.

From GitHub, available now:

```bash
agy plugin install https://github.com/zencodeinc/hydracept-public/tree/main/public/agents/antigravity
agy plugin list
```

The plugin installs enabled. When the Hydracept server needs you to sign in, open
`/plugin`, expand **hydracept** under **Installed**, and choose **Sign in**. Choose
**Allow** on the Hydracept page.

## What you can ask for

- Text, reasoning, structured (JSON, ranking, verdicts), classification and translation work.
- Domain capabilities (registrar operations, not AI). The rule bundled with the plugin makes the agent confirm the name, action and price with you before it runs one.
- A price quote before any spend, durable jobs you can poll or cancel, and a sealed receipt that records the provider and model that ran.

Starter prompts:

- "Check Hydracept status for my workspace"
- "Find a Hydracept capability for translating short product copy and show me a quote"
- "Run a quoted Hydracept job to extract fields from this text, then show the receipt"

## Skills

| Skill | Use it to |
| --- | --- |
| `hydracept-quote-and-run` | Find a capability, quote it, run it and read the receipt |
| `hydracept-jobs-and-receipts` | Find, inspect, cancel and audit earlier jobs |

## AI model providers

Hydracept is operated by Zencode Consulting Inc. When you run a text, reasoning,
structured, classification or translation capability, Hydracept sends your request to a
third-party AI model, and that model writes the result. OpenAI is the default. Anthropic,
Google, DeepSeek, Mistral AI, xAI and Xiaomi are fallbacks. Z.AI and Meta models run only
when you pin them. If you connect your own provider key (BYOK), your request goes to the
provider that issued that key. Domain jobs are registrar operations and use no AI model.
Each job's receipt records the provider and model that ran.

## Authentication and data

- OAuth 2.0 authorization code with PKCE (S256) and dynamic client registration. The plugin contains no API key, client secret or token.
- The endpoint `https://api.hydracept.com/mcp/antigravity` rejects API keys. Do not paste a Hydracept API key anywhere.
- The plugin has no hooks and no scripts. It installs no binaries and sends nothing until you call a tool.

## Scope

This connector does **not** generate images, video, audio or 3D, and it does not transfer
money. The full hosted catalog at `https://api.hydracept.com/mcp` is a separate API-key
surface and is not part of this plugin.

## Manual MCP config

```json
{
  "mcpServers": {
    "hydracept": {
      "url": "https://api.hydracept.com/mcp/antigravity"
    }
  }
}
```

## Links

- Product page: https://hydracept.com/antigravity/
- Privacy: https://hydracept.com/privacy.html
- Terms: https://hydracept.com/terms.html
- Support: support@hydracept.com

A Zencode product · © Zencode Consulting Inc.
