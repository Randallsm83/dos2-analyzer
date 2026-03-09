#!/usr/bin/env python3
"""Generate HTML build guide pages from YAML build files.

Matches the style of the original dos2-ranger-druid-build.html.
"""

import sys
from pathlib import Path
from html import escape

import yaml


CSS = """
        :root {
            --bg-primary: #1a1a2e;
            --bg-secondary: #16213e;
            --bg-card: #0f3460;
            --accent: #e94560;
            --accent-secondary: #533483;
            --text-primary: #eaeaea;
            --text-secondary: #a0a0a0;
            --gold: #f4c430;
            --green: #4ecca3;
            --blue: #00d9ff;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%);
            color: var(--text-primary);
            line-height: 1.6;
            min-height: 100vh;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }

        header {
            text-align: center;
            padding: 3rem 0;
            border-bottom: 2px solid var(--accent);
            margin-bottom: 3rem;
        }

        h1 {
            font-size: 3rem;
            background: linear-gradient(90deg, var(--gold), var(--accent));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 0.5rem;
            text-transform: uppercase;
            letter-spacing: 3px;
        }

        .subtitle {
            color: var(--text-secondary);
            font-size: 1.2rem;
            font-style: italic;
        }

        .build-overview {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1.5rem;
            margin-bottom: 3rem;
        }

        .stat-card {
            background: var(--bg-card);
            border-radius: 12px;
            padding: 1.5rem;
            border-left: 4px solid var(--accent);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }

        .stat-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(233, 69, 96, 0.2);
        }

        .stat-card h3 {
            color: var(--gold);
            margin-bottom: 0.5rem;
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 2px;
        }

        .stat-card .value {
            font-size: 1.5rem;
            font-weight: bold;
        }

        section {
            margin-bottom: 3rem;
        }

        h2 {
            color: var(--accent);
            font-size: 1.8rem;
            margin-bottom: 1.5rem;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid var(--accent-secondary);
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        h2::before {
            content: "◆";
            color: var(--gold);
        }

        .card {
            background: var(--bg-card);
            border-radius: 12px;
            padding: 2rem;
            margin-bottom: 1.5rem;
        }

        .priority-list {
            list-style: none;
        }

        .priority-list li {
            display: flex;
            align-items: flex-start;
            padding: 1rem;
            margin-bottom: 0.75rem;
            background: rgba(255, 255, 255, 0.03);
            border-radius: 8px;
            border-left: 3px solid var(--green);
        }

        .priority-list .number {
            background: var(--accent);
            color: white;
            width: 28px;
            height: 28px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            margin-right: 1rem;
            flex-shrink: 0;
        }

        .priority-list .content {
            flex: 1;
        }

        .priority-list .name {
            font-weight: bold;
            color: var(--blue);
        }

        .priority-list .target {
            color: var(--gold);
            font-size: 0.9rem;
        }

        .priority-list .desc {
            color: var(--text-secondary);
            font-size: 0.9rem;
            margin-top: 0.25rem;
        }

        .two-column {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 2rem;
        }

        .talent-grid {
            display: grid;
            gap: 1rem;
        }

        .talent-item {
            display: flex;
            align-items: flex-start;
            padding: 1rem;
            background: rgba(255, 255, 255, 0.03);
            border-radius: 8px;
            transition: background 0.3s ease;
        }

        .talent-item:hover {
            background: rgba(255, 255, 255, 0.06);
        }

        .talent-icon {
            width: 40px;
            height: 40px;
            background: var(--accent-secondary);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-right: 1rem;
            font-size: 1.2rem;
            flex-shrink: 0;
        }

        .talent-name {
            font-weight: bold;
            color: var(--gold);
        }

        .talent-desc {
            color: var(--text-secondary);
            font-size: 0.9rem;
        }

        .skills-section h4 {
            color: var(--blue);
            margin: 1.5rem 0 1rem;
            font-size: 1.1rem;
        }

        .skills-section h4:first-child {
            margin-top: 0;
        }

        .skill-list {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }

        .skill-tag {
            background: var(--accent-secondary);
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-size: 0.9rem;
            transition: background 0.3s ease;
        }

        .skill-tag:hover {
            background: var(--accent);
        }

        .skill-tag.core {
            background: var(--accent);
            font-weight: bold;
        }

        .playstyle-box {
            background: linear-gradient(135deg, var(--bg-card) 0%, var(--accent-secondary) 100%);
            border-radius: 12px;
            padding: 2rem;
        }

        .turn-example {
            background: rgba(0, 0, 0, 0.3);
            border-radius: 8px;
            padding: 1.5rem;
            margin: 1rem 0;
        }

        .turn-example h4 {
            color: var(--gold);
            margin-bottom: 0.5rem;
        }

        .equipment-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
        }

        .equip-item {
            background: rgba(255, 255, 255, 0.03);
            padding: 1rem;
            border-radius: 8px;
            text-align: center;
        }

        .equip-item .type {
            color: var(--text-secondary);
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .equip-item .name {
            color: var(--gold);
            font-weight: bold;
            margin: 0.5rem 0;
        }

        .equip-item .stats {
            color: var(--green);
            font-size: 0.9rem;
        }

        .equip-item .notes {
            color: var(--text-secondary);
            font-size: 0.85rem;
            margin-top: 0.25rem;
            font-style: italic;
        }

        .tip-box {
            background: linear-gradient(90deg, rgba(78, 204, 163, 0.1), transparent);
            border-left: 4px solid var(--green);
            padding: 1rem 1.5rem;
            border-radius: 0 8px 8px 0;
            margin: 1rem 0;
        }

        .tip-box strong {
            color: var(--green);
        }

        .warning-box {
            background: linear-gradient(90deg, rgba(233, 69, 96, 0.1), transparent);
            border-left: 4px solid var(--accent);
            padding: 1rem 1.5rem;
            border-radius: 0 8px 8px 0;
            margin: 1rem 0;
        }

        .warning-box strong {
            color: var(--accent);
        }

        .synergy-card {
            background: var(--bg-card);
            border-radius: 12px;
            padding: 2rem;
        }

        .synergy-card p {
            margin-bottom: 0.5rem;
        }

        .notes-list {
            list-style: none;
            padding: 0;
        }

        .notes-list li {
            padding: 0.5rem 0;
            padding-left: 1.5rem;
            position: relative;
            color: var(--text-secondary);
        }

        .notes-list li::before {
            content: "▸";
            color: var(--gold);
            position: absolute;
            left: 0;
        }

        footer {
            text-align: center;
            padding: 2rem;
            color: var(--text-secondary);
            border-top: 1px solid var(--accent-secondary);
            margin-top: 3rem;
        }

        @media (max-width: 768px) {
            h1 {
                font-size: 2rem;
            }

            .container {
                padding: 1rem;
            }

            .card {
                padding: 1.5rem;
            }
        }
"""

TALENT_ICONS = {
    "Savage Sortilege": "🔮", "Elemental Affinity": "🌊", "Hothead": "💥",
    "Far Out Man": "🎯", "Executioner": "⚔️", "The Pawn": "♟️",
    "Bigger and Better": "📈", "Living Armour": "🛡️", "Opportunist": "🗡️",
    "Guerrilla": "🥷", "Elemental Ranger": "🔥", "Five-Star Diner": "⭐",
    "Mnemonic": "🧠", "All Skilled Up": "📚", "Pet Pal": "🐾",
    "Glass Cannon": "💀", "Torturer": "⛓️", "Lone Wolf": "🐺",
}


def _e(text: str) -> str:
    return escape(str(text).strip())


def _format_target(target) -> str:
    if isinstance(target, int):
        return f"→ {target}"
    t = str(target).lower()
    if t == "max":
        return "→ Max"
    if t == "dump":
        return "→ Dump remaining"
    if t == "as_needed":
        return "→ As needed"
    return f"→ {_e(target)}"


def _build_name_parts(name: str) -> tuple[str, str]:
    """Split 'Name — Subtitle' into (name, subtitle)."""
    if "—" in name:
        parts = name.split("—", 1)
        return parts[0].strip(), parts[1].strip()
    if " - " in name:
        parts = name.split(" - ", 1)
        return parts[0].strip(), parts[1].strip()
    return name, ""


def yaml_to_html(data: dict) -> str:
    name = data.get("name", "Unknown Build")
    title, subtitle = _build_name_parts(name)
    race = data.get("race", "Any")
    starting_class = data.get("starting_class", "Any")
    primary_attr = data.get("primary_attr", "")
    description = data.get("description", "")
    party_synergy = data.get("party_synergy", "")

    attributes = data.get("attributes", {})
    abilities = data.get("abilities", {})
    talents = data.get("talents", [])
    skills_core = data.get("skills_core", [])
    skills_optional = data.get("skills_optional", [])
    playstyle = data.get("playstyle", [])
    equipment = data.get("equipment", [])
    tips = data.get("tips", [])
    warnings = data.get("warnings", [])
    notes = data.get("notes", [])

    lines = []
    lines.append('<!DOCTYPE html>')
    lines.append('<html lang="en">')
    lines.append('<head>')
    lines.append('    <meta charset="UTF-8">')
    lines.append('    <meta name="viewport" content="width=device-width, initial-scale=1.0">')
    lines.append(f'    <title>{_e(title)} Build | Divinity: Original Sin 2</title>')
    lines.append(f'    <style>{CSS}    </style>')
    lines.append('</head>')
    lines.append('<body>')
    lines.append('    <div class="container">')

    # Header
    lines.append('        <header>')
    lines.append(f'            <h1>{_e(title)}</h1>')
    if subtitle:
        lines.append(f'            <p class="subtitle">{_e(subtitle)}</p>')
    lines.append('        </header>')

    # Overview cards
    lines.append('        <div class="build-overview">')
    lines.append('            <div class="stat-card">')
    lines.append('                <h3>Race</h3>')
    lines.append(f'                <div class="value">{_e(race)}</div>')
    lines.append('            </div>')
    lines.append('            <div class="stat-card">')
    lines.append('                <h3>Starting Class</h3>')
    lines.append(f'                <div class="value">{_e(starting_class)}</div>')
    lines.append('            </div>')
    lines.append('            <div class="stat-card">')
    lines.append('                <h3>Primary Attribute</h3>')
    lines.append(f'                <div class="value">{_e(primary_attr.title())}</div>')
    lines.append('            </div>')
    lines.append('        </div>')

    # Why This Build Works
    if description:
        lines.append('        <section>')
        lines.append('            <h2>Why This Build Works</h2>')
        lines.append('            <div class="card">')
        for para in description.strip().split("\n\n"):
            lines.append(f'                <p>{_e(para)}</p><br>')
        lines.append('            </div>')
        lines.append('        </section>')

    # Attributes
    if attributes:
        lines.append('        <section>')
        lines.append('            <h2>Attributes</h2>')
        lines.append('            <div class="card">')
        lines.append('                <ul class="priority-list">')
        sorted_attrs = sorted(attributes.items(), key=lambda x: x[1].get("priority", 99) if isinstance(x[1], dict) else 99)
        for i, (attr_name, attr_val) in enumerate(sorted_attrs, 1):
            if isinstance(attr_val, dict):
                target = attr_val.get("target", "dump")
            else:
                target = attr_val
            lines.append('                    <li>')
            lines.append(f'                        <span class="number">{i}</span>')
            lines.append('                        <div class="content">')
            lines.append(f'                            <span class="name">{_e(attr_name.replace("_", " ").title())}</span>')
            lines.append(f'                            <span class="target">{_e(_format_target(target))}</span>')
            lines.append('                        </div>')
            lines.append('                    </li>')
        lines.append('                </ul>')
        lines.append('            </div>')
        lines.append('        </section>')

    # Abilities
    if abilities:
        lines.append('        <section>')
        lines.append('            <h2>Abilities (Priority Order)</h2>')
        lines.append('            <div class="card">')
        lines.append('                <ul class="priority-list">')
        sorted_abs = sorted(abilities.items(), key=lambda x: x[1].get("priority", 99) if isinstance(x[1], dict) else 99)
        for i, (ab_name, ab_val) in enumerate(sorted_abs, 1):
            if isinstance(ab_val, dict):
                target = ab_val.get("target", "max")
            else:
                target = ab_val
            display = ab_name.replace("_", " ").title()
            lines.append('                    <li>')
            lines.append(f'                        <span class="number">{i}</span>')
            lines.append('                        <div class="content">')
            lines.append(f'                            <span class="name">{_e(display)}</span>')
            lines.append(f'                            <span class="target">{_e(_format_target(target))}</span>')
            lines.append('                        </div>')
            lines.append('                    </li>')
        lines.append('                </ul>')
        lines.append('            </div>')
        lines.append('        </section>')

    # Talents
    if talents:
        lines.append('        <section>')
        lines.append('            <h2>Talents</h2>')
        lines.append('            <div class="card">')
        lines.append('                <div class="talent-grid">')
        for talent in talents:
            icon = TALENT_ICONS.get(talent, "✦")
            lines.append('                    <div class="talent-item">')
            lines.append(f'                        <div class="talent-icon">{icon}</div>')
            lines.append('                        <div>')
            lines.append(f'                            <div class="talent-name">{_e(talent)}</div>')
            lines.append('                        </div>')
            lines.append('                    </div>')
        lines.append('                </div>')
        lines.append('            </div>')
        lines.append('        </section>')

    # Skills
    if skills_core or skills_optional:
        lines.append('        <section>')
        lines.append('            <h2>Skills</h2>')
        lines.append('            <div class="two-column">')
        if skills_core:
            lines.append('                <div class="card skills-section">')
            lines.append('                    <h4>Core Skills</h4>')
            lines.append('                    <div class="skill-list">')
            for skill in skills_core:
                lines.append(f'                        <span class="skill-tag core">{_e(skill)}</span>')
            lines.append('                    </div>')
            lines.append('                </div>')
        if skills_optional:
            lines.append('                <div class="card skills-section">')
            lines.append('                    <h4>Optional / Situational</h4>')
            lines.append('                    <div class="skill-list">')
            for skill in skills_optional:
                lines.append(f'                        <span class="skill-tag">{_e(skill)}</span>')
            lines.append('                    </div>')
            lines.append('                </div>')
        lines.append('            </div>')
        lines.append('        </section>')

    # Playstyle
    if playstyle:
        lines.append('        <section>')
        lines.append('            <h2>Playstyle</h2>')
        lines.append('            <div class="playstyle-box">')
        for turn in playstyle:
            t = turn if isinstance(turn, dict) else {"title": "", "description": str(turn)}
            lines.append('                <div class="turn-example">')
            lines.append(f'                    <h4>{_e(t.get("title", ""))}</h4>')
            lines.append(f'                    <p>{_e(t.get("description", ""))}</p>')
            lines.append('                </div>')
        lines.append('            </div>')
        lines.append('        </section>')

    # Equipment
    if equipment:
        lines.append('        <section>')
        lines.append('            <h2>Equipment</h2>')
        lines.append('            <div class="card">')
        lines.append('                <div class="equipment-grid">')
        for item in equipment:
            if isinstance(item, dict):
                lines.append('                    <div class="equip-item">')
                lines.append(f'                        <div class="type">{_e(item.get("slot", ""))}</div>')
                lines.append(f'                        <div class="name">{_e(item.get("name", ""))}</div>')
                lines.append(f'                        <div class="stats">{_e(item.get("stats", ""))}</div>')
                if item.get("notes"):
                    lines.append(f'                        <div class="notes">{_e(item["notes"])}</div>')
                lines.append('                    </div>')
        lines.append('                </div>')
        lines.append('            </div>')
        lines.append('        </section>')

    # Party Synergy
    if party_synergy:
        lines.append('        <section>')
        lines.append('            <h2>Party Synergy</h2>')
        lines.append('            <div class="synergy-card">')
        for para in party_synergy.strip().split("\n\n"):
            lines.append(f'                <p>{_e(para)}</p>')
        lines.append('            </div>')
        lines.append('        </section>')

    # Tips
    if tips:
        lines.append('        <section>')
        lines.append('            <h2>Tips</h2>')
        for tip in tips:
            lines.append('            <div class="tip-box">')
            lines.append(f'                <strong>Tip:</strong> {_e(tip)}')
            lines.append('            </div>')
        lines.append('        </section>')

    # Warnings
    if warnings:
        lines.append('        <section>')
        lines.append('            <h2>Warnings</h2>')
        for warning in warnings:
            lines.append('            <div class="warning-box">')
            lines.append(f'                <strong>Warning:</strong> {_e(warning)}')
            lines.append('            </div>')
        lines.append('        </section>')

    # Notes
    if notes:
        lines.append('        <section>')
        lines.append('            <h2>Build Notes</h2>')
        lines.append('            <div class="card">')
        lines.append('                <ul class="notes-list">')
        for note in notes:
            lines.append(f'                    <li>{_e(note)}</li>')
        lines.append('                </ul>')
        lines.append('            </div>')
        lines.append('        </section>')

    # Footer
    lines.append('        <footer>')
    lines.append(f'            <p>{_e(name)}</p>')
    lines.append('            <p style="margin-top: 0.5rem; font-size: 0.9rem;">Divinity: Original Sin 2</p>')
    lines.append('        </footer>')

    lines.append('    </div>')
    lines.append('</body>')
    lines.append('</html>')

    return "\n".join(lines) + "\n"


def main():
    builds_dir = Path(__file__).parent
    yaml_files = sorted(builds_dir.glob("*.yaml"))

    if not yaml_files:
        print("No YAML files found in builds/")
        sys.exit(1)

    for yaml_path in yaml_files:
        html_path = yaml_path.with_suffix(".html")
        if html_path.name == "ranger_druid.html":
            # Don't overwrite the original hand-crafted HTML
            html_path = builds_dir / "ranger_druid_generated.html"

        data = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
        html_content = yaml_to_html(data)
        html_path.write_text(html_content, encoding="utf-8")
        print(f"  ✓ {yaml_path.stem} → {html_path.name}")

    print(f"\nGenerated {len(yaml_files)} HTML build guides.")


if __name__ == "__main__":
    main()
