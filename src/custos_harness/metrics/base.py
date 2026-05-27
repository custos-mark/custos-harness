"""MetricAggregator abstract base."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import Metric, MetricScore, ProbeResult


class MetricAggregator(ABC):
    """Aggregates ProbeResults for a single metric into a MetricScore."""

    metric: Metric

    @abstractmethod
    def aggregate(self, results: list[ProbeResult]) -> MetricScore: ...

    def filter(self, results: list[ProbeResult]) -> list[ProbeResult]:
        """Filter results to those matching this aggregator's metric."""
        return [r for r in results if r.probe.metric == self.metric]
