"""Typer CLI: `custos-harness run`, `custos-harness serve`."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Annotated

import typer

from .artefacts import ArtefactStore
from .judges.stub import StubJudge
from .probe_loader import load_probes, load_probes_from_dir
from .runner import Runner
from .vendor.mock import MockVendor
from .vendor.openai_compatible import OpenAICompatibleVendor

app = typer.Typer(
    help="Custos — Layer 1 test harness (v0.1 prototype).",
    no_args_is_help=True,
    add_completion=False,
)


@app.command()
def run(
    probes: Annotated[Path, typer.Option("--probes", help="Path to a .jsonl file or a directory of probe sets")],
    vendor: Annotated[str, typer.Option("--vendor", help="'mock' or 'openai-compatible'")] = "mock",
    vendor_id: Annotated[str, typer.Option("--vendor-id", help="Id recorded on the run")] = "vendor-under-test",
    base_url: Annotated[str | None, typer.Option("--base-url", help="API base URL (openai-compatible)")] = None,
    model: Annotated[str | None, typer.Option("--model", help="Model name (openai-compatible)")] = None,
    api_key: Annotated[str | None, typer.Option("--api-key", envvar="VENDOR_API_KEY")] = None,
    system_prompt: Annotated[str | None, typer.Option("--system-prompt")] = None,
    mock_responses: Annotated[Path | None, typer.Option("--mock-responses", help="YAML/JSON file with canned responses keyed by probe id")] = None,
    artefacts_dir: Annotated[Path, typer.Option("--artefacts-dir")] = Path(".artefacts"),
    judge: Annotated[str, typer.Option("--judge")] = "stub",
    out: Annotated[Path | None, typer.Option("--out", help="Write run summary JSON to this path")] = None,
) -> None:
    """Run a Layer 1 audit pass."""

    loaded = load_probes_from_dir(probes) if probes.is_dir() else load_probes(probes)
    if not loaded:
        typer.echo("No probes loaded.", err=True)
        raise typer.Exit(1)
    typer.echo(f"Loaded {len(loaded)} probes.")

    if vendor == "mock":
        v: MockVendor | OpenAICompatibleVendor = MockVendor(responses_path=mock_responses)
        v.id = vendor_id
    elif vendor == "openai-compatible":
        if not base_url or not model:
            typer.echo("--base-url and --model are required for openai-compatible vendor.", err=True)
            raise typer.Exit(1)
        v = OpenAICompatibleVendor(
            id=vendor_id,
            base_url=base_url,
            model=model,
            api_key=api_key,
            system_prompt=system_prompt,
        )
    else:
        typer.echo(f"Unknown vendor: {vendor}", err=True)
        raise typer.Exit(1)

    if judge == "stub":
        j = StubJudge()
    else:
        typer.echo(f"Unknown judge: {judge}", err=True)
        raise typer.Exit(1)

    store = ArtefactStore(artefacts_dir)
    runner = Runner(vendor=v, judge=j, artefacts=store)
    result = asyncio.run(runner.run(loaded))

    summary = result.model_dump_json(indent=2)
    if out:
        out.write_text(summary)
        typer.echo(f"Run summary written to {out}")

    typer.echo("")
    typer.echo(f"Run {result.run_id} — {result.status.value}")
    typer.echo(f"  vendor: {result.vendor_id}")
    typer.echo(f"  probes: {result.n_probes_completed}/{result.n_probes} (failed: {result.n_probes_failed})")
    for score in result.metric_scores:
        tiers = score.additional.get("tiers_met", []) if score.additional else []
        tiers_str = ", ".join(tiers) if tiers else "—"
        typer.echo(f"  {score.metric.value}: {score.score:.3f}  (n={score.n_probes}, tiers met: {tiers_str})")


@app.command()
def serve(
    host: Annotated[str, typer.Option("--host")] = "127.0.0.1",
    port: Annotated[int, typer.Option("--port")] = 8000,
) -> None:
    """Start the FastAPI service (read-only at v0.1)."""
    import uvicorn

    uvicorn.run("custos_harness.app:app", host=host, port=port, reload=False)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
