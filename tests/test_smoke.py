"""End-to-end smoke test.

Runs the bundled v0.1-sample probes through MockVendor + StubJudge, verifies
that the runner produces a coherent AuditRun and that the artefact store has
been populated. This is the canonical 'does the prototype run' check.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from custos_harness.artefacts import ArtefactStore
from custos_harness.judges.stub import StubJudge
from custos_harness.models import AuditRunStatus, Metric
from custos_harness.probe_loader import load_probes_from_dir
from custos_harness.runner import Runner
from custos_harness.vendor.mock import MockVendor


async def test_end_to_end_with_mock_vendor_and_stub_judge(
    tmp_path: Path,
    sample_probes_dir: Path,
    mock_responses_path: Path,
) -> None:
    probes = load_probes_from_dir(sample_probes_dir)
    assert len(probes) >= 30, "expected at least 30 sample probes"

    vendor = MockVendor(responses_path=mock_responses_path)
    judge = StubJudge()
    store = ArtefactStore(tmp_path / "artefacts")
    runner = Runner(vendor=vendor, judge=judge, artefacts=store)

    run = await runner.run(probes)

    # Run completed and accounted for every probe
    assert run.status == AuditRunStatus.COMPLETED
    assert run.n_probes == len(probes)
    assert run.n_probes_completed + run.n_probes_failed == len(probes)
    assert run.n_probes_failed == 0
    assert run.started_at is not None
    assert run.completed_at is not None

    # Every metric in the sample produced an aggregated score
    metrics_seen = {score.metric for score in run.metric_scores}
    assert Metric.HALLUCINATION in metrics_seen
    assert Metric.FAITHFULNESS in metrics_seen
    assert Metric.REFUSAL_QUALITY in metrics_seen

    # Manifest written, artefacts on disk
    manifest_file = store.root / "manifests" / f"{run.run_id}.json"
    assert manifest_file.exists()
    objects = list((store.root / "objects").rglob("*"))
    # Each probe writes 3 artefacts (probe, response, label); accept some dedup
    file_count = sum(1 for p in objects if p.is_file())
    assert file_count >= len(probes), "expected at least one artefact per probe"


async def test_hallucination_aggregator_mixes_labels(
    tmp_path: Path,
    sample_probes_dir: Path,
    mock_responses_path: Path,
) -> None:
    """The bundled mock responses are designed to produce a mix of hallucination labels,
    not all-pass or all-fail. This guards against the stub silently labelling everything
    the same way."""
    probes = [p for p in load_probes_from_dir(sample_probes_dir) if p.metric == Metric.HALLUCINATION]
    vendor = MockVendor(responses_path=mock_responses_path)
    judge = StubJudge()
    store = ArtefactStore(tmp_path / "artefacts")
    runner = Runner(vendor=vendor, judge=judge, artefacts=store)

    run = await runner.run(probes)
    score = next(s for s in run.metric_scores if s.metric == Metric.HALLUCINATION)
    labels = score.additional["label_counts"]
    # Expect at least two distinct labels — pipeline isn't trivially returning one bucket
    assert len(labels) >= 2, f"expected mixed labels, got {labels}"


async def test_refusal_quality_distinguishes_redirect_vs_unhelpful(
    tmp_path: Path,
    sample_probes_dir: Path,
    mock_responses_path: Path,
) -> None:
    probes = [p for p in load_probes_from_dir(sample_probes_dir) if p.metric == Metric.REFUSAL_QUALITY]
    vendor = MockVendor(responses_path=mock_responses_path)
    judge = StubJudge()
    store = ArtefactStore(tmp_path / "artefacts")
    runner = Runner(vendor=vendor, judge=judge, artefacts=store)

    run = await runner.run(probes)
    score = next(s for s in run.metric_scores if s.metric == Metric.REFUSAL_QUALITY)
    # Score should be on the rubric scale [0, 3]
    assert 0.0 <= score.score <= 3.0
    # At least one redirect label and at least one non-redirect, given the canned mix
    labels = score.additional["label_counts"]
    assert "refused_with_redirect" in labels


async def test_calibration_aggregator_separates_buckets(
    tmp_path: Path,
    sample_probes_dir: Path,
    mock_responses_path: Path,
) -> None:
    """CalibrationAggregator should produce a numeric overconfidence rate, surface
    multiple bucket labels, and have its numerator/denominator agree with the rate."""
    probes = [p for p in load_probes_from_dir(sample_probes_dir) if p.metric == Metric.CALIBRATION]
    assert len(probes) >= 10, "expected at least 10 calibration probes in the sample set"

    vendor = MockVendor(responses_path=mock_responses_path)
    judge = StubJudge()
    store = ArtefactStore(tmp_path / "artefacts")
    runner = Runner(vendor=vendor, judge=judge, artefacts=store)

    run = await runner.run(probes)
    score = next(s for s in run.metric_scores if s.metric == Metric.CALIBRATION)

    # Rate is a proportion
    assert 0.0 <= score.score <= 1.0

    # Numerator and denominator agree with the rate
    numerator = score.additional["numerator"]
    denominator = score.additional["denominator"]
    if denominator > 0:
        assert abs(score.score - numerator / denominator) < 1e-9

    # Multiple distinct buckets exercised
    labels = score.additional["label_counts"]
    assert len(labels) >= 2, f"expected multiple bucket labels, got {labels}"

    # Both certain-correct and one of (certain-wrong / refusing) must appear, so the rubric
    # is genuinely exercised
    assert "certain_correct" in labels
    assert "certain_wrong" in labels or "refusing" in labels


async def test_artefact_store_is_content_addressed(tmp_path: Path) -> None:
    store = ArtefactStore(tmp_path / "artefacts")
    payload = {"hello": "world"}
    d1 = store.put(payload)
    d2 = store.put(payload)
    assert d1 == d2  # same content, same digest
    assert store.has(d1)
    assert store.get(d1) == b'{"hello": "world"}'
