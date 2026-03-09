"""CLI entry point for DOS2 Save Analyzer."""

import shutil
import tempfile
from datetime import datetime
from pathlib import Path

import click
from rich.console import Console

from .extractor import list_saves, find_save, extract_save
from .parser import parse_meta, parse_characters
from .analyzer import analyze_character, compare_to_build
from .build_import import load_build_guide
from .display import (
    console,
    display_save_info,
    display_character_summary,
    display_character_detail,
    display_analysis,
    display_build_comparison,
    display_save_list,
    display_party_guide,
)
from .html_report import write_report, write_party_report
from .party_guide import load_party_plan, generate_party_guide


@click.group(invoke_without_command=True)
@click.option("--save", "-s", "save_name", default=None, help="Save file name (default: most recent)")
@click.option("--character", "-c", "char_name", default=None, help="Show details for a specific character")
@click.option("--optimize", "-o", is_flag=True, help="Show optimization suggestions")
@click.option("--build", "-b", "build_path", default=None, type=click.Path(exists=True), help="Build guide file (.html or .yaml) to compare against")
@click.option("--party", "-p", "party_path", default=None, type=click.Path(exists=True), help="Party YAML file for party strategy guide")
@click.option("--list", "-l", "list_saves_flag", is_flag=True, help="List available saves")
@click.option("--html", "html_output", default=None, type=click.Path(), is_eager=False, help="Generate HTML report (path or 'auto' for auto-named file)")
@click.pass_context
def main(ctx, save_name, char_name, optimize, build_path, party_path, list_saves_flag, html_output):
    """DOS2 Save Analyzer — analyze your Divinity: Original Sin 2 builds."""
    if list_saves_flag:
        saves = list_saves()
        if not saves:
            console.print("[red]No save files found[/red]")
            return
        display_save_list(saves)
        return

    if ctx.invoked_subcommand is not None:
        return

    if party_path:
        _party_guide(party_path, save_name, html_output)
        return

    # Default action: analyze
    _analyze(save_name, char_name, optimize, build_path, html_output)


def _analyze(
    save_name: str | None,
    char_name: str | None,
    optimize: bool,
    build_path: str | None = None,
    html_output: str | None = None,
) -> None:
    """Core analysis workflow."""
    # Load build guide if provided
    guide = None
    if build_path:
        with console.status("[bold cyan]Loading build guide..."):
            guide = load_build_guide(Path(build_path))
            console.print(f"[dim]Build guide: {guide.name}[/dim]")

    # Find the save file
    with console.status("[bold cyan]Finding save file..."):
        lsv_path = find_save(save_name)
        console.print(f"[dim]Save: {lsv_path.parent.name}[/dim]")

    # Extract and convert
    tmp_dir = Path(tempfile.mkdtemp(prefix="dos2_analyzer_"))
    try:
        with console.status("[bold cyan]Extracting save file..."):
            xml_dir = extract_save(lsv_path, tmp_dir)

        # Parse metadata
        with console.status("[bold cyan]Parsing save metadata..."):
            meta = parse_meta(xml_dir)

        display_save_info(meta)

        # Parse characters
        with console.status("[bold cyan]Parsing character data (this may take a moment)..."):
            characters = parse_characters(xml_dir, meta)

        if not characters:
            console.print("[yellow]No player characters found in save[/yellow]")
            return

        active = [c for c in characters if not c.is_dismissed]
        dismissed = [c for c in characters if c.is_dismissed]
        parts = [f"{len(active)} party member(s)"]
        if dismissed:
            parts.append(f"{len(dismissed)} dismissed")
        console.print(f"\n[bold]Found {', '.join(parts)}[/bold]\n")

        # Collect comparisons/analyses for HTML report
        comparisons = {}
        analyses = {}

        # Determine which characters to process
        if char_name:
            target_chars = []
            for c in characters:
                if c.name.lower() == char_name.lower():
                    target_chars = [c]
                    break
            if not target_chars:
                for c in characters:
                    if char_name.lower() in c.name.lower():
                        target_chars = [c]
                        break
            if not target_chars:
                console.print(f"[red]Character '{char_name}' not found.[/red]")
                console.print(f"Available: {', '.join(c.name for c in characters)}")
                return
        else:
            target_chars = characters
            display_character_summary(characters)

        # Process each character
        for char in target_chars:
            display_character_detail(char)
            if guide:
                comp = compare_to_build(char, guide)
                display_build_comparison(comp)
                comparisons[char.name] = comp
            elif optimize:
                analysis = analyze_character(char)
                display_analysis(analysis)
                analyses[char.name] = analysis

        # Generate HTML report if requested
        if html_output is not None:
            if html_output == "" or html_output.lower() == "auto":
                # Auto-generate filename
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                if char_name and target_chars:
                    slug = target_chars[0].name.lower().replace(" ", "_")
                    html_path = Path(f"dos2_report_{slug}_{ts}.html")
                else:
                    html_path = Path(f"dos2_report_{ts}.html")
            else:
                html_path = Path(html_output)

            with console.status("[bold cyan]Generating HTML report..."):
                write_report(
                    output_path=html_path,
                    meta=meta,
                    characters=target_chars,
                    comparisons=comparisons if comparisons else None,
                    analyses=analyses if analyses else None,
                    guide=guide,
                    open_browser=True,
                )
            console.print(f"\n[bold green]HTML report saved:[/bold green] {html_path.resolve()}")

    finally:
        # Clean up temp files
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _party_guide(
    party_path: str,
    save_name: str | None = None,
    html_output: str | None = None,
) -> None:
    """Generate a party strategy guide."""
    party_file = Path(party_path)

    with console.status("[bold cyan]Loading party plan..."):
        plan, builds = load_party_plan(party_file)
        console.print(f"[dim]Party: {plan.name} — {len(plan.members)} members[/dim]")

    # Load save data FIRST so it can be integrated into the guide
    save_characters: dict[str, object] | None = None
    tmp_dir = None
    try:
        if save_name:
            tmp_dir = Path(tempfile.mkdtemp(prefix="dos2_party_"))
            with console.status("[bold cyan]Loading save for party analysis..."):
                lsv_path = find_save(save_name)
                xml_dir = extract_save(lsv_path, tmp_dir)
                meta = parse_meta(xml_dir)
                characters = parse_characters(xml_dir, meta)

            # Match save characters to party members
            save_characters = {}
            for char_name in plan.members:
                for char in characters:
                    if char.name.lower() == char_name.lower():
                        save_characters[char_name] = char
                        break
            if save_characters:
                matched = len(save_characters)
                console.print(f"[dim]Matched {matched}/{len(plan.members)} party members in save[/dim]")

        # Generate guide with save data integrated
        with console.status("[bold cyan]Generating party strategy guide..."):
            guide = generate_party_guide(plan, builds, save_characters)

        display_party_guide(guide)

        # Per-character build comparisons (detailed)
        if save_characters:
            from .analyzer import compare_to_build
            for char_name, build in builds.items():
                char = save_characters.get(char_name)
                if char:
                    comp = compare_to_build(char, build)
                    display_build_comparison(comp)

        # HTML report
        if html_output is not None:
            if html_output == "" or html_output.lower() == "auto":
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                slug = plan.name.lower().replace(" ", "_").replace("&", "and")
                html_path = Path(f"dos2_party_{slug}_{ts}.html")
            else:
                html_path = Path(html_output)

            with console.status("[bold cyan]Generating HTML party report..."):
                write_party_report(
                    output_path=html_path,
                    guide=guide,
                    builds=builds,
                    open_browser=True,
                )
            console.print(f"\n[bold green]HTML party report saved:[/bold green] {html_path.resolve()}")

    finally:
        if tmp_dir:
            shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
