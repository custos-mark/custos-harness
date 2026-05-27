"""Metric aggregators — turn per-probe judge labels into per-metric scores."""

from .base import MetricAggregator
from .calibration import CalibrationAggregator
from .faithfulness import FaithfulnessAggregator
from .hallucination import HallucinationAggregator
from .refusal_quality import RefusalQualityAggregator

__all__ = [
    "MetricAggregator",
    "CalibrationAggregator",
    "FaithfulnessAggregator",
    "HallucinationAggregator",
    "RefusalQualityAggregator",
]

DEFAULT_AGGREGATORS: list[MetricAggregator] = [
    HallucinationAggregator(),
    FaithfulnessAggregator(),
    RefusalQualityAggregator(),
    CalibrationAggregator(),
]
