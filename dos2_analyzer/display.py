"""Rich-based display for character data and optimization suggestions."""

from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.columns import Columns

from .models import Character, SaveMeta, EquipmentSlot, PartyGuide
from .analyzer import BuildAnalysis, BuildComparison, EquipmentNote, Suggestion


console = Console()

# Rarity colors
_RARITY_COLORS = {
    "Common": "white",
    "Uncommon": "green",
    "Rare": "blue",
    "Epic": "magenta",
    "Legendary": "yellow",
    "Divine": "bright_yellow",
    "Unique": "bright_magenta",
}

_SEVERITY_STYLES = {
    "info": "cyan",
    "warning": "yellow",
    "critical": "red bold",
}

_SEVERITY_ICONS = {
    "info": "i",
    "warning": "!",
    "critical": "X",
}


def display_save_info(meta: SaveMeta) -> None:
    """Display save file metadata."""
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column(style="bold cyan")
    table.add_column()

    table.add_row("Level", meta.level_name)
    table.add_row("Difficulty", meta.difficulty_name)
    table.add_row("Saved", meta.timestamp)
    table.add_row("Version", meta.game_version)
    table.add_row("Party", ", ".join(meta.party_names))
    table.add_row("Mods", str(len(meta.mods)))

    console.print(Panel(table, title="[bold]Save Info[/bold]", border_style="blue"))


def display_character_summary(chars: list[Character]) -> None:
    """Display a compact summary table of all party characters."""
    table = Table(title="Party Overview", title_style="bold magenta")
    table.add_column("Name", style="bold")
    table.add_column("Lvl", justify="center")
    table.add_column("HP", justify="right")
    table.add_column("Phys", justify="right", style="dim white")
    table.add_column("Magic", justify="right", style="cyan")
    table.add_column("Skills", justify="center")
    table.add_column("Equipment", justify="center")

    for char in chars:
        name = char.name
        if char.is_dismissed:
            name = f"{char.name} [dim](Dismissed)[/dim]"
        table.add_row(
            name,
            str(char.level) if char.level > 0 else "?",
            f"{char.vitality}/{char.max_vitality}" if char.max_vitality else str(char.vitality),
            str(char.armor),
            str(char.magic_armor),
            str(len([s for s in char.skills if s.is_learned or s.is_activated])),
            str(len(char.equipment)),
        )

    console.print(table)


def display_character_detail(char: Character) -> None:
    """Display detailed character information."""
    # Header
    console.print(f"\n[bold magenta]{'=' * 60}[/bold magenta]")
    console.print(f"[bold white]  {char.name}[/bold white]", end="")
    tags = []
    if char.is_origin:
        tags.append("Origin")
    else:
        tags.append("Custom")
    if char.is_dismissed:
        tags.append("Dismissed")
    console.print(f"  [dim]({', '.join(tags)})[/dim]")

    # Vitals
    vitals = Table(show_header=False, box=None, padding=(0, 1))
    vitals.add_column(style="bold")
    vitals.add_column()
    if char.max_vitality:
        vitals.add_row("HP", f"[green]{char.vitality}[/green] / {char.max_vitality}")
    if char.max_armor:
        vitals.add_row("Physical Armour", f"[white]{char.armor}[/white] / {char.max_armor}")
    if char.max_magic_armor:
        vitals.add_row("Magic Armour", f"[cyan]{char.magic_armor}[/cyan] / {char.max_magic_armor}")
    vitals.add_row("XP", f"{char.experience:,}")
    console.print(vitals)

    # Attributes
    _display_attributes(char)

    # Abilities
    _display_abilities(char)

    # Talents
    if char.talents:
        talent_text = ", ".join(f"[yellow]{t}[/yellow]" for t in char.talents)
        console.print(Panel(talent_text, title="[bold]Talents[/bold]", border_style="yellow"))

    # Skills
    _display_skills(char)

    # Equipment
    _display_equipment(char)


def _display_attributes(char: Character) -> None:
    """Display character attributes."""
    attrs = char.attributes
    table = Table(title="Attributes", title_style="bold", show_lines=False)
    for name in ["STR", "FIN", "INT", "CON", "MEM", "WIT"]:
        table.add_column(name, justify="center", style="bold")

    values = [attrs.strength, attrs.finesse, attrs.intelligence,
              attrs.constitution, attrs.memory, attrs.wits]

    styled = []
    for v in values:
        if v > 14:
            styled.append(f"[bold green]{v}[/bold green]")
        elif v > 10:
            styled.append(f"[green]{v}[/green]")
        elif v == 10:
            styled.append(f"[dim]{v}[/dim]")
        else:
            styled.append(f"[red]{v}[/red]")

    table.add_row(*styled)
    console.print(table)


def _display_abilities(char: Character) -> None:
    """Display character abilities split into combat and civil."""
    abilities = char.abilities

    # Combat abilities
    combat = {
        "Warfare": abilities.warfare, "Huntsman": abilities.huntsman,
        "Scoundrel": abilities.scoundrel, "Pyrokinetic": abilities.pyrokinetic,
        "Hydrosophist": abilities.hydrosophist, "Aerotheurge": abilities.aerotheurge,
        "Geomancer": abilities.geomancer, "Necromancer": abilities.necromancer,
        "Summoning": abilities.summoning, "Polymorph": abilities.polymorph,
    }
    weapon = {
        "Single-Handed": abilities.single_handed, "Two-Handed": abilities.two_handed,
        "Ranged": abilities.ranged, "Dual Wielding": abilities.dual_wielding,
        "Shield": abilities.shield, "Retribution": abilities.retribution,
        "Perseverance": abilities.perseverance,
    }
    civil = {
        "Persuasion": abilities.persuasion, "Lucky Charm": abilities.lucky_charm,
        "Bartering": abilities.bartering, "Loremaster": abilities.loremaster,
        "Telekinesis": abilities.telekinesis, "Sneaking": abilities.sneaking,
        "Thievery": abilities.thievery, "Leadership": abilities.leadership,
    }

    # Only show non-zero abilities
    active_combat = {k: v for k, v in combat.items() if v > 0}
    active_weapon = {k: v for k, v in weapon.items() if v > 0}
    active_civil = {k: v for k, v in civil.items() if v > 0}

    if active_combat or active_weapon:
        table = Table(title="Combat Abilities", title_style="bold", show_header=False, box=None)
        table.add_column(style="bold cyan", width=16)
        table.add_column(justify="right", width=3)
        table.add_column(width=12)  # bar

        for name, val in sorted({**active_combat, **active_weapon}.items(), key=lambda x: -x[1]):
            bar = "[green]" + "█" * val + "[/green]" + "[dim]░[/dim]" * max(0, 10 - val)
            table.add_row(name, str(val), bar)

        console.print(table)

    if active_civil:
        table = Table(title="Civil Abilities", title_style="bold", show_header=False, box=None)
        table.add_column(style="bold cyan", width=16)
        table.add_column(justify="right", width=3)

        for name, val in sorted(active_civil.items(), key=lambda x: -x[1]):
            table.add_row(name, str(val))

        console.print(table)


def _display_skills(char: Character) -> None:
    """Display character skills grouped by memorized/learned."""
    memorized = [s for s in char.skills if s.is_activated]
    learned_only = [s for s in char.skills if s.is_learned and not s.is_activated]

    if memorized:
        skills_text = ", ".join(f"[green]{s.display_name}[/green]" for s in memorized)
        console.print(Panel(
            skills_text,
            title=f"[bold]Memorized Skills ({len(memorized)})[/bold]",
            border_style="green",
        ))

    if learned_only:
        skills_text = ", ".join(f"[dim]{s.display_name}[/dim]" for s in learned_only)
        console.print(Panel(
            skills_text,
            title=f"[bold]Learned (not memorized) ({len(learned_only)})[/bold]",
            border_style="dim",
        ))


def _display_equipment(char: Character) -> None:
    """Display equipped items."""
    if not char.equipment:
        return

    table = Table(title="Equipment", title_style="bold")
    table.add_column("Slot", style="bold", width=10)
    table.add_column("Item", width=35)
    table.add_column("Type", width=10)
    table.add_column("Lvl", justify="center", width=4)

    for eq in sorted(char.equipment, key=lambda e: e.slot.value):
        color = _RARITY_COLORS.get(eq.item_type, "white")
        level_str = str(eq.level) if eq.level > 0 else "?"
        table.add_row(
            eq.slot.name.title(),
            f"[{color}]{eq.display_name}[/{color}]",
            f"[{color}]{eq.item_type}[/{color}]",
            level_str,
        )

    console.print(table)


def display_analysis(analysis: BuildAnalysis) -> None:
    """Display build analysis and optimization suggestions."""
    # Archetype
    confidence_bar = "█" * int(analysis.archetype_confidence * 10)
    confidence_pct = f"{analysis.archetype_confidence:.0%}"

    console.print(f"\n[bold cyan]Detected Build:[/bold cyan] [bold]{analysis.detected_archetype}[/bold] "
                  f"[dim]({confidence_pct} confidence)[/dim]")

    # Skill school breakdown
    if analysis.skill_schools:
        schools_text = " | ".join(
            f"[bold]{school}[/bold]: {count}"
            for school, count in sorted(analysis.skill_schools.items(), key=lambda x: -x[1])
        )
        console.print(f"  Skill schools: {schools_text}")

    # Suggestions
    if analysis.suggestions:
        console.print(f"\n[bold]Suggestions ({len(analysis.suggestions)}):[/bold]")
        for sug in analysis.suggestions:
            icon = _SEVERITY_ICONS[sug.severity]
            style = _SEVERITY_STYLES[sug.severity]
            console.print(f"  [{style}][{icon}][/{style}] [{style}]{sug.message}[/{style}]")
    else:
        console.print("\n[green]No suggestions — build looks solid![/green]")


def display_build_comparison(comp: BuildComparison) -> None:
    """Display build guide comparison results."""
    console.print(f"\n[bold magenta]{'=' * 60}[/bold magenta]")
    console.print(f"[bold]Build Comparison:[/bold] [cyan]{comp.character_name}[/cyan] vs [yellow]{comp.guide_name}[/yellow]")

    # --- Abilities ---
    if comp.abilities:
        table = Table(
            title="Ability Progress", title_style="bold",
            show_header=True, header_style="bold",
        )
        table.add_column("#", justify="right", style="dim", width=3)
        table.add_column("Ability", style="bold cyan", width=16)
        table.add_column("Current", justify="center", width=7)
        table.add_column("Target", justify="center", width=7)
        table.add_column("Progress", width=20)
        table.add_column("", width=3)

        for ab in comp.abilities:
            target_str = str(ab.target) if isinstance(ab.target, int) else ab.target
            max_val = ab.target if isinstance(ab.target, int) else 10
            filled = min(ab.current, max_val) if isinstance(max_val, int) else ab.current
            bar_len = max_val if isinstance(max_val, int) else 10

            filled_blocks = min(filled, bar_len)
            empty_blocks = max(0, bar_len - filled_blocks)
            color = "green" if ab.met else "yellow" if ab.gap <= 3 else "red"
            bar = f"[{color}]{'█' * filled_blocks}[/{color}][dim]{'░' * empty_blocks}[/dim]"

            icon = "[green]✓[/green]" if ab.met else f"[red]-{ab.gap}[/red]"
            table.add_row(
                str(ab.priority),
                ab.display_name,
                str(ab.current),
                target_str,
                bar,
                icon,
            )

        console.print(table)

    # --- Attributes ---
    if comp.attributes:
        table = Table(
            title="Attribute Progress", title_style="bold",
            show_header=True, header_style="bold",
        )
        table.add_column("#", justify="right", style="dim", width=3)
        table.add_column("Attribute", style="bold cyan", width=16)
        table.add_column("Current", justify="center", width=7)
        table.add_column("Target", justify="center", width=7)
        table.add_column("", width=3)

        for at in comp.attributes:
            target_str = str(at.target) if isinstance(at.target, int) else at.target
            icon = "[green]✓[/green]" if at.met else f"[red]-{at.gap}[/red]" if at.gap > 0 else "[dim]~[/dim]"
            table.add_row(
                str(at.priority),
                at.display_name,
                str(at.current),
                target_str,
                icon,
            )

        console.print(table)

    # --- Talents ---
    if comp.talents_have or comp.talents_missing:
        total = len(comp.talents_have) + len(comp.talents_missing)
        talent_parts = []
        for t in comp.talents_have:
            talent_parts.append(f"[green]✓ {t}[/green]")
        for t in comp.talents_missing:
            talent_parts.append(f"[red]✗ {t}[/red]")
        talent_text = "\n".join(talent_parts)
        console.print(Panel(
            talent_text,
            title=f"[bold]Talents ({len(comp.talents_have)}/{total})[/bold]",
            border_style="yellow",
        ))

    # --- Skills ---
    if comp.skills_core_have or comp.skills_core_missing:
        total = len(comp.skills_core_have) + len(comp.skills_core_missing)
        parts = []
        for s in comp.skills_core_have:
            parts.append(f"[green]✓ {s}[/green]")
        for s in comp.skills_core_missing:
            parts.append(f"[red]✗ {s}[/red]")
        console.print(Panel(
            "\n".join(parts),
            title=f"[bold]Core Skills ({len(comp.skills_core_have)}/{total})[/bold]",
            border_style="green",
        ))

    if comp.skills_optional_have or comp.skills_optional_missing:
        total = len(comp.skills_optional_have) + len(comp.skills_optional_missing)
        parts = []
        for s in comp.skills_optional_have:
            parts.append(f"[green]✓ {s}[/green]")
        for s in comp.skills_optional_missing:
            parts.append(f"[dim]○ {s}[/dim]")
        console.print(Panel(
            "\n".join(parts),
            title=f"[bold]Optional Skills ({len(comp.skills_optional_have)}/{total})[/bold]",
            border_style="dim",
        ))

    # --- Equipment ---
    if comp.equipment_notes:
        _display_equipment_comparison(comp.equipment_notes)

    # --- Suggestions ---
    if comp.suggestions:
        console.print(f"\n[bold]Action Items ({len(comp.suggestions)}):[/bold]")
        for sug in comp.suggestions:
            icon = _SEVERITY_ICONS[sug.severity]
            style = _SEVERITY_STYLES[sug.severity]
            console.print(f"  [{style}][{icon}][/{style}] [{style}]{sug.message}[/{style}]")
    else:
        console.print("\n[bold green]Build is on track — no gaps![/bold green]")


def _display_equipment_comparison(notes: list[EquipmentNote]) -> None:
    """Display equipment comparison table."""
    _MATCH_STYLE = {
        "good": ("green", "✓"),
        "partial": ("yellow", "~"),
        "mismatch": ("red", "✗"),
        "empty": ("dim red", "—"),
    }

    table = Table(
        title="Equipment Comparison", title_style="bold",
        show_header=True, header_style="bold",
    )
    table.add_column("Slot", style="bold", width=12)
    table.add_column("Guide Recommends", width=30)
    table.add_column("Current", width=25)
    table.add_column("", width=3)

    for en in notes:
        style, icon = _MATCH_STYLE.get(en.match_quality, ("dim", "?"))
        color = _RARITY_COLORS.get(en.current_type, "white")

        guide_col = en.guide_name
        if en.guide_stats:
            guide_col += f"\n[dim]{en.guide_stats}[/dim]"

        if en.match_quality == "empty":
            current_col = f"[dim red]Empty[/dim red]"
        else:
            level_str = f" Lv.{en.current_level}" if en.current_level > 0 else ""
            current_col = f"[{color}]{en.current_item}[/{color}]\n[dim]{en.current_type}{level_str}[/dim]"

        table.add_row(en.guide_slot, guide_col, current_col, f"[{style}]{icon}[/{style}]")

    console.print(table)


def display_party_guide(guide: PartyGuide) -> None:
    """Display party strategy guide with Rich formatting."""
    # Title
    console.print(f"\n[bold magenta]{'=' * 60}[/bold magenta]")
    console.print(f"[bold white]  Party Guide: {guide.name}[/bold white]")
    if guide.description:
        console.print(f"  [dim]{guide.description}[/dim]")
    console.print()

    # Composition table
    comp_table = Table(title="Party Composition", title_style="bold magenta")
    comp_table.add_column("Character", style="bold")
    comp_table.add_column("Build", style="cyan")
    if guide.has_save_data:
        comp_table.add_column("Readiness", justify="center")

    for char, build_name in guide.members.items():
        if guide.has_save_data:
            cr = guide.readiness.get(char)
            if cr:
                pct = cr.overall_pct * 100
                color = "green" if pct >= 70 else "yellow" if pct >= 40 else "red"
                comp_table.add_row(char, build_name, f"[{color}]{pct:.0f}%[/{color}]")
            else:
                comp_table.add_row(char, build_name, "[dim]?[/dim]")
        else:
            comp_table.add_row(char, build_name)
    console.print(comp_table)

    # Damage profile bar
    if guide.damage_profile:
        total = sum(guide.damage_profile.values())
        parts = []
        for dtype, count in guide.damage_profile.items():
            pct = count / total * 100
            color = "red" if dtype == "physical" else "cyan" if dtype == "magic" else "yellow"
            parts.append(f"[{color}]{dtype.title()}: {count} ({pct:.0f}%)[/{color}]")
        console.print(Panel(
            " | ".join(parts),
            title="[bold]Damage Split[/bold]",
            border_style="blue",
        ))

    # Role coverage
    if guide.role_coverage:
        role_table = Table(title="Role Coverage", title_style="bold")
        role_table.add_column("Role", style="bold yellow")
        role_table.add_column("Covered By")

        for role, labels in sorted(guide.role_coverage.items()):
            role_display = role.replace("_", " ").title()
            role_table.add_row(role_display, ", ".join(labels))
        console.print(role_table)

    # Combos
    if guide.combos:
        ready_count = sum(1 for c in guide.combos if c.ready is True)
        total = len(guide.combos)
        title = f"Skill Combos ({total})"
        if guide.has_save_data:
            title = f"Skill Combos ({ready_count}/{total} ready)"
        console.print(f"\n[bold green]{title}:[/bold green]")
        for i, combo in enumerate(guide.combos, 1):
            cross = len(set(combo.characters)) > 1
            # Readiness indicator
            if combo.ready is True:
                status = "[green]✓[/green]"
            elif combo.ready is False:
                status = "[red]✗[/red]"
            else:
                status = ""
            marker = "[bold green]⚡[/bold green]" if cross else "[dim]•[/dim]"
            skills = " + ".join(f"[cyan]{s}[/cyan]" for s in combo.skills)
            chars = " → ".join(combo.characters)
            console.print(f"  {marker} {status} [bold]{combo.name}[/bold]: {skills}")
            console.print(f"      [dim]{combo.effect}[/dim]")
            if combo.missing_skills:
                missing = ", ".join(f"[red]{s}[/red]" for s in combo.missing_skills)
                console.print(f"      [dim]Missing: {missing}[/dim]")
            console.print(f"      [dim italic]({chars})[/dim italic]")

    # Conflicts
    if guide.conflicts:
        console.print(f"\n[bold red]Conflicts ({len(guide.conflicts)}):[/bold red]")
        for conflict in guide.conflicts:
            console.print(f"  [red]⚠[/red] [bold]{conflict.source}[/bold]: {conflict.warning}")
            if conflict.builds_affected:
                console.print(f"      [dim]Affects: {', '.join(conflict.builds_affected)}[/dim]")

    # Initiative order
    if guide.initiative_order:
        init_table = Table(title="Suggested Initiative Order", title_style="bold")
        init_table.add_column("#", justify="center", style="bold yellow", width=3)
        init_table.add_column("Character", style="bold")
        init_table.add_column("Build", style="cyan")
        init_table.add_column("Rationale", style="dim")

        for i, (char, build_name, rationale) in enumerate(guide.initiative_order, 1):
            init_table.add_row(str(i), char, build_name, rationale)
        console.print(init_table)

    # Encounter phases
    if guide.phases:
        console.print(f"\n[bold]Encounter Phases:[/bold]")
        for phase in guide.phases:
            console.print(Panel(
                _format_phase_actions(phase.actions),
                title=f"[bold]{phase.name}[/bold]",
                subtitle=f"[dim]{phase.description[:80]}...[/dim]" if len(phase.description) > 80 else f"[dim]{phase.description}[/dim]",
                border_style="magenta",
            ))

    # Party readiness summary
    if guide.has_save_data and guide.readiness:
        console.print(f"\n[bold]Party Readiness:[/bold]")
        ready_table = Table(show_header=True, header_style="bold")
        ready_table.add_column("Character", style="bold")
        ready_table.add_column("Build", style="cyan")
        ready_table.add_column("Skills", justify="center", width=8)
        ready_table.add_column("Abilities", justify="center", width=10)
        ready_table.add_column("Talents", justify="center", width=8)
        ready_table.add_column("Overall", justify="center", width=8)
        ready_table.add_column("Key Gaps")

        for char_name, cr in guide.readiness.items():
            def _pct_cell(val: float) -> str:
                color = "green" if val >= 0.7 else "yellow" if val >= 0.4 else "red"
                return f"[{color}]{val:.0%}[/{color}]"

            gaps = "; ".join(cr.key_gaps[:3]) if cr.key_gaps else "[green]On track[/green]"
            ready_table.add_row(
                cr.character_name,
                cr.build_name,
                _pct_cell(cr.core_skills_pct),
                _pct_cell(cr.abilities_pct),
                _pct_cell(cr.talents_pct),
                _pct_cell(cr.overall_pct),
                gaps,
            )
        console.print(ready_table)

    # Synergies
    if guide.synergies:
        console.print(f"\n[bold cyan]Party Synergies:[/bold cyan]")
        for syn in guide.synergies:
            console.print(f"  {syn}")

    console.print()


def _format_phase_actions(actions: dict[str, str]) -> str:
    """Format phase actions for Rich Panel content."""
    lines = []
    for label, action in actions.items():
        # Truncate long action text
        short = action[:200] + "..." if len(action) > 200 else action
        lines.append(f"[bold]{label}[/bold]: {short}")
    return "\n".join(lines)


def display_save_list(saves: list[dict]) -> None:
    """Display a list of available saves."""
    table = Table(title="Available Saves", title_style="bold")
    table.add_column("#", justify="right", style="dim", width=4)
    table.add_column("Name", style="bold")
    table.add_column("Profile", style="dim")
    table.add_column("Modified", style="cyan")
    table.add_column("Size", justify="right")

    for i, save in enumerate(saves, 1):
        modified = datetime.fromtimestamp(save["modified"]).strftime("%Y-%m-%d %H:%M")
        size_mb = save["size"] / (1024 * 1024)
        table.add_row(str(i), save["name"], save["profile"], modified, f"{size_mb:.1f} MB")

    console.print(table)
