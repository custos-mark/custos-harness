"""Judge interface and v0.1 stub implementation.

Real audits use a pinned LLM judge whose configuration and validation evidence
live in `custos-mark-private/judges/`. The interface here is what production
judges plug into.
"""

from .base import Judge
from .stub import StubJudge

__all__ = ["Judge", "StubJudge"]
