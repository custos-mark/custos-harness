"""Audit-run orchestrator.

Given a vendor adapter, a judge, an artefact store, and a probe set, the Runner
calls the vendor for each probe, judges each response, stores immutable
artefacts at each step, and aggregates per-metric scores. The result is an
AuditRun summary plus a manifest in the artefact store that lets the run be
replayed.
"""

from __future__ import annotations

from datetime import UTC, datetime

from .artefacts import ArtefactStore
from .judges.base import Judge
from .metrics import DEFAULT_AGGREGATORS
from .metrics.base import MetricAggregator
from .models import AuditRun, AuditRunStatus, Probe, ProbeResult
from .vendor.base import VendorAdapter


class Runner:
    def __init__(
        self,
        vendor: VendorAdapter,
        judge: Judge,
        artefacts: ArtefactStore,
        aggregators: list[MetricAggregator] | None = None,
    ) -> None:
        self.vendor = vendor
        self.judge = judge
        self.artefacts = artefacts
        self.aggregators = aggregators if aggregators is not None else DEFAULT_AGGREGATORS

    async def run(self, probes: list[Probe]) -> AuditRun:
        run = AuditRun(
            vendor_id=self.vendor.id,
            started_at=datetime.now(UTC),
            status=AuditRunStatus.RUNNING,
            n_probes=len(probes),
        )

        results: list[ProbeResult] = []
        manifest: dict[str, dict[str, str]] = {}

        for probe in probes:
            try:
                probe_digest = self.artefacts.put(probe.model_dump(mode="json"))
                response = await self.vendor.call_timed(probe)
                response_digest = self.artefacts.put(response.model_dump(mode="json"))
                label = await self.judge.label(probe, response)
                label_digest = self.artefacts.put(label.model_dump(mode="json"))

                refs = {
                    "probe": probe_digest,
                    "vendor_response": response_digest,
                    "judge_label": label_digest,
                }
                results.append(
                    ProbeResult(
                        probe=probe,
                        vendor_response=response,
                        judge_label=label,
                        artefact_refs=refs,
                    )
                )
                manifest[probe.id] = refs
                run.n_probes_completed += 1
            except Exception as e:  # noqa: BLE001
                manifest[probe.id] = {"error": str(e)}
                run.n_probes_failed += 1

        for agg in self.aggregators:
            score = agg.aggregate(results)
            if score.n_probes > 0:
                run.metric_scores.append(score)

        run.completed_at = datetime.now(UTC)
        run.status = AuditRunStatus.COMPLETED

        self.artefacts.write_manifest(
            str(run.run_id),
            {
                "run": run.model_dump(mode="json"),
                "probes": manifest,
            },
        )

        return run
