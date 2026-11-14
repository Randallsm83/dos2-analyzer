# List saves

A user asks which saves the tool can see and gets a table of every Story save across all profiles, newest first, with the names they can pass to `--save`.

## Sub-features

- `list-saves` prints the `Available Saves` table (`#`, `Name`, `Profile`, ...).
- `list-saves-empty` prints `No save files found` when the save root exists but holds no `.lsv`.
- `list-saves-no-root` fails when the save root is missing.

## How to get to it (user POV)

- `dos2-analyzer --list`
- `dos2-analyzer -l`

## Driving it with verify-dos2

Preconditions:

- `verify-dos2 doctor` prints `DOCTOR OK`.

- **List.** Only when `doctor` prints `saves: present`: run `verify-dos2 run list-saves --list`. `exit=0`; `stdout.txt` contains the `Available Saves` table with at least one row; the first row is the most recently modified save.
- **No save root.** When `doctor` prints `saves: MISSING`: run `verify-dos2 run list-saves-no-root --list`. `exit=1`; `stderr.txt` ends with `FileNotFoundError: DOS2 save directory not found at <home>/Documents/Larian Studios/Divinity Original Sin 2 Definitive Edition/PlayerProfiles`. This proves only the failure path.
- **Proof.** `git-status.before` equals `git-status.after`; `--list` writes no files.

## Gotchas

- `--list` does not need `Divine.exe`, only the save directory, so it is the first save-backed journey to try on a new machine.
- Only `Savegames/Story/<save>/*.lsv` is scanned; GM-mode or other save kinds are not listed.
- Neither the Mac nor hal9k-win had a DOS2 save root on 2026-11-13, so `list-saves` itself is unproven there.
