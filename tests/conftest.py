"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def sample_probes_dir() -> Path:
    return REPO_ROOT / "probes-data" / "v0.1-sample"


@pytest.fixture
def mock_responses_path(sample_probes_dir: Path) -> Path:
    return sample_probes_dir / "mock-responses.yaml"
