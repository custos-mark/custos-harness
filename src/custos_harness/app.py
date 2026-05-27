"""FastAPI app — read-only at v0.1.

Lists and serves audit-run summaries from the local artefact store. Kicking off
a run via HTTP is intentionally not implemented at v0.1 — the CLI is the
supported entry point. v0.2 adds POST /runs with proper auth and queueing.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException

from . import __version__

ARTEFACTS_ENV = "CUSTOS_HARNESS_ARTEFACTS_DIR"


def _artefacts_root() -> Path:
    return Path(os.environ.get(ARTEFACTS_ENV, ".artefacts"))


def _manifest_path(run_id: str) -> Path:
    return _artefacts_root() / "manifests" / f"{run_id}.json"


app = FastAPI(
    title="Custos — Layer 1 harness",
    description=(
        "Reference implementation, v0.1 prototype. Read-only API listing the "
        "audit-run summaries stored in the local artefact store. Real runs are "
        "kicked off via the `custos-harness run` CLI."
    ),
    version=__version__,
)


@app.get("/")
def root() -> dict[str, Any]:
    return {
        "name": "custos-harness",
        "version": __version__,
        "status": "v0.1 prototype",
        "methodology": "https://github.com/custos-mark/methodology",
        "docs": "/docs",
    }


@app.get("/runs")
def list_runs() -> list[dict[str, Any]]:
    """List audit runs available in the local artefact store."""
    manifests_dir = _artefacts_root() / "manifests"
    if not manifests_dir.exists():
        return []
    runs: list[dict[str, Any]] = []
    for path in sorted(manifests_dir.glob("*.json")):
        try:
            manifest = json.loads(path.read_text())
            run = manifest.get("run", {})
            runs.append(
                {
                    "run_id": run.get("run_id"),
                    "vendor_id": run.get("vendor_id"),
                    "status": run.get("status"),
                    "started_at": run.get("started_at"),
                    "completed_at": run.get("completed_at"),
                    "n_probes": run.get("n_probes"),
                    "n_probes_completed": run.get("n_probes_completed"),
                    "metric_scores": run.get("metric_scores", []),
                }
            )
        except Exception:  # noqa: BLE001
            continue
    return runs


@app.get("/runs/{run_id}")
def get_run(run_id: str) -> dict[str, Any]:
    """Get the full manifest for a single run, including probe-level artefact refs."""
    path = _manifest_path(run_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    return json.loads(path.read_text())
