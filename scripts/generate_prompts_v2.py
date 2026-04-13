"""
Mystery Cards — Prompt Generator v2
250 cards: 125 male + 125 female versions of every trait combination.
Gender affects only visual descriptors, never game mechanics.
A draw occurs when two cards share all three traits but differ in gender —
  visually they form a 'couple', the rarest and most striking outcome.

Three trait systems:
  Power Structures   → Setting & iconography
  Narrative Archetype → Pose, expression, costume
  Five Elements      → Colour palette & material texture

Gender modifiers layer onto Archetype to produce distinct but balanced visuals.
"""

import json, csv, itertools
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# POWER STRUCTURES  (setting layer)
# ─────────────────────────────────────────────────────────────
POWER = {
    "Crown": {
        "setting":   "throne room, vaulted stone ceiling, heraldic banners, golden throne, "
                     "flickering torchlight, ornate tapestries, marble floor",
        "prop":      "wearing a jewelled crown, one hand on a sceptre or armrest",
    },
    "Coin": {
        "setting":   "merchant counting house, stacked ledgers, balance scales and weights, "
                     "towers of coins, arched window onto a busy market below",
        "prop":      "ring-heavy fingers, holding or appraising a large gold coin",
    },
    "Scroll": {
        "setting":   "candlelit library, towering bookshelves, celestial globe, quill and "
                     "inkwell, scattered manuscripts, stone archways",
        "prop":      "ink-stained fingers, holding an unfurled scroll or open tome",
    },
    "Sword": {
        "setting":   "castle ramparts or battlefield, drifting smoke and dust, fallen banners, "
                     "shattered stone, ravens overhead",
        "prop":      "battle-worn armour or chainmail, sword raised or at guard position",
    },
    "Faith": {
        "setting":   "cathedral nave, soaring stained glass casting coloured shafts of light, "
                     "stone altar, incense smoke curling upward, rows of votive candles",
        "prop":      "hands in prayer or raised, prayer beads or sacred relic visible",
    },
}

# ─────────────────────────────────────────────────────────────
# NARRATIVE ARCHETYPES  (character layer — gender-neutral base)
# ─────────────────────────────────────────────────────────────
ARCHETYPE_BASE = {
    "Hero": {
        "pose":       "upright stance, chest forward, direct confident gaze at viewer, "
                      "cape or cloak catching wind",
        "expression": "determined, noble, open — radiating purpose and resolve",
    },
    "Trickster": {
        "pose":       "asymmetric lean, weight on one hip, head tilted, slightly side-on, "
                      "one hand concealed behind back",
        "expression": "sly half-smile, one eyebrow arched, eyes alive with private amusement",
    },
    "Shadow": {
        "pose":       "three-quarters turned away, body low and coiled, half-merged with "
                      "background darkness, only one eye clearly visible",
        "expression": "unreadable, cold, patient — the visible eye is calculating",
    },
    "Sage": {
        "pose":       "seated or leaning on a gnarled staff, hands folded or tracing symbols "
                      "in the air, weight of age carried easily",
        "expression": "eyes closed or distant, faint smile of deep knowing, utterly unhurried",
    },
    "Innocent": {
        "pose":       "slightly turned inward, open palms facing outward, light seeming to "
                      "gather around them naturally",
        "expression": "wide open eyes, genuine unguarded curiosity — no mask, no performance",
    },
}

# Gender-specific costume and physical detail per archetype
# These are the ONLY differences between male and female cards
ARCHETYPE_GENDER = {
    "Hero": {
        "male":   "broad-shouldered male figure, short cropped hair or warrior's braid, "
                  "practical plate armour with battle-worn sigil, strong jaw",
        "female": "tall female figure, hair pulled back severely or flowing under a helm, "
                  "fitted plate armour engraved with fine detail, fierce cheekbones",
    },
    "Trickster": {
        "male":   "lean wiry male, mismatched layered coat with hidden pockets, "
                  "a small feathered cap at a rakish angle, rings on every finger",
        "female": "lithe female figure, layered skirts with asymmetric hems concealing pouches, "
                  "elaborate headdress with tiny charms, bare midriff with painted symbols",
    },
    "Shadow": {
        "male":   "tall gaunt male silhouette, deep hooded cloak with no reflective surfaces, "
                  "long fingers visible at cloak's edge, scarred jaw line",
        "female": "lean female figure, cloak wrapping tightly, long dark hair blending into "
                  "shadow, one slender hand visible clutching the fabric from inside",
    },
    "Sage": {
        "male":   "elderly male, long white beard and wild brows, voluminous layered robes "
                  "with many pockets, staff carved with runes, bare weathered feet",
        "female": "elderly female, silver hair coiled elaborately with bone pins, "
                  "layered robes draped asymmetrically, hands adorned with faded tattoos",
    },
    "Innocent": {
        "male":   "young male figure, simple linen shirt and bare feet, tousled hair, "
                  "small creature or flower cradled in both hands",
        "female": "young female figure, simple dress with wildflowers woven into loose hair, "
                  "bare feet, a butterfly or small bird perched on one outstretched finger",
    },
}

# ─────────────────────────────────────────────────────────────
# FIVE ELEMENTS  (palette & atmosphere layer)
# ─────────────────────────────────────────────────────────────
ELEMENT = {
    "Metal": {
        "palette":    "silver, steel-blue and cold white",
        "light":      "harsh directional light, crisp high-contrast shadows, "
                      "metallic specular highlights",
        "texture":    "chainmail weave, hammered plate, sharp edges, mirror sheen, frost on iron",
        "atmosphere": "cold, precise, unyielding — the air itself feels metallic and sharp",
    },
    "Wood": {
        "palette":    "deep forest green, warm amber and bark brown",
        "light":      "dappled organic light filtering through a canopy, soft diffuse shadows",
        "texture":    "aged oak grain, bark patterns, woven wicker, moss and lichen, growth rings",
        "atmosphere": "alive and breathing, ancient — roots and new growth visible everywhere",
    },
    "Earth": {
        "palette":    "ochre, terracotta and burnt sienna",
        "light":      "warm low-angle amber sunlight, long deep brown shadows",
        "texture":    "cracked clay, rough sandstone, dry soil, weathered brick, dust in the air",
        "atmosphere": "heavy, grounded, immovable — gravity feels stronger here",
    },
    "Water": {
        "palette":    "deep teal, slate blue and pale seafoam",
        "light":      "diffuse cool light, subtle caustic reflections, soft dissolving edges",
        "texture":    "flowing silk and gauze, rippled reflection, seafoam, condensation",
        "atmosphere": "fluid and shifting — forms dissolve and reform at the edges",
    },
    "Fire": {
        "palette":    "deep crimson, ember orange and char black",
        "light":      "dramatic chiaroscuro, warm flickering light from below, "
                      "upward-cast shadows",
        "texture":    "flame patterns, charred wood, cinders, molten edges, heat shimmer",
        "atmosphere": "volatile and consuming — the air trembles with destructive energy",
    },
}

# ─────────────────────────────────────────────────────────────
# ARCHETYPE × POWER RELATION  (how each archetype inhabits each setting)
# ─────────────────────────────────────────────────────────────
ARCHETYPE_POWER_RELATION = {
    "Hero": {
        "Crown":  "rightful defender of the realm, at ease with authority, here by merit not birth",
        "Coin":   "champion of trade routes and merchants, status earned through deeds not gold",
        "Scroll": "the proven warrior who came seeking wisdom after battle, humbled by knowledge",
        "Sword":  "in their element, leading from the front, warrior at the height of their power",
        "Faith":  "crusader given divine purpose, devoted champion acting in the name of something greater",
    },
    "Trickster": {
        "Crown":  "the jester who whispers in the king's ear and truly holds the reins of power",
        "Coin":   "the confidence artist at the heart of commerce, always three moves ahead of everyone",
        "Scroll": "the plagiarist and forger, surrounded by stolen knowledge claimed as their own",
        "Sword":  "the spy behind enemy lines, the deserter who switched sides twice before breakfast",
        "Faith":  "the false prophet performing miracles for profit, believers none the wiser",
    },
    "Shadow": {
        "Crown":  "the hidden hand behind the throne, the true ruler who is never seen",
        "Coin":   "the fence and black marketeer, skimming from every transaction in the grey economy",
        "Scroll": "the censor and burner of books, keeper of dangerous truths that must never escape",
        "Sword":  "the assassin embedded in the army, the agent of covert war and silent removal",
        "Faith":  "the heretic in the cathedral, the doubter who knows every sacred secret and keeps them for leverage",
    },
    "Sage": {
        "Crown":  "the elder royal counselor whose whispered advice shaped three dynasties",
        "Coin":   "the economist who reads the flow of wealth like a natural force, beyond bribery",
        "Scroll": "completely at home, the author of half these texts, the scholar in their element",
        "Sword":  "the war strategist on a distant vantage, reading the field with total calm",
        "Faith":  "the theologian who has wrestled with the divine and emerged wiser, if more troubled",
    },
    "Innocent": {
        "Crown":  "the lost child in the palace, heir to a burden too heavy to yet understand",
        "Coin":   "wide-eyed at the market spectacle, unaware of the transactions happening around them",
        "Scroll": "the eager new student overwhelmed by the vastness of what they do not know",
        "Sword":  "the bystander caught in the war, or the raw young recruit on their first day",
        "Faith":  "the true believer untouched by doubt, acolyte luminous with genuine faith",
    },
}

# ─────────────────────────────────────────────────────────────
# ELEMENT COSTUME ACCENT  (element visible on the character)
# ─────────────────────────────────────────────────────────────
ELEMENT_COSTUME_ACCENT = {
    "Metal": "cold silver trim on every edge, frost-kissed metal clasps, breath faintly visible in the chill",
    "Wood":  "earthy bark-pattern embroidery on the hem, living vine or leaf tucked into fabric, brown-green cloth worn soft",
    "Earth": "dust-caked boots, ochre-stained cloth at the hem, a fired-clay charm or pottery shard worn as token",
    "Water": "mist-damp fabric clinging and shifting, seafoam lacework at collar and cuff, hair still wet",
    "Fire":  "ember-singed cloth edges still smoking faintly, char marks on sleeves, a warm inner glow at collar or cuffs",
}

# ─────────────────────────────────────────────────────────────
# STYLE CONSTANTS
# ─────────────────────────────────────────────────────────────
STYLE = (
    "digital painting, fantasy card art, portrait orientation, "
    "painterly detailed illustration, dramatic lighting, "
    "no text, no borders, no UI elements, no numbers, no watermarks"
)

# ─────────────────────────────────────────────────────────────
# PROMPT ASSEMBLY
# ─────────────────────────────────────────────────────────────
def build_prompt(power: str, archetype: str, element: str, gender: str) -> str:
    p   = POWER[power]
    ab  = ARCHETYPE_BASE[archetype]
    ag  = ARCHETYPE_GENDER[archetype][gender]
    e   = ELEMENT[element]
    rel = ARCHETYPE_POWER_RELATION[archetype][power]
    acc = ELEMENT_COSTUME_ACCENT[element]

    prompt = (
        f"{ag}, {acc}. "
        f"{ab['pose']}. "
        f"Expression: {ab['expression']}. "
        f"Role: {rel}. "
        f"Setting: {p['setting']}. {p['prop']}. "
        f"Colour palette: {e['palette']}. "
        f"Lighting: {e['light']}. "
        f"Textures throughout: {e['texture']}. "
        f"Atmosphere: {e['atmosphere']}. "
        f"{STYLE}."
    )
    return prompt

# ─────────────────────────────────────────────────────────────
# CARD GENERATION  (250 cards)
# ─────────────────────────────────────────────────────────────
def card_id(power, archetype, element, gender):
    return f"{power[:3].upper()}_{archetype[:3].upper()}_{element[:3].upper()}_{gender[0].upper()}"

def generate_all_cards():
    cards = []
    for power, archetype, element, gender in itertools.product(
        POWER.keys(), ARCHETYPE_BASE.keys(), ELEMENT.keys(), ["male", "female"]
    ):
        cards.append({
            "id":        card_id(power, archetype, element, gender),
            "power":     power,
            "archetype": archetype,
            "element":   element,
            "gender":    gender,
            "couple_id": card_id(power, archetype, element,
                                 "female" if gender == "male" else "male"),
            "prompt":    build_prompt(power, archetype, element, gender),
        })
    return cards

# ─────────────────────────────────────────────────────────────
# CURRENCY SYSTEM
# ─────────────────────────────────────────────────────────────
LEVELS = {
    1: {"axes_varying": 1, "earn": 10,  "lose": 5,   "unlock_at": 100,  "label": "One axis — learn the Elements"},
    2: {"axes_varying": 1, "earn": 10,  "lose": 10,  "unlock_at": 200,  "label": "One axis — learn the Archetypes"},
    3: {"axes_varying": 1, "earn": 10,  "lose": 15,  "unlock_at": 300,  "label": "One axis — learn the Powers"},
    4: {"axes_varying": 2, "earn": 20,  "lose": 25,  "unlock_at": 500,  "label": "Two axes — Elements + Archetypes"},
    5: {"axes_varying": 2, "earn": 20,  "lose": 35,  "unlock_at": 700,  "label": "Two axes — Powers + Archetypes"},
    6: {"axes_varying": 2, "earn": 20,  "lose": 50,  "unlock_at": 1000, "label": "Two axes — Powers + Elements"},
    7: {"axes_varying": 3, "earn": 40,  "lose": 80,  "unlock_at": None, "label": "Mastery — all three axes"},
}

PASS_COST = 3  # flat cost to skip a round without penalty

# ─────────────────────────────────────────────────────────────
# LEVEL SETS  (which card subsets map to which level)
# ─────────────────────────────────────────────────────────────
def get_level_card_pools(cards):
    """
    Level 1: vary Element only   (fix Power=Crown, Archetype=Hero)
    Level 2: vary Archetype only (fix Power=Crown, Element=Metal)
    Level 3: vary Power only     (fix Archetype=Hero, Element=Metal)
    Level 4: vary Element+Archetype (fix Power=Crown)
    Level 5: vary Power+Archetype   (fix Element=Metal)
    Level 6: vary Power+Element     (fix Archetype=Hero)
    Level 7: all cards
    Each level includes both genders.
    """
    return {
        1: [c for c in cards if c["power"]=="Crown"  and c["archetype"]=="Hero"],
        2: [c for c in cards if c["power"]=="Crown"  and c["element"]=="Metal"],
        3: [c for c in cards if c["archetype"]=="Hero" and c["element"]=="Metal"],
        4: [c for c in cards if c["power"]=="Crown"],
        5: [c for c in cards if c["element"]=="Metal"],
        6: [c for c in cards if c["archetype"]=="Hero"],
        7: cards,
    }

# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    out = Path(__file__).parent.parent / "resources" / "data"
    out.mkdir(exist_ok=True)

    cards = generate_all_cards()

    # CSV (primary output consumed by the game)
    with open(out / "all_cards_v2.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id","power","archetype","element","gender","couple_id","prompt"])
        w.writeheader(); w.writerows(cards)

    # Level pool summary
    pools = get_level_card_pools(cards)
    summary = {}
    for lvl, pool in pools.items():
        summary[lvl] = {
            "label":      LEVELS[lvl]["label"],
            "card_count": len(pool),
            "earn":       LEVELS[lvl]["earn"],
            "lose":       LEVELS[lvl]["lose"],
            "unlock_at":  LEVELS[lvl]["unlock_at"],
        }

    # Sample — spot-check combos from the plan
    spot_checks = [
        ("Sword",  "Sage",      "Fire"),
        ("Faith",  "Trickster", "Water"),
        ("Scroll", "Innocent",  "Metal"),
    ]
    print("\nSPOT CHECKS:")
    for pw, ar, el in spot_checks:
        cid = f"{pw[:3].upper()}_{ar[:3].upper()}_{el[:3].upper()}_M"
        match = next(c for c in cards if c["id"] == cid)
        print(f"\n{cid}:\n  {match['prompt'][:300]}…")

    # Print summary
    print(f"Total cards: {len(cards)}  ({len(cards)//2} male + {len(cards)//2} female)")
    print(f"Couple pairs (possible draws): {len(cards)//2}")
    print(f"\nLevel pools:")
    for lvl, data in summary.items():
        print(f"  L{lvl}  {data['card_count']:>4} cards  "
              f"+{data['earn']:>3}/−{data['lose']:>3}  "
              f"unlock:{str(data['unlock_at']):>6}  {data['label']}")
    print(f"\nPass cost: −{PASS_COST} (skip without penalty)")

