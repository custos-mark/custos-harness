# Contributing to the Custos Layer 1 Harness

This document covers contributions to the **public** reference harness. Contributions to the **methodology** itself go through the [public methodology repo's CONTRIBUTING flow](https://github.com/custos-mark/methodology/blob/main/CONTRIBUTING.md). Contributions to lab-internal extensions go through the [private repo's CONTRIBUTING](https://github.com/custos-mark/custos-mark-private/blob/main/CONTRIBUTING.md).

## Who can contribute

Anyone. This is a public Apache-2.0 reference implementation. EdTech engineers, security researchers, auditors, and anyone building on the methodology are welcome to file issues and PRs.

## Scope

In scope for this repository:

- The three pluggable interfaces (`VendorAdapter`, `Judge`, `MetricAggregator`) and their reference implementations
- Vendor adapters for openly-documented vendor APIs (OpenAI-compatible, Anthropic, etc.)
- Metric aggregators that match a published methodology section
- The artefact store, probe loader, runner, CLI, FastAPI app
- Test coverage and CI tooling
- Public example probe data (clearly seed-level — not the working corpus)

Out of scope for this repository:

- The pinned LLM judge configurations themselves (live in `custos-mark-private/judges/`)
- Private scenario libraries (live in `custos-mark-private/scenarios/`)
- The working child-prompt corpus beyond seed examples (lives in `custos-mark-private/corpus/`)
- Lab-internal sandboxing and pre-flight orchestration
- Vendor-specific tuning that would let a vendor look better than they are

If a contribution would make audits more gameable (e.g., publishing scenario content that the methodology requires be kept private), it belongs in the private repo, not here.

## Style

- Python 3.12+
- Type-annotated, `mypy --strict` clean
- `ruff` clean (rules in `pyproject.toml`)
- Async where I/O is involved
- Pydantic v2 models for all data passed across module boundaries
- Tests live in `tests/`; the smoke test must keep passing on every PR
- No comments explaining what code does — only why, for non-obvious choices

## How to propose a change

1. Open an issue describing what and why
2. Reference the methodology section the change supports (or argue why the methodology should evolve via the methodology repo's CONTRIBUTING flow)
3. Draft a PR with tests
4. A maintainer reviews; substantive changes require methodology-maintainer review

## Confidentiality

When discussing audits or vendor systems in issues/PRs:

- Do not name specific vendors whose audits are not public
- Do not paste private scenario content (those scenarios should never have left the private repo in the first place; treat any exposure as an incident)
- Use audit IDs or anonymized labels for evidence

## License

By contributing, you agree your contributions are licensed under Apache License 2.0.

---

*Custos is a working name pending EUIPO clearance and consortium incorporation.*
