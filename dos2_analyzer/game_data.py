"""Static DOS2 game knowledge for build analysis."""

# Skill ID prefix -> School mapping
SKILL_SCHOOLS: dict[str, str] = {}

# We map by substring patterns in skill IDs
_SKILL_PATTERNS: dict[str, str] = {
    # Warfare
    "BatteringRam": "Warfare", "BattleStomp": "Warfare", "CripplingBlow": "Warfare",
    "Whirlwind": "Warfare", "Enrage": "Warfare", "PhoenixDive": "Warfare",
    "BlitzAttack": "Warfare", "ThrowingShield": "Warfare", "Onslaught": "Warfare",
    "Guardian": "Warfare", "Provoke": "Warfare", "Overpower": "Warfare",
    "BreakTheShackles": "Warfare",
    # Huntsman
    "FirstAid": "Huntsman", "PinDown": "Huntsman", "ElementalArrowheads": "Huntsman",
    "Ricochet": "Huntsman", "BallisticShot": "Huntsman", "SkyShot": "Huntsman",
    "Marksman": "Huntsman", "Barrage": "Huntsman", "AssassinMark": "Huntsman",
    "ArrowSpray": "Huntsman", "FarSight": "Huntsman",
    # Scoundrel
    "ThrowingKnife": "Scoundrel", "Backlash": "Scoundrel", "CloakAndDagger": "Scoundrel",
    "Chloroform": "Scoundrel", "SleepingArms": "Scoundrel", "Sawtooth": "Scoundrel",
    "Adrenaline": "Scoundrel", "Cloak": "Scoundrel", "WindWalker": "Scoundrel",
    "Rupture": "Scoundrel", "Gag": "Scoundrel", "Terrify": "Scoundrel",
    "Mortal": "Scoundrel", "FanOfKnives": "Scoundrel",
    # Pyrokinetic
    "Fireball": "Pyrokinetic", "Ignition": "Pyrokinetic", "Searing": "Pyrokinetic",
    "PeaceOfMind": "Pyrokinetic", "HasteBuff": "Pyrokinetic", "Flaming": "Pyrokinetic",
    "LaserRay": "Pyrokinetic", "Supernova": "Pyrokinetic", "Spontaneous": "Pyrokinetic",
    "FireWhip": "Pyrokinetic", "MeteorShower": "Pyrokinetic", "Corpse": "Pyrokinetic",
    "Epidemic": "Pyrokinetic", "SavageSort": "Pyrokinetic",
    # Hydrosophist
    "Restoration": "Hydrosophist", "HealingTears": "Hydrosophist", "Rain": "Hydrosophist",
    "IceBreaker": "Hydrosophist", "ArmourOfFrost": "Hydrosophist", "Winter": "Hydrosophist",
    "IceFan": "Hydrosophist", "HailStrike": "Hydrosophist", "HealingRitual": "Hydrosophist",
    "MassCleans": "Hydrosophist", "Cryotherapy": "Hydrosophist", "DeepFreeze": "Hydrosophist",
    "IceBreakerCombined": "Hydrosophist",
    # Aerotheurge
    "Teleport": "Aerotheurge", "ShockingTouch": "Aerotheurge", "ElectricDischarge": "Aerotheurge",
    "BlindingRadiance": "Aerotheurge", "FavourableWind": "Aerotheurge", "Uncanny": "Aerotheurge",
    "DamagingFreeze": "Aerotheurge", "PressureSpike": "Aerotheurge", "ChainLightning": "Aerotheurge",
    "NetherSwap": "Aerotheurge", "Closed": "Aerotheurge", "Superconductor": "Aerotheurge",
    "Thunderstorm": "Aerotheurge", "Evasion": "Aerotheurge",
    # Geomancer
    "FossilStrike": "Geomancer", "ContaminateShout": "Geomancer", "Fortify": "Geomancer",
    "Impalement": "Geomancer", "MudSlip": "Geomancer", "SummonArtillery": "Geomancer",
    "EarthQuake": "Geomancer", "PoisonDart": "Geomancer", "WormTremor": "Geomancer",
    "AcidSpores": "Geomancer", "Corrosive": "Geomancer", "Mend": "Geomancer",
    "Reactive": "Geomancer", "PyroclasticEruption": "Geomancer",
    # Necromancer
    "Decaying": "Necromancer", "MosquitoSwarm": "Necromancer", "RaiseBloated": "Necromancer",
    "BloodSucker": "Necromancer", "InfectWill": "Necromancer", "BoneSpider": "Necromancer",
    "Shackles": "Necromancer", "BoneCage": "Necromancer", "LastRites": "Necromancer",
    "LivingOnTheEdge": "Necromancer", "DeathWish": "Necromancer", "GraspOfTheStarved": "Necromancer",
    "Totems": "Necromancer", "BloodStorm": "Necromancer", "BloodRain": "Necromancer",
    # Summoning
    "SummonCondor": "Summoning", "ElementalTotem": "Summoning", "Incarnate": "Summoning",
    "ConjureIncarnate": "Summoning", "DimensionalBolt": "Summoning", "Farsight": "Summoning",
    "DominionOfFlame": "Summoning", "SoulMate": "Summoning", "Supercharger": "Summoning",
    "PowerInfusion": "Summoning", "RallyingCry": "Summoning", "Cannibalise": "Summoning",
    "Planar": "Summoning", "SummonInnerDemon": "Summoning",
    # Polymorph
    "ChickenClaw": "Polymorph", "BullHorns": "Polymorph", "Tentacle": "Polymorph",
    "SpreadWings": "Polymorph", "SpiderLegs": "Polymorph", "Chameleon": "Polymorph",
    "HeartOfSteel": "Polymorph", "Medusa": "Polymorph", "Skin": "Polymorph",
    "Flayed": "Polymorph", "Equalise": "Polymorph", "Apotheosis": "Polymorph",
    "Terraform": "Polymorph", "PolymorphInto": "Polymorph",
}


def get_skill_school(skill_id: str) -> str:
    """Determine which school a skill belongs to."""
    for pattern, school in _SKILL_PATTERNS.items():
        if pattern in skill_id:
            return school
    # Fallback by prefix
    if "Summon_" in skill_id:
        return "Summoning"
    return "Other"


# Archetype definitions: primary ability -> archetype name
ARCHETYPES = {
    # Physical damage dealers
    "warfare_melee": {
        "name": "Warfare (Melee)",
        "primary_attr": "strength",
        "primary_abilities": ["warfare"],
        "key_talents": ["Opportunist", "Executioner", "The Pawn", "Hothead"],
        "key_skills": ["BatteringRam", "PhoenixDive", "Whirlwind", "Enrage", "Onslaught"],
    },
    "ranger": {
        "name": "Ranger",
        "primary_attr": "finesse",
        "primary_abilities": ["huntsman", "warfare"],
        "key_talents": ["Elemental Ranger", "Hothead", "Executioner", "The Pawn"],
        "key_skills": ["BallisticShot", "SkyShot", "Ricochet", "ElementalArrowheads", "FirstAid"],
    },
    "rogue": {
        "name": "Rogue",
        "primary_attr": "finesse",
        "primary_abilities": ["scoundrel", "warfare"],
        "key_talents": ["The Pawn", "Executioner", "Guerrilla", "Hothead"],
        "key_skills": ["Backlash", "CloakAndDagger", "Sawtooth", "Chloroform", "Adrenaline"],
    },
    # Magic damage dealers
    "pyro_geo": {
        "name": "Pyro/Geo Mage",
        "primary_attr": "intelligence",
        "primary_abilities": ["pyrokinetic", "geomancer"],
        "key_talents": ["Savage Sortilege", "Elemental Affinity", "Hothead", "Far Out Man"],
        "key_skills": ["Fireball", "LaserRay", "Ignition", "FossilStrike", "Impalement"],
    },
    "aero_hydro": {
        "name": "Aero/Hydro Mage",
        "primary_attr": "intelligence",
        "primary_abilities": ["aerotheurge", "hydrosophist"],
        "key_talents": ["Savage Sortilege", "Elemental Affinity", "Hothead", "Far Out Man"],
        "key_skills": ["Teleport", "ChainLightning", "NetherSwap", "Restoration", "ArmourOfFrost"],
    },
    "necromancer": {
        "name": "Necromancer",
        "primary_attr": "intelligence",
        "primary_abilities": ["necromancer", "warfare"],
        "key_talents": ["Savage Sortilege", "Elemental Affinity", "Executioner", "Hothead"],
        "key_skills": ["MosquitoSwarm", "Decaying", "BoneCage", "LivingOnTheEdge", "GraspOfTheStarved"],
    },
    "summoner": {
        "name": "Summoner",
        "primary_attr": "intelligence",
        "primary_abilities": ["summoning"],
        "key_talents": ["Far Out Man", "Elemental Affinity", "Mnemonic"],
        "key_skills": ["Incarnate", "ConjureIncarnate", "DimensionalBolt", "PowerInfusion", "RallyingCry"],
    },
    # Hybrid
    "battlemage": {
        "name": "Battlemage",
        "primary_attr": "intelligence",
        "primary_abilities": ["warfare", "pyrokinetic"],
        "key_talents": ["Savage Sortilege", "Executioner", "Hothead", "Opportunist"],
        "key_skills": ["Whirlwind", "PhoenixDive", "Fireball", "Supernova", "Sparking"],
    },
    "support": {
        "name": "Support/Healer",
        "primary_attr": "intelligence",
        "primary_abilities": ["hydrosophist"],
        "key_talents": ["Five-Star Diner", "Savage Sortilege", "Mnemonic", "Living Armour"],
        "key_skills": ["Restoration", "ArmourOfFrost", "HealingRitual", "MassCleans", "Rain"],
    },
}


# Level thresholds for XP
LEVEL_XP = {
    1: 0, 2: 2000, 3: 6000, 4: 13000, 5: 25000,
    6: 45000, 7: 75000, 8: 120000, 9: 186000, 10: 278000,
    11: 402000, 12: 566000, 13: 778000, 14: 1048000, 15: 1386000,
    16: 1804000, 17: 2314000, 18: 2930000, 19: 3668000, 20: 4545000,
    21: 5000000,
}

# Expected attribute points by level
# Level 1: base 10, +3 distributed = 13 total across all 6
# Each level gives 2 attribute points
def expected_attribute_points(level: int) -> int:
    """Total attribute points available at a given level (allocated above base 10)."""
    return 3 + (level - 1) * 2


def expected_combat_ability_points(level: int) -> int:
    """Total combat ability points at a given level."""
    return 2 + (level - 1)


def expected_civil_ability_points(level: int) -> int:
    """Total civil ability points at a given level."""
    return 1 + (level - 1) // 4  # +1 every 4 levels


def xp_for_level(level: int) -> int:
    """Get XP required to reach a given level."""
    return LEVEL_XP.get(level, 0)


# =============================================================================
# Party-level game knowledge: surfaces, combos, and conflicts
# =============================================================================

# Surface interaction rules: (surface_a, element_b) -> result
SURFACE_INTERACTIONS: list[dict] = [
    {"surface": "Water", "element": "Lightning", "result": "Electrified Water",
     "effect": "Stuns anyone standing in water (strips magic armour first)",
     "skills_a": ["Rain", "Hail Strike", "Winter Blast", "Global Cooling"],
     "skills_b": ["Chain Lightning", "Closed Circuit", "Electric Discharge", "Shocking Touch"]},
    {"surface": "Water", "element": "Ice", "result": "Ice Surface",
     "effect": "Freezes water → slippery ice surface, can Freeze enemies",
     "skills_a": ["Rain"], "skills_b": ["Global Cooling", "Hail Strike", "Winter Blast"]},
    {"surface": "Oil", "element": "Fire", "result": "Fire Explosion",
     "effect": "Detonates oil for massive AoE fire damage",
     "skills_a": ["Fossil Strike", "Contamination"], "skills_b": ["Fireball", "Laser Ray", "Ignition", "Searing Daggers"]},
    {"surface": "Poison", "element": "Fire", "result": "Poison Explosion",
     "effect": "Detonates poison for AoE fire + poison damage",
     "skills_a": ["Contamination", "Poison Dart"], "skills_b": ["Fireball", "Ignition"]},
    {"surface": "Blood", "element": "Lightning", "result": "Electrified Blood",
     "effect": "Stuns enemies standing in blood",
     "skills_a": ["Flesh Sacrifice", "Blood Rain"], "skills_b": ["Chain Lightning", "Closed Circuit"]},
    {"surface": "Blood", "element": "Summon", "result": "Power Incarnate",
     "effect": "Incarnate on blood gets lifesteal + physical damage (strongest variant)",
     "skills_a": ["Flesh Sacrifice"], "skills_b": ["Conjure Incarnate"]},
    {"surface": "Fire", "element": "Summon", "result": "Fire Incarnate",
     "effect": "Incarnate on fire deals fire damage + gets fire skills",
     "skills_a": ["Ignition", "Fireball"], "skills_b": ["Conjure Incarnate"]},
    {"surface": "Water", "element": "Summon", "result": "Water Incarnate",
     "effect": "Incarnate on water deals water damage + healing",
     "skills_a": ["Rain"], "skills_b": ["Conjure Incarnate"]},
]

# Cross-character skill combos — key multi-character synergies
SKILL_COMBOS: list[dict] = [
    # Stormchaser + anyone with Rain
    {"name": "Electrified Deluge",
     "skills": ["Rain", "Chain Lightning"],
     "effect": "Rain creates water everywhere → Chain Lightning stuns all enemies in water",
     "category": "cc", "damage_type": "magic"},
    {"name": "Shock Trap",
     "skills": ["Rain", "Closed Circuit"],
     "effect": "Rain → Closed Circuit for melee-range AoE stun on soaked enemies",
     "category": "cc", "damage_type": "magic"},
    {"name": "Pressure Detonation",
     "skills": ["Rain", "Pressure Spike"],
     "effect": "Rain creates water → Pressure Spike detonates water surface for bonus damage",
     "category": "damage", "damage_type": "magic"},
    # Teleport clustering
    {"name": "Cluster Bomb",
     "skills": ["Teleportation", "Whirlwind"],
     "effect": "Teleport enemies into a cluster → Eternal Warrior Whirlwinds them all",
     "category": "damage", "damage_type": "physical"},
    {"name": "Cluster Nuke",
     "skills": ["Teleportation", "Fireball"],
     "effect": "Teleport enemies into a cluster → Fireball for massive AoE",
     "category": "damage", "damage_type": "magic"},
    {"name": "Cluster Lightning",
     "skills": ["Teleportation", "Chain Lightning"],
     "effect": "Teleport enemies together → Chain Lightning bounces between all of them",
     "category": "damage", "damage_type": "magic"},
    # Scoundrel combos
    {"name": "Chicken Run",
     "skills": ["Rupture Tendons", "Chicken Claw"],
     "effect": "Rupture Tendons → Chicken Claw = chicken runs and bleeds to death",
     "category": "cc", "damage_type": "physical"},
    {"name": "Execute Setup",
     "skills": ["Teleportation", "Backlash"],
     "effect": "Teleport isolated target to your Assassin → Backlash behind for backstab",
     "category": "setup", "damage_type": "physical"},
    # Summoner combos
    {"name": "Blood Incarnate",
     "skills": ["Flesh Sacrifice", "Conjure Incarnate"],
     "effect": "Elf Flesh Sacrifice creates blood → Incarnate on blood = Power Incarnate with lifesteal",
     "category": "summon", "damage_type": "physical"},
    {"name": "Supercharged Strike",
     "skills": ["Supercharger", "Enrage"],
     "effect": "Summoner Supercharges warrior → warrior Enrages → guaranteed crits with massive damage boost",
     "category": "buff", "damage_type": "physical"},
    {"name": "Supercharged Backstab",
     "skills": ["Supercharger", "Backlash"],
     "effect": "Summoner Supercharges Assassin → Assassin backstabs with massive bonus damage",
     "category": "buff", "damage_type": "physical"},
    # Pyro/Geo setups
    {"name": "Oil Ignition",
     "skills": ["Fossil Strike", "Fireball"],
     "effect": "Fossil Strike creates oil → Fireball detonates for explosion + fire surface",
     "category": "damage", "damage_type": "magic"},
    # Necro combos
    {"name": "Corpse Nuke",
     "skills": ["Whirlwind", "Corpse Explosion"],
     "effect": "Warrior kills with Whirlwind → Pyro/Necro detonates corpses for AoE",
     "category": "damage", "damage_type": "physical"},
    # Support combos
    {"name": "Frost Shield",
     "skills": ["Armour of Frost", "Fortify"],
     "effect": "Stormchaser's Armour of Frost (magic armour) + Summoner/Geo's Fortify (phys armour) = full protection",
     "category": "buff", "damage_type": "none"},
    {"name": "Haste Chain",
     "skills": ["Haste", "Favourable Wind"],
     "effect": "Pyro Mage Haste (single target AP+movement) + Stormchaser Favourable Wind (party movement)",
     "category": "buff", "damage_type": "none"},
    {"name": "Nether Rescue",
     "skills": ["Nether Swap", "Phoenix Dive"],
     "effect": "Nether Swap endangered ally to safety → warrior Phoenix Dives back into the fray",
     "category": "utility", "damage_type": "none"},
]

# Surface/element conflicts — things that cancel or harm allies
SURFACE_CONFLICTS: list[dict] = [
    {"source": "Rain", "destroys": "Fire surfaces",
     "warning": "Rain extinguishes fire — coordinate with Pyro Mage. Cast fire spells BEFORE Rain.",
     "builds_affected": ["Stormchaser", "Pyro/Geo Mage"]},
    {"source": "Electrified Water", "destroys": "Ally safety in water",
     "warning": "Electrified water stuns ALLIES too. Don't shock water near your melee fighters.",
     "builds_affected": ["Stormchaser", "Eternal Warrior", "Assassin"]},
    {"source": "Fire surfaces", "destroys": "Oil/Poison surfaces",
     "warning": "Fire detonates oil and poison — can cause friendly fire explosions.",
     "builds_affected": ["Pyro/Geo Mage"]},
    {"source": "Global Cooling / Ice", "destroys": "Water surfaces",
     "warning": "Freezing water removes it for lightning combos. Ice also slows allies.",
     "builds_affected": ["Stormchaser"]},
    {"source": "Necrofire", "destroys": "Everything (cannot be extinguished)",
     "warning": "Cursed fire (Necrofire) cannot be extinguished by Rain. Avoid Curse near fire.",
     "builds_affected": ["Pyro/Geo Mage", "Stormchaser"]},
    {"source": "Thunderstorm", "destroys": "Positioning safety",
     "warning": "Thunderstorm hits RANDOM targets including allies. Only use when enemies are isolated.",
     "builds_affected": ["Stormchaser"]},
    {"source": "Meteor Shower", "destroys": "Friendly positioning",
     "warning": "Meteor Shower is massive AoE fire — keep melee allies out of the zone.",
     "builds_affected": ["Pyro/Geo Mage", "Eternal Warrior", "Assassin"]},
]

# Damage type classification for builds
BUILD_DAMAGE_TYPES: dict[str, str] = {
    "strength": "physical",
    "finesse": "physical",
    "intelligence": "magic",
}

# Role classification keywords (matched against build skills/abilities)
ROLE_KEYWORDS: dict[str, dict] = {
    "tank": {
        "abilities": ["warfare", "retribution", "perseverance"],
        "skills": ["Fortify", "Bone Cage", "Living on the Edge", "Challenge", "Shackles of Pain"],
        "talents": ["Living Armour", "Comeback Kid", "Opportunist"],
    },
    "healer": {
        "abilities": ["hydrosophist"],
        "skills": ["Restoration", "Armour of Frost", "Healing Ritual", "Mass Cleanse Wounds"],
        "talents": ["Five-Star Diner"],
    },
    "cc": {
        "abilities": ["aerotheurge", "hydrosophist", "polymorph"],
        "skills": ["Rain", "Chain Lightning", "Closed Circuit", "Chicken Claw",
                   "Medusa Head", "Worm Tremor", "Chloroform", "Battering Ram", "Battle Stomp"],
        "talents": [],
    },
    "dps_physical": {
        "abilities": ["warfare", "scoundrel", "huntsman", "dual_wielding", "two_handed", "ranged"],
        "skills": ["Whirlwind", "Onslaught", "Mortal Blow", "Fan of Knives",
                   "Ballistic Shot", "Barrage", "Arrow Spray"],
        "talents": ["Executioner", "Guerrilla"],
    },
    "dps_magic": {
        "abilities": ["pyrokinetic", "aerotheurge", "necromancer"],
        "skills": ["Fireball", "Laser Ray", "Chain Lightning", "Meteor Shower",
                   "Grasp of the Starved", "Pyroclastic Eruption"],
        "talents": ["Savage Sortilege"],
    },
    "support": {
        "abilities": ["summoning", "leadership"],
        "skills": ["Haste", "Peace of Mind", "Supercharger", "Rallying Cry",
                   "Favourable Wind", "Fortify", "Armour of Frost"],
        "talents": ["Far Out Man", "Mnemonic"],
    },
}

# Initiative order preferences by role (lower = goes first)
INITIATIVE_ORDER: dict[str, int] = {
    "cc": 1,         # CC first to lock down threats
    "support": 2,    # Buffs before damage dealers act
    "dps_magic": 3,  # Magic damage strips magic armour for CC follow-up
    "dps_physical": 4,  # Physical damage on stripped targets
    "tank": 5,       # Tank goes last — wants enemies to cluster around it
    "healer": 2,     # Heals concurrent with support
}
