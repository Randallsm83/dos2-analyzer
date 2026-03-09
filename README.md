# DOS2 Save Analyzer

Analyze your Divinity: Original Sin 2 save files — view party builds, stats, talents, skills, and get optimization suggestions.

## Prerequisites

- **Python 3.12+** (via mise)
- **lslib** — the [Divine CLI tool](https://github.com/Norbyte/lslib) must be installed at `~/.local/share/lslib/ExportTool/Packed/Tools/Divine.exe` (used to extract `.lsv` save files)
- **DOS2 save files** — the tool auto-discovers saves from the standard Steam location: `%LOCALAPPDATA%\Larian Studios\Divinity Original Sin 2 Definitive Edition\PlayerProfiles\`

## Install

```sh
# From the project directory
pip install -e .
```

Or run directly without installing:

```sh
python -m dos2_analyzer.cli
```

## Usage

```sh
# Analyze most recent save (basic overview)
dos2-analyzer

# Analyze with build suggestions
dos2-analyzer --optimize

# List available saves
dos2-analyzer --list

# Analyze a specific save
dos2-analyzer --save QuickSave

# Show details for one character
dos2-analyzer -c Fane

# Combine options
dos2-analyzer -s AutoSave_12 -c Sebille --optimize
```

### Options

| Flag | Short | Description |
|------|-------|-------------|
| `--optimize` | `-o` | Show build optimization suggestions |
| `--save NAME` | `-s` | Target a specific save file |
| `--character NAME` | `-c` | Show details for one character (partial match) |
| `--list` | `-l` | List all available save files |

## What it shows

- **Save info** — level, difficulty, game version, mod count
- **Party overview** — HP, armor, skill/equipment counts
- **Per-character detail** — attributes, combat/civil abilities, talents, memorized & learned skills
- **Build detection** — identifies archetypes (Ranger, Rogue, Pyro/Geo Mage, etc.)
- **Suggestions** — missing key talents, skills, unmemorized skills, summoning breakpoints
