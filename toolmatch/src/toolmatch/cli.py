"""CLI interface for toolmatch."""

from __future__ import annotations

from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .recommender import ToolRecommender
from .registry import ToolRegistry

app = typer.Typer(
    name="toolmatch",
    help="🎯 AI-powered tool selection — matches your goals to the best available tools",
    add_completion=False,
    no_args_is_help=True,
)
console = Console()


@app.command()
def match(
    goal: Annotated[str, typer.Argument(help="Your goal (e.g., 'make a youtube short', 'transcribe audio')")],
    top: Annotated[int, typer.Option("--top", "-t", help="Number of recommendations")] = 3,
    verbose: Annotated[bool, typer.Option("--verbose", "-v", help="Show detailed explanations")] = False,
    source: Annotated[str | None, typer.Option("--source", "-s", help="Filter by source (skill, mcp, builtin, plugin)")] = None,
) -> None:
    """Find the best tools for your goal."""
    registry = ToolRegistry()
    with console.status("[cyan]Discovering available tools...[/cyan]"):
        tools = registry.discover()

    if source:
        tools = [t for t in tools if t.source == source]
        if not tools:
            console.print(f"[red]No tools found for source: {source}[/red]")
            raise typer.Exit(1)

    recommender = ToolRecommender(registry)
    recommendations = recommender.recommend(goal, top_k=top)

    if not recommendations:
        console.print("[yellow]No matching tools found. Try a different query or check your installed skills/plugins.[/yellow]")
        return

    console.print(f"\n[bold]🎯 Goal:[/bold] {goal}\n")

    for i, rec in enumerate(recommendations, 1):
        _print_recommendation(console, rec, goal, i, verbose)

    # Summary table
    _print_summary_table(console, recommendations)


@app.command()
def list(
    source: Annotated[str | None, typer.Option("--source", "-s", help="Filter by source")] = None,
    detail: Annotated[bool, typer.Option("--detail", "-d", help="Show descriptions")] = False,
) -> None:
    """List all discovered tools."""
    registry = ToolRegistry()
    with console.status("[cyan]Discovering tools...[/cyan]"):
        tools = registry.discover()

    if source:
        tools = [t for t in tools if t.source == source]

    if not tools:
        console.print("[yellow]No tools found.[/yellow]")
        return

    table = Table(title="Available Tools", show_header=True, header_style="bold cyan")
    table.add_column("#", style="dim", width=3)
    table.add_column("Name", style="bold")
    table.add_column("Source", style="green")
    if detail:
        table.add_column("Description")
        table.add_column("Capabilities")

    for i, tool in enumerate(tools, 1):
        row = [str(i), tool.name, tool.source]
        if detail:
            row.extend([tool.description[:80] + "..." if len(tool.description) > 80 else tool.description,
                       ", ".join(tool.capabilities[:4]) + ("..." if len(tool.capabilities) > 4 else "")])
        table.add_row(*row)

    console.print(table)
    console.print(f"\n[dim]Total: {len(tools)} tools[/dim]")


@app.command()
def info(
    name: Annotated[str, typer.Argument(help="Tool name to inspect")],
) -> None:
    """Show detailed info for a specific tool."""
    registry = ToolRegistry()
    registry.discover()
    tool = registry.get_by_name(name)

    if not tool:
        console.print(f"[red]Tool not found: {name}[/red]")
        # Suggest similar
        results = registry.search(name, top_k=3)
        if results:
            console.print("\n[dim]Did you mean:[/dim]")
            for t, score in results:
                console.print(f"  • {t.name} ({t.source}) — {score:.0%} match")
        raise typer.Exit(1)

    content = [
        f"[bold]{tool.name}[/bold]",
        f"[green]Source:[/green] {tool.source}",
        f"[cyan]Description:[/cyan] {tool.description}",
    ]

    if tool.capabilities:
        content.append(f"[yellow]Capabilities:[/yellow] {', '.join(tool.capabilities)}")

    if tool.metadata:
        content.append(f"[dim]Metadata:[/dim] {tool.metadata}")

    console.print(Panel("\n".join(content), title="Tool Info", border_style="blue"))


@app.command()
def discover() -> None:
    """Force re-discovery of tools (useful after installing new skills/plugins)."""
    registry = ToolRegistry()
    with console.status("[cyan]Discovering tools...[/cyan]"):
        tools = registry.discover()

    by_source: dict[str, int] = {}
    for tool in tools:
        by_source[tool.source] = by_source.get(tool.source, 0) + 1

    console.print("[green]✓ Discovery complete[/green]\n")
    for source, count in sorted(by_source.items()):
        console.print(f"  {source}: {count} tools")
    console.print(f"\n[bold]Total:[/bold] {len(tools)} tools")


def _print_recommendation(console: Console, rec, goal: str, index: int, verbose: bool) -> None:
    """Print a single recommendation."""
    tool = rec.tool
    score_pct = f"{rec.score:.0%}"

    # Build content
    lines = [
        f"[bold]{index}. {tool.name}[/bold] [green]({tool.source})[/green] — {score_pct} match",
        f"   {tool.description}",
    ]

    if rec.reason:
        lines.append(f"   [dim]Why:[/dim] {rec.reason}")

    if tool.capabilities:
        lines.append(f"   [yellow]Capabilities:[/yellow] {', '.join(tool.capabilities[:5])}")

    if verbose:
        lines.append(f"   [dim]Path:[/dim] {tool.metadata.get('path', 'N/A')}")

    console.print(Panel("\n".join(lines), border_style="blue" if index == 1 else "dim"))

    if verbose and rec.alternatives:
        console.print("   [dim]Alternatives:[/dim]")
        for alt in rec.alternatives:
            alt_score = alt.matches(goal)
            console.print(f"     • {alt.name} ({alt.source}) — {alt_score:.0%}")


def _print_summary_table(console: Console, recommendations) -> None:
    """Print summary comparison table."""
    table = Table(title="Quick Comparison", show_header=True, header_style="bold cyan")
    table.add_column("Rank", justify="center", width=4)
    table.add_column("Tool", style="bold")
    table.add_column("Source", style="green")
    table.add_column("Match", justify="right")
    table.add_column("Key Capabilities")

    for i, rec in enumerate(recommendations, 1):
        caps = ", ".join(rec.tool.capabilities[:3])
        table.add_row(
            str(i),
            rec.tool.name,
            rec.tool.source,
            f"{rec.score:.0%}",
            caps + ("..." if len(rec.tool.capabilities) > 3 else ""),
        )

    console.print()
    console.print(table)


def main() -> None:
    """Entry point for console script."""
    app()


if __name__ == "__main__":
    main()
