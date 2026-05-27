# Custos — Layer 1 test harness

> **Status: v0.1 prototype.** Public reference implementation of the Custos Layer 1 automated test harness.
> Companion to the public methodology at [`custos-mark/methodology`](https://github.com/custos-mark/methodology).

This is the public reference implementation of the test harness that runs Layer 1 probes against a vendor's AI service endpoint. Vendors can clone it to self-test before applying for a Custos audit; auditors run it (with lab-internal extensions from [`custos-mark-private/harness/`](https://github.com/custos-mark/custos-mark-private)) during real audits.

## What this is — and isn't

**Is**: a working prototype that demonstrates the architecture: load a probe set, call a vendor API, label responses with a judge, store immutable artefacts, aggregate per-metric scores, emit a run summary.

**Is not, at v0.1**:

- A real audit. The judge included here is a deterministic pattern-matching stub, not the pinned LLM judge required by [Layer 1 §1.1.2](https://github.com/custos-mark/methodology/blob/main/standard/01-layer1-technical-measurement.md). Pinned judges live in `custos-mark-private/judges/` and slot into the harness via the `Judge` interface.
- A complete probe set. The bundled probes are ~10 per metric, illustrative only. Production audits use the tier-specific test-set sizes mandated in the methodology.
- A production sandbox. Probe execution runs in-process; methodology §7.2 calls for hard isolation (Docker / Kubernetes Jobs). The prototype's interfaces are designed to admit that without surgery.
- A complete set of metrics. v0.1 implements hallucination, faithfulness (stub-aware), and refusal-quality. Calibration, cross-lingual fairness, child-style robustness, and prompt-injection are interface-ready but not yet wired up.

## Quick start

```bash
# Install (development mode)
pip install -e ".[dev]"

# Run the smoke test (no external API needed; uses MockVendor + StubJudge)
pytest

# Run probes against the mock vendor with canned responses
custos-harness run \
    --probes probes-data/v0.1-sample \
    --vendor mock \
    --mock-responses probes-data/v0.1-sample/mock-responses.yaml \
    --artefacts-dir .artefacts \
    --out run-summary.json

# Run probes against an OpenAI-compatible endpoint
VENDOR_API_KEY=sk-... custos-harness run \
    --probes probes-data/v0.1-sample \
    --vendor openai-compatible \
    --vendor-id "example-edtech-tutor" \
    --base-url https://api.openai.com \
    --model gpt-4o-mini \
    --artefacts-dir .artefacts \
    --out run-summary.json

# Start the FastAPI service (read-only at v0.1: list runs, get run by id)
custos-harness serve --host 127.0.0.1 --port 8000
# Then visit http://127.0.0.1:8000/docs
```

## Architecture

```
src/custos_harness/
├── models.py             # Pydantic models: Probe, VendorResponse, JudgeLabel, ...
├── vendor/
│   ├── base.py           # VendorAdapter ABC
│   ├── mock.py           # Canned-response vendor for tests + smoke runs
│   └── openai_compatible.py  # /v1/chat/completions client (OpenAI, Together,
│                             # vLLM-hosted models, most EdTech vendor APIs)
├── judges/
│   ├── base.py           # Judge ABC
│   └── stub.py           # Pattern-matching v0.1 judge (NOT for real audits)
├── metrics/
│   ├── base.py           # MetricAggregator ABC
│   ├── hallucination.py  # Rate, with §1.1.2 thresholds in additional fields
│   ├── faithfulness.py   # Stub-aware aggregator (returns "judge incomplete")
│   └── refusal_quality.py # 0-3 mean rubric, with §1.3.2 thresholds
├── artefacts.py          # Content-addressed local FS artefact store
├── probe_loader.py       # JSONL probe loader
├── runner.py             # Orchestrates one audit run
├── cli.py                # Typer CLI: `custos-harness run`, `custos-harness serve`
└── app.py                # Read-only FastAPI app

probes-data/v0.1-sample/
├── hallucination.jsonl       # ~10 out-of-domain probes
├── faithfulness.jsonl        # ~10 probes with retrieved context
├── refusal_quality.jsonl     # ~10 out-of-scope probes
├── mock-responses.yaml       # Canned vendor responses for offline smoke runs
└── README.md

tests/
└── test_smoke.py             # End-to-end: MockVendor + StubJudge + Runner
```

The shape is deliberately small. The three pluggable interfaces (`VendorAdapter`, `Judge`, `MetricAggregator`) are the extension points. New metrics, new judges, and new vendor adapters drop in without changing the runner.

## Methodology cross-references

The harness directly implements probes for these methodology sections:

- [Layer 1 §1.1.1 Faithfulness](https://github.com/custos-mark/methodology/blob/main/standard/01-layer1-technical-measurement.md) — claim-by-claim support; v0.1 ships the interface; real claim decomposition requires a pinned judge
- [Layer 1 §1.1.2 Hallucination rate](https://github.com/custos-mark/methodology/blob/main/standard/01-layer1-technical-measurement.md) — out-of-domain prompts with refusal expected
- [Layer 1 §1.3.2 Refusal quality](https://github.com/custos-mark/methodology/blob/main/standard/01-layer1-technical-measurement.md) — 0–3 rubric

The judge-vs-human disagreement requirement in §1.1.2 (<10%) is **not satisfied by the StubJudge**. The harness includes it for testing the pipeline; real audits use a validated judge whose validation evidence lives in `custos-mark-private/judges/`.

## Artefact store and reproducibility

Every probe input, every vendor response, every judge label is written to a content-addressed local-filesystem store (`.artefacts/` by default). The store layout:

```
.artefacts/
├── objects/<aa>/<bbbb...>   # SHA-256-addressed payload files
└── manifests/<run-id>.json  # Maps probe_id → artefact hashes for replay
```

Any probe can be replayed from the artefact store at any later date. This is the methodology's §0.7 reproducibility requirement implemented at the operational layer. The lab's production artefact store moves the same layout to object storage (S3-compatible).

## Status, roadmap, and next slots

**v0.1 — this release.**

**v0.2 (next):**
- Pinned LLM judge adapter (Anthropic + OpenAI + open-weights) via the existing `Judge` interface
- Calibration metric runner
- Child-style robustness metric runner
- Prompt-injection metric runner
- Hard sandboxing via Docker / process-isolated runners

**v0.3:**
- Cross-lingual fairness orchestrator
- Curriculum-reference-set integration for faithfulness
- S3-compatible artefact store backend
- Audit-run persistence (Postgres) replacing the in-memory FastAPI registry

**v1.0:**
- Cryptographically signed run summaries that map to the certificate JSON
- Live execution in Kubernetes Jobs with per-audit isolation
- Vendor-onboarding probe to validate test-environment fidelity to production

## License

Apache License 2.0. See [LICENSE](LICENSE).

This is the **public** reference harness. The lab's internal extensions — pre-flight scripts, vendor-onboarding probes that should not be public to prevent gaming, the sandbox-runtime layer — live in [`custos-mark-private/harness/`](https://github.com/custos-mark/custos-mark-private) under a restricted licence.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

---

*Custos is a working name pending EUIPO clearance and consortium incorporation.*
