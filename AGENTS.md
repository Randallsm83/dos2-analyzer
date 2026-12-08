# AGENTS.md

Guidance for AI coding agents working in this repository.

## Project Overview

DOS2 Save Analyzer is a Python CLI tool that reads Divinity: Original Sin 2 `.lsv` save files, extracts character data, and provides build analysis, optimization suggestions, and party strategy guides. It outputs to both the terminal (via Rich) and standalone HTML reports.

## Prerequisites

- **Python 3.12+** (via mise)
- **lslib Divine.exe** at `~/.local/share/lslib/ExportTool/Packed/Tools/Divine.exe` — used to extract `.lsv` save archives and convert `.lsf` → `.lsx` (XML)
- **DOS2 save files** auto-discovered from `~/Documents/Larian Studios/Divinity Original Sin 2 Definitive Edition/PlayerProfiles/`
- **Windows host** — `extractor.py` runs `Divine.exe` directly via `subprocess` (no wine/mono wrapper), so save extraction does not work as-is on macOS or Linux

## Build & Run Commands

```sh
# Install in editable mode
pip install -e .

# Run without installing
python -m dos2_analyzer.cli

# CLI entry point (after install)
dos2-analyzer
dos2-analyzer --list
dos2-analyzer --optimize
dos2-analyzer --save QuickSave --character Fane --optimize
dos2-analyzer --party builds/parties/example.yaml --save QuickSave --html auto
dos2-analyzer --build builds/ranger.yaml --character Sebille
```

There is no linter, formatter, or test runner configured. There is no `tests/` directory. No CI/CD pipeline exists.

## Dependencies

Defined in `pyproject.toml` — `lxml`, `click`, `rich`, `pyyaml`. Build backend is `hatchling`.

## Architecture

### Data Flow Pipeline

The CLI orchestrates a linear pipeline:

1. **Extract** (`extractor.py`) — Calls `Divine.exe` via subprocess to unpack `.lsv` → `.lsf`, then convert `.lsf` → `.lsx` (XML) into a temp directory.
2. **Parse** (`parser.py`) — Uses `lxml.etree.iterparse` (streaming) for the ~67MB `globals.lsx`. Two-pass approach: first pass finds Character nodes, second pass matches Item nodes to character inventories via handle references. Parses `meta.lsx` for save metadata.
3. **Analyze** (`analyzer.py`) — Detects build archetypes via weighted scoring (abilities, attributes, talents, skills). Compares characters against `BuildGuide` targets. Generates `Suggestion` objects with category/severity.
4. **Display** (`display.py`) — Rich-based terminal output with panels, tables, and colored bars.
5. **HTML Report** (`html_report.py`) — Generates self-contained HTML files with inline CSS. Can auto-open in browser.

### Key Modules

- **`models.py`** — All dataclasses: `Character`, `Abilities`, `Attributes`, `Skill`, `Equipment`, `BuildGuide`, `PartyGuide`, `SaveMeta`, etc. Contains DOS2 game constants (equipment slot enums, talent bitfields, ability index maps, equipment name tables).
- **`game_data.py`** — Static game knowledge: skill→school mapping (`_SKILL_PATTERNS`), archetype definitions (`ARCHETYPES`), XP/level tables, surface interaction rules, cross-character skill combos, surface conflicts, role classification keywords.
- **`build_import.py`** — Loads build guides from either HTML (parsing CSS classes like `.stat-card`, `.skill-tag.core`, `.priority-list`) or YAML files. Normalizes ability/attribute names via alias dictionaries.
- **`party_guide.py`** — Cross-build analysis: loads party YAML (maps character→build file), detects damage profile (physical/magic split), role coverage, skill combos across builds, surface conflicts, initiative order, encounter phases. Optionally integrates save data for readiness scoring.
- **`parser.py`** — Talent parsing uses bitfield decoding (4×uint32 fields, 128 talent bits). Character name resolution has a 4-step fallback: PlayerCustomData → origin template UUID → PlayerData template → meta party names. Equipment level uses `LevelOverride` or `TreasureLevel` (not the `Level` attribute which is always empty).

### Build Guide System

Build guides live in `builds/` as YAML files defining target attributes, abilities, talents, core/optional skills, equipment, playstyle turns, and party synergy notes. Party compositions are defined in `builds/parties/` as YAML files mapping character names to build filenames; only `example.yaml` is tracked, the rest are gitignored. The `builds/generate_html.py` script converts YAML guides into styled standalone HTML pages.

### DOS2-Specific Parsing Details

- Save files are Larian's packed `.lsv` format → must be extracted with Divine.exe
- The XML uses a custom schema: `<node id="...">` with `<attribute id="..." value="..."/>` children, not standard XML element names
- Abilities are stored as indexed arrays (not named), requiring the `_ABILITY_FIELD_MAP` in `parser.py`
- Talents are stored as bitfield integers across 4 uint32 nodes — decoded by `_parse_talent_bitfields`
- Items are separate top-level nodes in `globals.lsx`, linked to characters via `Parent`→`Inventory` handle matching
- Hidden helmets (cosmetic toggle) drop their `Slot` attribute entirely — detected via stats ID keywords
