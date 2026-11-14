# Party strategy guide

A user points the CLI at a party YAML that maps character names to build guides and gets a strategy guide: composition, damage split, role coverage, cross-character skill combos, surface conflicts, initiative order and encounter phases, in the terminal and optionally as a standalone HTML page. With `--save` it also scores each member's readiness against their build.

## Sub-features

- `party-terminal` prints the guide for a party YAML without any save.
- `party-html` writes the same guide as HTML and asks the browser to open it.
- `party-bad-path` rejects a party file that does not exist.
- `party-save` adds save data: matched-member count, readiness columns and per-member build comparisons (save-backed).

## How to get to it (user POV)

- `dos2-analyzer --party builds/parties/example.yaml`
- `dos2-analyzer --party builds/parties/example.yaml --html auto` (or `--html <file>`)
- `dos2-analyzer --party builds/parties/<party>.yaml --save QuickSave --html auto`

## Driving it with verify-dos2

Preconditions:

- `verify-dos2 doctor` prints `DOCTOR OK`.
- `builds/parties/example.yaml` is the shipped example (`name: "My Party"`, members Ifan, Lohse, Sebille, Fane).

- **Terminal guide.** Run `verify-dos2 run party-terminal --party "$PWD/builds/parties/example.yaml"`. `exit=0`; `stdout.txt` contains `Party: My Party — 4 members`, `Party Guide: My Party`, a `Party Composition` table with `Ifan │ Eternal Warrior`, `Lohse │ Stormchaser`, `Sebille │ Assassin`, `Fane │ Summoner`, a `Damage Split` panel reading `Physical: 2 (50%) | Magic: 2 (50%)`, and the headings `Role Coverage`, `Skill Combos (13):`, `Conflicts (4):`, `Suggested Initiative Order`, `Encounter Phases:`. `stderr.txt` is empty.
- **HTML report.** Run `verify-dos2 run party-html --party "$PWD/builds/parties/example.yaml" --html party.html`. `exit=0`; `stdout.txt` ends with `HTML party report saved:` and the work-dir path; `files-created.txt` is `./party.html`; `files/party.html` has `<title>DOS2 Party Guide — My Party</title>`, `<h1>Party Guide: My Party</h1>` and the sections `Party Composition`, `Damage Profile`, `Role Coverage`, `Skill Combos (13)`, `Conflicts &amp; Warnings (4)`, `Suggested Initiative Order`, `Encounter Phases`, `Party Synergies`, `Individual Build Guides`; `browser-open.log` holds the `file://` URL of that same file.
- **Bad path.** Run `verify-dos2 run party-bad-path --party "$PWD/builds/parties/nope.yaml"`. `exit=2`; `stderr.txt` contains `Invalid value for '--party' / '-p': Path` and `does not exist`. No files created.
- **With a save.** Only when `doctor` prints `divine: present` and `saves: present`: run `verify-dos2 run party-save --party "$PWD/builds/parties/example.yaml" --save <save name from list-saves> --html party.html`. `exit=0`; `stdout.txt` contains `Matched N/4 party members in save` and one `Build Comparison: <name> vs <build>` block per matched member; the HTML contains a `Party Readiness` section.
- **Proof.** `git-status.before` equals `git-status.after` for every run above.

## Gotchas

- A relative `--party builds/...` fails with exit 2 under the harness because the cwd is the work dir, not the repo.
- Build files in the party YAML resolve from the party file's grandparent (`builds/`) first, then its own dir. A party YAML copied elsewhere loses its builds.
- `builds/parties/*` other than `example.yaml` is gitignored; the user's own parties may exist only on their Windows machine.
- Without the harness the CLI opens the real default browser after writing HTML. Always drive HTML through `verify-dos2 run` so `BROWSER` points at the recorder.
- Member names in `--save` mode match save characters case-insensitively by full name only; a partial name does not match.
