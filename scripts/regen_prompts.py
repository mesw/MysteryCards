#!/usr/bin/env python3
"""
Rewrites all card prompts in all_cards_v2.csv to be close-up headshot portraits.
Face, neck and shoulders only — no full-body descriptions, no nudity, no cleavage.

Usage:  python3 scripts/regen_prompts.py
Writes back to resources/data/all_cards_v2.csv in-place.
"""

import csv, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "resources", "data", "all_cards_v2.csv")

# ── Framing (gender-specific so the model anchors on it immediately) ─────────
FRAMING = {
    "male":   "close-up portrait of a man, face and shoulders only, face filling the frame",
    "female": "close-up portrait of a woman, face and shoulders only, face filling the frame",
}

# ── Face / hair description  (archetype × gender) ────────────────────────────
FACE = {
    ("Hero",     "male"):   "strong jaw, short cropped hair or warrior's braid, a firm determined brow",
    ("Hero",     "female"): "fierce cheekbones, hair pulled back severely or swept under a helm, penetrating direct gaze",
    ("Trickster","male"):   "sharp angular features, roguish stubble, a small feathered cap set at a rakish angle",
    ("Trickster","female"): "quick eyes beneath an elaborate headdress hung with tiny charms, a subtle painted mark at the temple",
    ("Shadow",   "male"):   "gaunt hollowed cheeks, scarred jaw, deep-set eyes the only brightness in shadow",
    ("Shadow",   "female"): "long dark hair falling across one side of the face, sharp cheekbones, one eye visible",
    ("Sage",     "male"):   "long white beard and wild brows, deep-lined face, silver-streaked hair carrying the weight of years lightly",
    ("Sage",     "female"): "silver hair coiled with bone pins, faded tattoos at the collar, deep-set eyes full of quiet knowing",
    ("Innocent", "male"):   "tousled hair, soft round jaw, wide eyes that see everything without guile",
    ("Innocent", "female"): "wildflowers woven into loose hair, soft open features, eyes wide with genuine unguarded curiosity",
}

# ── Element accent visible at face / collar level ────────────────────────────
ELEMENT_ACCENT = {
    "Metal": "cold silver clasps at the collar, frost catching in the hair, breath faintly visible in icy air",
    "Wood":  "a living vine or small leaf tucked at the collar, bark-pattern stitching at the neckline, skin touched by green dappled light",
    "Earth": "faint ochre dust on the skin, a small fired-clay bead at the throat, warm earthy tones in cloth edge at collar",
    "Water": "mist beading on the skin, damp hair clinging to the cheek, seafoam-lace at the collar edge",
    "Fire":  "ember-singed collar edge still faintly smoking, a warm inner glow rising at the neckline",
}

# ── Head angle / gaze (archetype) ────────────────────────────────────────────
GAZE = {
    "Hero":      "facing directly at the viewer, chin slightly raised, confident unwavering gaze",
    "Trickster": "head tilted, slightly side-on to the viewer, one eyebrow raised",
    "Shadow":    "three-quarters turned away from the viewer, face half-merged with shadow, only one eye clearly visible",
    "Sage":      "face serene and unhurried, eyes distant or softly half-closed in reflection",
    "Innocent":  "face open and unguarded, eyes wide, looking with wondering curiosity",
}

# ── Expression (archetype) ───────────────────────────────────────────────────
EXPRESSION = {
    "Hero":      "Expression: determined, noble, open — radiating purpose and resolve.",
    "Trickster": "Expression: sly half-smile, one eyebrow arched, eyes alive with private amusement.",
    "Shadow":    "Expression: unreadable, cold, patient — the visible eye is calculating.",
    "Sage":      "Expression: a faint smile of deep knowing, utterly unhurried, as if time itself defers.",
    "Innocent":  "Expression: wide open eyes, genuine unguarded curiosity — no mask, no performance.",
}

# ── Role (archetype × power) ─────────────────────────────────────────────────
ROLE = {
    ("Hero",     "Crown"):  "Role: rightful defender of the realm, at ease with authority, here by merit not birth.",
    ("Hero",     "Coin"):   "Role: champion of trade routes and merchants, status earned through deeds not gold.",
    ("Hero",     "Scroll"): "Role: guardian of ancient knowledge, the steady hand that guides crumbling institutions.",
    ("Hero",     "Sword"):  "Role: battle-hardened protector, first at the breach, last to abandon the field.",
    ("Hero",     "Faith"):  "Role: steadfast pillar of the faith, leading by example in sacrifice and devotion.",
    ("Trickster","Crown"):  "Role: the jester who whispers in the king's ear and truly holds the reins of power.",
    ("Trickster","Coin"):   "Role: the merchant who always wins — never cheats, but never plays on even terms either.",
    ("Trickster","Scroll"): "Role: the forger, the revisionist, the one who rewrites history to suit tomorrow's need.",
    ("Trickster","Sword"):  "Role: the spy who stole the battle plans, the double agent the general never suspected.",
    ("Trickster","Faith"):  "Role: the false prophet, beloved and believed, whose sincerity is entirely performed.",
    ("Shadow",   "Crown"):  "Role: the hidden hand behind the throne, the true ruler who is never seen.",
    ("Shadow",   "Coin"):   "Role: the silent partner who owns the debt and therefore the debtor.",
    ("Shadow",   "Scroll"): "Role: the secret archivist who keeps the forbidden texts, knowing which truths are dangerous.",
    ("Shadow",   "Sword"):  "Role: the assassin sent instead of an army, when the target must simply disappear.",
    ("Shadow",   "Faith"):  "Role: the heretic who has read further than the priests — and chosen silence over the pyre.",
    ("Sage",     "Crown"):  "Role: the elder royal counselor whose whispered advice shaped three dynasties.",
    ("Sage",     "Coin"):   "Role: the elder merchant who remembers every market crash and knows the next one is coming.",
    ("Sage",     "Scroll"): "Role: the scholar whose life's work is one paragraph no one else can yet read.",
    ("Sage",     "Sword"):  "Role: the old general long retired, whose map-work won wars younger soldiers now claim credit for.",
    ("Sage",     "Faith"):  "Role: the elder spiritual guide who has already moved beyond the rituals they still teach.",
    ("Innocent", "Crown"):  "Role: the lost child in the palace, heir to a burden too heavy to yet understand.",
    ("Innocent", "Coin"):   "Role: the young apprentice in the counting house, honest in a trade that rewards dishonesty.",
    ("Innocent", "Scroll"): "Role: the child prodigy who has read everything and still cannot understand why adults lie.",
    ("Innocent", "Sword"):  "Role: the new recruit who still believes in glory, before the first real battle teaches otherwise.",
    ("Innocent", "Faith"):  "Role: the young acolyte whose faith is entirely genuine, untouched by institution or politics.",
}

# ── Power headpiece / prop visible at head-and-shoulder level ────────────────
POWER_PROP = {
    "Crown":  "wearing a jewelled crown",
    "Coin":   "a gold coin medallion at the throat, one ring on a visible finger",
    "Scroll": "a small rolled scroll tucked at the collar, ink-stained fingers at the edge of the frame",
    "Sword":  "the pommel of a sword hilt visible at one shoulder, gauntleted hand gripping it",
    "Faith":  "a sacred amulet or relic at the throat, devotional light falling on the face",
}

# ── Background (atmospheric blur, power) ─────────────────────────────────────
BACKGROUND = {
    "Crown":  "blurred throne room behind — gilded, flickering torchlight, heraldic banners out of focus",
    "Coin":   "blurred counting house behind — towers of coins, balance scales out of focus",
    "Scroll": "blurred library alcove behind — illuminated manuscripts, candlelight out of focus",
    "Sword":  "blurred battlefield or war tent behind — banners, smoke out of focus",
    "Faith":  "blurred sacred shrine behind — candles, incense smoke out of focus",
}

# ── Element palette + lighting + atmosphere (unchanged from originals) ────────
ELEMENT_PALETTE = {
    "Metal": (
        "Colour palette: silver, steel-blue and cold white. "
        "Lighting: harsh directional light, crisp high-contrast shadows, metallic specular highlights. "
        "Textures throughout: chainmail weave, hammered plate, sharp edges, mirror sheen, frost on iron. "
        "Atmosphere: cold, precise, unyielding — the air itself feels metallic and sharp."
    ),
    "Wood": (
        "Colour palette: deep forest green, warm amber and bark brown. "
        "Lighting: dappled organic light filtering through a canopy, soft diffuse shadows. "
        "Textures throughout: aged oak grain, bark patterns, woven wicker, moss and lichen, growth rings. "
        "Atmosphere: alive and breathing, ancient — roots and new growth visible everywhere."
    ),
    "Earth": (
        "Colour palette: ochre, terracotta and burnt sienna. "
        "Lighting: warm low-angle amber sunlight, long deep brown shadows. "
        "Textures throughout: cracked clay, rough sandstone, dry soil, weathered brick, dust in the air. "
        "Atmosphere: heavy, grounded, immovable — gravity feels stronger here."
    ),
    "Water": (
        "Colour palette: deep teal, slate blue and pale seafoam. "
        "Lighting: diffuse cool light, subtle caustic reflections, soft dissolving edges. "
        "Textures throughout: flowing silk and gauze, rippled reflection, seafoam, condensation. "
        "Atmosphere: fluid and shifting — forms dissolve and reform at the edges."
    ),
    "Fire": (
        "Colour palette: deep crimson, ember orange and char black. "
        "Lighting: dramatic chiaroscuro, warm flickering light from below, upward-cast shadows. "
        "Textures throughout: flame patterns, charred wood, cinders, molten edges, heat shimmer. "
        "Atmosphere: volatile and consuming — the air trembles with destructive energy."
    ),
}

# ── Tail ─────────────────────────────────────────────────────────────────────
TAIL = (
    "digital painting, fantasy portrait card art, extreme close-up headshot, "
    "painterly detailed illustration, dramatic lighting, "
    "fully clothed, no nudity, no cleavage, no bare skin below the collarbone, "
    "no text, no borders, no UI elements, no numbers, no watermarks."
)


def build_prompt(power: str, archetype: str, element: str, gender: str) -> str:
    parts = [
        FRAMING[gender] + ",",
        FACE[(archetype, gender)] + ",",
        ELEMENT_ACCENT[element] + ".",
        GAZE[archetype] + ".",
        EXPRESSION[archetype],
        ROLE[(archetype, power)],
        POWER_PROP[power] + ".",
        BACKGROUND[power] + ".",
        ELEMENT_PALETTE[element],
        TAIL,
    ]
    return " ".join(parts)


def main():
    rows = []
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            rows.append(row)

    updated = 0
    for row in rows:
        if len(row) < 7:
            print(f"WARNING: short row {row}", file=sys.stderr)
            continue
        card_id, power, archetype, element, gender, couple_id = row[:6]
        try:
            new_prompt = build_prompt(power, archetype, element, gender)
        except KeyError as e:
            print(f"ERROR: missing template key {e} for {card_id}", file=sys.stderr)
            sys.exit(1)
        row[6] = new_prompt
        updated += 1

    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        writer.writerow(header)
        writer.writerows(rows)

    print(f"Updated {updated} prompts in {CSV_PATH}")


if __name__ == "__main__":
    main()
