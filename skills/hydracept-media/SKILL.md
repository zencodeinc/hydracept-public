---
name: hydracept-media
description: >
  Produce media assets through Hydracept — video from a prompt or still image,
  voiceover, music, sound effects, transcription, and 3D meshes — as durable,
  receipted jobs instead of one-off provider SDK calls.
---

# Hydracept Media

Task-oriented routing for media requests. Pick the capability from the artifact the
user wants, not from a provider name. Every route below is a durable job with a
retained artifact and a receipt.

## Route the request

| User asks for | Capability | Required input | Output |
| --- | --- | --- | --- |
| Short video, animatic, animated still | `video.generate.v1` | `prompt` (optionally `sourceImage`) | MP4 |
| Voiceover, narration, TTS | `audio.voice.generate.v1` | `text` | OGG audio |
| Incremental spoken delivery | `audio.voice.speak.v1` | `text` | OGG audio |
| Music bed, loop, jingle | `audio.music.generate.v1` | `prompt` | OGG audio |
| Sound effect, UI blip, impact | `audio.sfx.generate.v1` | `prompt` | OGG audio |
| Transcribe a clip | `audio.transcribe.v1` | `audio` (base64 or payload ref) | transcript |
| 3D mesh from views | `model.generate.3d.v1` | `inputArtifactIds` (1–4) | GLB |
| 3D mesh from one concept image | `model.generate.3d.from-image.v1` | `baseArtifactId` | GLB + turnaround |

Resolve when the request is ambiguous (`python -m hydracept capabilities find "<words>"`
or MCP `resolve_capability`). Do not guess a key from this table when the user's words
clearly name a different artifact.

## Run it

```bash
python -m hydracept run video.generate.v1 --prompt "Slow dolly across a foggy harbor at dawn" --json
python -m hydracept run audio.voice.generate.v1 --prompt "Narration text here" --json
python -m hydracept run audio.music.generate.v1 --prompt "Calm 8-bit menu loop, 30 seconds" --json
python -m hydracept run audio.sfx.generate.v1 --prompt "Short metallic UI confirm" --json
python -m hydracept run model.generate.3d.from-image.v1 --input-file request.json --json
```

`run` composes workspace bootstrap, admits the job, waits, and persists the artifact.
For a long render, use `--no-wait` and poll `hydracept_job_status` / `GET /v1/jobs/{jobId}`.
Do not cancel a job just to stop waiting locally.

When `execution.managedInferenceAvailable` is true, do not ask the user for a provider
API key. Quote first only when the user asks about cost: `hydracept_quote_capability`
(`POST /capabilities/{key}/quote`). Do not attach a stale `execution.quoteId`; pricing
is sealed at admission.

## Field notes that change the result

- **Video**: `sourceImage` animates exactly one still as the opening frame. Use
  `referenceArtifactIds` for previously generated artifacts; `startFrameArtifactId` /
  `endFrameArtifactId` pin endpoints. `aspectRatio` and `durationSeconds` are the usual
  levers.
- **Voice**: omit `voiceId` for the managed default. List selectable voices with
  `GET /v1/capabilities/audio.voice.generate.v1/voices`. `audio.voice.speak.v1` is for
  incremental delivery; use `audio.voice.generate.v1` when a retained file is enough.
- **Music / SFX**: `durationMs` controls length; `loop` is for seamless SFX loops;
  `forceInstrumental` removes vocals from music. Output is OGG unless
  `outputFormatPreference` requests another supported format.
- **Transcription**: `audio` is base64 or a payload reference, `mediaType` defaults to
  `audio/webm`, and `language` is an optional hint. Transcription is transient unless
  retention is explicitly authorized.
- **3D**: `model.generate.3d.v1` needs existing image artifacts, so generate views first
  with `image.generate.v1`. `model.generate.3d.from-image.v1` takes one
  `baseArtifactId` and can require turnaround approval before meshing.

## Verify before reporting success

- Wait for `succeeded`; a submitted job is not a finished asset.
- Download the artifact and confirm its media type matches the request
  (`video/mp4`, `audio/ogg`, `model/gltf-binary`).
- Keep the receipt with the artifact for cost and provenance review.
- For 3D, report the GLB path; turnaround images are intermediate review material.
- Do not describe audio or video content you have not received an artifact for.
