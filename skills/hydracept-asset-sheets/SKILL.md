---
name: hydracept-asset-sheets
description: >
  Generate a cohesive sheet of related game assets (animation frames, icon packs, item
  families, VFX frames, UI glyphs) in one Hydracept job and slice it into individual
  transparent PNGs. Use when many small assets must share palette, lighting and scale.
---

# Cohesive asset sheets with Hydracept

Generate one composition that contains a whole set, then slice it into centered per-cell artifacts. Because every cell comes from a single generation, the set shares palette, lighting and scale in a way separate single-image calls rarely match.

Hydracept is an API and CLI, not an engine plugin. Download the sliced PNGs and import them into Unity, Godot, Unreal or your web build.

## When to use

- Sprite or animation frames, character poses, inventory icon packs, item families, prop packs, VFX frames, UI glyph sets.
- Small-format assets where cohesion across the set matters more than hero-resolution detail.

Use `hydracept-transparent-game-assets` for one standalone asset, and variants (`variantCount`) when you want alternative takes of the same prompt rather than a set.

| Use a sheet when | Use variants when |
| --- | --- |
| The set must look like one family | You will pick one winner and discard the rest |
| Many small assets from one generation | One chosen asset from several attempts |

## Setup

```bash
pip install -U hydracept
python -m hydracept init --apply --yes --json
python -m hydracept doctor
```

Use the stdio MCP server, the CLI or the HTTP API with a Hydracept key. The OAuth-only hosted directory connectors are text-focused and do not run image generation. Never paste keys into chat.

## Request

Capability: `image.generate.v1` with a `sheet` object. It is not a separate capability.

```json
{
  "context": { "productId": "my-game", "projectId": "<project id>", "environment": "development" },
  "input": {
    "prompt": "SNES-era pixel art knight sword swing animation",
    "requestTransparentOutput": true,
    "sheet": {
      "rows": 4,
      "columns": 4,
      "slice": true,
      "animation": { "facing": "right" },
      "labels": ["frame-01", "frame-02", "frame-03", "frame-04",
                 "frame-05", "frame-06", "frame-07", "frame-08",
                 "frame-09", "frame-10", "frame-11", "frame-12",
                 "frame-13", "frame-14", "frame-15", "frame-16"],
      "normalize": { "width": 256, "height": 256, "center": true }
    }
  },
  "execution": { "executionPreference": "automatic" },
  "idempotencyKey": "sword-swing-sheet-1"
}
```

Submit to `POST /v1/capabilities/image.generate.v1/jobs`.

## Sheet options

- `sheet.rows` and `sheet.columns`: the grid.
- `sheet.slice`: must be `true` to get individual frames back.
- `sheet.animation`: subtle frame-to-frame motion with a locked facing direction; use it when frame order matters.
- `sheet.labels`: names for cells in the API response only. They are never sent to the provider and never drawn on the image.
- `sheet.normalize`: per-cell output size (`width`, `height`) and `center`, which trims and centers each cell. `center` does not switch the slicer to blob detection.
- `requestTransparentOutput: true` for game-ready alpha frames.
- `variantCount` must be `1` when slicing is on.

Hydracept mattes the chroma plate, grid-slices (with a blob fallback if the layout is skewed), centers each cell and returns each one as its own artifact.

## Sizing

Size by either axis; you do not need both.

- Cell size: `sheet.normalize.width/height`. The canvas is cell x columns by cell x rows.
- Canvas size: `width`/`height`. Each cell is canvas / columns by canvas / rows.
- If you give both they must agree or the request is rejected.

The resulting canvas must meet the model's minimum, which is data-driven: read `canvasFloor` and `sheetSlicing` from `GET /v1/capabilities/image.generate.v1`. On the default image model edges are multiples of 16 and the minimum square canvas is 816 x 816. There is no per-slice pixel floor, so any rows x columns that fits a legal canvas slices cleanly (for example 2x2 with normalize 408x408, or 4x4 on a 1024x1024 canvas).

## Workflow

1. Define the family: style, count, palette, intended in-game use. Write one prompt for the whole set.
2. Pick rows, columns and a canvas that meets the model minimum.
3. Submit one sheet job with `slice: true` and `requestTransparentOutput: true`.
4. Poll `GET /v1/jobs/{jobId}` until `succeeded`. Every cell is its own artifact with `label`, `filename` and `sliceCellId`.
5. Download each artifact (`GET /v1/jobs/{jobId}/artifacts/{artifactId}`) and run `python -m hydracept verify <png> --json` on the frames you ship. Check `transparencyReport.verdict`, not a preview.
6. Prefer one cohesive sheet over many unrelated single-image jobs. Keep the job receipt for cost and provenance.

## Docs

- https://docs.hydracept.com/image-production/
