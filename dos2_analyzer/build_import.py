"""Import build guides from HTML pages or YAML config files."""

import re
from pathlib import Path

from lxml import html

from .models import AbilityTarget, AttributeTarget, BuildGuide, EquipmentRec, TurnExample


# Normalize ability name variations to field names
_ABILITY_ALIASES: dict[str, str] = {
    "summoning": "summoning", "summon": "summoning",
    "warfare": "warfare",
    "huntsman": "huntsman", "hunter": "huntsman",
    "scoundrel": "scoundrel",
    "pyrokinetic": "pyrokinetic", "pyro": "pyrokinetic",
    "hydrosophist": "hydrosophist", "hydro": "hydrosophist",
    "aerotheurge": "aerotheurge", "aero": "aerotheurge", "aerothurge": "aerotheurge",
    "geomancer": "geomancer", "geo": "geomancer",
    "necromancer": "necromancer", "necro": "necromancer",
    "polymorph": "polymorph", "poly": "polymorph",
    "ranged": "ranged",
    "dual wielding": "dual_wielding", "dual-wielding": "dual_wielding",
    "single-handed": "single_handed",
    "two-handed": "two_handed",
    "retribution": "retribution",
    "perseverance": "perseverance",
    # Civil
    "persuasion": "persuasion",
    "lucky charm": "lucky_charm",
    "bartering": "bartering", "barter": "bartering",
    "loremaster": "loremaster",
    "telekinesis": "telekinesis",
    "sneaking": "sneaking",
    "thievery": "thievery",
    "leadership": "leadership",
}

_ATTR_ALIASES: dict[str, str] = {
    "finesse": "finesse", "fin": "finesse", "dex": "finesse",
    "strength": "strength", "str": "strength",
    "intelligence": "intelligence", "int": "intelligence",
    "constitution": "constitution", "con": "constitution",
    "memory": "memory", "mem": "memory",
    "wits": "wits", "wit": "wits",
}


def load_build_guide(path: Path) -> BuildGuide:
    """Load a build guide from a file (HTML or YAML)."""
    suffix = path.suffix.lower()
    if suffix in (".html", ".htm"):
        return _parse_html_guide(path)
    elif suffix in (".yaml", ".yml"):
        return _parse_yaml_guide(path)
    else:
        raise ValueError(f"Unsupported build guide format: {suffix} (use .html or .yaml)")


def _parse_html_guide(path: Path) -> BuildGuide:
    """Parse a structured HTML build guide.

    Expects the format used in dos2-ranger-druid-build.html with:
    - <h1> for build name
    - .stat-card for overview (race, class, primary attr)
    - .priority-list for attribute/ability priorities
    - .talent-name for talents
    - .skill-tag for skills (.core class = core)
    """
    tree = html.parse(str(path))
    root = tree.getroot()

    guide = BuildGuide(name="Unknown Build")

    # Build name from <h1>
    h1 = root.find(".//h1")
    if h1 is not None and h1.text_content().strip():
        guide.name = h1.text_content().strip()

    # Subtitle
    subtitle = root.find(".//*[@class='subtitle']")
    if subtitle is not None:
        guide.name += f" — {subtitle.text_content().strip()}"

    # Overview stat cards
    for card in root.findall(".//*[@class='stat-card']"):
        h3 = card.find(".//h3")
        value_el = card.find(".//*[@class='value']")
        if h3 is None or value_el is None:
            continue
        label = h3.text_content().strip().lower()
        value = value_el.text_content().strip()

        if "race" in label:
            guide.race = value
        elif "class" in label:
            guide.starting_class = value
        elif "primary" in label and "attr" in label:
            guide.primary_attr = _normalize_attr(value)

    # Parse sections by <h2> headings
    for section in root.findall(".//section"):
        h2 = section.find(".//h2")
        if h2 is None:
            continue
        heading = h2.text_content().strip().lower()

        if "attribute" in heading:
            guide.attributes = _parse_priority_list_attrs(section)
        elif "abilit" in heading:
            guide.abilities = _parse_priority_list_abilities(section)
        elif "talent" in heading:
            guide.talents = _parse_talents(section)
        elif "skill" in heading:
            core, optional = _parse_skills(section)
            guide.skills_core = core
            guide.skills_optional = optional

    # Parse warning/tip boxes
    for box in root.findall(".//*[@class='warning-box']"):
        text = box.text_content().strip()
        if text:
            guide.warnings.append(text)
    for box in root.findall(".//*[@class='tip-box']"):
        text = box.text_content().strip()
        if text:
            guide.tips.append(text)

    # Description from "Why This Build Works" or first .card paragraph
    for section in root.findall(".//section"):
        h2 = section.find(".//h2")
        if h2 is not None and "why" in h2.text_content().strip().lower():
            card = section.find(".//*[@class='card']")
            if card is not None:
                guide.description = card.text_content().strip()
            break

    # Playstyle turn examples
    for section in root.findall(".//section"):
        h2 = section.find(".//h2")
        if h2 is not None and "playstyle" in h2.text_content().strip().lower():
            for te in section.findall(".//*[@class='turn-example']"):
                h4 = te.find(".//h4")
                p = te.find(".//p")
                if h4 is not None and p is not None:
                    guide.playstyle.append(TurnExample(
                        title=h4.text_content().strip(),
                        description=p.text_content().strip(),
                    ))
            break

    # Equipment recommendations
    for section in root.findall(".//section"):
        h2 = section.find(".//h2")
        if h2 is not None and "equipment" in h2.text_content().strip().lower():
            for item in section.findall(".//*[@class='equip-item']"):
                slot_el = item.find(".//*[@class='type']")
                name_el = item.find(".//*[@class='name']")
                stats_el = item.find(".//*[@class='stats']")
                if slot_el is not None and name_el is not None:
                    guide.equipment.append(EquipmentRec(
                        slot=slot_el.text_content().strip(),
                        name=name_el.text_content().strip(),
                        stats=stats_el.text_content().strip() if stats_el is not None else "",
                    ))
            break

    # Party synergy
    for section in root.findall(".//section"):
        h2 = section.find(".//h2")
        if h2 is not None and "party" in h2.text_content().strip().lower() and "synergy" in h2.text_content().strip().lower():
            card = section.find(".//*[@class='card']")
            if card is not None:
                guide.party_synergy = card.text_content().strip()
            break

    return guide


def _parse_priority_list_attrs(section) -> list[AttributeTarget]:
    """Parse attribute priorities from a .priority-list section."""
    targets = []
    for i, li in enumerate(section.findall(".//*[@class='priority-list']/li"), 1):
        name_el = li.find(".//*[@class='name']")
        target_el = li.find(".//*[@class='target']")
        if name_el is None:
            continue

        name = _normalize_attr(name_el.text_content().strip())
        if not name:
            continue

        target: int | str = "dump"
        if target_el is not None:
            target = _parse_target_value(target_el.text_content().strip())

        targets.append(AttributeTarget(name=name, target=target, priority=i))

    return targets


def _parse_priority_list_abilities(section) -> list[AbilityTarget]:
    """Parse ability priorities from a .priority-list section."""
    targets = []
    for i, li in enumerate(section.findall(".//*[@class='priority-list']/li"), 1):
        name_el = li.find(".//*[@class='name']")
        target_el = li.find(".//*[@class='target']")
        if name_el is None:
            continue

        raw_name = name_el.text_content().strip().lower()
        name = _ABILITY_ALIASES.get(raw_name, raw_name)

        target: int | str = "max"
        if target_el is not None:
            target = _parse_target_value(target_el.text_content().strip())

        targets.append(AbilityTarget(name=name, target=target, priority=i))

    return targets


def _parse_talents(section) -> list[str]:
    """Parse talent names from .talent-name elements."""
    talents = []
    for el in section.findall(".//*[@class='talent-name']"):
        name = el.text_content().strip()
        if name:
            talents.append(name)
    return talents


def _parse_skills(section) -> tuple[list[str], list[str]]:
    """Parse skills from .skill-tag elements. .core class = core skills."""
    core = []
    optional = []
    for el in section.findall(".//*[@class='skill-tag core']"):
        name = el.text_content().strip()
        if name:
            core.append(name)
    for el in section.findall(".//*[@class='skill-tag']"):
        name = el.text_content().strip()
        if name and name not in core:
            optional.append(name)
    return core, optional


def _normalize_attr(text: str) -> str:
    """Normalize an attribute name to a field name."""
    return _ATTR_ALIASES.get(text.strip().lower(), "")


def _parse_target_value(text: str) -> int | str:
    """Parse a target value like '→ 10 ASAP', '→ Max (40+)', '→ As needed'."""
    text = text.strip().lstrip("→").strip()
    lower = text.lower()

    if "as needed" in lower or "as_needed" in lower:
        return "as_needed"
    if "dump" in lower or "leftover" in lower or "remaining" in lower:
        return "dump"
    if "max" in lower:
        # Try to extract a number like "Max (40+)"
        m = re.search(r"(\d+)", text)
        if m:
            return int(m.group(1))
        return "max"

    # Try to extract first number: "10 ASAP" -> 10, "3 (max 5)" -> 3
    m = re.search(r"(\d+)", text)
    if m:
        return int(m.group(1))

    return "max"


def _parse_yaml_guide(path: Path) -> BuildGuide:
    """Parse a YAML build config file."""
    try:
        import yaml
    except ImportError:
        raise ImportError("PyYAML is required for YAML build configs: pip install pyyaml")

    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Invalid YAML build config: expected a mapping, got {type(data).__name__}")

    guide = BuildGuide(
        name=data.get("name", path.stem),
        character=data.get("character", ""),
        race=data.get("race", ""),
        starting_class=data.get("starting_class", data.get("class", "")),
        primary_attr=_normalize_attr(data.get("primary_attr", "")),
    )

    # Attributes
    for attr_data in _iter_yaml_entries(data.get("attributes", {})):
        name = _normalize_attr(attr_data.get("name", ""))
        if name:
            target = attr_data.get("target", "max")
            if isinstance(target, str) and target.isdigit():
                target = int(target)
            guide.attributes.append(AttributeTarget(
                name=name,
                target=target,
                priority=attr_data.get("priority", 99),
            ))

    # Abilities
    for ab_data in _iter_yaml_entries(data.get("abilities", [])):
        raw_name = ab_data.get("name", "").lower()
        name = _ABILITY_ALIASES.get(raw_name, raw_name)
        if name:
            target = ab_data.get("target", "max")
            if isinstance(target, str) and target.isdigit():
                target = int(target)
            guide.abilities.append(AbilityTarget(
                name=name,
                target=target,
                priority=ab_data.get("priority", 99),
            ))

    # Talents, skills
    guide.talents = data.get("talents", [])
    guide.skills_core = data.get("skills_core", [])
    guide.skills_optional = data.get("skills_optional", [])
    guide.notes = data.get("notes", [])
    if isinstance(guide.notes, str):
        guide.notes = [guide.notes]

    # Rich content
    guide.description = data.get("description", "")
    guide.party_synergy = data.get("party_synergy", "")

    guide.tips = data.get("tips", [])
    if isinstance(guide.tips, str):
        guide.tips = [guide.tips]
    guide.warnings = data.get("warnings", [])
    if isinstance(guide.warnings, str):
        guide.warnings = [guide.warnings]

    # Playstyle turn examples
    for entry in data.get("playstyle", []):
        if isinstance(entry, dict):
            guide.playstyle.append(TurnExample(
                title=entry.get("title", ""),
                description=entry.get("description", ""),
            ))
        elif isinstance(entry, str):
            guide.playstyle.append(TurnExample(title="", description=entry))

    # Equipment recommendations
    for entry in data.get("equipment", []):
        if isinstance(entry, dict):
            guide.equipment.append(EquipmentRec(
                slot=entry.get("slot", ""),
                name=entry.get("name", ""),
                stats=entry.get("stats", ""),
                notes=entry.get("notes", ""),
            ))

    return guide


def _iter_yaml_entries(data) -> list[dict]:
    """Handle both dict-style and list-style YAML ability/attribute entries."""
    if isinstance(data, list):
        return [e if isinstance(e, dict) else {"name": str(e)} for e in data]
    elif isinstance(data, dict):
        result = []
        for i, (key, val) in enumerate(data.items(), 1):
            if isinstance(val, dict):
                entry = {"name": key, **val}
            else:
                entry = {"name": key, "target": val}
            entry.setdefault("priority", i)
            result.append(entry)
        return result
    return []
