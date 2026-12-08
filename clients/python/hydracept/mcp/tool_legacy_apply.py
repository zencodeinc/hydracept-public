"""Public-client copy of hydracept_contracts.mcp_tool_legacy_apply."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from mcp.server.mcpserver.server import MCPServer

from hydracept.mcp.tool_legacy_aliases import (
    MCP_TOOL_LEGACY_CALL_ALIASES,
    MCP_TOOL_LEGACY_FULL_SURFACE_ALIASES,
    MCP_TOOL_LEGACY_UNAVAILABLE_ON_COMPACT,
)
from hydracept.mcp.tool_profiles import (
    MCP_TOOL_PROFILE_COMPACT,
    MCP_TOOL_PROFILE_FULL,
    normalize_mcp_tool_profile,
    resolve_mcp_tool_profile,
)
from hydracept.mcp.tool_surface_names import full_surface_canonical_call_aliases


def _call_aliases_for_profile(profile: str) -> dict[str, str]:
    normalized = normalize_mcp_tool_profile(profile)
    if normalized == MCP_TOOL_PROFILE_FULL:
        return full_surface_canonical_call_aliases()
    if normalized == MCP_TOOL_PROFILE_COMPACT:
        return dict(MCP_TOOL_LEGACY_CALL_ALIASES)
    raise ValueError(f"unknown MCP profile {profile!r}")


def _unavailable_tool_payload(name: str, hint: Mapping[str, str]) -> dict[str, Any]:
    use_tool = str(hint.get("useTool") or "").strip()
    use_surface = str(hint.get("useSurface") or "").strip() or "full"
    message = str(hint.get("message") or "").strip() or (
        f"{name} is not available on this MCP surface. Use {use_tool} on the {use_surface} surface."
    )
    return {
        "error": True,
        "code": "TOOL_NOT_ON_SURFACE",
        "tool": name,
        "useTool": use_tool,
        "useSurface": use_surface,
        "message": message,
    }


def restrict_mcp_tools_list(server: MCPServer, allowed_names: frozenset[str] | set[str]) -> None:
    allowed = frozenset(str(name) for name in allowed_names)
    manager = server._tool_manager
    original_list = manager.list_tools

    def list_tools_filtered() -> list[Any]:
        return [tool for tool in original_list() if tool.name in allowed]

    manager.list_tools = list_tools_filtered  # type: ignore[method-assign]


def install_mcp_tool_legacy_call_aliases(
    server: MCPServer,
    *,
    profile: str | None = None,
    aliases: Mapping[str, str] | None = None,
    unavailable: Mapping[str, Mapping[str, str]] | None = None,
) -> None:
    resolved = normalize_mcp_tool_profile(profile if profile is not None else resolve_mcp_tool_profile())
    resolved_aliases = dict(aliases) if aliases is not None else _call_aliases_for_profile(resolved)
    tools_map = getattr(server._tool_manager, "_tools", {})
    registered = set(tools_map.keys()) if isinstance(tools_map, dict) else set()

    unavailable_hints: dict[str, Mapping[str, str]] = {}
    if unavailable is not None:
        unavailable_hints = {str(k): dict(v) for k, v in unavailable.items()}
    elif resolved == MCP_TOOL_PROFILE_COMPACT and aliases is None:
        unavailable_hints = {
            name: hint
            for name, hint in MCP_TOOL_LEGACY_UNAVAILABLE_ON_COMPACT.items()
            if MCP_TOOL_LEGACY_FULL_SURFACE_ALIASES.get(name) not in registered
        }

    effective_aliases: dict[str, str] = {}
    for legacy, canonical in resolved_aliases.items():
        if canonical in registered:
            effective_aliases[str(legacy)] = str(canonical)
        elif str(legacy) in registered:
            effective_aliases[str(legacy)] = str(legacy)
        elif str(legacy) in unavailable_hints:
            continue
        elif str(legacy) in MCP_TOOL_LEGACY_UNAVAILABLE_ON_COMPACT:
            unavailable_hints[str(legacy)] = MCP_TOOL_LEGACY_UNAVAILABLE_ON_COMPACT[str(legacy)]
        else:
            continue

    if not effective_aliases and not unavailable_hints:
        return

    manager = server._tool_manager
    original = manager.call_tool

    async def call_tool_with_aliases(
        name: str,
        arguments: dict[str, Any],
        context: Any,
        convert_result: bool = False,
    ) -> Any:
        if name in unavailable_hints and name not in effective_aliases:
            return _unavailable_tool_payload(name, unavailable_hints[name])
        canonical = effective_aliases.get(name, name)
        if canonical not in registered and name in unavailable_hints:
            return _unavailable_tool_payload(name, unavailable_hints[name])
        return await original(canonical, arguments, context, convert_result=convert_result)

    manager.call_tool = call_tool_with_aliases  # type: ignore[method-assign]
