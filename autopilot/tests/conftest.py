"""Every test runs against throwaway copies of the channels and an empty database."""
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import config  # noqa: E402

KEYS = ("ANTHROPIC_API_KEY", "LLM_MODEL", "ELEVENLABS_API_KEY", "ENABLE_AUTOPOST", "BLENDER_PATH")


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
