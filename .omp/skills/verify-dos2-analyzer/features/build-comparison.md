# Build guide comparison

A user compares a saved character against a target build guide (one of the shipped `builds/*.yaml` or a styled `builds/*.html` page) and sees ability, attribute, talent, core/optional skill and equipment progress with the gaps to close.

## Sub-features

- `build-yaml` compares against a YAML guide.
- `build-html` compares against an HTML guide (parsed from its `.stat-card`, `.priority-list`, `.skill-tag` markup).
- `build-bad-format` rejects a guide that is neither `.yaml`/`.yml` nor `.html`/`.htm`.
- `build-report` writes the comparison into the HTML analysis report.

## How to get to it (user POV)

- `dos2-analyzer --build builds/ranger.yaml --character Sebille`
- `dos2-analyzer --build builds/ranger_druid.html -c Sebille --html auto`

## Driving it with verify-dos2

Preconditions:

- `verify-dos2 doctor` prints `DOCTOR OK`.
- Every journey except **Bad format** also needs `divine: present` and `saves: present`, on an OS that can execute `Divine.exe`, and a save containing the named character.

- **YAML guide.** Run `verify-dos2 run build-yaml --build "$PWD/builds/ranger.yaml" -c <character>`. `exit=0`; `stdout.txt` starts with `Build guide: Ranger`, then contains `Build Comparison: <character> vs Ranger`, `Ability Progress`, `Attribute Progress`, `Talents (h/n)`, `Core Skills (h/n)`, `Equipment Comparison`, and either gap lines or `Build is on track — no gaps!`.
- **HTML guide.** Run `verify-dos2 run build-html --build "$PWD/builds/ranger_druid.html" -c <character>`. Same blocks, guide name taken from the page's `<h1>`.
- **Bad format (save-free).** Run `verify-dos2 run build-bad-format --build "$PWD/pyproject.toml" -c Sebille`. `exit=1`; `stderr.txt` ends with `ValueError: Unsupported build guide format: .toml (use .html or .yaml)`. The guide is checked before any save lookup, so this runs anywhere.
- **Report.** Run `verify-dos2 run build-report --build "$PWD/builds/ranger.yaml" -c <character> --html report.html`. `files/report.html` exists and `browser-open.log` holds its URL.
- **Proof.** `git-status.before` equals `git-status.after`.

## Gotchas

- Blocked on this Mac and on hal9k-win for the same reasons as [Save analysis](./save-analysis.md): no executable `Divine.exe` at the default path and no DOS2 save.
- The guide loads before the save is located, so with no saves the run prints `Build guide: Ranger` and then exits 1 with `FileNotFoundError: DOS2 save directory not found`. That only proves guide parsing, not the comparison.
- `--build` wins over `--optimize`: with both, only the comparison prints.
- `--build` uses Click's `exists=True`, so a missing guide file exits 2 before the format check; use an existing non-guide file such as `pyproject.toml` for the bad-format journey.
