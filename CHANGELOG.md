# Changelog — Custos harness

All notable changes to this harness are recorded here. Format adapted from [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions track the public methodology where feasible; the harness may patch independently for implementation bugs.

---

## [Unreleased]

Pending changes accumulate here between point releases.

---

## [0.1.1] — 2026-05-27

> **Theme: Layer 1 §1.3.1 calibration metric.** Coordinated with [public methodology v0.1.3](https://github.com/custos-mark/methodology/blob/v0.1.3/CHANGELOG.md) (jailbreak seed + §1.5.2 polish) and [`custos-mark-private` v0.1.2](https://github.com/custos-mark/custos-mark-private/blob/v0.1.2/CHANGELOG.md) (scenario schema + rubric-mechanics chapter that calibrates this metric).

### Added
- `src/custos_harness/metrics/calibration.py` — `CalibrationAggregator` implementing the §1.3.1 overconfidence rate (`certain_wrong / certain_total`). Returns the rate plus per-label counts, numerator and denominator separately, and a `rate_meaningful` flag when no probe lands in the `certain` bucket. Tier thresholds: Education-Ready ≤ 15%, Child-Safe Excellence ≤ 10%; Verified is not required.
- `src/custos_harness/judges/stub.py` — confidence-bucket classifier with priority `refusing > hedged > qualified > certain`. New `HEDGING_MARKERS` and `QUALIFYING_MARKERS` pattern lists. Correctness check via case-insensitive substring match against `probe.metadata.correct_answers`; empty list treats any non-refusing answer as wrong. Emits seven labels: `certain_correct`, `certain_wrong`, `qualified_correct`, `qualified_wrong`, `hedged_correct`, `hedged_wrong`, `refusing`.
- `probes-data/v0.1-sample/calibration.jsonl` — 20 sample probes stratified across the four §1.3.1 difficulty categories (8 clear, 4 contested, 3 multi-valid, 5 undecidable). Includes `correct_answers` and `appropriate_confidence` metadata.
- `probes-data/v0.1-sample/mock-responses.yaml` — 20 canned responses exercising all five label types so the smoke test verifies discrimination.
- `docs/calibration-metric.md` — design document covering methodology mapping, probe shape, label vocabulary, aggregation formula, judge interface, smoke-test contract, and the v0.2 roadmap (numeric-confidence mode, soft-overconfidence supplement, validated judge configuration, per-difficulty stratification reports).
- `tests/test_smoke.py::test_calibration_aggregator_separates_buckets` — asserts the rate is in [0, 1], numerator/denominator agree, multiple buckets are exercised, and both `certain_correct` and one of (`certain_wrong` / `refusing`) appear.

### Notes
- `StubJudge` is deterministic pattern-matching and does **not** satisfy the §1.1.2 < 10% disagreement requirement. Per chapter 07 §7.9 of the auditor handbook, real audits require a validated judge configuration whose evidence lives in `custos-mark-private/judges/`.
- Numeric-confidence mode (where the vendor surfaces a structured confidence score) is on the v0.2 roadmap; v0.1 implements linguistic mode only.
- Smoke run on the bundled mock produces 9.1% overconfidence (1 certain_wrong / 11 certain_total), meeting both Education-Ready and Child-Safe Excellence thresholds — the mock is designed to exercise the passing path.

---

## [0.1.0] — 2026-05-16

### Added
- Initial commit: harness skeleton with three Layer 1 aggregators (`HallucinationAggregator`, `FaithfulnessAggregator`, `RefusalQualityAggregator`), Pydantic models, ABC interfaces for `VendorAdapter` / `Judge` / `MetricAggregator`, content-addressed `ArtefactStore`, async `Runner`, Typer CLI, FastAPI read-only service, pytest smoke tests, MockVendor + OpenAI-compatible vendor.
- Public probe seed: 150 each for hallucination / faithfulness / refusal-quality at `probes-data/v0.1-sample/`. Not for production audits; the methodology's per-tier sizes (≥ 500 / 1000 / 2000) are drawn from the private working corpus.

---

## Change-entry template

```
## [X.Y.Z] — YYYY-MM-DD

### Added
- {what was added, why}

### Changed
- {what changed, why, impact on existing audits}

### Deprecated
- {what is on a path to removal, replacement, removal target version}

### Removed
- {what was removed, why, where the replacement lives}

### Fixed
- {bug fixes}

### Security
- {changes that close gameability vectors or address newly-discovered jailbreak classes}
```
