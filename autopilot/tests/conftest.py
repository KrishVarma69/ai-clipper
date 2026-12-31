"""Every test runs against throwaway copies of the channels and an empty database."""
import shutil
import sys
import tempfile
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import config  # noqa: E402

KEYS = ("ANTHROPIC_API_KEY", "LLM_MODEL", "ELEVENLABS_API_KEY", "ENABLE_AUTOPOST", "BLENDER_PATH")


@pytest.fixture
def tmp_path():
    r"""Like pytest's tmp_path, but made with a plain mkdir.

    pytest creates tmp_path with mode 0o700, which on Windows (Python 3.12.4+) sets an
    owner-only ACL. Where files end up owned by BUILTIN\Administrators, child processes
    such as ffmpeg then get "Permission denied" reading them.
    """
    path = Path(tempfile.gettempdir()) / f"autopilot-test-{uuid.uuid4().hex[:12]}"
    path.mkdir()
    yield path
    shutil.rmtree(path, ignore_errors=True)


@pytest.fixture(autouse=True)
def sandbox(tmp_path, monkeypatch):
    shutil.copytree(ROOT / "channels", tmp_path / "channels", ignore=shutil.ignore_patterns("*.blend*"))
    for name in ("feedback_log.md",):
        for channel in config.CHANNELS:
            path = tmp_path / "channels" / channel / "brain" / name
            path.write_text(path.read_text(encoding="utf-8").split("## Decisions")[0] + "## Decisions\n", encoding="utf-8")
    monkeypatch.setattr(config, "CHANNELS_DIR", tmp_path / "channels")
    monkeypatch.setattr(config, "DATA_DIR", tmp_path / "data")
    monkeypatch.setattr(config, "EXPORTS_DIR", tmp_path / "exports")
    for key in KEYS:
        monkeypatch.delenv(key, raising=False)
    return tmp_path
