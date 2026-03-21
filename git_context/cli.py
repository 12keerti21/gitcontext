"""CLI entry point for git-context using Click + Rich."""

from __future__ import annotations

import asyncio
import re
import sys
import time
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table

from git_context import __version__
from git_context.config import LLM_PROFILES, LLM_CATEGORIES, DEFAULT_MODEL

console = Console()

GITHUB_URL_RE = re.compile(
    r"^https://github\.com/([A-Za-z0-9_.\-]+)/([A-Za-z0-9_.\-]+?)(?:\.git)?/?$"
)

PHASE_ORDER = ["clone", "filter", "parse", "analyze", "assemble"]
PHASE_LABELS = {
    "clone":   "Clone & Scan",
    "filter":  "Filter & Classify",
    "parse":   "Parse & Extract",
    "analyze": "Semantic Analysis",
    "assemble":"Assemble Context",
}


def validate_github_url(url: str) -> tuple[str, str] | None:
    """Return (owner, repo) if valid, else None."""
    m = GITHUB_URL_RE.match(url.strip())
    if m:
        return m.group(1), m.group(2)
    return None


@click.group(invoke_without_command=True, context_settings={"help_option_names": ["-h", "--help"]})
@click.pass_context
def main(ctx: click.Context) -> None:
    """git-context — compress a GitHub repo into an LLM-ready context file.

    \b
    Examples:
      git-context generate https://github.com/expressjs/express
      git-context generate https://github.com/pallets/flask --model gpt-4o
      git-context generate https://github.com/expressjs/express --budget 64000
      git-context --list-models
      git-context serve
    """
    if ctx.invoked_subcommand is None:
        console.print(ctx.get_help())


@main.command("generate", hidden=False)
@click.argument("repo_url")
@click.option("--model", "-m", default=None,
              help=f"Target LLM model (sets token budget automatically). Default: {DEFAULT_MODEL}.")
@click.option("--budget", "-b", default=None, type=int,
              help="Explicit token budget. Mutually exclusive with --model.")
@click.option("--list-models", "list_models", is_flag=True, default=False,
              help="Print all available LLM profiles and exit.")
@click.option("--output", "-o", default=None,
              help="Output file path (default: {repo}-context.md).")
@click.option("--no-tests", is_flag=True, default=False,
              help="Exclude test files from context.")
@click.option("--no-docs", is_flag=True, default=False,
              help="Exclude documentation files from context.")
@click.option("--verbose", "-v", is_flag=True, default=False,
              help="Show detailed progress.")
@click.option("--quiet", "-q", is_flag=True, default=False,
              help="Suppress all output except errors.")
def generate_cmd(
    repo_url: str,
    model: str | None,
    budget: int | None,
    list_models: bool,
    output: str | None,
    no_tests: bool,
    no_docs: bool,
    verbose: bool,
    quiet: bool,
) -> None:
    """Generate a context file from a GitHub repository URL."""
    if list_models:
        _print_models()
        return

    if model is not None and budget is not None:
        console.print("[red]Error:[/red] --model and --budget are mutually exclusive. Use one or the other.")
        sys.exit(1)

    # Resolve token budget
    if budget is not None:
        token_budget = budget
        model_name = "custom"
    elif model is not None:
        if model not in LLM_PROFILES:
            console.print(f"[red]Unknown model:[/red] {model!r}. Run [cyan]git-context --list-models[/cyan] to see options.")
            sys.exit(1)
        token_budget = LLM_PROFILES[model].recommended_budget
        model_name = model
    else:
        model_name = DEFAULT_MODEL
        token_budget = LLM_PROFILES[DEFAULT_MODEL].recommended_budget

    parsed = validate_github_url(repo_url)
    if parsed is None:
        console.print(Panel(
            "[red]Invalid GitHub URL.[/red]\n\n"
            "Expected format: [cyan]https://github.com/{owner}/{repo}[/cyan]",
            title="[red]Error[/red]",
            border_style="red",
        ))
        sys.exit(1)

    owner, repo_name = parsed
    output_path = output or f"{repo_name}-context.md"
    profile = LLM_PROFILES.get(model_name)
    model_display = profile.name if profile else model_name

    if not quiet:
        console.print(f"\n[bold cyan]git-context[/bold cyan] [dim]v{__version__}[/dim]")
        console.print(f"[dim]Repository:[/dim] [blue]{owner}/{repo_name}[/blue]")
        console.print(f"[dim]Target model:[/dim] {model_display}")
        console.print(f"[dim]Token budget:[/dim] {token_budget:,}\n")

    asyncio.run(_run_cli(
        repo_url=repo_url,
        token_budget=token_budget,
        model_name=model_display,
        include_tests=not no_tests,
        include_docs=not no_docs,
        output_path=output_path,
        verbose=verbose,
        quiet=quiet,
    ))


def _print_models() -> None:
    """Print all LLM profiles grouped by category."""
    for cat_key, cat in LLM_CATEGORIES.items():
        table = Table(
            title=f"[bold]{cat['label']}[/bold] — {cat['description']}",
            show_header=True,
            header_style="dim",
            border_style="zinc",
            min_width=60,
        )
        table.add_column("Key", style="cyan", width=20)
        table.add_column("Model", width=22)
        table.add_column("Provider", width=12)
        table.add_column("Budget", justify="right")
        for key in cat["models"]:
            p = LLM_PROFILES[key]
            table.add_row(key, p.name, p.provider, f"{p.recommended_budget:,} tokens")
        console.print(table)
        console.print()


async def _run_cli(
    repo_url: str,
    token_budget: int,
    model_name: str,
    include_tests: bool,
    include_docs: bool,
    output_path: str,
    verbose: bool,
    quiet: bool,
) -> None:
    from git_context.pipeline.orchestrator import run_pipeline

    start_time = time.time()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=30),
        TimeElapsedColumn(),
        console=console,
        transient=not verbose,
        disable=quiet,
    ) as progress:
        tasks = {
            phase: progress.add_task(
                f"[dim]{PHASE_LABELS[phase]}[/dim]", total=1.0, completed=0.0
            )
            for phase in PHASE_ORDER
        }

        final_content: str | None = None
        final_stats: dict | None = None
        error_msg: str | None = None

        async for event in run_pipeline(
            repo_url=repo_url,
            token_budget=token_budget,
            include_tests=include_tests,
            include_docs=include_docs,
        ):
            etype = event["event"]
            data = event["data"]

            if etype == "phase":
                phase = data.get("phase", "")
                msg = data.get("message", "")
                prog = data.get("progress", 0.0)

                if phase in tasks:
                    label = PHASE_LABELS.get(phase, phase)
                    progress.update(
                        tasks[phase],
                        description=f"[green]{label}[/green]: [dim]{msg}[/dim]",
                        completed=prog,
                    )

            elif etype == "complete":
                final_content = data.get("content")
                final_stats = data.get("stats", {})
                for task_id in tasks.values():
                    progress.update(task_id, completed=1.0)

            elif etype == "error":
                error_msg = data.get("message", "Unknown error")

    if error_msg:
        console.print(Panel(
            f"[red]{error_msg}[/red]",
            title="[red]Error[/red]",
            border_style="red",
        ))
        sys.exit(1)

    if final_content is None:
        console.print("[red]No output produced.[/red]")
        sys.exit(1)

    Path(output_path).write_text(final_content, encoding="utf-8")

    if not quiet:
        elapsed = time.time() - start_time
        stats = final_stats or {}

        table = Table.grid(padding=(0, 2))
        table.add_column(style="dim", justify="right")
        table.add_column(style="bold white")
        table.add_row("Files scanned:", f"{stats.get('total_files', 0):,}")
        table.add_row("Files analyzed:", f"{stats.get('filtered_files', 0):,}")
        table.add_row("Target model:", model_name)
        table.add_row("Token budget:", f"{token_budget:,}")
        table.add_row("Actual tokens:", f"{stats.get('actual_tokens', 0):,}")
        table.add_row("Compression:", f"{stats.get('compression_ratio', 0):.1f}x")
        table.add_row("Processing time:", f"{elapsed:.1f}s")
        table.add_row("Output:", f"[cyan]{output_path}[/cyan]")

        console.print(Panel(
            table,
            title="[green]Context generated successfully[/green]",
            border_style="green",
        ))


@main.command("list-models")
def list_models_cmd() -> None:
    """List all supported LLM profiles with their token budgets."""
    _print_models()


@main.command("version")
def version_cmd() -> None:
    """Print the current version."""
    console.print(f"git-context v{__version__}")


@main.command("serve")
@click.option("--port", "-p", default=3000, show_default=True, help="Port to listen on.")
@click.option("--host", default="0.0.0.0", show_default=True, help="Bind address.")
@click.option("--no-open", is_flag=True, default=False, help="Don't auto-open browser.")
def serve(port: int, host: str, no_open: bool) -> None:
    """Start the git-context web UI."""
    from git_context.server import start_server

    console.print(f"\n[bold cyan]git-context[/bold cyan] web UI")
    console.print(f"[dim]Starting on[/dim] [blue]http://localhost:{port}[/blue]\n")
    start_server(host=host, port=port, open_browser=not no_open)
