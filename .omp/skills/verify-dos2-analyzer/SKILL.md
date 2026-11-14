---
name: verify-dos2-analyzer
description: "Drive the dos2-analyzer CLI (Divinity: Original Sin 2 save analyzer and party/build guide generator) the way a user does and capture terminal and HTML evidence. Use when proving a change to party guides, build comparison, save analysis, or HTML reports actually works from the command line."
---

# Verify dos2-analyzer

The user surface is one Click/Rich CLI, `python -m dos2_analyzer.cli` (installed name `dos2-analyzer`). There is no server: every drive is a separate short-lived process. The helper `scripts/verify-dos2` (paths below are relative to the repo root) gives each run its own working directory and captures the command, stdout, stderr, exit code, any files written, and any browser the CLI tried to open.

Two kinds of features exist:

- **Save-free:** the party strategy guide (`--party`), terminal and HTML. Runs on any machine with Python 3.12.
- **Save-backed:** `--list`, plain analysis, `--character`, `--optimize`, `--build`, and `--party ... --save`. These need lslib `Divine.exe` at `~/.local/share/lslib/ExportTool/Packed/Tools/Divine.exe` (executed directly, so Windows only) and DOS2 saves under `~/Documents/Larian Studios/Divinity Original Sin 2 Definitive Edition/PlayerProfiles/<profile>/Savegames/Story/<save>/*.lsv`. `doctor` reports both. When either is missing, report save-backed journeys as not verifiable with that reason; do not fake a save.

Map of features: [features/README.md](features/README.md).

## Launch

```sh
source ~/.config/zsh/agent-env.zsh   # puts uv on PATH in agent shells
.omp/skills/verify-dos2-analyzer/scripts/verify-dos2 launch
```

Creates a Python 3.12 venv at `${XDG_STATE_HOME:-~/.local/state}/verify-dos2-analyzer/venv` and installs the four dependencies from `pyproject.toml` (`uv pip install -r pyproject.toml`). The checkout is not installed or built; runs import it through `PYTHONPATH` with bytecode writing off, so nothing lands in the repo. Ready when it prints `READY venv=... repo=...`. Re-running is idempotent.

## Doctor

```sh
.omp/skills/verify-dos2-analyzer/scripts/verify-dos2 doctor
```

Read-only. Requires `DOCTOR OK`, which means: venv Python >= 3.12, `dos2_analyzer` imports from this checkout (prints its path), `--help` lists `--party`. It also prints the checkout commit and dirty-entry count (never touched), and `divine:` / `saves:` lines saying whether save-backed features can run here. Run it first and again whenever output looks wrong.

## Drive

```sh
.omp/skills/verify-dos2-analyzer/scripts/verify-dos2 run <label> [dos2-analyzer args...]
```

Runs `python -m dos2_analyzer.cli <args>` with cwd set to a fresh `work/<label>-<timestamp>/` directory, `COLUMNS=120`, `FORCE_COLOR`/`CLICOLOR_FORCE` removed (agent shells set `FORCE_COLOR=3`, which makes Rich write ANSI codes into captures and breaks `grep -F` assertions), and stdout/stderr redirected, so Rich prints plain text. Prints `exit=<code> evidence=<dir>`.

- **Pass file arguments as absolute paths** (`"$PWD/builds/..."` from the repo root). The cwd is the isolated work dir, so `builds/...` fails Click's `exists=True` check with exit 2.
- `--html <name>` with a relative name writes into the work dir and the helper copies it to evidence. `--html auto` names it `dos2_party_<slug>_<ts>.html` / `dos2_report_<ts>.html`.
- The CLI always calls `webbrowser.open` after writing HTML. The helper sets `BROWSER` to `scripts/record-browser`, which appends the requested URL to `browser-open.log` instead of opening a browser.

Example (the proven journey):

```sh
.omp/skills/verify-dos2-analyzer/scripts/verify-dos2 run party-html --party "$PWD/builds/parties/example.yaml" --html party.html
```

Expected: `exit=0`; `stdout.txt` contains `Party Guide: My Party` and the four members Ifan, Lohse, Sebille, Fane; `files/party.html` has `<title>DOS2 Party Guide — My Party</title>`; `browser-open.log` holds the `file://` URL of that HTML.

## Evidence

Every run writes `${XDG_STATE_HOME:-~/.local/state}/verify-dos2-analyzer/evidence/<label>-<timestamp>/`:

| File | Content |
| --- | --- |
| `cmd.txt` | exact argv and cwd |
| `stdout.txt`, `stderr.txt`, `exit_code` | the user-visible result |
| `files-created.txt`, `files/` | everything the CLI wrote in its cwd (HTML reports) |
| `browser-open.log` | URLs the CLI tried to open (absent when it opened none) |
| `git-status.before`, `git-status.after` | checkout status around the run; the helper prints `WARNING` if they differ |

Proof standards: drive only the CLI as a user would (no importing modules and calling functions), assert on the terminal text and on the written HTML together, and confirm side effects from the files above, not from the CLI's own "saved" line. A save-backed run extracts the save into a system temp dir (`dos2_analyzer_*` / `dos2_party_*`) that the CLI deletes itself; it never writes to the save. A failure with a traceback is evidence too: keep it and quote the last line.

## Cleanup

```sh
.omp/skills/verify-dos2-analyzer/scripts/verify-dos2 cleanup
```

Deletes the venv and every `work/` dir, keeps `evidence/`, and lists the evidence dirs that remain. The CLI starts no background processes, so there is nothing to kill. Delete old evidence by hand only when it is no longer needed.

## Helpers

- `scripts/verify-dos2 launch|doctor|run <label> [args...]|cleanup` — the whole harness, shown above.
- `scripts/record-browser <url>` — `BROWSER` stand-in used by `run`; appends the URL to `$DOS2_VERIFY_OPEN_LOG`. Not called directly.

Keep the feature map honest as the CLI changes with `/maintain-verification-skill`.
