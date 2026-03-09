"""Analyze character builds and provide optimization suggestions."""

from dataclasses import dataclass, field

from .models import (
    Character, Abilities, BuildGuide, AbilityTarget, AttributeTarget,
    EquipmentSlot, EquipmentRec,
)
from .game_data import (
    ARCHETYPES,
    get_skill_school,
    expected_attribute_points,
    expected_combat_ability_points,
    xp_for_level,
)


@dataclass
class Suggestion:
    """A build optimization suggestion."""
    category: str  # "talent", "ability", "skill", "equipment", "attribute"
    severity: str  # "info", "warning", "critical"
    message: str


@dataclass
class BuildAnalysis:
    """Analysis result for a character."""
    character_name: str
    detected_archetype: str
    archetype_confidence: float  # 0-1
    suggestions: list[Suggestion] = field(default_factory=list)
    skill_schools: dict[str, int] = field(default_factory=dict)  # school -> count


def detect_archetype(char: Character) -> tuple[str, float]:
    """Detect the most likely build archetype for a character.

    Returns (archetype_key, confidence).
    """
    best_match = "unknown"
    best_score = 0.0

    abilities = char.abilities
    # Get non-zero combat abilities
    ability_scores = {
        "warfare": abilities.warfare,
        "huntsman": abilities.huntsman,
        "scoundrel": abilities.scoundrel,
        "pyrokinetic": abilities.pyrokinetic,
        "hydrosophist": abilities.hydrosophist,
        "aerotheurge": abilities.aerotheurge,
        "geomancer": abilities.geomancer,
        "necromancer": abilities.necromancer,
        "summoning": abilities.summoning,
        "polymorph": abilities.polymorph,
    }

    total_combat = sum(ability_scores.values())
    if total_combat == 0:
        return "unknown", 0.0

    # Count skills per school
    school_counts: dict[str, int] = {}
    for skill in char.skills:
        if skill.is_learned or skill.is_activated:
            school = get_skill_school(skill.skill_id)
            school_counts[school] = school_counts.get(school, 0) + 1

    talent_set = set(char.talents)

    for arch_key, arch in ARCHETYPES.items():
        score = 0.0

        # Check primary abilities
        primary_total = sum(ability_scores.get(a, 0) for a in arch["primary_abilities"])
        if total_combat > 0:
            score += (primary_total / total_combat) * 40  # Up to 40 pts

        # Check primary attribute
        primary_attr = arch["primary_attr"]
        attr_val = getattr(char.attributes, primary_attr, 10)
        if attr_val > 12:
            score += 15  # Invested in the right attribute

        # Check key talents
        matching_talents = sum(1 for t in arch["key_talents"] if t in talent_set)
        if arch["key_talents"]:
            score += (matching_talents / len(arch["key_talents"])) * 20

        # Check key skills
        skill_ids = {s.skill_id for s in char.skills if s.is_learned or s.is_activated}
        matching_skills = sum(1 for ks in arch["key_skills"] if any(ks in sid for sid in skill_ids))
        if arch["key_skills"]:
            score += (matching_skills / len(arch["key_skills"])) * 25

        if score > best_score:
            best_score = score
            best_match = arch_key

    confidence = min(best_score / 100.0, 1.0)
    return best_match, confidence


def analyze_character(char: Character) -> BuildAnalysis:
    """Perform full analysis on a character build."""
    arch_key, confidence = detect_archetype(char)
    arch_name = ARCHETYPES.get(arch_key, {}).get("name", "Unknown")

    # Count skills by school
    school_counts: dict[str, int] = {}
    for skill in char.skills:
        if skill.is_learned or skill.is_activated:
            school = get_skill_school(skill.skill_id)
            if school != "Other":
                school_counts[school] = school_counts.get(school, 0) + 1

    analysis = BuildAnalysis(
        character_name=char.name,
        detected_archetype=arch_name,
        archetype_confidence=confidence,
        skill_schools=school_counts,
    )

    # Generate suggestions
    if arch_key in ARCHETYPES:
        _check_archetype_suggestions(char, ARCHETYPES[arch_key], analysis)

    _check_general_suggestions(char, analysis)

    return analysis


def _check_archetype_suggestions(
    char: Character,
    archetype: dict,
    analysis: BuildAnalysis,
) -> None:
    """Check archetype-specific optimizations."""
    # Missing key talents
    talent_set = set(char.talents)
    for talent in archetype["key_talents"]:
        if talent not in talent_set:
            analysis.suggestions.append(Suggestion(
                category="talent",
                severity="info",
                message=f"Consider picking '{talent}' — strong for {archetype['name']} builds",
            ))

    # Missing key skills
    skill_ids = {s.skill_id for s in char.skills if s.is_learned or s.is_activated}
    for key_skill in archetype["key_skills"]:
        if not any(key_skill in sid for sid in skill_ids):
            analysis.suggestions.append(Suggestion(
                category="skill",
                severity="info",
                message=f"Missing key skill containing '{key_skill}' for {archetype['name']}",
            ))

    # Check primary attribute investment
    primary_attr = archetype["primary_attr"]
    attr_val = getattr(char.attributes, primary_attr, 10)
    if attr_val < 14 and char.level >= 4:
        analysis.suggestions.append(Suggestion(
            category="attribute",
            severity="warning",
            message=f"{primary_attr.title()} is {attr_val} — consider investing more for a {archetype['name']} build",
        ))


def _check_general_suggestions(char: Character, analysis: BuildAnalysis) -> None:
    """Check general build health."""
    # Check for spread too thin on abilities
    abilities = char.abilities
    combat_values = [
        abilities.warfare, abilities.huntsman, abilities.scoundrel,
        abilities.pyrokinetic, abilities.hydrosophist, abilities.aerotheurge,
        abilities.geomancer, abilities.necromancer, abilities.summoning,
        abilities.polymorph,
    ]
    non_zero = [v for v in combat_values if v > 0]
    if len(non_zero) > 4 and char.level < 10:
        analysis.suggestions.append(Suggestion(
            category="ability",
            severity="warning",
            message=f"Abilities spread across {len(non_zero)} combat schools — consider focusing on 2-3 for better scaling early game",
        ))

    # Summoning check: ideally at 10 ASAP
    if abilities.summoning > 0 and abilities.summoning < 10 and char.level >= 6:
        analysis.suggestions.append(Suggestion(
            category="ability",
            severity="info",
            message=f"Summoning is {abilities.summoning} — the biggest power spike is at 10 (Champion Incarnate)",
        ))

    # Check for unmemorized skills
    learned_not_mem = [s for s in char.skills if s.is_learned and not s.is_activated]
    if len(learned_not_mem) > 3:
        analysis.suggestions.append(Suggestion(
            category="skill",
            severity="info",
            message=f"{len(learned_not_mem)} learned skills not memorized — consider investing in Memory or Mnemonic talent",
        ))

    # Equipment level check
    for eq in char.equipment:
        if eq.level < char.level - 2 and char.level > 3:
            analysis.suggestions.append(Suggestion(
                category="equipment",
                severity="warning",
                message=f"{eq.slot.name} ({eq.display_name}) is level {eq.level}, you're level {char.level} — upgrade when possible",
            ))

    # Teleportation check — one of the best skills in the game
    has_teleport = any("Teleport" in s.skill_id for s in char.skills if s.is_learned or s.is_activated)
    if not has_teleport and char.level >= 4:
        analysis.suggestions.append(Suggestion(
            category="skill",
            severity="info",
            message="No Teleportation skill found — it's one of the best utility skills in the game (Aero 2)",
        ))


# ---------------------------------------------------------------------------
# Build guide comparison
# ---------------------------------------------------------------------------

@dataclass
class AbilityComparison:
    """Comparison of a single ability against a build target."""
    name: str
    display_name: str
    current: int
    target: int | str
    priority: int

    @property
    def met(self) -> bool:
        if isinstance(self.target, int):
            return self.current >= self.target
        return False  # "dump"/"as_needed" are never "met" per se

    @property
    def gap(self) -> int:
        if isinstance(self.target, int):
            return max(0, self.target - self.current)
        return 0


@dataclass
class AttributeComparison:
    """Comparison of a single attribute against a build target."""
    name: str
    display_name: str
    current: int
    target: int | str
    priority: int

    @property
    def met(self) -> bool:
        if isinstance(self.target, int):
            return self.current >= self.target
        return False

    @property
    def gap(self) -> int:
        if isinstance(self.target, int):
            return max(0, self.target - self.current)
        return 0


@dataclass
class EquipmentNote:
    """Comparison of one equipment slot against a build guide recommendation."""
    guide_slot: str          # e.g. "Weapon", "Armor"
    guide_name: str          # e.g. "Staff (Air or Water)"
    guide_stats: str         # e.g. "+Intelligence, +Aerotheurge"
    guide_notes: str         # extra notes from guide
    current_item: str        # display name or "Empty"
    current_type: str        # rarity
    current_level: int       # item level
    current_category: str    # equipment_category
    match_quality: str       # "good", "partial", "mismatch", "empty"


@dataclass
class BuildComparison:
    """Full comparison of a character against a build guide."""
    character_name: str
    guide_name: str
    abilities: list[AbilityComparison] = field(default_factory=list)
    attributes: list[AttributeComparison] = field(default_factory=list)
    talents_have: list[str] = field(default_factory=list)
    talents_missing: list[str] = field(default_factory=list)
    skills_core_have: list[str] = field(default_factory=list)
    skills_core_missing: list[str] = field(default_factory=list)
    skills_optional_have: list[str] = field(default_factory=list)
    skills_optional_missing: list[str] = field(default_factory=list)
    equipment_notes: list[EquipmentNote] = field(default_factory=list)
    suggestions: list[Suggestion] = field(default_factory=list)


# Display-name to field-name map for abilities
_ABILITY_DISPLAY = {
    "warfare": "Warfare", "huntsman": "Huntsman", "scoundrel": "Scoundrel",
    "pyrokinetic": "Pyrokinetic", "hydrosophist": "Hydrosophist",
    "aerotheurge": "Aerotheurge", "geomancer": "Geomancer",
    "necromancer": "Necromancer", "summoning": "Summoning",
    "polymorph": "Polymorph", "ranged": "Ranged",
    "single_handed": "Single-Handed", "two_handed": "Two-Handed",
    "dual_wielding": "Dual Wielding", "shield": "Shield",
    "retribution": "Retribution", "perseverance": "Perseverance",
    "persuasion": "Persuasion", "lucky_charm": "Lucky Charm",
    "bartering": "Bartering", "loremaster": "Loremaster",
    "telekinesis": "Telekinesis", "sneaking": "Sneaking",
    "thievery": "Thievery", "leadership": "Leadership",
}

_ATTR_DISPLAY = {
    "strength": "Strength", "finesse": "Finesse", "intelligence": "Intelligence",
    "constitution": "Constitution", "memory": "Memory", "wits": "Wits",
}


def compare_to_build(char: Character, guide: BuildGuide) -> BuildComparison:
    """Compare a character's current state to a build guide."""
    comp = BuildComparison(
        character_name=char.name,
        guide_name=guide.name,
    )

    # --- Abilities ---
    for ab in sorted(guide.abilities, key=lambda a: a.priority):
        current = getattr(char.abilities, ab.name, 0)
        comp.abilities.append(AbilityComparison(
            name=ab.name,
            display_name=_ABILITY_DISPLAY.get(ab.name, ab.name.title()),
            current=current,
            target=ab.target,
            priority=ab.priority,
        ))

    # --- Attributes ---
    for at in sorted(guide.attributes, key=lambda a: a.priority):
        current = getattr(char.attributes, at.name, 10)
        comp.attributes.append(AttributeComparison(
            name=at.name,
            display_name=_ATTR_DISPLAY.get(at.name, at.name.title()),
            current=current,
            target=at.target,
            priority=at.priority,
        ))

    # --- Talents ---
    char_talents_lower = {t.lower().replace(" ", ""): t for t in char.talents}
    for talent in guide.talents:
        key = talent.lower().replace(" ", "")
        if key in char_talents_lower:
            comp.talents_have.append(talent)
        else:
            comp.talents_missing.append(talent)

    # --- Skills ---
    char_skill_names = set()
    for s in char.skills:
        if s.is_learned or s.is_activated:
            char_skill_names.add(s.display_name.lower().replace(" ", ""))
            char_skill_names.add(s.skill_id.lower())

    for skill in guide.skills_core:
        if _skill_matches(skill, char_skill_names):
            comp.skills_core_have.append(skill)
        else:
            comp.skills_core_missing.append(skill)

    for skill in guide.skills_optional:
        if _skill_matches(skill, char_skill_names):
            comp.skills_optional_have.append(skill)
        else:
            comp.skills_optional_missing.append(skill)

    # --- Equipment ---
    if guide.equipment:
        _compare_equipment(char, guide, comp)

    # --- Generate targeted suggestions ---
    _build_comparison_suggestions(char, guide, comp)

    return comp


def _skill_matches(guide_skill: str, char_skills: set[str]) -> bool:
    """Fuzzy-match a guide skill name against character's skill set."""
    key = guide_skill.lower().replace(" ", "")
    for cs in char_skills:
        if key in cs or cs in key:
            return True
    return False


# Map guide equipment slot names to EquipmentSlot values
_GUIDE_SLOT_MAP: dict[str, list[EquipmentSlot]] = {
    "weapon": [EquipmentSlot.WEAPON],
    "shield": [EquipmentSlot.SHIELD],
    "helmet": [EquipmentSlot.HELMET],
    "armor": [EquipmentSlot.BREAST],
    "chest": [EquipmentSlot.BREAST],
    "leggings": [EquipmentSlot.LEGGINGS],
    "boots": [EquipmentSlot.BOOTS],
    "gloves": [EquipmentSlot.GLOVES],
    "belt": [EquipmentSlot.BELT],
    "amulet": [EquipmentSlot.AMULET],
    "ring": [EquipmentSlot.RING, EquipmentSlot.RING2],
    "accessories": [EquipmentSlot.RING, EquipmentSlot.RING2, EquipmentSlot.AMULET, EquipmentSlot.BELT],
}


def _compare_equipment(
    char: Character,
    guide: BuildGuide,
    comp: BuildComparison,
) -> None:
    """Compare character equipment to guide recommendations."""
    # Index equipped items by slot
    equipped: dict[EquipmentSlot, "Equipment"] = {}  # noqa: F821
    for eq in char.equipment:
        equipped[eq.slot] = eq

    for rec in guide.equipment:
        slot_key = rec.slot.lower().strip()
        target_slots = _GUIDE_SLOT_MAP.get(slot_key, [])

        if not target_slots:
            # Try substring match for flexibility
            for key, slots in _GUIDE_SLOT_MAP.items():
                if key in slot_key or slot_key in key:
                    target_slots = slots
                    break

        # Find the best match across all target slots
        best_item = None
        best_quality = "empty"
        for ts in target_slots:
            item = equipped.get(ts)
            if item is None:
                continue
            quality = _match_quality(rec, item)
            # Prefer better match quality
            if best_item is None or _quality_rank(quality) > _quality_rank(best_quality):
                best_item = item
                best_quality = quality

        comp.equipment_notes.append(EquipmentNote(
            guide_slot=rec.slot,
            guide_name=rec.name,
            guide_stats=rec.stats,
            guide_notes=rec.notes,
            current_item=best_item.display_name if best_item else "Empty",
            current_type=best_item.item_type if best_item else "",
            current_level=best_item.level if best_item else 0,
            current_category=best_item.equipment_category if best_item else "",
            match_quality=best_quality,
        ))


# DOS2 armor weight classes map to their primary scaling attribute.
# Guides often say "Intelligence Robes" meaning Mage gear, etc.
_ARMOR_EQUIVALENCES: dict[str, set[str]] = {
    "mage": {"intelligence", "int", "robes", "robe"},
    "intelligence": {"mage", "robes", "robe"},
    "robes": {"mage", "intelligence", "int"},
    "light": {"finesse", "fin", "leather"},
    "finesse": {"light", "leather"},
    "heavy": {"strength", "str", "plate"},
    "strength": {"heavy", "plate"},
}


def _match_quality(rec: EquipmentRec, item) -> str:
    """Determine how well an equipped item matches a guide recommendation."""
    rec_lower = rec.name.lower()
    cat = item.equipment_category.lower()
    display = item.display_name.lower()

    # Direct match: category or display name appears in recommendation
    if cat in rec_lower or display in rec_lower:
        return "good"

    # Check armor weight/attribute equivalences (e.g. "Intelligence Boots" ~ "Mage Boots")
    rec_words = set(rec_lower.split())
    cat_words = set(cat.split())
    display_words = set(display.split())
    item_words = cat_words | display_words

    for word in item_words:
        equivalents = _ARMOR_EQUIVALENCES.get(word, set())
        if equivalents & rec_words:
            return "good"
    for word in rec_words:
        equivalents = _ARMOR_EQUIVALENCES.get(word, set())
        if equivalents & item_words:
            return "good"

    # Partial: same broad type keyword (e.g. guide says "Staff", we have any staff variant)
    for keyword in cat.split():
        if len(keyword) > 2 and keyword in rec_lower:
            return "partial"
    # Reverse: guide keywords in item
    for word in rec_lower.split():
        if len(word) > 3 and word in cat:
            return "partial"
    return "mismatch"


def _quality_rank(quality: str) -> int:
    return {"good": 3, "partial": 2, "mismatch": 1, "empty": 0}.get(quality, 0)


def _build_comparison_suggestions(
    char: Character,
    guide: BuildGuide,
    comp: BuildComparison,
) -> None:
    """Generate prioritized suggestions based on comparison gaps."""
    # Highest priority ability gaps first
    for ab in comp.abilities:
        if ab.gap > 0:
            comp.suggestions.append(Suggestion(
                category="ability",
                severity="warning" if ab.priority <= 2 else "info",
                message=f"{ab.display_name}: {ab.current} → {ab.target} (need {ab.gap} more, priority #{ab.priority})",
            ))

    # Attribute gaps
    for at in comp.attributes:
        if at.gap > 0:
            comp.suggestions.append(Suggestion(
                category="attribute",
                severity="warning" if at.priority <= 2 else "info",
                message=f"{at.display_name}: {at.current} → {at.target} (need {at.gap} more, priority #{at.priority})",
            ))

    # Missing core skills are more important than talents
    for skill in comp.skills_core_missing:
        comp.suggestions.append(Suggestion(
            category="skill",
            severity="warning",
            message=f"Missing core skill: {skill}",
        ))

    # Missing talents
    for i, talent in enumerate(comp.talents_missing):
        comp.suggestions.append(Suggestion(
            category="talent",
            severity="warning" if i < 3 else "info",
            message=f"Missing talent #{i + 1}: {talent}",
        ))

    # Optional skills as info only
    for skill in comp.skills_optional_missing:
        comp.suggestions.append(Suggestion(
            category="skill",
            severity="info",
            message=f"Optional skill not learned: {skill}",
        ))

    # Equipment suggestions
    for en in comp.equipment_notes:
        if en.match_quality == "empty":
            comp.suggestions.append(Suggestion(
                category="equipment",
                severity="warning",
                message=f"No {en.guide_slot} equipped — guide recommends: {en.guide_name}",
            ))
        elif en.match_quality == "mismatch":
            comp.suggestions.append(Suggestion(
                category="equipment",
                severity="info",
                message=f"{en.guide_slot}: have {en.current_item} ({en.current_category}) — guide recommends {en.guide_name}",
            ))
