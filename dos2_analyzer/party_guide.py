"""Party guide generator — cross-build strategy analysis for DOS2 parties."""

from pathlib import Path

import yaml

from .build_import import load_build_guide
from .game_data import (
    BUILD_DAMAGE_TYPES,
    INITIATIVE_ORDER,
    ROLE_KEYWORDS,
    SKILL_COMBOS,
    SURFACE_CONFLICTS,
)
from .models import (
    BuildGuide,
    Character,
    CharacterReadiness,
    EncounterPhase,
    PartyGuide,
    PartyPlan,
    SkillCombo,
    SurfaceConflict,
)


def load_party_plan(path: Path, builds_dir: Path | None = None) -> tuple[PartyPlan, dict[str, BuildGuide]]:
    """Load a party YAML and resolve each member's build guide.

    Returns:
        (PartyPlan, {character_name: BuildGuide})
    """
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Invalid party YAML: expected mapping, got {type(data).__name__}")

    plan = PartyPlan(
        name=data.get("name", path.stem),
        description=data.get("description", ""),
        members=data.get("members", {}),
    )

    if not plan.members:
        raise ValueError("Party YAML must have a 'members' mapping (character: build_file)")

    # Resolve build files
    if builds_dir is None:
        builds_dir = path.parent.parent  # party YAML in builds/parties/ → builds/
        if not any(builds_dir.glob("*.yaml")):
            builds_dir = path.parent

    builds: dict[str, BuildGuide] = {}
    for char_name, build_file in plan.members.items():
        build_path = _resolve_build_path(build_file, builds_dir)
        builds[char_name] = load_build_guide(build_path)

    return plan, builds


def generate_party_guide(
    plan: PartyPlan,
    builds: dict[str, BuildGuide],
    characters: dict[str, Character] | None = None,
) -> PartyGuide:
    """Generate a full party strategy guide from a plan and its builds.

    Args:
        plan: The party plan.
        builds: Dict of character_name -> BuildGuide.
        characters: Optional dict of character_name -> Character from a save file.
                    When provided, readiness data is computed and combos are
                    annotated with actual skill availability.
    """
    guide = PartyGuide(
        name=plan.name,
        description=plan.description,
        members={name: builds[name].name for name in builds},
    )

    guide.damage_profile = _analyze_damage_profile(builds)
    guide.role_coverage = _detect_roles(builds)
    guide.combos = _detect_combos(builds)
    guide.conflicts = _detect_conflicts(builds)
    guide.initiative_order = _suggest_initiative(builds, guide.role_coverage)
    guide.phases = _generate_phases(builds, guide.role_coverage, guide.combos)
    guide.synergies = _aggregate_synergies(builds)
    guide.warnings = _aggregate_warnings(builds)
    guide.tips = _aggregate_tips(builds)

    # Integrate save data if available
    if characters:
        guide.has_save_data = True
        _annotate_combo_readiness(guide.combos, characters)
        guide.readiness = _compute_readiness(builds, characters)

    return guide


# ---------------------------------------------------------------------------
# Damage profile
# ---------------------------------------------------------------------------

def _analyze_damage_profile(builds: dict[str, BuildGuide]) -> dict[str, int]:
    """Classify each build as physical or magic and count the split."""
    profile: dict[str, int] = {"physical": 0, "magic": 0, "hybrid": 0}
    for build in builds.values():
        dmg = BUILD_DAMAGE_TYPES.get(build.primary_attr, "")
        if dmg:
            profile[dmg] = profile.get(dmg, 0) + 1
        else:
            # Check abilities for hints
            phys_score = _ability_score(build, ["warfare", "huntsman", "scoundrel", "two_handed", "dual_wielding", "ranged"])
            magic_score = _ability_score(build, ["pyrokinetic", "hydrosophist", "aerotheurge", "geomancer", "necromancer"])
            if phys_score > 0 and magic_score > 0:
                profile["hybrid"] += 1
            elif phys_score > magic_score:
                profile["physical"] += 1
            elif magic_score > phys_score:
                profile["magic"] += 1
            else:
                profile["hybrid"] += 1
    # Remove zero entries
    return {k: v for k, v in profile.items() if v > 0}


def _ability_score(build: BuildGuide, ability_names: list[str]) -> int:
    """Sum target values for a set of abilities in a build."""
    total = 0
    for ab in build.abilities:
        if ab.name in ability_names:
            if isinstance(ab.target, int):
                total += ab.target
            elif ab.target in ("max", "dump"):
                total += 10  # treat open-ended as significant
    return total


# ---------------------------------------------------------------------------
# Role detection
# ---------------------------------------------------------------------------

def _detect_roles(builds: dict[str, BuildGuide]) -> dict[str, list[str]]:
    """Detect roles covered by the party, returning role → [build names]."""
    coverage: dict[str, list[str]] = {}
    for char_name, build in builds.items():
        all_skills = set(build.skills_core + build.skills_optional)
        ability_names = {ab.name for ab in build.abilities if _is_significant_ability(ab)}
        talent_names = set(build.talents)
        label = f"{char_name} ({build.name})"

        for role, keywords in ROLE_KEYWORDS.items():
            score = 0
            # Ability matches
            for ab in keywords["abilities"]:
                if ab in ability_names:
                    score += 2
            # Skill matches
            for skill in keywords["skills"]:
                if skill in all_skills:
                    score += 1
            # Talent matches
            for talent in keywords["talents"]:
                if talent in talent_names:
                    score += 1

            if score >= 2:  # threshold: at least 2 matches to claim a role
                coverage.setdefault(role, []).append(label)

    return coverage


def _is_significant_ability(ab) -> bool:
    """Check if an ability target is significant (not just a 1-point dip)."""
    if isinstance(ab.target, int):
        return ab.target >= 2
    return ab.target in ("max", "dump")


# ---------------------------------------------------------------------------
# Combo detection
# ---------------------------------------------------------------------------

def _detect_combos(builds: dict[str, BuildGuide]) -> list[SkillCombo]:
    """Cross-reference all builds' skills against the SKILL_COMBOS knowledge base."""
    # Collect skill → character mapping
    skill_owners: dict[str, list[str]] = {}
    for char_name, build in builds.items():
        label = f"{char_name} ({build.name})"
        for skill in build.skills_core + build.skills_optional:
            skill_owners.setdefault(skill, []).append(label)

    combos: list[SkillCombo] = []
    for combo_def in SKILL_COMBOS:
        required_skills = combo_def["skills"]
        # Find which characters can contribute each skill
        contributors: dict[str, list[str]] = {}
        for skill in required_skills:
            if skill in skill_owners:
                contributors[skill] = skill_owners[skill]

        # All required skills must be available in the party
        if len(contributors) < len(required_skills):
            continue

        # For a true cross-character combo, we need at least 2 different characters
        # (but single-character combos are still useful to surface)
        all_chars = set()
        for chars in contributors.values():
            all_chars.update(chars)

        # Build the participating character list (one per skill, preferring cross-char)
        char_list = _pick_combo_characters(required_skills, contributors)

        combos.append(SkillCombo(
            name=combo_def["name"],
            characters=char_list,
            skills=required_skills,
            effect=combo_def["effect"],
            category=combo_def.get("category", ""),
            damage_type=combo_def.get("damage_type", ""),
        ))

    # Sort: cross-character combos first, then by category
    category_order = {"cc": 0, "damage": 1, "setup": 2, "buff": 3, "summon": 4, "utility": 5}
    combos.sort(key=lambda c: (
        0 if len(set(c.characters)) > 1 else 1,
        category_order.get(c.category, 9),
    ))

    return combos


def _pick_combo_characters(skills: list[str], contributors: dict[str, list[str]]) -> list[str]:
    """Pick one character per skill, preferring cross-character distribution."""
    result = []
    used = set()
    for skill in skills:
        owners = contributors.get(skill, [])
        # Prefer someone not already used (cross-character)
        pick = next((o for o in owners if o not in used), owners[0] if owners else "?")
        result.append(pick)
        used.add(pick)
    return result


# ---------------------------------------------------------------------------
# Conflict detection
# ---------------------------------------------------------------------------

def _detect_conflicts(builds: dict[str, BuildGuide]) -> list[SurfaceConflict]:
    """Detect surface/timing conflicts between party builds."""
    # Collect all build names in the party
    build_names = {build.name for build in builds.values()}
    # Also collect all skills across the party
    all_party_skills: set[str] = set()
    for build in builds.values():
        all_party_skills.update(build.skills_core)
        all_party_skills.update(build.skills_optional)

    conflicts: list[SurfaceConflict] = []
    for conflict_def in SURFACE_CONFLICTS:
        # Check if any of the affected builds are in our party
        affected_in_party = [b for b in conflict_def["builds_affected"] if _build_name_matches(b, build_names)]
        if len(affected_in_party) < 1:
            continue

        # Check if the source skill/element is actually available in the party
        source = conflict_def["source"]
        # Source might be a skill name or a general element name
        source_relevant = _source_is_relevant(source, all_party_skills, build_names)
        if not source_relevant:
            continue

        conflicts.append(SurfaceConflict(
            source=source,
            warning=conflict_def["warning"],
            builds_affected=affected_in_party,
        ))

    return conflicts


def _build_name_matches(pattern: str, build_names: set[str]) -> bool:
    """Check if a conflict build pattern matches any party build name."""
    pattern_lower = pattern.lower()
    for name in build_names:
        if pattern_lower in name.lower() or name.lower() in pattern_lower:
            return True
    return False


def _source_is_relevant(source: str, party_skills: set[str], build_names: set[str]) -> bool:
    """Check if a conflict source is relevant to the current party."""
    # Direct skill name match
    if source in party_skills:
        return True
    # Partial match (e.g. "Rain" in "Rain of Arrows" or build name contains element)
    source_lower = source.lower()
    for skill in party_skills:
        if source_lower in skill.lower():
            return True
    # Element-based matches (fire surfaces, electrified water, etc.)
    element_keywords = {
        "fire": ["Fireball", "Ignition", "Laser Ray", "Searing Daggers", "Meteor Shower", "Spontaneous Combustion"],
        "electrified": ["Chain Lightning", "Closed Circuit", "Electric Discharge", "Shocking Touch", "Thunderstorm"],
        "necrofire": ["Curse"],
        "ice": ["Global Cooling", "Hail Strike", "Winter Blast"],
        "meteor": ["Meteor Shower"],
        "thunder": ["Thunderstorm"],
    }
    for keyword, skills in element_keywords.items():
        if keyword in source_lower:
            if any(s in party_skills for s in skills):
                return True
    return False


# ---------------------------------------------------------------------------
# Initiative order
# ---------------------------------------------------------------------------

def _suggest_initiative(
    builds: dict[str, BuildGuide],
    role_coverage: dict[str, list[str]],
) -> list[tuple[str, str, str]]:
    """Suggest turn order based on roles. Returns [(char, build_name, rationale)]."""
    # Invert role_coverage: build_label → [roles]
    label_roles: dict[str, list[str]] = {}
    for role, labels in role_coverage.items():
        for label in labels:
            label_roles.setdefault(label, []).append(role)

    # Build initiative entries
    entries: list[tuple[int, str, str, str]] = []  # (priority, char, build_name, rationale)
    for char_name, build in builds.items():
        label = f"{char_name} ({build.name})"
        roles = label_roles.get(label, ["dps_physical"])
        primary_role = min(roles, key=lambda r: INITIATIVE_ORDER.get(r, 5))
        priority = INITIATIVE_ORDER.get(primary_role, 5)

        role_display = primary_role.replace("_", " ").title()
        rationale = f"{role_display} — "
        if primary_role == "cc":
            rationale += "goes first to lock down threats before they act"
        elif primary_role == "support":
            rationale += "buffs/heals before damage dealers take their turns"
        elif primary_role == "healer":
            rationale += "heals and restores armour early to prevent CC on allies"
        elif primary_role == "dps_magic":
            rationale += "strips magic armour to enable CC follow-up"
        elif primary_role == "dps_physical":
            rationale += "finishes targets with physical armour stripped"
        elif primary_role == "tank":
            rationale += "acts last — wants enemies clustered around for Retribution/AoE"
        else:
            rationale += "flexible turn position"

        entries.append((priority, char_name, build.name, rationale))

    entries.sort(key=lambda e: e[0])
    return [(char, build_name, rationale) for _, char, build_name, rationale in entries]


# ---------------------------------------------------------------------------
# Encounter phases
# ---------------------------------------------------------------------------

def _generate_phases(
    builds: dict[str, BuildGuide],
    role_coverage: dict[str, list[str]],
    combos: list[SkillCombo],
) -> list[EncounterPhase]:
    """Generate encounter phase breakdown (opener, sustain, cleanup)."""
    phases: list[EncounterPhase] = []

    # Phase 1: Opener
    opener_actions: dict[str, str] = {}
    for char_name, build in builds.items():
        label = f"{char_name} ({build.name})"
        # Use the first playstyle entry if available (typically the opener)
        if build.playstyle:
            opener_actions[label] = build.playstyle[0].description.strip()
        else:
            opener_actions[label] = _infer_opener(build)

    # Enhance opener with cross-character combos
    opener_combo_notes = []
    for combo in combos:
        if combo.category in ("cc", "setup"):
            opener_combo_notes.append(f"→ {combo.name}: {' + '.join(combo.skills)}")

    opener_desc = "Strip armour and lock down the biggest threats."
    if opener_combo_notes:
        opener_desc += " Key combos: " + "; ".join(opener_combo_notes[:3])

    phases.append(EncounterPhase(
        name="Opener",
        description=opener_desc,
        actions=opener_actions,
    ))

    # Phase 2: Sustain
    sustain_actions: dict[str, str] = {}
    for char_name, build in builds.items():
        label = f"{char_name} ({build.name})"
        if len(build.playstyle) >= 2:
            sustain_actions[label] = build.playstyle[1].description.strip()
        else:
            sustain_actions[label] = _infer_sustain(build)

    phases.append(EncounterPhase(
        name="Sustain",
        description="Maintain pressure — keep CC up, heal through damage, focus fire priority targets.",
        actions=sustain_actions,
    ))

    # Phase 3: Cleanup
    cleanup_actions: dict[str, str] = {}
    for char_name, build in builds.items():
        label = f"{char_name} ({build.name})"
        if len(build.playstyle) >= 3:
            cleanup_actions[label] = build.playstyle[2].description.strip()
        else:
            cleanup_actions[label] = _infer_cleanup(build)

    phases.append(EncounterPhase(
        name="Cleanup",
        description="Finish remaining enemies — use high-AP executes and corpse combos.",
        actions=cleanup_actions,
    ))

    return phases


def _infer_opener(build: BuildGuide) -> str:
    """Infer an opener from the build's skill list."""
    core = build.skills_core
    parts = []
    # CC/positioning first
    for skill in ["Teleportation", "Rain", "Flesh Sacrifice", "Adrenaline"]:
        if skill in core:
            parts.append(skill)
    # Then primary damage/setup
    for skill in core:
        if skill not in parts and len(parts) < 3:
            parts.append(skill)
    return " → ".join(parts) if parts else "Use core skills to set up"


def _infer_sustain(build: BuildGuide) -> str:
    """Infer sustain actions from the build."""
    parts = []
    core = build.skills_core
    # Healing/support
    for skill in ["Restoration", "Armour of Frost", "Fortify", "Living on the Edge"]:
        if skill in core:
            parts.append(f"Keep {skill} ready for allies")
            break
    # Damage continuation
    dmg_skills = [s for s in core if s not in ["Teleportation", "Nether Swap", "Rain",
                                                 "Restoration", "Armour of Frost", "Fortify"]]
    if dmg_skills:
        parts.append(f"Cycle through {', '.join(dmg_skills[:3])}")
    return ". ".join(parts) if parts else "Continue cycling damage and utility skills"


def _infer_cleanup(build: BuildGuide) -> str:
    """Infer cleanup actions from the build."""
    high_ap = []
    for skill in build.skills_core + build.skills_optional:
        if skill in ("Onslaught", "Mortal Blow", "Arrow Spray", "Thunderstorm",
                      "Meteor Shower", "Pyroclastic Eruption", "Grasp of the Starved",
                      "Corpse Explosion", "Blood Storm"):
            high_ap.append(skill)
    if high_ap:
        return f"Finish with {', '.join(high_ap[:2])}"
    return "Auto-attack or use remaining cooldowns to finish targets"


# ---------------------------------------------------------------------------
# Aggregate text from builds
# ---------------------------------------------------------------------------

def _aggregate_synergies(builds: dict[str, BuildGuide]) -> list[str]:
    """Collect party_synergy text from each build."""
    synergies = []
    for char_name, build in builds.items():
        if build.party_synergy.strip():
            synergies.append(f"**{char_name} ({build.name})**: {build.party_synergy.strip()}")
    return synergies


def _aggregate_warnings(builds: dict[str, BuildGuide]) -> list[str]:
    """Collect unique warnings across all builds."""
    seen: set[str] = set()
    warnings: list[str] = []
    for build in builds.values():
        for w in build.warnings:
            if w not in seen:
                seen.add(w)
                warnings.append(w)
    return warnings


def _aggregate_tips(builds: dict[str, BuildGuide]) -> list[str]:
    """Collect unique tips across all builds."""
    seen: set[str] = set()
    tips: list[str] = []
    for build in builds.values():
        for t in build.tips:
            if t not in seen:
                seen.add(t)
                tips.append(t)
    return tips


# ---------------------------------------------------------------------------
# Save-integrated readiness
# ---------------------------------------------------------------------------

def _annotate_combo_readiness(
    combos: list[SkillCombo],
    characters: dict[str, Character],
) -> None:
    """Annotate each combo with whether the party currently has the required skills."""
    # Build actual skill set from save characters
    actual_skills: dict[str, set[str]] = {}  # char_name -> {skill_display_names}
    for char_name, char in characters.items():
        actual_skills[char_name] = {
            s.display_name for s in char.skills if s.is_learned or s.is_activated
        }
    all_actual = set()
    for skills in actual_skills.values():
        all_actual.update(skills)

    for combo in combos:
        missing = [s for s in combo.skills if s not in all_actual]
        combo.missing_skills = missing
        combo.ready = len(missing) == 0


def _compute_readiness(
    builds: dict[str, BuildGuide],
    characters: dict[str, Character],
) -> dict[str, CharacterReadiness]:
    """Compute per-character readiness scores by comparing save data to build targets."""
    readiness: dict[str, CharacterReadiness] = {}

    for char_name, build in builds.items():
        char = characters.get(char_name)
        if char is None:
            continue

        cr = CharacterReadiness(
            character_name=char_name,
            build_name=build.name,
        )

        # --- Core skills ---
        char_skill_names = {
            s.display_name for s in char.skills if s.is_learned or s.is_activated
        }
        for skill in build.skills_core:
            if skill in char_skill_names:
                cr.core_skills_have.append(skill)
            else:
                cr.core_skills_missing.append(skill)
        total_core = len(build.skills_core)
        cr.core_skills_pct = len(cr.core_skills_have) / total_core if total_core else 1.0

        # --- Abilities ---
        ability_progress = []
        for ab in build.abilities:
            actual = getattr(char.abilities, ab.name, 0)
            if isinstance(ab.target, int) and ab.target > 0:
                pct = min(actual / ab.target, 1.0)
            elif ab.target in ("max", "dump"):
                pct = min(actual / 10, 1.0)  # treat as 10
            else:
                pct = 1.0 if actual > 0 else 0.5  # as_needed
            ability_progress.append(pct)
            if pct < 0.5 and ab.priority <= 3:
                cr.key_gaps.append(f"{ab.name}: {actual} → {ab.target}")
        cr.abilities_pct = sum(ability_progress) / len(ability_progress) if ability_progress else 1.0

        # --- Talents ---
        char_talents = set(char.talents)
        have_count = sum(1 for t in build.talents if t in char_talents)
        total_talents = len(build.talents)
        cr.talents_pct = have_count / total_talents if total_talents else 1.0
        for t in build.talents[:4]:  # top 4 priority
            if t not in char_talents:
                cr.key_gaps.append(f"Missing talent: {t}")

        # Add critical missing core skills to key_gaps
        for skill in cr.core_skills_missing[:3]:
            cr.key_gaps.append(f"Missing core skill: {skill}")

        # --- Overall ---
        cr.overall_pct = (
            cr.core_skills_pct * 0.40
            + cr.abilities_pct * 0.35
            + cr.talents_pct * 0.25
        )

        readiness[char_name] = cr

    return readiness


# ---------------------------------------------------------------------------
# Path resolution
# ---------------------------------------------------------------------------

def _resolve_build_path(build_file: str, builds_dir: Path) -> Path:
    """Resolve a build filename to a full path, trying common patterns."""
    # Already a full path?
    p = Path(build_file)
    if p.is_absolute() and p.exists():
        return p

    # Relative to builds dir
    candidate = builds_dir / build_file
    if candidate.exists():
        return candidate

    # Try adding .yaml extension
    if not build_file.endswith((".yaml", ".yml")):
        candidate = builds_dir / f"{build_file}.yaml"
        if candidate.exists():
            return candidate
        candidate = builds_dir / f"{build_file}.yml"
        if candidate.exists():
            return candidate

    raise FileNotFoundError(
        f"Build file not found: {build_file} (searched in {builds_dir})"
    )
