"""Generate styled HTML reports from analysis and build comparison data."""

import webbrowser
from datetime import datetime
from html import escape
from pathlib import Path

from .models import Character, SaveMeta, BuildGuide, PartyGuide
from .analyzer import BuildAnalysis, BuildComparison, EquipmentNote, Suggestion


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
    --red: #e94560;
    --yellow: #f4c430;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%);
    color: var(--text-primary);
    line-height: 1.6;
    min-height: 100vh;
}

.container { max-width: 1200px; margin: 0 auto; padding: 2rem; }

header {
    text-align: center;
    padding: 2rem 0;
    border-bottom: 2px solid var(--accent);
    margin-bottom: 2rem;
}

h1 {
    font-size: 2.5rem;
    background: linear-gradient(90deg, var(--gold), var(--accent));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-transform: uppercase;
    letter-spacing: 3px;
}

.subtitle { color: var(--text-secondary); font-size: 1rem; margin-top: 0.5rem; }

h2 {
    color: var(--accent);
    font-size: 1.5rem;
    margin-bottom: 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid var(--accent-secondary);
}

h2::before { content: "◆ "; color: var(--gold); }

h3 { color: var(--blue); font-size: 1.2rem; margin-bottom: 0.75rem; }

section { margin-bottom: 2.5rem; }

.card {
    background: var(--bg-card);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
}

/* Save info grid */
.save-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1rem;
}

.save-item {
    background: var(--bg-card);
    border-radius: 8px;
    padding: 1rem;
    border-left: 3px solid var(--accent);
}

.save-item .label {
    color: var(--gold);
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.save-item .value { font-size: 1.1rem; font-weight: bold; }

/* Character header */
.char-header {
    display: flex;
    align-items: center;
    gap: 2rem;
    flex-wrap: wrap;
}

.char-name {
    font-size: 2rem;
    color: var(--gold);
    font-weight: bold;
}

.char-tag {
    background: var(--accent-secondary);
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    font-size: 0.85rem;
}

.vitals-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 0.75rem;
    margin-top: 1rem;
}

.vital {
    background: rgba(255,255,255,0.03);
    padding: 0.75rem;
    border-radius: 8px;
    text-align: center;
}

.vital .label { color: var(--text-secondary); font-size: 0.8rem; text-transform: uppercase; }
.vital .value { font-size: 1.3rem; font-weight: bold; }
.vital .value.hp { color: var(--green); }
.vital .value.phys { color: #c0c0c0; }
.vital .value.magic { color: var(--blue); }

/* Attributes */
.attr-grid {
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 0.5rem;
    text-align: center;
}

.attr-box {
    background: rgba(255,255,255,0.03);
    padding: 0.75rem 0.5rem;
    border-radius: 8px;
}

.attr-box .label { color: var(--text-secondary); font-size: 0.75rem; text-transform: uppercase; }
.attr-box .value { font-size: 1.5rem; font-weight: bold; }
.attr-box .value.high { color: var(--green); }
.attr-box .value.mid { color: #8bc34a; }
.attr-box .value.base { color: var(--text-secondary); }
.attr-box .value.low { color: var(--red); }

/* Ability bars */
.ability-row {
    display: flex;
    align-items: center;
    padding: 0.5rem 0;
    gap: 0.75rem;
}

.ability-name { width: 140px; color: var(--blue); font-weight: bold; font-size: 0.9rem; }
.ability-value { width: 30px; text-align: right; font-weight: bold; }

.ability-bar {
    flex: 1;
    height: 20px;
    background: rgba(255,255,255,0.05);
    border-radius: 4px;
    overflow: hidden;
    max-width: 200px;
}

.ability-fill {
    height: 100%;
    border-radius: 4px;
    transition: width 0.3s ease;
}

.ability-fill.green { background: linear-gradient(90deg, var(--green), #3da882); }
.ability-fill.yellow { background: linear-gradient(90deg, var(--yellow), #d4a017); }
.ability-fill.red { background: linear-gradient(90deg, var(--red), #c0392b); }

/* Skill tags */
.skill-list { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 1rem; }

.skill-tag {
    padding: 0.4rem 0.8rem;
    border-radius: 20px;
    font-size: 0.85rem;
}

.skill-tag.core { background: var(--accent); font-weight: bold; }
.skill-tag.optional { background: var(--accent-secondary); }
.skill-tag.have { background: var(--green); color: #1a1a2e; font-weight: bold; }
.skill-tag.missing { background: rgba(233,69,96,0.3); border: 1px solid var(--red); }
.skill-tag.optional-missing { background: rgba(255,255,255,0.05); color: var(--text-secondary); }

/* Talent list */
.talent-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.5rem 0;
}

.talent-icon { font-size: 1.2rem; width: 24px; text-align: center; }
.talent-icon.have { color: var(--green); }
.talent-icon.missing { color: var(--red); }
.talent-name { font-weight: bold; }
.talent-name.have { color: var(--green); }
.talent-name.missing { color: var(--red); }

/* Comparison tables */
.comp-table { width: 100%; border-collapse: collapse; }
.comp-table th {
    text-align: left;
    padding: 0.75rem;
    color: var(--gold);
    border-bottom: 2px solid var(--accent-secondary);
    font-size: 0.85rem;
    text-transform: uppercase;
}
.comp-table td { padding: 0.6rem 0.75rem; border-bottom: 1px solid rgba(255,255,255,0.05); }
.comp-table tr:hover { background: rgba(255,255,255,0.03); }

.progress-bar {
    width: 120px;
    height: 16px;
    background: rgba(255,255,255,0.05);
    border-radius: 3px;
    overflow: hidden;
    display: inline-block;
    vertical-align: middle;
}

.progress-fill {
    height: 100%;
    border-radius: 3px;
}

.status-met { color: var(--green); font-weight: bold; }
.status-gap { color: var(--red); font-weight: bold; }
.status-flex { color: var(--text-secondary); }

/* Action items */
.action-item {
    display: flex;
    align-items: flex-start;
    gap: 0.75rem;
    padding: 0.6rem 0.75rem;
    margin: 0.25rem 0;
    border-radius: 6px;
}

.action-item.warning { background: rgba(244,196,48,0.1); border-left: 3px solid var(--yellow); }
.action-item.info { background: rgba(0,217,255,0.1); border-left: 3px solid var(--blue); }
.action-item.critical { background: rgba(233,69,96,0.1); border-left: 3px solid var(--red); }

.action-icon { font-weight: bold; width: 24px; text-align: center; flex-shrink: 0; }
.action-icon.warning { color: var(--yellow); }
.action-icon.info { color: var(--blue); }
.action-icon.critical { color: var(--red); }

/* Tips and warnings */
.tip-box {
    background: linear-gradient(90deg, rgba(78,204,163,0.1), transparent);
    border-left: 4px solid var(--green);
    padding: 0.75rem 1.25rem;
    border-radius: 0 8px 8px 0;
    margin: 0.5rem 0;
}

.tip-box strong { color: var(--green); }

.warning-box {
    background: linear-gradient(90deg, rgba(233,69,96,0.1), transparent);
    border-left: 4px solid var(--accent);
    padding: 0.75rem 1.25rem;
    border-radius: 0 8px 8px 0;
    margin: 0.5rem 0;
}

.warning-box strong { color: var(--accent); }

/* Score ring */
.score-ring {
    width: 80px; height: 80px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.5rem; font-weight: bold;
    flex-shrink: 0;
}

.score-ring.good { background: conic-gradient(var(--green) var(--pct), rgba(255,255,255,0.1) 0); }
.score-ring.mid { background: conic-gradient(var(--yellow) var(--pct), rgba(255,255,255,0.1) 0); }
.score-ring.bad { background: conic-gradient(var(--red) var(--pct), rgba(255,255,255,0.1) 0); }

.score-inner {
    width: 60px; height: 60px;
    background: var(--bg-card);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
}

/* Party overview */
.party-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 1rem;
}

.party-card {
    background: var(--bg-card);
    border-radius: 12px;
    padding: 1.25rem;
    border-top: 3px solid var(--accent);
}

.party-card .name { font-size: 1.2rem; font-weight: bold; color: var(--gold); margin-bottom: 0.5rem; }

/* Equipment */
.equip-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 0.75rem;
}

.equip-card {
    background: rgba(255,255,255,0.03);
    padding: 0.75rem;
    border-radius: 8px;
    text-align: center;
}

.equip-slot { color: var(--text-secondary); font-size: 0.75rem; text-transform: uppercase; }
.equip-name { color: var(--gold); font-weight: bold; margin: 0.25rem 0; }
.equip-type { font-size: 0.85rem; }

.rarity-common { color: #ffffff; }
.rarity-uncommon { color: #4ecca3; }
.rarity-rare { color: #4a90d9; }
.rarity-epic { color: #b666d2; }
.rarity-legendary { color: #f4c430; }
.rarity-divine { color: #ffd700; }
.rarity-unique { color: #ff69b4; }

/* Build guide reference */
.guide-ref {
    background: rgba(83,52,131,0.15);
    border: 1px solid var(--accent-secondary);
    border-radius: 12px;
    padding: 0.25rem 1.25rem;
}

.guide-ref summary { padding: 0.75rem 0; list-style: none; }
.guide-ref summary::-webkit-details-marker { display: none; }
.guide-ref[open] summary h3::before { content: "▼ "; }
.guide-ref:not([open]) summary h3::before { content: "▶ "; }
.guide-ref summary h3 { color: var(--accent); margin: 0; }
.guide-ref summary h3::before { color: var(--gold); }
.guide-body { padding-bottom: 1rem; }

footer {
    text-align: center;
    padding: 2rem;
    color: var(--text-secondary);
    border-top: 1px solid var(--accent-secondary);
    margin-top: 2rem;
    font-size: 0.85rem;
}

@media (max-width: 768px) {
    h1 { font-size: 1.8rem; }
    .container { padding: 1rem; }
    .attr-grid { grid-template-columns: repeat(3, 1fr); }
}
"""


def _e(text) -> str:
    return escape(str(text).strip())


def _attr_class(val: int) -> str:
    if val > 14:
        return "high"
    if val > 10:
        return "mid"
    if val == 10:
        return "base"
    return "low"


def _rarity_class(rarity: str) -> str:
    return f"rarity-{rarity.lower()}"


def _pct(current: int, target) -> float:
    if isinstance(target, int) and target > 0:
        return min(current / target, 1.0)
    return 0.5  # flexible targets


def _bar_color(current: int, target) -> str:
    if isinstance(target, int):
        if current >= target:
            return "green"
        if current >= target * 0.6:
            return "yellow"
        return "red"
    return "green"


def generate_report(
    meta: SaveMeta,
    characters: list[Character],
    comparisons: dict[str, BuildComparison] | None = None,
    analyses: dict[str, BuildAnalysis] | None = None,
    guide: BuildGuide | None = None,
) -> str:
    """Generate a full HTML report.

    Args:
        meta: Save file metadata.
        characters: List of party characters.
        comparisons: Optional dict of char_name -> BuildComparison.
        analyses: Optional dict of char_name -> BuildAnalysis.
        guide: Optional BuildGuide used for comparisons.
    """
    comparisons = comparisons or {}
    analyses = analyses or {}

    lines = [
        '<!DOCTYPE html>',
        '<html lang="en">',
        '<head>',
        '    <meta charset="UTF-8">',
        '    <meta name="viewport" content="width=device-width, initial-scale=1.0">',
        f'    <title>DOS2 Analysis — {_e(meta.save_name)} | {_e(meta.timestamp)}</title>',
        f'    <style>{CSS}</style>',
        '</head>',
        '<body>',
        '<div class="container">',
    ]

    # Header
    title = "DOS2 Save Analysis"
    subtitle = f"{_e(meta.save_name)} — {_e(meta.difficulty_name)} — {_e(meta.timestamp)}"
    if guide:
        title = f"Build Report: {_e(guide.name)}"
    lines.append('<header>')
    lines.append(f'    <h1>{title}</h1>')
    lines.append(f'    <p class="subtitle">{subtitle}</p>')
    lines.append('</header>')

    # Save info
    lines.append(_section_save_info(meta))

    # Party overview
    if len(characters) > 1:
        lines.append(_section_party_overview(characters))

    # Per-character sections
    for char in characters:
        comp = comparisons.get(char.name)
        analysis = analyses.get(char.name)
        lines.append(_section_character(char, comp, analysis, guide))

    # Footer
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines.append(f'<footer>Generated by DOS2 Analyzer — {now}</footer>')
    lines.append('</div>')
    lines.append('</body>')
    lines.append('</html>')

    return "\n".join(lines) + "\n"


def _section_save_info(meta: SaveMeta) -> str:
    return f"""
<section>
    <h2>Save Info</h2>
    <div class="save-grid">
        <div class="save-item"><div class="label">Location</div><div class="value">{_e(meta.level_name)}</div></div>
        <div class="save-item"><div class="label">Difficulty</div><div class="value">{_e(meta.difficulty_name)}</div></div>
        <div class="save-item"><div class="label">Save</div><div class="value">{_e(meta.save_name)}</div></div>
        <div class="save-item"><div class="label">Version</div><div class="value">{_e(meta.game_version)}</div></div>
        <div class="save-item"><div class="label">Party</div><div class="value">{_e(', '.join(meta.party_names))}</div></div>
        <div class="save-item"><div class="label">Mods</div><div class="value">{len(meta.mods)}</div></div>
    </div>
</section>"""


def _section_party_overview(characters: list[Character]) -> str:
    cards = []
    for c in characters:
        origin = "(Origin)" if c.is_origin else "(Custom)"
        dismissed = " (Dismissed)" if c.is_dismissed else ""
        skills_count = len([s for s in c.skills if s.is_learned or s.is_activated])
        cards.append(f"""
        <div class="party-card">
            <div class="name">{_e(c.name)} <span style="color:var(--text-secondary);font-size:0.8rem">{origin}{dismissed}</span></div>
            <div class="vitals-grid">
                <div class="vital"><div class="label">HP</div><div class="value hp">{c.vitality}/{c.max_vitality}</div></div>
                <div class="vital"><div class="label">Phys</div><div class="value phys">{c.armor}</div></div>
                <div class="vital"><div class="label">Magic</div><div class="value magic">{c.magic_armor}</div></div>
                <div class="vital"><div class="label">Skills</div><div class="value">{skills_count}</div></div>
            </div>
        </div>""")
    return f"""
<section>
    <h2>Party Overview</h2>
    <div class="party-grid">{''.join(cards)}</div>
</section>"""


def _section_character(
    char: Character,
    comp: BuildComparison | None,
    analysis: BuildAnalysis | None,
    guide: BuildGuide | None,
) -> str:
    parts = []
    origin = "Origin" if char.is_origin else "Custom"
    dismissed_tag = ' <span class="char-tag" style="background:var(--red)">Dismissed</span>' if char.is_dismissed else ""

    parts.append(f'<section id="char-{_e(char.name.lower().replace(" ", "-"))}">')
    parts.append('<div class="card">')

    # Header + vitals
    parts.append(f"""
    <div class="char-header">
        <span class="char-name">{_e(char.name)}</span>
        <span class="char-tag">{origin}</span>{dismissed_tag}
        <span class="char-tag">Level {char.level}</span>
        <span class="char-tag">XP: {char.experience:,}</span>
    </div>
    <div class="vitals-grid" style="margin-top:1rem">
        <div class="vital"><div class="label">HP</div><div class="value hp">{char.vitality} / {char.max_vitality}</div></div>
        <div class="vital"><div class="label">Physical Armour</div><div class="value phys">{char.armor} / {char.max_armor}</div></div>
        <div class="vital"><div class="label">Magic Armour</div><div class="value magic">{char.magic_armor} / {char.max_magic_armor}</div></div>
    </div>""")

    # Attributes
    attrs = char.attributes
    attr_data = [
        ("STR", attrs.strength), ("FIN", attrs.finesse), ("INT", attrs.intelligence),
        ("CON", attrs.constitution), ("MEM", attrs.memory), ("WIT", attrs.wits),
    ]
    attr_boxes = "".join(
        f'<div class="attr-box"><div class="label">{name}</div><div class="value {_attr_class(val)}">{val}</div></div>'
        for name, val in attr_data
    )
    parts.append(f'<h3 style="margin-top:1.5rem">Attributes</h3>')
    parts.append(f'<div class="attr-grid">{attr_boxes}</div>')

    # Abilities
    abilities = char.abilities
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
    }
    civil = {
        "Persuasion": abilities.persuasion, "Lucky Charm": abilities.lucky_charm,
        "Bartering": abilities.bartering, "Loremaster": abilities.loremaster,
        "Telekinesis": abilities.telekinesis, "Sneaking": abilities.sneaking,
        "Thievery": abilities.thievery, "Leadership": abilities.leadership,
    }

    active = {k: v for k, v in {**combat, **weapon}.items() if v > 0}
    active_civil = {k: v for k, v in civil.items() if v > 0}

    if active:
        parts.append('<h3 style="margin-top:1.5rem">Combat Abilities</h3>')
        for name, val in sorted(active.items(), key=lambda x: -x[1]):
            pct = min(val / 10, 1.0) * 100
            parts.append(f"""
            <div class="ability-row">
                <span class="ability-name">{_e(name)}</span>
                <span class="ability-value">{val}</span>
                <div class="ability-bar"><div class="ability-fill green" style="width:{pct}%"></div></div>
            </div>""")

    if active_civil:
        parts.append('<h3 style="margin-top:1rem">Civil Abilities</h3>')
        for name, val in sorted(active_civil.items(), key=lambda x: -x[1]):
            pct = min(val / 10, 1.0) * 100
            parts.append(f"""
            <div class="ability-row">
                <span class="ability-name">{_e(name)}</span>
                <span class="ability-value">{val}</span>
                <div class="ability-bar"><div class="ability-fill green" style="width:{pct}%"></div></div>
            </div>""")

    # Talents
    if char.talents:
        talent_html = "".join(
            f'<span class="skill-tag core">{_e(t)}</span>' for t in char.talents
        )
        parts.append(f'<h3 style="margin-top:1.5rem">Talents</h3>')
        parts.append(f'<div class="skill-list">{talent_html}</div>')

    # Skills
    memorized = [s for s in char.skills if s.is_activated]
    learned_only = [s for s in char.skills if s.is_learned and not s.is_activated]

    if memorized:
        skill_html = "".join(f'<span class="skill-tag have">{_e(s.display_name)}</span>' for s in memorized)
        parts.append(f'<h3 style="margin-top:1.5rem">Memorized Skills ({len(memorized)})</h3>')
        parts.append(f'<div class="skill-list">{skill_html}</div>')

    if learned_only:
        skill_html = "".join(f'<span class="skill-tag optional">{_e(s.display_name)}</span>' for s in learned_only)
        parts.append(f'<h3 style="margin-top:0.75rem">Learned (Not Memorized) ({len(learned_only)})</h3>')
        parts.append(f'<div class="skill-list">{skill_html}</div>')

    # Equipment
    if char.equipment:
        equip_cards = "".join(
            f'<div class="equip-card"><div class="equip-slot">{_e(eq.slot.name.title())}</div>'
            f'<div class="equip-name {_rarity_class(eq.item_type)}">{_e(eq.display_name)}</div>'
            f'<div class="equip-type {_rarity_class(eq.item_type)}">{_e(eq.item_type)}'
            f'{" Lv." + str(eq.level) if eq.level > 0 else ""}</div></div>'
            for eq in sorted(char.equipment, key=lambda e: e.slot.value)
        )
        parts.append(f'<h3 style="margin-top:1.5rem">Equipment</h3>')
        parts.append(f'<div class="equip-grid">{equip_cards}</div>')

    parts.append('</div>')  # close card

    # Build comparison
    if comp:
        parts.append(_section_comparison(comp, guide))

    # Generic analysis
    if analysis and not comp:
        parts.append(_section_analysis(analysis))

    parts.append('</section>')
    return "\n".join(parts)


def _section_comparison(comp: BuildComparison, guide: BuildGuide | None) -> str:
    parts = []
    parts.append(f'<div class="card" style="margin-top:1.5rem">')
    parts.append(f'<h3>Build Comparison: {_e(comp.character_name)} vs {_e(comp.guide_name)}</h3>')

    # Ability comparison table
    if comp.abilities:
        parts.append('<h3 style="margin-top:1rem">Ability Progress</h3>')
        parts.append('<table class="comp-table"><thead><tr>')
        parts.append('<th>#</th><th>Ability</th><th>Current</th><th>Target</th><th>Progress</th><th></th>')
        parts.append('</tr></thead><tbody>')
        for ab in comp.abilities:
            target_str = str(ab.target) if isinstance(ab.target, int) else _e(ab.target)
            pct_val = _pct(ab.current, ab.target) * 100
            color = _bar_color(ab.current, ab.target)
            if ab.met:
                status = '<span class="status-met">✓</span>'
            elif ab.gap > 0:
                status = f'<span class="status-gap">-{ab.gap}</span>'
            else:
                status = '<span class="status-flex">~</span>'
            parts.append(f'<tr><td style="color:var(--text-secondary)">{ab.priority}</td>'
                         f'<td style="color:var(--blue);font-weight:bold">{_e(ab.display_name)}</td>'
                         f'<td style="text-align:center">{ab.current}</td>'
                         f'<td style="text-align:center">{target_str}</td>'
                         f'<td><div class="progress-bar"><div class="progress-fill" '
                         f'style="width:{pct_val}%;background:var(--{color})"></div></div></td>'
                         f'<td>{status}</td></tr>')
        parts.append('</tbody></table>')

    # Attribute comparison
    if comp.attributes:
        parts.append('<h3 style="margin-top:1.5rem">Attribute Progress</h3>')
        parts.append('<table class="comp-table"><thead><tr>')
        parts.append('<th>#</th><th>Attribute</th><th>Current</th><th>Target</th><th></th>')
        parts.append('</tr></thead><tbody>')
        for at in comp.attributes:
            target_str = str(at.target) if isinstance(at.target, int) else _e(at.target)
            if at.met:
                status = '<span class="status-met">✓</span>'
            elif at.gap > 0:
                status = f'<span class="status-gap">-{at.gap}</span>'
            else:
                status = '<span class="status-flex">~</span>'
            parts.append(f'<tr><td style="color:var(--text-secondary)">{at.priority}</td>'
                         f'<td style="color:var(--blue);font-weight:bold">{_e(at.display_name)}</td>'
                         f'<td style="text-align:center">{at.current}</td>'
                         f'<td style="text-align:center">{target_str}</td>'
                         f'<td>{status}</td></tr>')
        parts.append('</tbody></table>')

    # Talents
    all_talents = comp.talents_have + comp.talents_missing
    if all_talents:
        parts.append(f'<h3 style="margin-top:1.5rem">Talents ({len(comp.talents_have)}/{len(all_talents)})</h3>')
        for t in comp.talents_have:
            parts.append(f'<div class="talent-item"><span class="talent-icon have">✓</span><span class="talent-name have">{_e(t)}</span></div>')
        for t in comp.talents_missing:
            parts.append(f'<div class="talent-item"><span class="talent-icon missing">✗</span><span class="talent-name missing">{_e(t)}</span></div>')

    # Core skills
    if comp.skills_core_have or comp.skills_core_missing:
        total = len(comp.skills_core_have) + len(comp.skills_core_missing)
        parts.append(f'<h3 style="margin-top:1.5rem">Core Skills ({len(comp.skills_core_have)}/{total})</h3>')
        parts.append('<div class="skill-list">')
        for s in comp.skills_core_have:
            parts.append(f'<span class="skill-tag have">{_e(s)}</span>')
        for s in comp.skills_core_missing:
            parts.append(f'<span class="skill-tag missing">{_e(s)}</span>')
        parts.append('</div>')

    # Optional skills
    if comp.skills_optional_have or comp.skills_optional_missing:
        total = len(comp.skills_optional_have) + len(comp.skills_optional_missing)
        parts.append(f'<h3 style="margin-top:1rem">Optional Skills ({len(comp.skills_optional_have)}/{total})</h3>')
        parts.append('<div class="skill-list">')
        for s in comp.skills_optional_have:
            parts.append(f'<span class="skill-tag have">{_e(s)}</span>')
        for s in comp.skills_optional_missing:
            parts.append(f'<span class="skill-tag optional-missing">{_e(s)}</span>')
        parts.append('</div>')

    # Equipment comparison
    if comp.equipment_notes:
        parts.append(f'<h3 style="margin-top:1.5rem">Equipment Comparison</h3>')
        parts.append('<table class="comp-table"><thead><tr>')
        parts.append('<th>Slot</th><th>Guide Recommends</th><th>Current</th><th></th>')
        parts.append('</tr></thead><tbody>')
        _MATCH_HTML = {
            "good": '<span class="status-met">✓</span>',
            "partial": '<span class="status-flex">~</span>',
            "mismatch": '<span class="status-gap">✗</span>',
            "empty": '<span class="status-gap">—</span>',
        }
        for en in comp.equipment_notes:
            guide_cell = _e(en.guide_name)
            if en.guide_stats:
                guide_cell += f'<br><span style="color:var(--text-secondary);font-size:0.85rem">{_e(en.guide_stats)}</span>'
            if en.match_quality == "empty":
                current_cell = '<span style="color:var(--red)">Empty</span>'
            else:
                rclass = _rarity_class(en.current_type)
                level_str = f" Lv.{en.current_level}" if en.current_level > 0 else ""
                current_cell = f'<span class="{rclass}">{_e(en.current_item)}</span> <span class="{rclass}" style="font-size:0.85rem">{_e(en.current_type)}{level_str}</span>'
            status = _MATCH_HTML.get(en.match_quality, '')
            parts.append(f'<tr><td style="font-weight:bold">{_e(en.guide_slot)}</td>'
                         f'<td>{guide_cell}</td>'
                         f'<td>{current_cell}</td>'
                         f'<td>{status}</td></tr>')
        parts.append('</tbody></table>')

    # Action items
    if comp.suggestions:
        parts.append(f'<h3 style="margin-top:1.5rem">Action Items ({len(comp.suggestions)})</h3>')
        for sug in comp.suggestions:
            parts.append(f'<div class="action-item {sug.severity}">'
                         f'<span class="action-icon {sug.severity}">{"!" if sug.severity == "warning" else "i" if sug.severity == "info" else "X"}</span>'
                         f'<span>{_e(sug.message)}</span></div>')

    # Full build guide reference (collapsible)
    if guide:
        parts.append(_section_guide_reference(guide))

    parts.append('</div>')
    return "\n".join(parts)


def _section_guide_reference(guide: BuildGuide) -> str:
    """Render the full build guide as a collapsible reference section."""
    parts = []
    parts.append('<details class="guide-ref" style="margin-top:1.5rem">')
    parts.append(f'<summary><h3 style="display:inline;cursor:pointer">Build Guide: {_e(guide.name)}</h3></summary>')
    parts.append('<div class="guide-body">')

    # Overview (race, class, primary attr)
    meta_items = []
    if guide.race:
        meta_items.append(f'<span class="char-tag">{_e(guide.race)}</span>')
    if guide.starting_class:
        meta_items.append(f'<span class="char-tag">{_e(guide.starting_class)}</span>')
    if guide.primary_attr:
        meta_items.append(f'<span class="char-tag">Primary: {_e(guide.primary_attr.title())}</span>')
    if meta_items:
        parts.append(f'<div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-bottom:1rem">{" ".join(meta_items)}</div>')

    # Description
    if guide.description:
        parts.append(f'<p style="color:var(--text-secondary);line-height:1.7;margin-bottom:1rem">{_e(guide.description)}</p>')

    # Playstyle
    if guide.playstyle:
        parts.append('<h3 style="margin-top:1rem">Playstyle</h3>')
        for turn in guide.playstyle:
            parts.append(f'<div class="tip-box" style="margin-bottom:0.5rem">')
            parts.append(f'<strong style="color:var(--gold)">{_e(turn.title)}:</strong> ')
            parts.append(f'{_e(turn.description)}</div>')

    # Equipment recommendations (full, with notes)
    if guide.equipment:
        parts.append('<h3 style="margin-top:1rem">Equipment Recommendations</h3>')
        for rec in guide.equipment:
            parts.append(f'<div style="background:rgba(255,255,255,0.03);border-radius:8px;padding:0.75rem;margin-bottom:0.5rem">')
            parts.append(f'<div><strong style="color:var(--blue)">{_e(rec.slot)}:</strong> '
                         f'<span style="color:var(--text-primary)">{_e(rec.name)}</span></div>')
            if rec.stats:
                parts.append(f'<div style="color:var(--green);font-size:0.9rem">{_e(rec.stats)}</div>')
            if rec.notes:
                parts.append(f'<div style="color:var(--text-secondary);font-size:0.85rem;font-style:italic">{_e(rec.notes)}</div>')
            parts.append('</div>')

    # Party synergy
    if guide.party_synergy:
        parts.append('<h3 style="margin-top:1rem">Party Synergy</h3>')
        parts.append(f'<p style="color:var(--text-secondary);line-height:1.7">{_e(guide.party_synergy)}</p>')

    # Tips
    if guide.tips:
        parts.append('<h3 style="margin-top:1rem">Tips</h3>')
        for tip in guide.tips:
            parts.append(f'<div class="tip-box"><strong>Tip:</strong> {_e(tip)}</div>')

    # Warnings
    if guide.warnings:
        parts.append('<h3 style="margin-top:1rem">Warnings</h3>')
        for w in guide.warnings:
            parts.append(f'<div class="warning-box"><strong>Warning:</strong> {_e(w)}</div>')

    parts.append('</div>')  # guide-body
    parts.append('</details>')
    return "\n".join(parts)


def _section_analysis(analysis: BuildAnalysis) -> str:
    parts = []
    parts.append('<div class="card" style="margin-top:1.5rem">')
    parts.append(f'<h3>Build Analysis: {_e(analysis.detected_archetype)} '
                 f'({analysis.archetype_confidence:.0%} confidence)</h3>')

    if analysis.skill_schools:
        parts.append('<h3 style="margin-top:1rem">Skill Schools</h3>')
        for school, count in sorted(analysis.skill_schools.items(), key=lambda x: -x[1]):
            pct = min(count / 10, 1.0) * 100
            parts.append(f"""
            <div class="ability-row">
                <span class="ability-name">{_e(school)}</span>
                <span class="ability-value">{count}</span>
                <div class="ability-bar"><div class="ability-fill green" style="width:{pct}%"></div></div>
            </div>""")

    if analysis.suggestions:
        parts.append(f'<h3 style="margin-top:1.5rem">Suggestions ({len(analysis.suggestions)})</h3>')
        for sug in analysis.suggestions:
            parts.append(f'<div class="action-item {sug.severity}">'
                         f'<span class="action-icon {sug.severity}">{"!" if sug.severity == "warning" else "i"}</span>'
                         f'<span>{_e(sug.message)}</span></div>')
    else:
        parts.append('<div class="tip-box" style="margin-top:1rem"><strong>Build looks solid — no suggestions!</strong></div>')

    parts.append('</div>')
    return "\n".join(parts)


def write_report(
    output_path: Path,
    meta: SaveMeta,
    characters: list[Character],
    comparisons: dict[str, BuildComparison] | None = None,
    analyses: dict[str, BuildAnalysis] | None = None,
    guide: BuildGuide | None = None,
    open_browser: bool = True,
) -> Path:
    """Write HTML report to file and optionally open in browser."""
    html = generate_report(meta, characters, comparisons, analyses, guide)
    output_path = output_path.resolve()
    output_path.write_text(html, encoding="utf-8")
    if open_browser:
        webbrowser.open(output_path.as_uri())
    return output_path


def generate_party_report(
    guide: PartyGuide,
    builds: dict[str, 'BuildGuide'] | None = None,
) -> str:
    """Generate a full HTML party strategy report."""
    builds = builds or {}

    lines = [
        '<!DOCTYPE html>',
        '<html lang="en">',
        '<head>',
        '    <meta charset="UTF-8">',
        '    <meta name="viewport" content="width=device-width, initial-scale=1.0">',
        f'    <title>DOS2 Party Guide — {_e(guide.name)}</title>',
        f'    <style>{CSS}{_PARTY_CSS}</style>',
        '</head>',
        '<body>',
        '<div class="container">',
    ]

    # Header
    lines.append('<header>')
    lines.append(f'    <h1>Party Guide: {_e(guide.name)}</h1>')
    if guide.description:
        lines.append(f'    <p class="subtitle">{_e(guide.description)}</p>')
    lines.append('</header>')

    # Composition
    lines.append(_section_party_composition(guide))

    # Damage profile
    lines.append(_section_damage_profile(guide))

    # Role coverage
    if guide.role_coverage:
        lines.append(_section_role_coverage(guide))

    # Combos
    if guide.combos:
        lines.append(_section_combos(guide))

    # Conflicts
    if guide.conflicts:
        lines.append(_section_conflicts(guide))

    # Initiative
    if guide.initiative_order:
        lines.append(_section_initiative(guide))

    # Encounter phases
    if guide.phases:
        lines.append(_section_phases(guide))

    # Party readiness (if save data is available)
    readiness_html = _section_readiness(guide)
    if readiness_html:
        lines.append(readiness_html)

    # Synergies
    if guide.synergies:
        lines.append(_section_synergies(guide))

    # Individual build references (collapsible)
    if builds:
        lines.append('<section><h2>Individual Build Guides</h2>')
        for char_name, build in builds.items():
            lines.append(f'<div style="margin-bottom:0.5rem">')
            lines.append(f'<strong style="color:var(--gold)">{_e(char_name)}</strong>')
            lines.append(_section_guide_reference(build))
            lines.append('</div>')
        lines.append('</section>')

    # Footer
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines.append(f'<footer>Generated by DOS2 Analyzer — {now}</footer>')
    lines.append('</div>')
    lines.append('</body>')
    lines.append('</html>')

    return "\n".join(lines) + "\n"


def write_party_report(
    output_path: Path,
    guide: PartyGuide,
    builds: dict[str, 'BuildGuide'] | None = None,
    open_browser: bool = True,
) -> Path:
    """Write HTML party report to file and optionally open in browser."""
    html = generate_party_report(guide, builds)
    output_path = output_path.resolve()
    output_path.write_text(html, encoding="utf-8")
    if open_browser:
        webbrowser.open(output_path.as_uri())
    return output_path


_PARTY_CSS = """
/* Party guide specific styles */
.damage-bar-container {
    display: flex;
    height: 32px;
    border-radius: 8px;
    overflow: hidden;
    margin: 1rem 0;
}

.damage-bar-segment {
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    font-size: 0.9rem;
}

.damage-bar-segment.physical { background: linear-gradient(90deg, #c0392b, #e74c3c); }
.damage-bar-segment.magic { background: linear-gradient(90deg, #2980b9, #3498db); }
.damage-bar-segment.hybrid { background: linear-gradient(90deg, #8e44ad, #9b59b6); }

.combo-card {
    background: var(--bg-card);
    border-radius: 12px;
    padding: 1.25rem;
    margin-bottom: 0.75rem;
    border-left: 4px solid var(--green);
}

.combo-card.cross { border-left-color: var(--gold); }

.combo-skills {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin: 0.5rem 0;
}

.combo-arrow { color: var(--gold); font-weight: bold; }

.phase-card {
    background: var(--bg-card);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    border-top: 3px solid var(--accent);
}

.phase-card h3 { color: var(--gold); margin-bottom: 0.5rem; }

.phase-action {
    padding: 0.5rem 0;
    border-bottom: 1px solid rgba(255,255,255,0.05);
}

.phase-action:last-child { border-bottom: none; }
.phase-action .label { color: var(--blue); font-weight: bold; font-size: 0.9rem; }
.phase-action .desc { color: var(--text-secondary); font-size: 0.9rem; margin-top: 0.25rem; }

.init-number {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: var(--gold);
    color: var(--bg-primary);
    font-weight: bold;
    font-size: 0.9rem;
}
"""


def _section_party_composition(guide: PartyGuide) -> str:
    has_readiness = guide.has_save_data and guide.readiness
    extra_th = '<th>Readiness</th>' if has_readiness else ''
    rows = ""
    for char, build_name in guide.members.items():
        extra_td = ""
        if has_readiness:
            cr = guide.readiness.get(char)
            if cr:
                pct = cr.overall_pct * 100
                color = 'var(--green)' if pct >= 70 else 'var(--yellow)' if pct >= 40 else 'var(--red)'
                extra_td = f'<td style="font-weight:bold;color:{color}">{pct:.0f}%</td>'
            else:
                extra_td = '<td style="color:var(--text-secondary)">?</td>'
        rows += f'<tr><td style="font-weight:bold;color:var(--gold)">{_e(char)}</td><td style="color:var(--blue)">{_e(build_name)}</td>{extra_td}</tr>'
    return f"""
<section>
    <h2>Party Composition</h2>
    <table class="comp-table">
        <thead><tr><th>Character</th><th>Build</th>{extra_th}</tr></thead>
        <tbody>{rows}</tbody>
    </table>
</section>"""


def _section_damage_profile(guide: PartyGuide) -> str:
    total = sum(guide.damage_profile.values()) or 1
    segments = ""
    for dtype, count in guide.damage_profile.items():
        pct = count / total * 100
        segments += f'<div class="damage-bar-segment {dtype}" style="width:{pct}%">{_e(dtype.title())} {count} ({pct:.0f}%)</div>'
    return f"""
<section>
    <h2>Damage Profile</h2>
    <div class="damage-bar-container">{segments}</div>
</section>"""


def _section_role_coverage(guide: PartyGuide) -> str:
    rows = ""
    for role, labels in sorted(guide.role_coverage.items()):
        display = role.replace("_", " ").title()
        rows += f'<tr><td style="color:var(--gold);font-weight:bold">{_e(display)}</td><td>{_e(", ".join(labels))}</td></tr>'
    return f"""
<section>
    <h2>Role Coverage</h2>
    <table class="comp-table">
        <thead><tr><th>Role</th><th>Covered By</th></tr></thead>
        <tbody>{rows}</tbody>
    </table>
</section>"""


def _section_combos(guide: PartyGuide) -> str:
    ready_count = sum(1 for c in guide.combos if c.ready is True)
    total = len(guide.combos)
    heading = f"Skill Combos ({total})"
    if guide.has_save_data:
        heading = f"Skill Combos ({ready_count}/{total} ready)"

    cards = ""
    for combo in guide.combos:
        cross = len(set(combo.characters)) > 1
        css_class = "combo-card cross" if cross else "combo-card"
        skills_html = ' <span class="combo-arrow">→</span> '.join(
            f'<span class="skill-tag core">{_e(s)}</span>' for s in combo.skills
        )
        chars = " → ".join(combo.characters)
        cat_tag = f'<span class="char-tag">{_e(combo.category.upper())}</span>' if combo.category else ""
        # Readiness badge
        ready_badge = ""
        if combo.ready is True:
            ready_badge = '<span class="char-tag" style="background:var(--green);color:var(--bg-primary)">READY</span>'
        elif combo.ready is False:
            missing = ", ".join(combo.missing_skills)
            ready_badge = f'<span class="char-tag" style="background:var(--red)">MISSING: {_e(missing)}</span>'
        cards += f"""
        <div class="{css_class}">
            <div style="display:flex;align-items:center;gap:0.75rem;flex-wrap:wrap">
                <strong style="color:var(--gold);font-size:1.1rem">{_e(combo.name)}</strong>
                {cat_tag} {ready_badge}
            </div>
            <div class="combo-skills">{skills_html}</div>
            <div style="color:var(--text-secondary);font-size:0.9rem">{_e(combo.effect)}</div>
            <div style="color:var(--text-secondary);font-size:0.8rem;font-style:italic;margin-top:0.25rem">{_e(chars)}</div>
        </div>"""
    return f"""
<section>
    <h2>{heading}</h2>
    {cards}
</section>"""


def _section_conflicts(guide: PartyGuide) -> str:
    items = ""
    for c in guide.conflicts:
        affected = ", ".join(c.builds_affected)
        items += f"""
        <div class="warning-box">
            <strong>⚠ {_e(c.source)}:</strong> {_e(c.warning)}
            <div style="font-size:0.85rem;color:var(--text-secondary);margin-top:0.25rem">Affects: {_e(affected)}</div>
        </div>"""
    return f"""
<section>
    <h2>Conflicts &amp; Warnings ({len(guide.conflicts)})</h2>
    {items}
</section>"""


def _section_initiative(guide: PartyGuide) -> str:
    rows = ""
    for i, (char, build_name, rationale) in enumerate(guide.initiative_order, 1):
        rows += f'<tr><td><span class="init-number">{i}</span></td>'
        rows += f'<td style="font-weight:bold">{_e(char)}</td>'
        rows += f'<td style="color:var(--blue)">{_e(build_name)}</td>'
        rows += f'<td style="color:var(--text-secondary)">{_e(rationale)}</td></tr>'
    return f"""
<section>
    <h2>Suggested Initiative Order</h2>
    <table class="comp-table">
        <thead><tr><th>#</th><th>Character</th><th>Build</th><th>Rationale</th></tr></thead>
        <tbody>{rows}</tbody>
    </table>
</section>"""


def _section_phases(guide: PartyGuide) -> str:
    phase_cards = ""
    for phase in guide.phases:
        actions_html = ""
        for label, action in phase.actions.items():
            # Truncate very long actions
            short = action[:300] + "..." if len(action) > 300 else action
            actions_html += f'<div class="phase-action"><div class="label">{_e(label)}</div><div class="desc">{_e(short)}</div></div>'
        phase_cards += f"""
        <div class="phase-card">
            <h3>{_e(phase.name)}</h3>
            <p style="color:var(--text-secondary);margin-bottom:0.75rem">{_e(phase.description)}</p>
            {actions_html}
        </div>"""
    return f"""
<section>
    <h2>Encounter Phases</h2>
    {phase_cards}
</section>"""


def _section_synergies(guide: PartyGuide) -> str:
    items = ""
    for syn in guide.synergies:
        items += f'<div class="tip-box">{_e(syn)}</div>'
    return f"""
<section>
    <h2>Party Synergies</h2>
    {items}
</section>"""


def _section_readiness(guide: PartyGuide) -> str:
    """Render per-character readiness table."""
    if not guide.has_save_data or not guide.readiness:
        return ""

    def _pct_cell(val: float) -> str:
        color = 'var(--green)' if val >= 0.7 else 'var(--yellow)' if val >= 0.4 else 'var(--red)'
        return f'<td style="font-weight:bold;color:{color};text-align:center">{val:.0%}</td>'

    rows = ""
    for char_name, cr in guide.readiness.items():
        gaps = "; ".join(cr.key_gaps[:4]) if cr.key_gaps else '<span style="color:var(--green)">On track</span>'
        rows += '<tr>'
        rows += f'<td style="font-weight:bold">{_e(cr.character_name)}</td>'
        rows += f'<td style="color:var(--blue)">{_e(cr.build_name)}</td>'
        rows += _pct_cell(cr.core_skills_pct)
        rows += _pct_cell(cr.abilities_pct)
        rows += _pct_cell(cr.talents_pct)
        rows += _pct_cell(cr.overall_pct)
        rows += f'<td style="color:var(--text-secondary);font-size:0.85rem">{gaps}</td>'
        rows += '</tr>'

    return f"""
<section>
    <h2>Party Readiness</h2>
    <table class="comp-table">
        <thead><tr><th>Character</th><th>Build</th><th>Skills</th><th>Abilities</th><th>Talents</th><th>Overall</th><th>Key Gaps</th></tr></thead>
        <tbody>{rows}</tbody>
    </table>
</section>"""
