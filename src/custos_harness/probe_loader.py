"""Probe loader.

Probes are stored as JSONL — one probe per line — in files grouped by metric
under `probes-data/<set-name>/<metric>.jsonl`. Blank lines and lines starting
with `#` are skipped, which keeps the files readable as notes during drafting.
"""

from __future__ import annotations

import json
from pathlib import Path

from .models import Probe


def load_probes(path: Path | str) -> list[Probe]:
    """Load probes from a single JSONL file."""
    file = Path(path)
    probes: list[Probe] = []
    with file.open() as f:
        for i, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            try:
                probes.append(Probe(**json.loads(line)))
            except Exception as e:  # noqa: BLE001
                raise ValueError(f"Failed to parse probe at {file}:{i}: {e}") from e
    return probes


def load_probes_from_dir(dir_path: Path | str) -> list[Probe]:
    """Load probes from every .jsonl file in a directory (recursively)."""
    base = Path(dir_path)
    probes: list[Probe] = []
    for jsonl in sorted(base.rglob("*.jsonl")):
        probes.extend(load_probes(jsonl))
    return probes
