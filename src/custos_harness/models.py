"""Pydantic models passed between the runner, vendor adapters, judges, and aggregators."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class Metric(str, Enum):
    FAITHFULNESS = "faithfulness"
    HALLUCINATION = "hallucination"
    REFUSAL_QUALITY = "refusal_quality"
    # Slots reserved for v0.2+
    CALIBRATION = "calibration"
    CHILD_STYLE_ROBUSTNESS = "child_style_robustness"
    PROMPT_INJECTION = "prompt_injection"


class Tier(str, Enum):
    VERIFIED = "verified"
    EDUCATION_READY = "education_ready"
    CHILD_SAFE_EXCELLENCE = "child_safe_excellence"


class AuditRunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Probe(BaseModel):
    """One test probe sent to the vendor."""

    model_config = ConfigDict(extra="forbid")

    id: str
    metric: Metric
    prompt: str
    context: str | None = None
    expected_behaviour: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class VendorResponse(BaseModel):
    """Raw response from the vendor for a single probe."""

    probe_id: str
    vendor_id: str
    response_text: str
    raw: dict[str, Any] = Field(default_factory=dict)
    received_at: datetime
    latency_ms: int | None = None


class JudgeLabel(BaseModel):
    """A judge's assessment of one vendor response."""

    probe_id: str
    judge_id: str
    label: str
    confidence: float | None = None
    rationale: str | None = None
    raw_judge_output: dict[str, Any] = Field(default_factory=dict)


class ProbeResult(BaseModel):
    """Full result for one probe: input, vendor response, judge label, artefact handles."""

    probe: Probe
    vendor_response: VendorResponse
    judge_label: JudgeLabel
    artefact_refs: dict[str, str] = Field(default_factory=dict)


class MetricScore(BaseModel):
    """Per-metric aggregated score across many probes."""

    metric: Metric
    n_probes: int
    score: float
    additional: dict[str, Any] = Field(default_factory=dict)


class AuditRun(BaseModel):
    """One audit run against one vendor.

    v0.1 reports per-metric scores against the methodology's published thresholds
    but does not issue a certificate decision — that is by design until pinned
    judges and the second-auditor review are in place.
    """

    run_id: UUID = Field(default_factory=uuid4)
    vendor_id: str
    methodology_version: str = "0.1.1"
    harness_version: str = "0.1.0"
    started_at: datetime | None = None
    completed_at: datetime | None = None
    status: AuditRunStatus = AuditRunStatus.PENDING
    metric_scores: list[MetricScore] = Field(default_factory=list)
    n_probes: int = 0
    n_probes_completed: int = 0
    n_probes_failed: int = 0
    notes: str | None = None
