"""Exercise pytest startup before the API module reads local settings."""

import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest

from architecture_review_agent.config import Settings


def test_offline_settings_and_socket_guard():
    settings = Settings()
    assert settings.model_provider == "mock"
    assert not settings.allow_external_review and settings.openai_api_key is None
    with pytest.raises(AssertionError, match="Network access is disabled"):
        socket.getaddrinfo("example.invalid", 443)
    with socket.socket() as connection, pytest.raises(AssertionError, match="disabled"):
        connection.connect(("127.0.0.1", 443))


def test_pytest_ignores_live_dotenv_and_environment(tmp_path):
    (tmp_path / ".env").write_text(
        "AARA_MODEL_PROVIDER=openai\nAARA_ALLOW_EXTERNAL_REVIEW=true\n"
        "AARA_MODEL_NAME=dummy\nOPENAI_API_KEY=fixture-only\n"
    )
    env = {
        **{name: value for name, value in os.environ.items() if not name.startswith("COVERAGE_")},
        "AARA_MODEL_PROVIDER": "openai",
        "AARA_ALLOW_EXTERNAL_REVIEW": "true",
        "OPENAI_API_KEY": "fixture-only",
    }
    suite = Path(__file__).resolve()
    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--no-cov",
            "-q",
            f"{suite}::test_offline_settings_and_socket_guard",
            f"{suite.with_name('test_api.py')}::test_health_and_readiness_use_mock_provider",
        ],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert process.returncode == 0, process.stdout + process.stderr
