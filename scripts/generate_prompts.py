"""
Mystery Cards — Prompt Generator
Generates flux-1-schnell image prompts for all 125 card combinations.

Three trait systems, each driving a distinct visual layer:
  Power Structures  → Setting & iconography (where / what surrounds the character)
  Narrative Archetype → Pose, expression, costume (who the character is)
  Five Elements     → Colour palette & material texture (atmosphere)
"""

import json, csv, itertools
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# VISUAL LANGUAGE DEFINITIONS
# Each trait defines its contribution to THREE visual layers:
#   setting   : environment, architecture, objects, props
#   character : pose, expression, costume, body language
#   palette   : dominant colours, light quality, textures
# ─────────────────────────────────────────────────────────────

POWER = {
    "Crown": {
        "setting":   "throne room, vaulted stone ceiling, heraldic banners, golden throne, "
                     "flickering torchlight, ornate tapestries, marble floor",
        "character": "wearing royal robes and jewelled crown, commanding upright posture, "
                     "one hand resting on armrest or sceptre",
        "palette":   "deep crimson and imperial gold, warm candlelight, rich shadows",
    },
    "Coin": {
        "setting":   "merchant's counting house, stacked ledgers, scales and weights, "
                     "coin towers, barrels and crates, arched window onto a busy market",
        "character": "fur-trimmed coat, ring-heavy fingers, appraising expression, "
                     "one hand weighing something, shrewd eyes",
        "palette":   "amber and brass tones, warm lantern light, dark lacquered wood",
    },
    "Scroll": {
        "setting":   "candlelit library, towering bookshelves, maps and celestial globes, "
                     "quill and inkwell, scattered manuscripts, stone archways",
        "character": "ink-stained fingers, scholarly robes, leaning over a desk or "
                     "holding an unfurled scroll, spectacles or magnifier nearby",
        "palette":   "aged parchment yellows and deep indigo, cool candlelight, dusty shadows",
    },
    "Sword": {
        "setting":   "castle ramparts or battlefield, smoke and dust, shield wall, "
                     "fallen banners, shattered stone, ravens circling overhead",
        "character": "full armour or chainmail, sword raised or at guard, "
                     "battle-worn, scarred, fierce direct gaze",
        "palette":   "gunmetal grey and blood red, harsh noon light or fire-lit smoke",
    },
    "Faith": {
        "setting":   "cathedral nave, soaring stained glass windows casting coloured light, "
                     "stone altar, incense smoke, rows of candles, carved saints",
        "character": "religious robes or vestments, hands in prayer or raised, "
                     "eyes upward or closed, serene or fervent expression",
        "palette":   "deep violet and sacred gold, diffused stained-glass light, soft shadow",
    },
}

ARCHETYPE = {
    "Hero": {
        "pose":       "upright, chest forward, direct confident gaze straight at the viewer, "
                      "cape or cloak catching wind, one hand on weapon hilt or raised",
        "expression": "determined, noble, open, radiating purpose and resolve",
        "costume":    "practical heroic garb, well-worn armour or travelling clothes, "
                      "insignia or emblem visible, nothing ostentatious",
    },
    "Trickster": {
        "pose":       "asymmetric lean, weight on one hip, one hand behind back, "
                      "head tilted, slightly side-on to viewer",
        "expression": "sly half-smile, one eyebrow raised, eyes full of private amusement",
        "costume":    "layered mismatched clothing, hidden pockets, jester or rogue elements, "
                      "colours slightly clashing, small bells or charms",
    },
    "Shadow": {
        "pose":       "turned three-quarters away, hood partially drawn, body low and coiled, "
                      "half-merged with background darkness, only one eye clearly visible",
        "expression": "unreadable, cold, patient — if eyes are visible they are calculating",
        "costume":    "dark layered cloak, no reflective surfaces, face wrapping or deep hood, "
                      "blends into environment deliberately",
    },
    "Sage": {
        "pose":       "seated cross-legged or leaning on a gnarled staff, "
                      "hands folded or tracing symbols in the air, weight of age in posture",
        "expression": "eyes closed or distant, slight smile of deep knowing, utterly unhurried",
        "costume":    "voluminous layered robes, many pockets and pouches, "
                      "long white or silver hair and beard, worn comfortable footwear",
    },
    "Innocent": {
        "pose":       "slightly turned inward, open palms, looking with wonder rather than fear, "
                      "light seeming to gather around them naturally",
        "expression": "wide open eyes, genuine unguarded curiosity or gentle joy, "
                      "no mask, no performance — completely present",
        "costume":    "simple clean clothing, no armour or decoration, "
                      "small natural details — a flower, a feather, bare feet",
    },
}

ELEMENT = {
    "Metal": {
        "palette":   "silver, steel-blue and cold white, polished reflective surfaces, "
                     "harsh directional light creating crisp high-contrast shadows",
        "texture":   "chainmail weave, hammered plate, rivets, sharp edges, "
                     "mirror-like sheen, frost on iron",
        "atmosphere":"cold, precise, unyielding — the air feels metallic and sharp",
    },
    "Wood": {
        "palette":   "forest green, warm brown and amber, dappled organic light "
                     "filtering through canopy, muted earth tones",
        "texture":   "grain of aged oak, bark patterns, woven wicker, moss and lichen, "
                     "rough-hewn timber, knots and growth rings",
        "atmosphere":"alive, breathing, ancient — roots and growth visible everywhere",
    },
    "Earth": {
        "palette":   "ochre, terracotta, burnt sienna and sand, warm amber sunlight "
                     "at low angle, deep brown shadows",
        "texture":   "cracked clay, rough sandstone, dry soil, ceramic tiles, "
                     "weathered brick, dust in the air",
        "atmosphere":"heavy, grounded, immovable — gravity feels stronger here",
    },
    "Water": {
        "palette":   "deep teal, slate blue and seafoam, diffuse cool light, "
                     "subtle caustic reflections, mist and soft edges",
        "texture":   "flowing silk and gauze, rippled reflection, rain on stone, "
                     "seafoam, rivulets, condensation on surfaces",
        "atmosphere":"fluid, shifting, reflective — edges dissolve into each other",
    },
    "Fire": {
        "palette":   "deep red, ember orange and char black, dramatic chiaroscuro, "
                     "warm flickering light from below casting upward shadows",
        "texture":   "flame patterns, charred wood, cinders, molten edges, "
                     "soot-streaked surfaces, heat shimmer",
        "atmosphere":"volatile, consuming, alive with destructive energy",
    },
}

# ─────────────────────────────────────────────────────────────
# PROMPT ASSEMBLY
# ─────────────────────────────────────────────────────────────

STYLE_SUFFIX = (
    "digital painting, fantasy card art, portrait orientation, "
    "painterly detailed illustration, dramatic lighting, "
    "no text, no borders, no UI elements, no numbers"
)

def build_prompt(power: str, archetype: str, element: str) -> str:
    p = POWER[power]
    a = ARCHETYPE[archetype]
    e = ELEMENT[element]

    prompt = (
        f"A {archetype.lower()} character in a {power.lower()}'s domain. "
        f"Setting: {p['setting']}. "
        f"The figure is {a['pose']}. "
        f"Expression: {a['expression']}. "
        f"Costume: {a['costume']}, {p['character']}. "
        f"Colour palette: {e['palette']}. "
        f"Textures: {e['texture']}. "
        f"Atmosphere: {e['atmosphere']}. "
        f"{STYLE_SUFFIX}."
    )
    return prompt

# ─────────────────────────────────────────────────────────────
# GENERATE ALL 125 CARDS
# ─────────────────────────────────────────────────────────────

def generate_all_cards():
    cards = []
    for power, archetype, element in itertools.product(
        POWER.keys(), ARCHETYPE.keys(), ELEMENT.keys()
    ):
        cards.append({
            "id":        f"{power[:3].upper()}_{archetype[:3].upper()}_{element[:3].upper()}",
            "power":     power,
            "archetype": archetype,
            "element":   element,
            "prompt":    build_prompt(power, archetype, element),
        })
    return cards

# ─────────────────────────────────────────────────────────────
# LEVEL SYSTEM — generate card subsets by learning level
# ─────────────────────────────────────────────────────────────

def get_level_sets(cards: list) -> dict:
    """
    Returns representative sets for each learning level.

    Level 1-3: Fix 2 traits, vary 1 → 5 cards  (learn one axis)
    Level 4-6: Fix 1 trait, vary 2 → 25 cards  (learn two axes)
    Level 7:   All 125 cards                    (mastery)
    """
    sets = {}

    # Levels 1-3: one axis at a time
    # Use Crown + Hero as the fixed anchor for level 1 (Element varies)
    # Use Crown + Metal as the fixed anchor for level 2 (Archetype varies)
    # Use Hero + Metal as the fixed anchor for level 3 (Power varies)
    sets["level_1_element"] = [
        c for c in cards if c["power"] == "Crown" and c["archetype"] == "Hero"
    ]
    sets["level_2_archetype"] = [
        c for c in cards if c["power"] == "Crown" and c["element"] == "Metal"
    ]
    sets["level_3_power"] = [
        c for c in cards if c["archetype"] == "Hero" and c["element"] == "Metal"
    ]

    # Levels 4-6: two axes at a time
    sets["level_4_fix_power_Crown"] = [
        c for c in cards if c["power"] == "Crown"
    ]
    sets["level_5_fix_archetype_Hero"] = [
        c for c in cards if c["archetype"] == "Hero"
    ]
    sets["level_6_fix_element_Metal"] = [
        c for c in cards if c["element"] == "Metal"
    ]

    # Level 7: full deck
    sets["level_7_full"] = cards

    return sets

# ─────────────────────────────────────────────────────────────
# DISTINGUISHABILITY SCORE
# Cards that share 2 traits are easiest to compare (differ on 1 axis).
# Cards that share 0 traits are hardest (differ on all 3).
# Returns a matrix of shared-trait counts between card pairs.
# ─────────────────────────────────────────────────────────────

def shared_traits(a, b):
    return sum([
        a["power"]     == b["power"],
        a["archetype"] == b["archetype"],
        a["element"]   == b["element"],
    ])

def distinguishability_summary(card_set):
    pairs = list(itertools.combinations(card_set, 2))
    counts = {0: 0, 1: 0, 2: 0}
    for a, b in pairs:
        s = shared_traits(a, b)
        counts[s] = counts.get(s, 0) + 1
    return {
        "total_pairs":       len(pairs),
        "differ_on_1_axis":  counts.get(2, 0),  # share 2, differ 1 → easiest
        "differ_on_2_axes":  counts.get(1, 0),
        "differ_on_3_axes":  counts.get(0, 0),  # share 0, differ all → hardest
    }

# ─────────────────────────────────────────────────────────────
# MAIN — write outputs
# ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    out = Path("/home/claude/output")
    out.mkdir(exist_ok=True)

    cards = generate_all_cards()

    # 1. Full JSON
    with open(out / "all_cards.json", "w") as f:
        json.dump(cards, f, indent=2)

    # 2. Full CSV
    with open(out / "all_cards.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "power", "archetype", "element", "prompt"])
        w.writeheader()
        w.writerows(cards)

    # 3. Level sets + distinguishability report
    level_sets = get_level_sets(cards)
    report = {}
    for level_name, card_set in level_sets.items():
        report[level_name] = {
            "card_count": len(card_set),
            "cards": [c["id"] for c in card_set],
            "distinguishability": distinguishability_summary(card_set),
        }

    with open(out / "level_report.json", "w") as f:
        json.dump(report, f, indent=2)

    # 4. Human-readable sample — first 5 cards, full prompts
    with open(out / "sample_prompts.txt", "w") as f:
        f.write("MYSTERY CARDS — SAMPLE PROMPTS\n")
        f.write("=" * 60 + "\n\n")
        for c in cards[:5]:
            f.write(f"ID: {c['id']}\n")
            f.write(f"Traits: {c['power']} · {c['archetype']} · {c['element']}\n")
            f.write(f"Prompt:\n{c['prompt']}\n")
            f.write("-" * 60 + "\n\n")

    # 5. Summary stats
    print(f"Total cards generated : {len(cards)}")
    print(f"\nLevel set sizes:")
    for k, v in report.items():
        d = v["distinguishability"]
        print(f"  {k:<35} {v['card_count']:>3} cards  |  "
              f"easy pairs (1-axis): {d['differ_on_1_axis']:>4}  "
              f"medium: {d['differ_on_2_axes']:>4}  "
              f"hard: {d['differ_on_3_axes']:>4}")

