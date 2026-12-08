"""Prefer the in-repo hydracept package; enforce hermetic tests (no prod network)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

_CLIENTS_PYTHON = str(Path(__file__).resolve().parents[1])
if _CLIENTS_PYTHON not in sys.path:
    sys.path.insert(0, _CLIENTS_PYTHON)

# clients/python/tests/conftest.py -> parents[3] is the repository root.
_REPO_ROOT = Path(__file__).resolve().parents[3]
_API_TESTS = _REPO_ROOT / "apps" / "api" / "tests"
_GUARD = _API_TESTS / "network_guard_bootstrap.py"
if not _GUARD.is_file():
    raise ImportError(
        "HYDRACEPT_TESTS_SOCKET_GUARD requires "
        f"{_GUARD}; refusing to run clients/python tests without it"
    )
if str(_API_TESTS) not in sys.path:
    sys.path.insert(0, str(_API_TESTS))

os.environ["HYDRACEPT_TESTS_SOCKET_GUARD"] = "1"

from network_guard_bootstrap import install_socket_guard  # noqa: E402

install_socket_guard()
if not getattr(__import__("socket").socket.connect, "__hydracept_guard__", False):
    raise RuntimeError("socket guard failed to install; refusing to continue")


import pytest  # noqa: E402

# Host credentials and endpoints a developer machine or the smoke-host runner may
# export. Tests that need one set it explicitly with monkeypatch.
_HOST_ENV_TO_CLEAR = (
    "HYDRACEPT_API_KEY",
    "HYDRACEPT_TOKEN",
    "HYDRACEPT_API_URL",
    "HYDRACEPT_APP_URL",
    "HYDRACEPT_WORKSPACE",
    "HYDRACEPT_PROJECT",
    "HYDRACEPT_PROJECT_ID",
    "HYDRACEPT_PROJECT_NAME",
    "HYDRACEPT_ENVIRONMENT",
    "HYDRACEPT_OPENAI_API_KEY",
    "HYDRACEPT_ANTHROPIC_API_KEY",
    "HYDRACEPT_ELEVENLABS_API_KEY",
    "HYDRACEPT_MESHY_API_KEY",
    "HYDRACEPT_DEPLOY_SMOKE_API_KEY",
)


@pytest.fixture(autouse=True)
def _isolated_home(tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch):
    """Never read the real ~/.hydracept session or host credentials.

    hydracept-ci 45765754737: the smoke-host runner has a real ~/.hydracept/session.json,
    so fetch_session_context() tried https://app.hydracept.com and the socket guard
    failed two tests. Every test gets an empty HOME instead.
    """
    home = tmp_path_factory.mktemp("home")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(home / ".cache"))
    monkeypatch.setenv("XDG_DATA_HOME", str(home / ".local" / "share"))
    for name in _HOST_ENV_TO_CLEAR:
        monkeypatch.delenv(name, raising=False)
    yield home
