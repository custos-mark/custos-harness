"""Content-addressed local-filesystem artefact store.

Every probe input, vendor response, and judge label is stored under its SHA-256
hash. A per-run manifest maps logical names (probe_id + kind) to artefact hashes
so any audit run can be replayed bit-for-bit from these artefacts.

The store is small and local. Production audits run against an S3-compatible
backend with the same key/manifest layout.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


class ArtefactStore:
    def __init__(self, root: Path | str) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "objects").mkdir(exist_ok=True)
        (self.root / "manifests").mkdir(exist_ok=True)

    def put(self, content: bytes | str | dict[str, Any]) -> str:
        """Store content; return its SHA-256 digest."""
        if isinstance(content, dict):
            payload = json.dumps(content, sort_keys=True, default=str).encode()
        elif isinstance(content, str):
            payload = content.encode()
        else:
            payload = content

        digest = hashlib.sha256(payload).hexdigest()
        path = self.root / "objects" / digest[:2] / digest[2:]
        path.parent.mkdir(exist_ok=True)
        if not path.exists():
            path.write_bytes(payload)
        return digest

    def get(self, digest: str) -> bytes:
        path = self.root / "objects" / digest[:2] / digest[2:]
        return path.read_bytes()

    def has(self, digest: str) -> bool:
        return (self.root / "objects" / digest[:2] / digest[2:]).exists()

    def write_manifest(self, run_id: str, manifest: dict[str, Any]) -> Path:
        path = self.root / "manifests" / f"{run_id}.json"
        path.write_text(json.dumps(manifest, indent=2, default=str))
        return path

    def read_manifest(self, run_id: str) -> dict[str, Any]:
        path = self.root / "manifests" / f"{run_id}.json"
        return json.loads(path.read_text())
