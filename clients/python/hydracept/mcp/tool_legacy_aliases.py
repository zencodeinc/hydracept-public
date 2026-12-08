"""Public-client copy of hydracept_contracts.mcp_tool_legacy_aliases."""

from __future__ import annotations

from typing import Final

# Compact-safe aliases: target is always on the compact allowlist.
MCP_TOOL_LEGACY_CALL_ALIASES: Final[dict[str, str]] = {
    "resolve_capability": "hydracept_resolve_capability",
    "hydracept_status": "hydracept_workspace_status",
}

MCP_TOOL_LEGACY_FULL_SURFACE_ALIASES: Final[dict[str, str]] = {
    "request_capability_quote": "hydracept_request_capability_quote",
    "get_capability_request_quote": "hydracept_get_capability_request_quote",
}

MCP_TOOL_LEGACY_UNAVAILABLE_ON_COMPACT: Final[dict[str, dict[str, str]]] = {
    "request_capability_quote": {
        "useTool": "hydracept_request_capability_quote",
        "useSurface": "full",
        "message": (
            "request_capability_quote is not on the compact MCP surface. "
            "Use hydracept_quote_capability for an execution price preview, or "
            "hydracept_request_capability_quote on POST /mcp/full for a human-paid "
            "commission request."
        ),
    },
    "get_capability_request_quote": {
        "useTool": "hydracept_get_capability_request_quote",
        "useSurface": "full",
        "message": (
            "get_capability_request_quote is not on the compact MCP surface. "
            "Use hydracept_get_capability_request_quote on POST /mcp/full to read a "
            "commission quote."
        ),
    },
}

VSCODE_DIRECTORY_COMPAT_CALL_NAMES: Final[tuple[str, ...]] = (
    "get_capability_request_quote",
    "request_capability_quote",
    "hydracept_invoke",
    "hydracept_job_inspect",
    "hydracept_lockfile_emit",
    "hydracept_manifest_create",
    "hydracept_manifest_verify",
    "hydracept_verify_lockfile",
    "hydracept_project_get_operation",
    "hydracept_project_request_operation",
    "resolve_capability",
    "hydracept_status",
)

MCP_TOOL_LEGACY_CALL_ALIAS_NAMES: Final[tuple[str, ...]] = tuple(
    sorted(
        set(MCP_TOOL_LEGACY_CALL_ALIASES)
        | set(MCP_TOOL_LEGACY_FULL_SURFACE_ALIASES)
    )
)


def vscode_directory_compat_call_aliases() -> dict[str, str]:
    return {
        **MCP_TOOL_LEGACY_CALL_ALIASES,
        **MCP_TOOL_LEGACY_FULL_SURFACE_ALIASES,
    }
