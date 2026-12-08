"""Capability input overflow contract.

Hydracept never silently truncates semantic user input to satisfy a provider
limit. Callers discover the effective limit and overflow policy on the
capability descriptor; admission rejects overflow before quote, reservation,
or provider submission.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field, model_serializer

from hydracept_contracts.errors import HydraceptErrorCode
from hydracept_contracts.prompt_delivery import PromptPayloadOverflow
from hydracept_contracts.token_estimate import approximate_token_count

__all__ = [
    "ConstraintMeasurement",
    "FieldInputConstraint",
    "ModelFieldConstraint",
    "OverflowPolicy",
    "PromptTooLongError",
    "constraints_from_schema",
    "enforce_input_constraints",
]

_ = HydraceptErrorCode  # re-exported for callers that built 422 bodies from it


def _registry_prompt_limits(
    provider_id: str,
    *,
    fallback: dict[str, int],
    field: str = "prompt",
) -> dict[str, int]:
    """Registry-declared ceilings, overlaid on the published fallback envelope."""
    from hydracept_contracts.model_registry import prompt_character_limits

    declared = prompt_character_limits(provider_id)
    merged = dict(fallback)
    if declared:
        merged.update({model: limit for model, limit in declared.items() if limit})
    return merged


def resolve_recipe_prompt_budget(
    provider_id: str,
    fallback: int,
    *,
    field: str = "prompt",
) -> int:
    """The provider's lowest declared prompt ceiling, for recipe assembly.

    A recipe composes text before a model is chosen, so it must fit whatever
    model the route may pick. The floor across the provider's declared rows is
    therefore the safe target, and it comes from the registry rather than a
    literal here. ``fallback`` is used only when the registry declares nothing.
    """
    declared = [
        limit
        for limit in _registry_prompt_limits(provider_id, fallback={}, field=field).values()
        if limit
    ]
    if declared:
        return min(declared)
    return int(fallback)

#: Provider defaults published on the capability schema when the registry
#: records no verified number. These are envelopes for discovery only; the
#: enforced per-model number always comes from ``data/model_registry.yaml``
#: through ``prompt_character_limit``.
TTS_DEFAULT_CHARACTER_LIMIT = 10_000
TTS_MODEL_CHARACTER_LIMITS: dict[str, int] = _registry_prompt_limits(
    "elevenlabs-tts",
    fallback={
        "eleven_multilingual_v2": 10_000,
        "eleven_v4_turbo": 40_000,
        "eleven_turbo_v2_5": 40_000,
        "eleven_flash_v2_5": 40_000,
    },
    field="text",
)
# Downstream image prompt caps (OpenAI Images / Gemini / fal).
IMAGE_DEFAULT_CHARACTER_LIMIT = 32_000
IMAGE_MODEL_CHARACTER_LIMITS: dict[str, int] = _registry_prompt_limits(
    "openai-image",
    fallback={
        "gpt-image-2": 32_000,
        "gpt-image-2.6-sunburst": 32_000,
        "gpt-image-2.6-flare": 32_000,
        "gpt-image-2.5-flare": 32_000,
        "gpt-image-2.5-sunburst": 32_000,
    },
)
MESH_TEXTURE_PROMPT_MAX = 800
SFX_PROMPT_CHARACTER_LIMIT = 450
#: Per-image negative-prompt ceiling (a provider control, not the main prompt).
NEGATIVE_PROMPT_CHARACTER_LIMIT = 2000
# Downstream ElevenLabs /v1/music prompt cap (every Compose music model).
MUSIC_PROMPT_CHARACTER_LIMIT = 4_100
MUSIC_PROVIDER_CHARACTER_LIMIT = MUSIC_PROMPT_CHARACTER_LIMIT


class OverflowPolicy(StrEnum):
    """What Hydracept does when a field exceeds its measured maximum."""

    REJECT = "reject"
    CHUNK = "chunk"
    PRUNE = "prune"


class ConstraintMeasurement(StrEnum):
    CHARACTERS = "characters"
    TOKENS = "tokens"


class ModelFieldConstraint(BaseModel):
    """Per-model overlay on a field constraint."""

    max: int | None = None
    overflow: OverflowPolicy | None = None

    model_config = {"populate_by_name": True}


class FieldInputConstraint(BaseModel):
    """Normative limit for one capability input field."""

    measurement: ConstraintMeasurement = ConstraintMeasurement.CHARACTERS
    max: int | None = None
    overflow: OverflowPolicy = OverflowPolicy.REJECT
    semantic: bool = True
    by_model: dict[str, ModelFieldConstraint] = Field(default_factory=dict, alias="byModel")

    model_config = {"populate_by_name": True}

    @model_serializer(mode="wrap")
    def _omit_empty(self, serializer):  # noqa: ANN001
        data = serializer(self)
        if not data.get("byModel"):
            data.pop("byModel", None)
        if data.get("max") is None:
            data.pop("max", None)
        return data

    def resolve(self, model_id: str | None) -> tuple[int | None, OverflowPolicy]:
        """Return (max, overflow) for the selected model, else the field default."""
        if model_id and model_id in self.by_model:
            overlay = self.by_model[model_id]
            maximum = overlay.max if overlay.max is not None else self.max
            overflow = overlay.overflow if overlay.overflow is not None else self.overflow
            return maximum, overflow
        return self.max, self.overflow


class PromptTooLongError(PromptPayloadOverflow):
    """Semantic input exceeded a character (or token) contract.

    An alias of :class:`PromptPayloadOverflow` so admission, adapter, and recipe
    overflow all raise one type and publish one 422 body. ``actual``/``maximum``
    and ``measured``/``permitted`` are the same numbers; ``overflow`` and
    ``policy`` are the same decision.
    """

    def __init__(
        self,
        *,
        field: str,
        actual: int,
        maximum: int,
        capability_key: str | None = None,
        provider: str | None = None,
        measurement: ConstraintMeasurement = ConstraintMeasurement.CHARACTERS,
        overflow: OverflowPolicy = OverflowPolicy.REJECT,
        model_id: str | None = None,
    ) -> None:
        super().__init__(
            measured=actual,
            permitted=maximum,
            field=field,
            capability_key=capability_key,
            provider=provider,
            model_id=model_id,
            policy=overflow.value,
            measurement=measurement.value,
        )
        self.actual = self.measured
        self.maximum = self.permitted
        self.overflow = (
            overflow if isinstance(overflow, OverflowPolicy) else OverflowPolicy(overflow)
        )

    @property
    def measurement_enum(self) -> ConstraintMeasurement:
        return ConstraintMeasurement(self.measurement)

    def to_detail(self) -> dict[str, Any]:
        detail = super().to_detail()
        detail["actualCharacters" if self.measurement == "characters" else "actualTokens"] = (
            self.measured
        )
        detail["maxCharacters" if self.measurement == "characters" else "maxTokens"] = (
            self.permitted
        )
        detail.pop(
            "actualCharacters" if self.measurement != "characters" else "actualTokens", None
        )
        detail.pop("maxCharacters" if self.measurement != "characters" else "maxTokens", None)
        return detail


def constraints_from_schema(schema: dict[str, Any] | None) -> dict[str, FieldInputConstraint]:
    """Derive character/reject constraints from JSON Schema string maxLength."""
    if not schema:
        return {}
    properties = schema.get("properties")
    if not isinstance(properties, dict):
        return {}
    out: dict[str, FieldInputConstraint] = {}
    for name, spec in properties.items():
        if not isinstance(spec, dict):
            continue
        if spec.get("type") == "string" and isinstance(spec.get("maxLength"), int):
            out[str(name)] = FieldInputConstraint(
                measurement=ConstraintMeasurement.CHARACTERS,
                max=int(spec["maxLength"]),
                overflow=OverflowPolicy.REJECT,
            )
    return out


def merge_constraints(
    base: dict[str, FieldInputConstraint],
    overlay: dict[str, FieldInputConstraint] | None,
) -> dict[str, FieldInputConstraint]:
    merged = dict(base)
    if overlay:
        merged.update(overlay)
    return merged


def lookup_input_strings(input_data: dict[str, Any] | None, field: str) -> list[tuple[str, str]]:
    """Return (json-pointer-ish field, string value) for a constraint field path."""
    if not input_data:
        return []
    if field == "messages":
        found: list[tuple[str, str]] = []
        messages = input_data.get("messages")
        if not isinstance(messages, list):
            return found
        for index, message in enumerate(messages):
            if isinstance(message, dict) and isinstance(message.get("content"), str):
                found.append((f"input.messages[{index}].content", message["content"]))
        return found
    current: Any = input_data
    for part in field.split("."):
        if not isinstance(current, dict):
            return []
        current = current.get(part)
    if isinstance(current, str):
        return [(f"input.{field}", current)]
    return []


def selected_model_id(input_data: dict[str, Any] | None) -> str | None:
    if not input_data:
        return None
    for key in ("modelId", "model"):
        value = input_data.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def enforce_input_constraints(
    constraints: dict[str, FieldInputConstraint] | None,
    input_data: dict[str, Any] | None,
    *,
    capability_key: str | None = None,
    provider: str | None = None,
    model_id: str | None = None,
) -> None:
    """Reject semantic overflow. Chunk/prune are recorded on the descriptor;
    until orchestration implements them, overflow still fails closed at `max`.
    """
    if not constraints:
        return
    resolved_model = model_id or selected_model_id(input_data)
    for field, constraint in constraints.items():
        maximum, overflow = constraint.resolve(resolved_model)
        if maximum is None:
            continue
        if constraint.measurement == ConstraintMeasurement.TOKENS:
            if overflow == OverflowPolicy.PRUNE and not constraint.semantic:
                continue
            for pointer, value in lookup_input_strings(input_data, field):
                actual = approximate_token_count(value)
                if actual > maximum:
                    raise PromptTooLongError(
                        field=pointer,
                        actual=actual,
                        maximum=maximum,
                        capability_key=capability_key,
                        provider=provider,
                        measurement=constraint.measurement,
                        overflow=overflow,
                        model_id=resolved_model,
                    )
            continue
        if constraint.measurement != ConstraintMeasurement.CHARACTERS:
            # Other measurements are not enforced at the HTTP boundary yet.
            continue
        if overflow == OverflowPolicy.PRUNE and not constraint.semantic:
            continue
        for pointer, value in lookup_input_strings(input_data, field):
            actual = len(value)
            if actual > maximum:
                raise PromptTooLongError(
                    field=pointer,
                    actual=actual,
                    maximum=maximum,
                    capability_key=capability_key,
                    provider=provider,
                    measurement=constraint.measurement,
                    overflow=overflow,
                    model_id=resolved_model,
                )
