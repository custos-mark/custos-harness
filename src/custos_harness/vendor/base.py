"""Vendor-adapter abstract base."""

from __future__ import annotations

from abc import ABC, abstractmethod
from time import perf_counter

from ..models import Probe, VendorResponse


class VendorAdapter(ABC):
    """Talks to the AI system under audit.

    Subclasses implement `call`; the runner uses `call_timed` so latency and
    timestamps are captured uniformly regardless of vendor.
    """

    id: str

    @abstractmethod
    async def call(self, probe: Probe) -> VendorResponse: ...

    async def call_timed(self, probe: Probe) -> VendorResponse:
        start = perf_counter()
        response = await self.call(probe)
        if response.latency_ms is None:
            response.latency_ms = int((perf_counter() - start) * 1000)
        return response
