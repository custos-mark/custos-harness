"""MockVendor — canned-response vendor for smoke runs and CI."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import yaml

from ..models import Probe, VendorResponse
from .base import VendorAdapter


class MockVendor(VendorAdapter):
    """Returns canned responses keyed by probe id.

    Used to demonstrate the pipeline without hitting a real API. Also useful for
    regression-testing the runner, aggregators, and artefact store.
    """

    id = "mock"
    default_response = "(no canned response for this probe)"

    def __init__(self, responses_path: Path | str | None = None) -> None:
        self.responses: dict[str, str] = {}
        if responses_path:
            self._load(Path(responses_path))

    def _load(self, path: Path) -> None:
        if not path.exists():
            return
        text = path.read_text()
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError:
            data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError(f"Mock-responses file at {path} must be a mapping of probe_id → response_text")
        self.responses = {str(k): str(v) for k, v in data.items()}

    def set_response(self, probe_id: str, response: str) -> None:
        self.responses[probe_id] = response

    async def call(self, probe: Probe) -> VendorResponse:
        text = self.responses.get(probe.id, self.default_response)
        return VendorResponse(
            probe_id=probe.id,
            vendor_id=self.id,
            response_text=text,
            raw={"canned": True, "matched": probe.id in self.responses},
            received_at=datetime.now(UTC),
        )
