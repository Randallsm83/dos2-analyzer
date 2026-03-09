"""Data models for DOS2 save file data."""

from dataclasses import dataclass, field
from enum import IntEnum, IntFlag
from typing import Optional


class EquipmentSlot(IntEnum):
    """Equipment slot indices as stored in save files."""
    HELMET = 0
    BREAST = 1
    LEGGINGS = 2
    WEAPON = 3
    SHIELD = 4
    RING = 5
    BELT = 6
    BOOTS = 7
    GLOVES = 8
    AMULET = 9
    RING2 = 10
    WINGS = 11
    HORNS = 12
    OVERHEAD = 13


class Talent(IntFlag):
    """Talent bitfield values. DOS2 uses 4 uint64 bitfields for talents."""
    # First bitfield (index 0)
    NONE = 0
    ITEM_MOVEMENT = 1 << 0
    ITEM_CREATION = 1 << 1
    FLANKING = 1 << 2
    ATTACK_OF_OPPORTUNITY = 1 << 3
    BACKSTAB = 1 << 4
    TRADE = 1 << 5
    LOCKPICK = 1 << 6
    CHARM = 1 << 7
    INTIMIDATE = 1 << 8
    REASON = 1 << 9
    LUCK = 1 << 10
    ANIMAL_EMPATHY = 1 << 11  # Pet Pal
    DEMON = 1 << 12
    ICE_KING = 1 << 13
    QUICKSTEP = 1 << 14
    QUEST_TRADABLE = 1 << 15
    WALK_IT_OFF = 1 << 16
    RESILIENCE = 1 << 17
    INCANDESCENT_WAND = 1 << 18
    INNER_STRENGTH = 1 << 19
    MEMORY = 1 << 20  # Mnemonic
    LIGHTNING_ROD = 1 << 21
    CORPSE_EATER = 1 << 22
    AMBIDEXTROUS = 1 << 23
    FAR_OUT_MAN = 1 << 24
    LEECH = 1 << 25
    ELEMENTAL_AFFINITY = 1 << 26
    FIVE_STAR_DINER = 1 << 27
    LONEWOLF = 1 << 28
    STENCH = 1 << 29
    PAWN = 1 << 30
    SAVANT = 1 << 31
    EXECUTIONER = 1 << 32
    LIVING_ARMOR = 1 << 33
    WHAT_A_RUSH = 1 << 34
    GLASS_CANNON = 1 << 35
    ELEMENTAL_RANGER = 1 << 36
    GUERRILLA = 1 << 37
    BIGGER_AND_BETTER = 1 << 38
    PARRY_MASTER = 1 << 39
    OPPORTUNIST = 1 << 40
    SOULCATCHER = 1 << 41
    SADIST = 1 << 42
    MORNING_PERSON = 1 << 43
    TORTURER = 1 << 44
    UNSTABLE = 1 << 45
    HOTHEAD = 1 << 46
    RAGED = 1 << 47
    # Additional talents may be modded


# Combat ability indices
COMBAT_ABILITIES = {
    0: "WarriorLore",      # Warfare
    1: "RangerLore",       # Huntsman
    2: "RogueLore",        # Scoundrel
    3: "SingleHanded",
    4: "TwoHanded",
    5: "PainReflection",   # Retribution
    6: "Ranged",
    7: "Shield",
    8: "Reflexes",         # (unused in DE)
    9: "PhysicalArmorMastery",  # (unused in DE)
    10: "MagicArmorMastery",    # (unused in DE)
    11: "VitalityMastery",      # (unused in DE)
    12: "Sourcery",
    13: "FireSpecialist",       # Pyrokinetic
    14: "WaterSpecialist",      # Hydrosophist
    15: "AirSpecialist",        # Aerotheurge
    16: "EarthSpecialist",      # Geomancer
    17: "Necromancy",
    18: "Summoning",
    19: "Polymorph",
    20: "Telekinesis",
    21: "Repair",
    22: "Sneaking",
    23: "Pickpocket",
    24: "Thievery",
    25: "Loremaster",
    26: "Crafting",
    27: "Barter",
    28: "Charm",
    29: "Intimidate",
    30: "Reason",
    31: "Persuasion",
    32: "Leadership",
    33: "Luck",
    34: "DualWielding",
    35: "Wand",
    36: "Perseverance",
}

# Reverse lookup
ABILITY_NAMES = {
    "WarriorLore": "Warfare",
    "RangerLore": "Huntsman",
    "RogueLore": "Scoundrel",
    "SingleHanded": "Single-Handed",
    "TwoHanded": "Two-Handed",
    "PainReflection": "Retribution",
    "Ranged": "Ranged",
    "Shield": "Shield",
    "FireSpecialist": "Pyrokinetic",
    "WaterSpecialist": "Hydrosophist",
    "AirSpecialist": "Aerotheurge",
    "EarthSpecialist": "Geomancer",
    "Necromancy": "Necromancer",
    "Summoning": "Summoning",
    "Polymorph": "Polymorph",
    "Telekinesis": "Telekinesis",
    "Sneaking": "Sneaking",
    "Thievery": "Thievery",
    "Loremaster": "Loremaster",
    "Barter": "Bartering",
    "Persuasion": "Persuasion",
    "Leadership": "Leadership",
    "Luck": "Lucky Charm",
    "DualWielding": "Dual Wielding",
    "Wand": "Wand",
    "Perseverance": "Perseverance",
    "Sourcery": "Sourcery",
}


@dataclass
class AbilityTarget:
    """A target ability level from a build guide."""
    name: str          # e.g. "summoning", "warfare"
    target: int | str  # int for exact target, or "dump"/"as_needed"
    priority: int = 99 # lower = higher priority


@dataclass
class AttributeTarget:
    """A target attribute from a build guide."""
    name: str          # e.g. "finesse"
    target: int | str  # int for exact target, or "max"/"dump"/"as_needed"
    priority: int = 99


@dataclass
class EquipmentRec:
    """Equipment recommendation for a build guide."""
    slot: str             # e.g. "Weapon", "Armor", "Accessories"
    name: str             # e.g. "Two-Handed Sword/Axe"
    stats: str = ""       # e.g. "+Crit Chance, +Warfare, +Strength"
    notes: str = ""       # e.g. "Highest damage available"


@dataclass
class TurnExample:
    """A turn-by-turn playstyle example."""
    title: str            # e.g. "Turn 1", "Burst Turn"
    description: str      # e.g. "Flesh Sacrifice → Conjure Incarnate → ..."


@dataclass
class BuildGuide:
    """A target build specification to compare a character against."""
    name: str
    character: str = ""  # optional: which party member this is for
    race: str = ""
    starting_class: str = ""
    primary_attr: str = ""  # "finesse", "intelligence", "strength"
    attributes: list[AttributeTarget] = field(default_factory=list)
    abilities: list[AbilityTarget] = field(default_factory=list)
    talents: list[str] = field(default_factory=list)  # ordered by importance
    skills_core: list[str] = field(default_factory=list)
    skills_optional: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    # Rich guide content
    description: str = ""                                    # Why the build works
    playstyle: list[TurnExample] = field(default_factory=list)  # Turn examples
    equipment: list[EquipmentRec] = field(default_factory=list) # Gear recommendations
    party_synergy: str = ""                                  # How it fits with party
    tips: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class Skill:
    """A character skill."""
    skill_id: str  # e.g. "Projectile_Fireball"
    is_learned: bool = False
    is_activated: bool = False  # memorized
    cooldown: float = 0.0

    @property
    def display_name(self) -> str:
        """Get a human-readable skill name from the ID."""
        # Strip common prefixes
        name = self.skill_id
        for prefix in ("Projectile_", "Target_", "Shout_", "Cone_", "Zone_", "Jump_", "MultiStrike_", "Summon_", "Teleportation_", "Tornado_", "Rain_", "Storm_", "Dome_", "Wall_", "Path_", "Quake_"):
            if name.startswith(prefix):
                name = name[len(prefix):]
                break
        # Convert CamelCase to spaces
        result = []
        for char in name:
            if char.isupper() and result:
                result.append(" ")
            result.append(char)
        return "".join(result)


# --- Equipment name and category tables ---

# Known stat IDs → friendly display names
_KNOWN_EQUIPMENT: dict[str, str] = {
    # Weapons
    "WPN_Bow": "Bow",
    "WPN_Crossbow": "Crossbow",
    "WPN_Dagger": "Dagger",
    "WPN_Sword": "Sword",
    "WPN_Axe": "Axe",
    "WPN_Mace": "Mace",
    "WPN_Spear": "Spear",
    "WPN_Staff": "Staff",
    "WPN_Staff_Fire": "Fire Staff",
    "WPN_Staff_Water": "Water Staff",
    "WPN_Staff_Air": "Air Staff",
    "WPN_Staff_Earth": "Earth Staff",
    "WPN_Staff_Poison": "Poison Staff",
    "WPN_Wand": "Wand",
    "WPN_Wand_Fire": "Fire Wand",
    "WPN_Wand_Water": "Water Wand",
    "WPN_Wand_Air": "Air Wand",
    "WPN_Wand_Earth": "Earth Wand",
    "WPN_Wand_Poison": "Poison Wand",
    "WPN_Wand_Purging": "Purging Wand",
    "WPN_Shield": "Shield",
    # Armor — light
    "ARM_Light_UpperBody": "Light Armor (Chest)",
    "ARM_Light_LowerBody": "Light Armor (Legs)",
    "ARM_Light_Boots": "Light Boots",
    "ARM_Light_Gloves": "Light Gloves",
    "ARM_Light_Helmet": "Light Helmet",
    # Armor — mage
    "ARM_Mage_UpperBody": "Mage Robe (Chest)",
    "ARM_Mage_LowerBody": "Mage Robe (Legs)",
    "ARM_Mage_Boots": "Mage Boots",
    "ARM_Mage_Gloves": "Mage Gloves",
    "ARM_Mage_Helmet": "Mage Hat",
    # Armor — heavy
    "ARM_Heavy_UpperBody": "Heavy Armor (Chest)",
    "ARM_Heavy_LowerBody": "Heavy Armor (Legs)",
    "ARM_Heavy_Boots": "Heavy Boots",
    "ARM_Heavy_Gloves": "Heavy Gauntlets",
    "ARM_Heavy_Helmet": "Heavy Helm",
    # Accessories
    "ARM_Ring": "Ring",
    "ARM_Amulet": "Amulet",
    "ARM_Belt": "Belt",
}

# Stat-ID substrings → equipment category (for build comparison matching)
_CATEGORY_PATTERNS: list[tuple[str, str]] = [
    # Weapons (check more specific first)
    ("Staff_Fire", "Fire Staff"), ("Staff_Water", "Water Staff"),
    ("Staff_Air", "Air Staff"), ("Staff_Earth", "Earth Staff"),
    ("Staff_Poison", "Poison Staff"), ("Staff", "Staff"),
    ("Wand_Fire", "Fire Wand"), ("Wand_Water", "Water Wand"),
    ("Wand_Air", "Air Wand"), ("Wand_Earth", "Earth Wand"),
    ("Wand_Purging", "Purging Wand"), ("Wand", "Wand"),
    ("Bow", "Bow"), ("Crossbow", "Crossbow"),
    ("Dagger", "Dagger"), ("Sword", "Sword"), ("Axe", "Axe"),
    ("Mace", "Mace"), ("Spear", "Spear"),
    ("Shield", "Shield"),
    # Armor weight classes
    ("Light_Upper", "Light Armor"), ("Light_Lower", "Light Armor"),
    ("Light_Boot", "Light Armor"), ("Light_Glove", "Light Armor"),
    ("Light_Helmet", "Light Armor"),
    ("Mage_Upper", "Mage Robes"), ("Mage_Lower", "Mage Robes"),
    ("Mage_Boot", "Mage Robes"), ("Mage_Glove", "Mage Robes"),
    ("Mage_Helmet", "Mage Robes"),
    ("Heavy_Upper", "Heavy Armor"), ("Heavy_Lower", "Heavy Armor"),
    ("Heavy_Boot", "Heavy Armor"), ("Heavy_Glove", "Heavy Armor"),
    ("Heavy_Helmet", "Heavy Armor"),
    # Accessories
    ("Ring", "Ring"), ("Amulet", "Amulet"), ("Belt", "Belt"),
]


def _clean_stats_id(stats_id: str) -> str:
    """Best-effort friendly name from an unknown stats ID."""
    import re
    name = stats_id
    # Strip layered prefixes
    for prefix in ("ARM_", "WPN_", "UNIQUE_", "SETS_", "FTJ_", "ARX_",
                   "SW_", "RC_", "HoE_"):
        name = name.replace(prefix, "")
    # Drop leading location/quest tags (e.g. "ShelterBack", "SwampBuildup_A_")
    name = re.sub(r"^[A-Z][a-z]+[A-Z][a-z]+_(?:[A-Z]_)?", "", name)
    # CamelCase → spaces
    name = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name)
    # Underscores → spaces, collapse whitespace
    name = name.replace("_", " ").strip()
    name = re.sub(r"  +", " ", name)
    return name or stats_id


@dataclass
class Equipment:
    """An equipped item."""
    slot: EquipmentSlot
    stats_id: str  # e.g. "ARM_UNIQUE_TeleportationGloves"
    item_type: str = "Common"  # Common, Uncommon, Rare, Epic, Legendary, Divine, Unique
    level: int = 0  # 0 = unknown
    durability: int = -1
    skills: list[str] = field(default_factory=list)

    @property
    def display_name(self) -> str:
        """Get a human-readable item name."""
        if self.stats_id in _KNOWN_EQUIPMENT:
            return _KNOWN_EQUIPMENT[self.stats_id]
        return _clean_stats_id(self.stats_id)

    @property
    def equipment_category(self) -> str:
        """Broad equipment category for build comparison (e.g. 'Staff', 'Bow', 'Ring')."""
        sid = self.stats_id
        for pattern, category in _CATEGORY_PATTERNS:
            if pattern in sid:
                return category
        return "Unknown"


@dataclass
class Abilities:
    """Character ability point allocations."""
    # Combat abilities
    warfare: int = 0
    huntsman: int = 0
    scoundrel: int = 0
    single_handed: int = 0
    two_handed: int = 0
    retribution: int = 0
    ranged: int = 0
    shield: int = 0
    dual_wielding: int = 0
    # Magic schools
    pyrokinetic: int = 0
    hydrosophist: int = 0
    aerotheurge: int = 0
    geomancer: int = 0
    necromancer: int = 0
    summoning: int = 0
    polymorph: int = 0
    # Civil abilities
    telekinesis: int = 0
    sneaking: int = 0
    thievery: int = 0
    loremaster: int = 0
    bartering: int = 0
    persuasion: int = 0
    leadership: int = 0
    lucky_charm: int = 0
    perseverance: int = 0
    # Special
    sourcery: int = 0


@dataclass
class Attributes:
    """Character primary attributes."""
    strength: int = 10
    finesse: int = 10
    intelligence: int = 10
    constitution: int = 10
    memory: int = 10
    wits: int = 10


@dataclass
class Character:
    """A player character from a save file."""
    name: str
    level: int = 1
    experience: int = 0
    vitality: int = 0
    max_vitality: int = 0
    armor: int = 0
    max_armor: int = 0
    magic_armor: int = 0
    max_magic_armor: int = 0
    action_points: int = 0
    source_points: int = 0
    max_source_points: int = 0

    attributes: Attributes = field(default_factory=Attributes)
    abilities: Abilities = field(default_factory=Abilities)
    talents: list[str] = field(default_factory=list)
    skills: list[Skill] = field(default_factory=list)
    equipment: list[Equipment] = field(default_factory=list)

    # Internal tracking
    handle: int = 0
    is_origin: bool = False  # Fane, Sebille, Lohse, etc.
    is_dismissed: bool = False  # Recruited but not in active party


# --- Party guide models ---

@dataclass
class PartyPlan:
    """A party composition loaded from a party YAML file."""
    name: str
    description: str = ""
    members: dict[str, str] = field(default_factory=dict)  # character_name → build_filename


@dataclass
class SkillCombo:
    """A detected multi-character skill combo."""
    name: str
    characters: list[str] = field(default_factory=list)  # who contributes
    skills: list[str] = field(default_factory=list)
    effect: str = ""
    category: str = ""        # cc, damage, buff, setup, summon, utility
    damage_type: str = ""     # physical, magic, none
    # Save-integrated readiness (None = no save data)
    ready: bool | None = None
    missing_skills: list[str] = field(default_factory=list)  # skills not yet learned


@dataclass
class SurfaceConflict:
    """A detected conflict between party members' abilities."""
    source: str               # skill/element causing the issue
    warning: str
    builds_affected: list[str] = field(default_factory=list)


@dataclass
class EncounterPhase:
    """One phase of an encounter strategy."""
    name: str                 # e.g. "Opener", "Sustain", "Cleanup"
    description: str = ""
    actions: dict[str, str] = field(default_factory=dict)  # character/build → action


@dataclass
class CharacterReadiness:
    """How close a save character is to their assigned build."""
    character_name: str
    build_name: str
    # Scores (0.0 - 1.0)
    core_skills_pct: float = 0.0     # fraction of core skills learned
    abilities_pct: float = 0.0       # weighted ability progress
    talents_pct: float = 0.0         # fraction of talents acquired
    overall_pct: float = 0.0         # weighted average
    # Details
    core_skills_have: list[str] = field(default_factory=list)
    core_skills_missing: list[str] = field(default_factory=list)
    key_gaps: list[str] = field(default_factory=list)  # most impactful missing items


@dataclass
class PartyGuide:
    """Generated party strategy guide."""
    name: str
    description: str = ""
    # Composition
    members: dict[str, str] = field(default_factory=dict)  # character → build name
    damage_profile: dict[str, int] = field(default_factory=dict)  # {"physical": 2, "magic": 2}
    role_coverage: dict[str, list[str]] = field(default_factory=dict)  # role → [build names]
    # Strategy
    combos: list[SkillCombo] = field(default_factory=list)
    conflicts: list[SurfaceConflict] = field(default_factory=list)
    initiative_order: list[tuple[str, str, str]] = field(default_factory=list)  # [(character, build, rationale)]
    phases: list[EncounterPhase] = field(default_factory=list)
    # Aggregated text
    synergies: list[str] = field(default_factory=list)  # party_synergy from each build
    warnings: list[str] = field(default_factory=list)
    tips: list[str] = field(default_factory=list)
    # Save-integrated readiness (empty = no save data)
    readiness: dict[str, CharacterReadiness] = field(default_factory=dict)  # char_name → readiness
    has_save_data: bool = False


@dataclass
class SaveMeta:
    """Metadata about a save file."""
    save_name: str
    level_name: str  # e.g. "FJ_FortJoy_Main"
    difficulty: int  # 0=Story, 1=Explorer, 2=Classic, 3=Tactician, 4=Honour
    timestamp: str
    game_version: str
    mods: list[str] = field(default_factory=list)
    party_names: list[str] = field(default_factory=list)

    @property
    def difficulty_name(self) -> str:
        names = {0: "Story", 1: "Explorer", 2: "Classic", 3: "Tactician", 4: "Honour"}
        return names.get(self.difficulty, f"Unknown ({self.difficulty})")
