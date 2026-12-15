---
name: hydracept-transparent-game-assets
description: >
  Generate transparent PNG game assets (sprites, icons, props, UI glyphs) for Unity, Godot,
  Unreal, or web pipelines with Hydracept image.generate.v1, then verify the alpha from the
  file bytes. Use when a game or app needs cut-out art with no background.
---

# Transparent game assets with Hydracept

Produce cut-out PNGs (alpha channel, no background plate) for a game or web pipeline, and prove the alpha is correct instead of trusting a preview.

Hydracept is an API and CLI. It is **not** a Unity, Godot or Unreal plugin: generate the asset with Hydracept, then import the downloaded PNG into your engine like any other texture.

## When to use

- A sprite, icon, prop, item, VFX frame or UI glyph that must have a transparent background.
- You want several takes to choose from, or a receipt with cost and provenance for the asset.

For a **family** of matching assets (an icon pack, an animation, a set of poses) use the `hydracept-asset-sheets` skill instead; a single prompt per asset drifts in style.

## Setup (once per workspace)

```bash
pip install -U hydracept
python -m hydracept init --apply --yes --json
python -m hydracept doctor
```

The hosted OAuth-only connectors (for example `https://api.hydracept.com/mcp/claude`) are text-focused directory surfaces. For image generation use the stdio MCP server bound by `init` (`python -m hydracept mcp serve`), the CLI, or the HTTP API with a Hydracept API key.

Never paste provider or Hydracept keys into chat. If `execution.managedInferenceAvailable` is true you do not need a provider key to start; for ongoing production use, connect your own provider key (BYOK) through the activation form or the Connections docs.

## Request

Capability: `image.generate.v1`. The one switch that matters is `requestTransparentOutput: true`.

```bash
python -m hydracept run image.generate.v1 --prompt "pixel art healing potion icon, isolated"
```

As a durable job over HTTP (`POST /v1/capabilities/image.generate.v1/jobs`):

```json
{
  "context": { "productId": "my-game", "projectId": "<project id>", "environment": "development" },
  "input": {
    "prompt": "pixel art healing potion icon, isolated",
    "requestTransparentOutput": true,
    "variantCount": 3
  },
  "execution": { "executionPreference": "automatic" },
  "idempotencyKey": "potion-icon-1"
}
```

Rules that avoid wasted runs:

- Set `requestTransparentOutput: true`. Do **not** ask for a chroma-key plate, magenta field or "transparent background" in the prompt text instead.
- Do not set `transparencyMethod`. Hydracept uses native alpha on models that have it (all GPT Image 2, 2.5 and 2.6 models) and matte normalization only on models without it. A client `transparencyMethod: "matte-v9"` is ignored on native-alpha models.
- `transparentRegions` defaults to `borderConnected` (unused canvas connected to the frame edge becomes transparent), which is right for isolated sprites and icons. Use `borderConnectedAndEnclosed` only for full-bleed plates with interior openings such as windows; `keyColor` applies to the matte path only.
- `variantCount` is 2 to 4 for alternative takes of one asset; it must be `1` if you also slice a sheet.
- Width and height snap up to multiples of 16.
- Opaque jobs (`requestTransparentOutput: false`) fill the canvas. Do not re-key the returned PNG.

## Verify the alpha from bytes

**Never judge transparency from a chat thumbnail, IDE preview, vision description or a generic image read.** Viewers composite transparent pixels onto black or white and a model can describe that as a solid background that is not in the file.

```bash
python -m hydracept verify path/to/asset.png --json
```

- `transparencyReport.verdict == "valid_transparent_sprite"` means the decoded PNG passed Hydracept's alpha, isolation and leftover-chroma checks.
- Do not replace that verdict with a shortcut such as transparent-pixel ratio or corner count alone.
- Do not regenerate an asset only because a preview looks black or white when the report passes.
- Judge composition and style by eye, and alpha correctness by the report.

## Workflow

1. State the asset in game terms (subject, art style, camera, size), not provider terms.
2. Optionally quote first (`hydracept_quote_capability` or `POST /v1/capabilities/image.generate.v1/quote`). Do not reuse a stale `execution.quoteId`; omit it and let admission seal the price.
3. Submit the job with `requestTransparentOutput: true` (and `variantCount` 2 to 4 if choosing between takes).
4. Poll until `succeeded`, then download each artifact (`GET /v1/jobs/{jobId}/artifacts/{artifactId}`).
5. Run `python -m hydracept verify <png> --json` on the file you intend to ship.
6. Import the PNG into Unity, Godot, Unreal or the web build. Keep the receipt (`GET /v1/jobs/{jobId}/receipt`) for cost and provenance.

## Docs

- https://docs.hydracept.com/image-production/
- https://docs.hydracept.com/connections/
