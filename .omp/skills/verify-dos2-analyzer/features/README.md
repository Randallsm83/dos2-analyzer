# dos2-analyzer verification map

This directory is the maintained source for verifying the user-facing behavior of the dos2-analyzer CLI. Read this index before driving the CLI, then use the matching feature file as the recipe. Map written against commit `25f4668`.

## Baseline preconditions

- `verify-dos2 launch` has printed `READY` and `verify-dos2 doctor` prints `DOCTOR OK`.
- Commands below run from the repo root; `verify-dos2` means `.omp/skills/verify-dos2-analyzer/scripts/verify-dos2`.
- Save-free journeys need nothing else. They use the shipped `builds/*.yaml` guides and `builds/parties/example.yaml` (members Ifan, Lohse, Sebille, Fane).
- Save-backed journeys additionally need `doctor` to print `divine: present` and `saves: present`, plus a running OS that can execute `Divine.exe` (Windows). Otherwise they are reported as not verifiable with that reason.

## Driving conventions

- One `verify-dos2 run <label> [args...]` per user command. The label names the sub-feature.
- File arguments are absolute (`"$PWD/builds/..."`); the run's cwd is an isolated work dir.
- Write HTML with a relative `--html <name>.html` so it lands in the work dir and is copied to evidence.
- Never point the CLI at a save while the game is writing it; the CLI only reads saves, but a half-written `.lsv` fails extraction.

## Proof and skip reporting

- CLI proof is `cmd.txt`, `stdout.txt`, `stderr.txt` and `exit_code` from the run's evidence dir.
- HTML proof is the copied file under `files/` plus `browser-open.log` showing the CLI asked to open exactly that file.
- `git-status.before` and `git-status.after` must match; the CLI must not write into the checkout.
- Record the feature ID and the evidence dir with every claim.
- Report a skipped save-backed journey with the `doctor` lines that rule it out. Do not report it as verified through the party guide.

## Feature entry contract

Each feature file starts with an H1 title and one paragraph describing the user-visible behavior, then exactly four H2 sections: `Sub-features`, `How to get to it (user POV)`, `Driving it with verify-dos2`, `Gotchas`.

## Features

- [Party strategy guide](./party-guide.md) covers the save-free terminal guide, its HTML report, and save-backed readiness. Proven end to end.
- [Save analysis](./save-analysis.md) covers the default overview, single-character detail, `--optimize` suggestions and the HTML analysis report. Save-backed.
- [Build guide comparison](./build-comparison.md) covers comparing a character against a YAML or HTML build guide. Save-backed.
- [List saves](./list-saves.md) covers `--list`. Save-backed.
