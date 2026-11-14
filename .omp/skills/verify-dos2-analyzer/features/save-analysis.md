# Save analysis

A user runs the CLI with no flags (or with a save, a character, or `--optimize`) and sees the save's metadata, a party overview, and per-character detail: attributes, combat and civil abilities, talents, memorized and learned skills, equipment. `--optimize` adds a detected build archetype and suggestions. `--html` writes the same as a standalone report.

## Sub-features

- `analyze-default` analyzes the most recent save: `Save Info`, `Found N party member(s)`, `Party Overview`, one detail block per character.
- `analyze-save` picks a save by name (exact, then partial, case-insensitive).
- `analyze-character` shows one character (exact, then partial name match) and skips the overview table.
- `analyze-character-missing` prints `Character '<name>' not found.` and the available names.
- `analyze-optimize` adds `Detected Build: <archetype> (<n>% confidence)` and `Suggestions (<n>):` or `No suggestions — build looks solid!`.
- `analyze-html` writes `dos2_report_<ts>.html` / `dos2_report_<char>_<ts>.html` or the given file.

## How to get to it (user POV)

- `dos2-analyzer`
- `dos2-analyzer --save QuickSave`
- `dos2-analyzer -c Fane --optimize`
- `dos2-analyzer -s AutoSave_12 -c Sebille --optimize --html auto`

## Driving it with verify-dos2

Preconditions:

- `verify-dos2 doctor` prints `DOCTOR OK`, `divine: present` and `saves: present`, on an OS that can execute `Divine.exe`.
- At least one DOS2 save exists; take its name from the `list-saves` feature.

- **Default.** Run `verify-dos2 run analyze-default`. `exit=0`; `stdout.txt` contains a `Save Info` panel (Location, Difficulty), `Found N party member(s)`, the `Party Overview` table, and for each character a name line followed by `Attributes`, `Combat Abilities`, `Talents`, `Memorized Skills (n)`, `Equipment`.
- **Named save.** Run `verify-dos2 run analyze-save --save <name>`. `stdout.txt` prints `Save: <name>` (the save's folder name).
- **One character with suggestions.** Run `verify-dos2 run analyze-optimize --save <name> -c <character> --optimize`. No `Party Overview` table; one detail block; `Detected Build:` line and a suggestions list.
- **Missing character.** Run `verify-dos2 run analyze-character-missing --save <name> -c Zzz`. `exit=0`; `stdout.txt` contains `Character 'Zzz' not found.` and `Available:`.
- **HTML.** Run `verify-dos2 run analyze-html --save <name> -c <character> --optimize --html report.html`. `files/report.html` has `<title>DOS2 Analysis — <save> | <timestamp></title>` and a `Save Info` heading; `browser-open.log` holds its URL.
- **Proof.** `git-status.before` equals `git-status.after`; the save's `.lsv` mtime is unchanged before and after (`stat -f %m <lsv>`); no `dos2_analyzer_*` dir remains in the system temp dir after the run.

## Gotchas

- Not verifiable on the Mac: `Divine.exe` is absent and is executed directly (a Windows binary), and there are no DOS2 saves. On hal9k-win (checked 2026-11-13) the default `Divine.exe` path is also missing (an lslib copy exists at `E:\My Dev\BG3\Packed\Tools\Divine.exe`) and no DOS2 `.lsv` exists under Documents or LocalAppData, only Baldur's Gate 3 saves. Report this journey as blocked until a DOS2 save and Divine at the default path exist.
- With no save directory the CLI exits 1 with a traceback ending `FileNotFoundError: DOS2 save directory not found at ...`. That is the expected failure when preconditions are unmet, not a regression.
- The README says saves live under `%LOCALAPPDATA%`, but the code reads `~/Documents/Larian Studios/...`. Trust the code.
- Parsing `globals.lsx` (~67 MB) takes noticeable time; wait for the exit, not a fixed sleep.
- Without `-c`, `--optimize` and `--build` apply to every character, so output is long.
