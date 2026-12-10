"""Lock ordinary pytest to offline settings before collecting application modules."""

import os
import socket

import pytest

from architecture_review_agent.config import Settings


def _deny_network(*args: object, **kwargs: object) -> None:
    raise AssertionError("Network access is disabled in the offline test suite.")


def pytest_sessionstart(session: pytest.Session) -> None:
    patch = pytest.MonkeyPatch()
    session.config.add_cleanup(patch.undo)
    for name in tuple(os.environ):
        if name.upper().startswith("AARA_") or name.upper() == "OPENAI_API_KEY":
            patch.delenv(name)
    patch.setitem(Settings.model_config, "env_file", None)
    patch.setattr(socket.socket, "connect", _deny_network)
    patch.setattr(socket.socket, "connect_ex", _deny_network)
    patch.setattr(socket, "getaddrinfo", _deny_network)
