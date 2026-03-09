"""Parse DOS2 save XML files into data models."""

from pathlib import Path

from lxml import etree

from .models import (
    Abilities,
    Attributes,
    Character,
    Equipment,
    EquipmentSlot,
    SaveMeta,
    Skill,
    Talent,
    ABILITY_NAMES,
)
from .game_data import LEVEL_XP


# Ability index to Abilities field name mapping
_ABILITY_FIELD_MAP = {
    0: "warfare",
    1: "huntsman",
    2: "scoundrel",
    3: "single_handed",
    4: "two_handed",
    5: "retribution",
    6: "ranged",
    7: "shield",
    12: "sourcery",
    13: "pyrokinetic",
    14: "hydrosophist",
    15: "aerotheurge",
    16: "geomancer",
    17: "necromancer",
    18: "summoning",
    19: "polymorph",
    20: "telekinesis",
    22: "sneaking",
    24: "thievery",
    25: "loremaster",
    27: "bartering",
    31: "persuasion",
    32: "leadership",
    33: "lucky_charm",
    34: "dual_wielding",
    36: "perseverance",
}

# Known talent names by bit position (from https://docs.larian.game/Talent_list)
# The wiki uses 1-based indices, but bitfields are 0-based, so we subtract 1
_TALENT_NAMES = {
    # Index = wiki_value - 1 (converting from 1-based to 0-based)
    0: "ItemMovement",       # 1
    1: "ItemCreation",       # 2
    2: "Flanking",           # 3
    3: "AttackOfOpportunity", # 4
    4: "Backstab",           # 5
    5: "Trade",              # 6
    6: "Lockpick",           # 7
    7: "ChanceToHitRanged",  # 8
    8: "ChanceToHitMelee",   # 9
    9: "Damage",             # 10
    10: "ActionPoints",      # 11
    11: "ActionPoints2",     # 12
    12: "Criticals",         # 13
    13: "IncreasedArmor",    # 14
    14: "Sight",             # 15
    15: "ResistFear",        # 16
    16: "ResistKnockdown",   # 17
    17: "ResistStun",        # 18
    18: "ResistPoison",      # 19
    19: "ResistSilence",     # 20
    20: "ResistDead",        # 21
    21: "Carry",             # 22
    22: "Kinetics",          # 23 (Throwing)
    23: "Repair",            # 24
    24: "ExpGain",           # 25
    25: "ExtraStatPoints",   # 26
    26: "ExtraSkillPoints",  # 27
    27: "Durability",        # 28
    28: "Awareness",         # 29
    29: "Vitality",          # 30
    30: "FireSpells",        # 31
    31: "WaterSpells",       # 32
    32: "AirSpells",         # 33
    33: "EarthSpells",       # 34
    34: "Charm",             # 35
    35: "Intimidate",        # 36
    36: "Reason",            # 37
    37: "Luck",              # 38
    38: "Initiative",        # 39
    39: "InventoryAccess",   # 40
    40: "AvoidDetection",    # 41
    41: "AnimalEmpathy",     # 42
    42: "Escapist",          # 43
    43: "StandYourGround",   # 44
    44: "SurpriseAttack",    # 45
    45: "LightStep",         # 46
    46: "ResurrectToFullHealth", # 47
    47: "Scientist",         # 48
    48: "Raistlin",          # 49
    49: "MrKnowItAll",       # 50
    50: "WhatARush",         # 51
    51: "FaroutDude",        # 52
    52: "Leech",             # 53
    53: "ElementalAffinity", # 54
    54: "FiveStarRestaurant", # 55
    55: "Bully",             # 56
    56: "ElementalRanger",   # 57
    57: "LightningRod",      # 58
    58: "Politician",        # 59
    59: "WeatherProof",      # 60
    60: "LoneWolf",          # 61
    61: "Zombie",            # 62
    62: "Demon",             # 63
    63: "IceKing",           # 64
    64: "Courageous",        # 65
    65: "GoldenMage",        # 66
    66: "WalkItOff",         # 67
    67: "FolkDancer",        # 68
    68: "SpillNoBlood",      # 69
    69: "Stench",            # 70
    70: "Kickstarter",       # 71
    71: "WarriorLoreNaturalArmor", # 72
    72: "WarriorLoreNaturalHealth", # 73
    73: "WarriorLoreNaturalResistance", # 74
    74: "RangerLoreArrowRecover", # 75
    75: "RangerLoreEvasionBonus", # 76
    76: "RangerLoreRangedAPBonus", # 77
    77: "RogueLoreDaggerAPBonus", # 78
    78: "RogueLoreDaggerBackStab", # 79
    79: "RogueLoreMovementBonus", # 80
    80: "RogueLoreHoldResistance", # 81
    81: "NoAttackOfOpportunity", # 82
    82: "WarriorLoreGrenadeRange", # 83
    83: "RogueLoreGrenadePrecision", # 84
    84: "ExtraWandCharge",   # 85
    85: "DualWieldingDodging", # 86
    86: "Human_Inventive",   # 87
    87: "Human_Civil",       # 88
    88: "Elf_Lore",          # 89
    89: "Elf_CorpseEating",  # 90
    90: "Dwarf_Sturdy",      # 91
    91: "Dwarf_Sneaking",    # 92
    92: "Lizard_Resistance", # 93
    93: "Lizard_Persuasion", # 94
    94: "Perfectionist",     # 95
    95: "Executioner",       # 96
    96: "ViolentMagic",      # 97
    97: "QuickStep",         # 98
    98: "Quest_SpidersKiss_Str", # 99
    99: "Quest_SpidersKiss_Int", # 100
    100: "Quest_SpidersKiss_Per", # 101
    101: "Quest_SpidersKiss_Null", # 102
    102: "Memory",           # 103
    103: "Quest_TradeSecrets", # 104
    104: "Quest_GhostTree",  # 105
    105: "BeastMaster",      # 106
    106: "LivingArmor",      # 107
    107: "Torturer",         # 108
    108: "Ambidextrous",     # 109
    109: "Unstable",         # 110
    110: "ResurrectExtraHealth", # 111
    111: "NaturalConductor", # 112
    112: "Quest_Rooted",     # 113
    113: "PainDrinker",      # 114
    114: "DeathfogResistant", # 115
    115: "Sourcerer",        # 116
    116: "Rager",            # 117
    117: "Elementalist",     # 118
    118: "Sadist",           # 119
    119: "Haymaker",         # 120
    120: "Gladiator",        # 121
    121: "Indomitable",      # 122
    122: "WildMag",          # 123
    123: "Jitterbug",        # 124
    124: "Soulcatcher",      # 125
    125: "MasterThief",      # 126
    126: "GreedyVessel",     # 127
    127: "MagicCycles",      # 128
}

# Friendly display names for talents
_TALENT_DISPLAY = {
    "AnimalEmpathy": "Pet Pal",
    "LoneWolf": "Lone Wolf",
    "WalkItOff": "Walk It Off",
    "FaroutDude": "Far Out Man",
    "ElementalAffinity": "Elemental Affinity",
    "FiveStarRestaurant": "Five-Star Diner",
    "LivingArmor": "Living Armour",
    "WhatARush": "What A Rush",
    "ElementalRanger": "Elemental Ranger",
    "ResurrectToFullHealth": "Morning Person",
    "IceKing": "Ice King",
    "ViolentMagic": "Savage Sortilege",
    "Raistlin": "All Skilled Up",
    "QuickStep": "The Pawn",
    "AttackOfOpportunity": "Opportunist",
    "Zombie": "Undead",
    "Courageous": "Comeback Kid",
    "MrKnowItAll": "Know-It-All",
    "WarriorLoreNaturalArmor": "Thick Skin",
    "WarriorLoreNaturalHealth": "Sturdy (Warrior)",
    "WarriorLoreNaturalResistance": "Natural Resistance",
    "RangerLoreArrowRecover": "Arrow Recovery",
    "RangerLoreEvasionBonus": "Evasion Bonus",
    "RangerLoreRangedAPBonus": "Ranged AP Bonus",
    "RogueLoreDaggerAPBonus": "Dagger AP Bonus",
    "RogueLoreDaggerBackStab": "Backstab (Rogue)",
    "RogueLoreMovementBonus": "Movement Bonus",
    "RogueLoreHoldResistance": "Hold Resistance",
    "NoAttackOfOpportunity": "Sidestep",
    "WarriorLoreGrenadeRange": "Grenade Range",
    "RogueLoreGrenadePrecision": "Grenade Precision",
    "ExtraWandCharge": "Magician",
    "DualWieldingDodging": "Parry Master",
    "Human_Inventive": "Ingenious",
    "Human_Civil": "Thrifty",
    "Elf_Lore": "Ancestral Knowledge",
    "Elf_CorpseEating": "Corpse Eater",
    "Dwarf_Sturdy": "Sturdy (Dwarf)",
    "Dwarf_Sneaking": "Sneaking",
    "Lizard_Resistance": "Sophisticated",
    "Lizard_Persuasion": "Persuasive",
    "Quest_SpidersKiss_Str": "Spider's Kiss (STR)",
    "Quest_SpidersKiss_Int": "Spider's Kiss (INT)",
    "Quest_SpidersKiss_Per": "Spider's Kiss (PER)",
    "Quest_SpidersKiss_Null": "Spider's Kiss (Null)",
    "Quest_TradeSecrets": "Trade Secrets",
    "Quest_GhostTree": "Ghost Tree",
    "BeastMaster": "Beast Master",
    "ResurrectExtraHealth": "Morning Person (Resurrect)",
    "NaturalConductor": "Natural Conductor",
    "Quest_Rooted": "Rooted",
    "PainDrinker": "Pain Drinker",
    "DeathfogResistant": "Deathfog Resistant",
    "WildMag": "Wild Magic",
    "GreedyVessel": "Greedy Vessel",
    "MagicCycles": "Magic Cycles",
    "MasterThief": "Master Thief",
    "Kinetics": "Throwing",
    "ExtraStatPoints": "Bigger and Better",
    "ExtraSkillPoints": "All Skilled Up",
    "Bully": "Bully",
    "Rager": "Rager",
    "Haymaker": "Haymaker",
    "Gladiator": "Gladiator",
    "Indomitable": "Indomitable",
    "Jitterbug": "Jitterbug",
    "Elementalist": "Elementalist",
}

# Origin character template IDs
_ORIGIN_TEMPLATES = {
    "3f3588a9-27f4-49d0-b7e4-ff19beb3c470": "Fane",
    "859f6b8d-c5da-4ace-97a4-2c9ee9ef5939": "Sebille",
    "ce6d75eb-7484-4a2a-83b3-59bcf08d1cf0": "Lohse",
    "fb4371c4-ad47-4383-969d-e2e8a8036467": "Ifan",
    "c8dc3f27-ade9-47df-b9a1-b8fd8f495fdb": "Red Prince",
    "4fbbc710-5666-4bdd-9226-e5b1e13fd976": "Beast",
}


def _get_attr(node: etree._Element, attr_id: str) -> str | None:
    """Get the value of an <attribute id='...'/> child of a node."""
    for child in node:
        if child.tag == "attribute" and child.get("id") == attr_id:
            return child.get("value")
    return None


def _get_attrs(node: etree._Element) -> dict[str, str]:
    """Get all attribute id->value pairs from direct children."""
    attrs = {}
    for child in node:
        if child.tag == "attribute":
            aid = child.get("id")
            if aid:
                attrs[aid] = child.get("value", "")
    return attrs


def _parse_talent_bitfields(talent_nodes: list[etree._Element]) -> list[str]:
    """Parse talent bitfield nodes into a list of talent names."""
    talents = []
    for i, node in enumerate(talent_nodes):
        value_str = _get_attr(node, "Object") or node.get("value", "0")
        try:
            value = int(value_str)
        except ValueError:
            continue
        if value == 0:
            continue
        # Each bitfield node is a uint32 (type="5"), so 32 bits per field
        offset = i * 32
        for bit in range(32):
            if value & (1 << bit):
                talent_idx = offset + bit
                name = _TALENT_NAMES.get(talent_idx, f"Unknown_{talent_idx}")
                display = _TALENT_DISPLAY.get(name, name)
                talents.append(display)
    return talents


def _parse_abilities(abilities_node: etree._Element) -> Abilities:
    """Parse an Abilities node into an Abilities dataclass."""
    abilities = Abilities()
    if abilities_node is None:
        return abilities

    for child in abilities_node:
        if child.tag != "attribute":
            continue
        field_name = child.get("id")
        value_str = child.get("value", "0")
        try:
            value = int(value_str)
        except ValueError:
            continue
        if field_name and hasattr(abilities, field_name.lower()):
            setattr(abilities, field_name.lower(), value)

    return abilities


def _parse_abilities_indexed(abilities_node: etree._Element) -> Abilities:
    """Parse indexed ability nodes (used in PermanentBoost)."""
    abilities = Abilities()
    if abilities_node is None:
        return abilities

    # The abilities node may contain attribute children with indices
    idx = 0
    for child in abilities_node:
        if child.tag == "attribute":
            value_str = child.get("value", "0")
            try:
                value = int(value_str)
            except ValueError:
                idx += 1
                continue
            field = _ABILITY_FIELD_MAP.get(idx)
            if field and value != 0:
                setattr(abilities, field, value)
            idx += 1

    return abilities


def parse_meta(xml_dir: Path) -> SaveMeta:
    """Parse meta.lsx for save metadata."""
    meta_path = xml_dir / "meta.lsx"
    if not meta_path.exists():
        raise FileNotFoundError(f"meta.lsx not found in {xml_dir}")

    tree = etree.parse(str(meta_path))
    root = tree.getroot()

    # Find the MetaData node
    meta_node = root.find(".//node[@id='MetaData']/children/node[@id='MetaData']")
    if meta_node is None:
        raise ValueError("Could not find MetaData node in meta.lsx")

    attrs = _get_attrs(meta_node)

    # Parse mods
    mods = []
    for mod_node in root.iter("node"):
        if mod_node.get("id") == "ModuleShortDesc":
            mod_name = _get_attr(mod_node, "Name")
            if mod_name:
                mods.append(mod_name)

    # Parse party names
    party_names = []
    for char_meta in root.iter("node"):
        if char_meta.get("id") == "CharacterMetaData":
            name = _get_attr(char_meta, "CharacterName")
            if name:
                party_names.append(name)

    # Parse save time
    save_time_node = root.find(".//node[@id='SaveTime']")
    timestamp = ""
    if save_time_node is not None:
        st = _get_attrs(save_time_node)
        year = int(st.get("Year", "0")) + 1900
        month = st.get("Month", "?")
        day = st.get("Day", "?")
        hours = st.get("Hours", "?")
        minutes = st.get("Minutes", "?")
        timestamp = f"{year}-{month}-{day} {hours}:{minutes}"

    # Game version
    game_version = ""
    gv_node = root.find(".//node[@id='GameVersion']")
    if gv_node is not None:
        game_version = _get_attr(gv_node, "Object") or ""

    return SaveMeta(
        save_name=attrs.get("SaveGameID", "Unknown"),
        level_name=attrs.get("Level", "Unknown"),
        difficulty=int(attrs.get("Difficulty", "0")),
        timestamp=timestamp,
        game_version=game_version,
        mods=mods,
        party_names=party_names,
    )


def parse_characters(xml_dir: Path, meta: SaveMeta) -> list[Character]:
    """Parse globals.lsx to extract player characters.

    Uses iterparse for memory efficiency on the ~67MB file.
    Two-pass approach:
      1. Find player Character nodes and collect their Inventory handles.
      2. Find Item nodes whose Inventory matches a player's handle (equipment).
    """
    globals_path = xml_dir / "globals.lsx"
    if not globals_path.exists():
        raise FileNotFoundError(f"globals.lsx not found in {xml_dir}")

    # Build a name lookup from meta party names
    party_name_set = set(meta.party_names)

    characters: list[Character] = []
    # Map inventory handle -> Character for equipment matching in pass 2
    inventory_to_char: dict[str, Character] = {}

    # --- Pass 1: Parse Character nodes ---
    context = etree.iterparse(str(globals_path), events=("end",), tag="node", huge_tree=True)

    for event, elem in context:
        if elem.get("id") != "Character":
            continue

        # Find key child nodes from the Character's <children> block
        stats_node = None
        player_data_node = None
        player_upgrade_node = None
        skill_mgr_node = None
        children_elem = None

        for child in elem:
            if child.tag == "children":
                children_elem = child
                for subchild in child:
                    if subchild.tag != "node":
                        continue
                    nid = subchild.get("id")
                    if nid == "Stats":
                        stats_node = subchild
                    elif nid == "PlayerData":
                        player_data_node = subchild
                    elif nid == "PlayerUpgrade":
                        # We want the one with IsCustom=True
                        if _get_attr(subchild, "IsCustom") == "True":
                            player_upgrade_node = subchild
                    elif nid == "SkillManager":
                        skill_mgr_node = subchild

        if stats_node is None:
            elem.clear()
            continue

        is_player = _get_attr(stats_node, "IsPlayer")
        in_party = _get_attr(stats_node, "InParty")

        # Filter out summons: real player characters always have a PlayerData node
        if player_data_node is None:
            elem.clear()
            continue

        # Filter out summons that have PlayerData: summons have finite LifeTime
        lifetime_str = _get_attr(elem, "LifeTime")
        if lifetime_str is not None and lifetime_str != "-1":
            elem.clear()
            continue

        # Active party member: IsPlayer=True AND InParty=True
        # Dismissed companion: has PlayerData but IsPlayer=False or InParty=False
        is_active = is_player == "True" and in_party == "True"
        is_dismissed = not is_active

        if is_dismissed:
            # Verify it's actually a recruited companion (has PlayerCustomData.Name)
            pd_children = player_data_node.find("children")
            has_custom_name = False
            if pd_children is not None:
                for sub in pd_children:
                    if sub.tag == "node" and sub.get("id") == "PlayerCustomData":
                        if _get_attr(sub, "Name"):
                            has_custom_name = True
                        break
            if not has_custom_name:
                elem.clear()
                continue

        # This is a player character - parse it fully
        char = _parse_character_node(
            elem, stats_node, player_data_node, player_upgrade_node,
            skill_mgr_node, meta,
        )
        if char:
            char.is_dismissed = is_dismissed
            # Collect the character's Inventory handle for equipment matching
            inv_handle = _get_attr(elem, "Inventory")
            if inv_handle:
                inventory_to_char[inv_handle] = char
            characters.append(char)

        # Free memory
        elem.clear()

    # Deduplicate: if a dismissed character has the same name as an active one,
    # drop the dismissed duplicate (game engine artifact for custom characters).
    active_names = {c.name for c in characters if not c.is_dismissed}
    deduped = [c for c in characters if not c.is_dismissed or c.name not in active_names]
    characters = deduped

    # Rebuild inventory map after dedup
    inventory_to_char = {h: c for h, c in inventory_to_char.items() if c in characters}

    # --- Pass 2: Parse Item nodes for equipment ---
    if inventory_to_char:
        _parse_equipment_from_items(globals_path, inventory_to_char)

    return characters


def _xp_to_level(xp: int) -> int:
    """Calculate character level from experience points."""
    level = 1
    for lvl in sorted(LEVEL_XP.keys()):
        if xp >= LEVEL_XP[lvl]:
            level = lvl
        else:
            break
    return level


def _parse_character_node(
    char_elem: etree._Element,
    stats_node: etree._Element,
    player_data_node: etree._Element | None,
    player_upgrade_node: etree._Element | None,
    skill_mgr_node: etree._Element | None,
    meta: SaveMeta,
) -> Character | None:
    """Parse a single Character XML node into a Character model."""
    char_attrs = _get_attrs(char_elem)
    stats_attrs = _get_attrs(stats_node)

    # --- Determine name ---
    name = "Unknown"
    # 1) Try PlayerCustomData inside PlayerData (most reliable source)
    if player_data_node is not None:
        pd_children = player_data_node.find("children")
        if pd_children is not None:
            for sub in pd_children:
                if sub.tag == "node" and sub.get("id") == "PlayerCustomData":
                    pcd_name = _get_attr(sub, "Name")
                    if pcd_name:
                        name = pcd_name
                    break

    # 2) Fallback: try origin template matching
    if name == "Unknown":
        template_id = char_attrs.get("OriginalTemplate", "")
        for origin_id, origin_name in _ORIGIN_TEMPLATES.items():
            if origin_id in template_id:
                name = origin_name
                break

    # 3) Fallback: match by PlayerData/OriginalTemplate against origin UUIDs
    if name == "Unknown" and player_data_node is not None:
        pd_template = _get_attr(player_data_node, "OriginalTemplate")
        if pd_template:
            for origin_id, origin_name in _ORIGIN_TEMPLATES.items():
                if origin_id in pd_template:
                    name = origin_name
                    break

    # 4) Last resort: first non-origin name from meta party list
    if name == "Unknown" and meta.party_names:
        for pname in meta.party_names:
            if pname not in _ORIGIN_TEMPLATES.values():
                name = pname
                break

    # --- Calculate level from XP ---
    experience = int(stats_attrs.get("Experience", "0"))
    level = _xp_to_level(experience)

    # Build character
    char = Character(
        name=name,
        level=level,
        experience=experience,
        vitality=int(char_attrs.get("Vitality", "0")),
        max_vitality=int(char_attrs.get("MaxVitalityPatchCheck", "0")),
        armor=int(char_attrs.get("Armor", "0")),
        max_armor=int(char_attrs.get("MaxArmorPatchCheck", "0")),
        magic_armor=int(char_attrs.get("MagicArmor", "0")),
        max_magic_armor=int(char_attrs.get("MaxMagicArmorPatchCheck", "0")),
        action_points=int(char_attrs.get("ActionPoints", "0")),
    )

    # Detect if origin character
    char.is_origin = name in _ORIGIN_TEMPLATES.values()

    # --- Parse PlayerUpgrade for attributes, abilities, talents ---
    if player_upgrade_node is not None:
        _parse_player_upgrade(player_upgrade_node, char)

    # --- Parse skills ---
    if skill_mgr_node is not None:
        _parse_skills(skill_mgr_node, char)

    return char


def _parse_player_upgrade(upgrade_node: etree._Element, char: Character) -> None:
    """Parse PlayerUpgrade (IsCustom=True) for attributes, abilities, and talents.

    In the save XML, PlayerUpgrade with IsCustom=True contains:
    - Attributes: indexed children (0=Str, 1=Fin, 2=Int, 3=Con, 4=Mem, 5=Wits)
    - Abilities: indexed children matching the DOS2 ability enum
    - Talents: bitfield children
    """
    children = upgrade_node.find("children")
    if children is None:
        return

    attr_values: list[int] = []
    ability_values: list[int] = []
    talent_nodes: list[etree._Element] = []

    for node in children:
        if node.tag != "node":
            continue
        node_id = node.get("id", "")

        if node_id == "Attributes":
            val_str = _get_attr(node, "Object")
            if val_str is not None:
                try:
                    attr_values.append(int(val_str))
                except ValueError:
                    attr_values.append(10)
        elif node_id == "Abilities":
            val_str = _get_attr(node, "Object")
            if val_str is not None:
                try:
                    ability_values.append(int(val_str))
                except ValueError:
                    ability_values.append(0)
        elif node_id == "Talents":
            talent_nodes.append(node)

    # Map indexed attributes to named fields
    _ATTR_INDEX = ["strength", "finesse", "intelligence", "constitution", "memory", "wits"]
    if attr_values:
        attrs = Attributes()
        for i, field_name in enumerate(_ATTR_INDEX):
            if i < len(attr_values):
                setattr(attrs, field_name, attr_values[i])
        char.attributes = attrs

    # Map indexed abilities to named fields
    if ability_values:
        abilities = Abilities()
        for i, val in enumerate(ability_values):
            field = _ABILITY_FIELD_MAP.get(i)
            if field and val != 0:
                setattr(abilities, field, val)
        char.abilities = abilities

    # Parse talents
    if talent_nodes:
        char.talents = _parse_talent_bitfields(talent_nodes)


def _parse_skills(skill_mgr_node: etree._Element, char: Character) -> None:
    """Parse SkillManager to get learned/memorized skills."""
    children = skill_mgr_node.find("children")
    if children is None:
        return

    for node in children:
        if node.tag != "node":
            continue
        if node.get("id") != "Skills":
            continue

        attrs = _get_attrs(node)
        skill_id = attrs.get("MapKey", "")
        if not skill_id:
            continue

        # Skip internal/mod utility skills
        if any(skill_id.startswith(p) for p in ("Shout_LeaderLib", "Shout_Epip", "Shout_Toggle")):
            continue

        is_learned = attrs.get("IsLearned", "False") == "True"
        is_activated = attrs.get("IsActivated", "False") == "True"
        cooldown = float(attrs.get("ActiveCooldown", "0"))

        char.skills.append(Skill(
            skill_id=skill_id,
            is_learned=is_learned,
            is_activated=is_activated,
            cooldown=cooldown,
        ))


# Stats ID substrings that indicate a helmet item
_HELMET_KEYWORDS = ("Helmet", "_Hat", "Hood", "Crown", "Mask", "Circlet", "Headgear")


def _is_helmet_stats(stats_id: str) -> bool:
    """Check if a Stats ID looks like a helmet/headgear item."""
    return any(kw in stats_id for kw in _HELMET_KEYWORDS)


def _parse_equipment_from_items(
    globals_path: Path, inventory_to_char: dict[str, Character],
) -> None:
    """Second pass over globals.lsx to find equipped items for player characters.

    Items are separate top-level nodes in globals.lsx (not nested inside
    Character nodes).  An item's ``Parent`` attribute matches the owning
    character's ``Inventory`` handle.
    """
    context = etree.iterparse(
        str(globals_path), events=("end",), tag="node", huge_tree=True,
    )

    for _event, elem in context:
        if elem.get("id") != "Item":
            continue

        item_attrs = _get_attrs(elem)
        parent_handle = item_attrs.get("Parent", "")

        # Check if this item belongs to a player character
        char = inventory_to_char.get(parent_handle)
        if char is None:
            elem.clear()
            continue

        slot_str = item_attrs.get("Slot")
        stats_id = item_attrs.get("Stats", "")

        if not stats_id:
            elem.clear()
            continue

        # Hidden helmets: when "Set Helmet Not Visible" is toggled in DOS2,
        # the Slot attribute is removed entirely.  Detect these by Stats ID.
        if slot_str is None:
            if _is_helmet_stats(stats_id):
                slot = EquipmentSlot.HELMET
            else:
                elem.clear()
                continue
        else:
            try:
                slot_val = int(slot_str)
            except ValueError:
                elem.clear()
                continue

            # Only care about equipment slots (0-13)
            if slot_val < 0 or slot_val > 13:
                elem.clear()
                continue

            try:
                slot = EquipmentSlot(slot_val)
            except ValueError:
                elem.clear()
                continue

        item_type = item_attrs.get("ItemType", "") or "Common"

        # Level: the string "Level" attribute is always empty in practice.
        # Use LevelOverride (explicit override) or TreasureLevel instead.
        level = 0
        for level_key in ("LevelOverride", "TreasureLevel"):
            lv_str = item_attrs.get(level_key)
            if lv_str is not None:
                try:
                    lv = int(lv_str)
                    if lv > 0:
                        level = lv
                        break
                except ValueError:
                    pass

        char.equipment.append(Equipment(
            slot=slot,
            stats_id=stats_id,
            item_type=item_type,
            level=level,
        ))

        elem.clear()
