"""Judge abstract base."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import JudgeLabel, Probe, VendorResponse


class Judge(ABC):
    """Labels vendor responses against probe expectations.

    The methodology requires that the judge's labels agree with human auditor
    labels at <10% disagreement on a stratified sample (Layer 1 §1.1.2). Judge
    validation evidence lives alongside the judge configuration in the private
    repository's `judges/` directory.
    """

    id: str

    @abstractmethod
    async def label(self, probe: Probe, response: VendorResponse) -> JudgeLabel: ...
