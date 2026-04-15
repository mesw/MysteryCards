"""
MysteryCards — Prompt Generator v3
===================================
New trait system:
  Power:     Crown / Coin / Hammer / Sword / Tome
  Archetype: Hero / Trickster / Assassin / Wise / Demagogue
  Element:   Metal / Wood / Earth / Water / Fire

250 cards: 125 male + 125 female.
Portrait style: extreme close-up headshot (face and shoulders only).

Visual language rules:
  Power     → setting, environment, props, clothing status (blurred background + prop at collar)
  Archetype → pose, expression, gaze, build (read from face and hands alone)
  Element   → colour palette, light quality, texture/atmosphere (never adds new objects)

Ambiguity rules encoded in ELEMENT_FACE_LIGHT:
  1. Element/Power material overlap  → element uses a different register of that material
  2. Element/Archetype mood conflict → element is environmental; character keeps their own light
     Assassin + Fire  : character in cold shadow, fire silhouetting from behind
     Wise     + Fire  : single candle only — never open blaze
     Demagogue + Water: passion in driving rain — adversity not calm
  3. Power setting defaults are overridden by explicit archetype body language
"""

import csv, itertools
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# ABBREVIATIONS
# ─────────────────────────────────────────────────────────────
ABBREV = {
    "Crown": "CRO", "Coin": "COI", "Hammer": "HAM", "Sword": "SWO", "Tome": "TOM",
    "Hero":  "HER", "Trickster": "TRI", "Assassin": "ASA", "Wise": "WIS", "Demagogue": "DEM",
    "Metal": "MET", "Wood": "WOO", "Earth": "EAR", "Water": "WAT", "Fire": "FIR",
}

POWERS     = ["Crown", "Coin", "Hammer", "Sword", "Tome"]
ARCHETYPES = ["Hero", "Trickster", "Assassin", "Wise", "Demagogue"]
ELEMENTS   = ["Metal", "Wood", "Earth", "Water", "Fire"]
GENDERS    = ["male", "female"]

def card_id(power, archetype, element, gender):
    return f"{ABBREV[power]}_{ABBREV[archetype]}_{ABBREV[element]}_{gender[0].upper()}"

# ─────────────────────────────────────────────────────────────
# FRAMING  (gender-specific — anchors the model immediately)
# ─────────────────────────────────────────────────────────────
FRAMING = {
    "male":   "close-up portrait of a man, face and shoulders only, face filling the frame",
    "female": "close-up portrait of a woman, face and shoulders only, face filling the frame",
}

# ─────────────────────────────────────────────────────────────
# FACE  (archetype × gender)
# ─────────────────────────────────────────────────────────────
FACE = {
    ("Hero",      "male"):   "strong jaw, weathered face showing quiet resolve, practical braid or close-cropped hair, firm determined brow",
    ("Hero",      "female"): "fierce cheekbones, hair pulled back severely or swept under a helm, penetrating focused gaze",
    ("Trickster", "male"):   "sharp angular features, knowing smirk, head slightly tilted, a subtle concealed detail at the collar",
    ("Trickster", "female"): "quick clever eyes beneath layered asymmetric accessories, a subtle painted mark at the temple",
    ("Assassin",  "male"):   "lean hollowed cheeks, cold flat eyes, hooded or deep shadow obscuring half the face, only eyes and jaw visible",
    ("Assassin",  "female"): "lean angular face, cold expressionless eyes, dark hair partially covering one side, minimal visible features",
    ("Wise",      "male"):   "weathered face carrying years lightly, deep-set knowing eyes, silver-streaked or white hair, dignified",
    ("Wise",      "female"): "weathered face of deliberate presence, deep calm eyes, silver or white hair with dignified unhurried bearing",
    ("Demagogue", "male"):   "powerful jaw, fire in the eyes, face caught mid-speech, commanding presence that fills the frame",
    ("Demagogue", "female"): "commanding face caught mid-speech or cry, fire in the eyes, powerful presence, no restraint visible",
}

# ─────────────────────────────────────────────────────────────
# GAZE  (archetype — head angle and eye direction)
# ─────────────────────────────────────────────────────────────
GAZE = {
    "Hero":      "facing directly at the viewer, chin slightly raised, confident unwavering gaze",
    "Trickster": "head tilted, slightly side-on to the viewer, one eyebrow raised — knowing what you don't",
    "Assassin":  "three-quarters turned or face partially obscured, only the cold eyes fully visible in shadow",
    "Wise":      "face serene and unhurried, eyes distant — looking through rather than at, as if seeing further",
    "Demagogue": "face angled slightly upward or outward, eyes ablaze, mouth open or barely closed mid-word",
}

# ─────────────────────────────────────────────────────────────
# EXPRESSION  (archetype)
# ─────────────────────────────────────────────────────────────
EXPRESSION = {
    "Hero":      "Expression: determined, resolute, calm confidence — no fear, no performance, open and direct.",
    "Trickster": "Expression: sly half-smile, one eyebrow arched, eyes alive with private amusement.",
    "Assassin":  "Expression: cold, flat, hunter's gaze — no emotion visible, face a controlled blank.",
    "Wise":      "Expression: deep calm, a faint distance from urgency — as if time itself is not pressing.",
    "Demagogue": "Expression: passionate, fire in the eyes, mouth open mid-speech — consuming intensity.",
}

# ─────────────────────────────────────────────────────────────
# ROLE  (archetype × power — the scene concept)
# ─────────────────────────────────────────────────────────────
ROLE = {
    ("Hero",      "Crown"):  "Role: noble servant of the realm, helping others from a position of power — merit over birthright.",
    ("Hero",      "Coin"):   "Role: the fair dealer making an honest trade when cheating would be easier.",
    ("Hero",      "Hammer"): "Role: the artisan at the height of their craft, pouring everything into a masterwork.",
    ("Hero",      "Sword"):  "Role: sword in hand, facing the enemy directly — the warrior completely in their element.",
    ("Hero",      "Tome"):   "Role: the decisive teacher, sharing knowledge actively with those who need it.",
    ("Trickster", "Crown"):  "Role: engaged in private conspiratorial dialogue with another royal — peer diplomatic maneuvering.",
    ("Trickster", "Coin"):   "Role: the swindler with rigged scales, always three moves ahead — the knowing smirk of someone winning.",
    ("Trickster", "Hammer"): "Role: the clever smith who tricks the material — works smarter not harder, always a shortcut.",
    ("Trickster", "Sword"):  "Role: sword drawn but held to the side, dividing the opponent's attention — the dirty fighter's feint.",
    ("Trickster", "Tome"):   "Role: the old seducer, using apparent scholarly wisdom and intellectual charm to manipulate.",
    ("Assassin",  "Crown"):  "Role: a cold still figure at the royal banquet, patient and watchful near the goblets, unseen by the court.",
    ("Assassin",  "Coin"):   "Role: a cold professional figure, payment received on the table, expression entirely absent — a transaction without words.",
    ("Assassin",  "Hammer"): "Role: carefully assembling a hidden mechanism with cold patient precision, hands deliberate, every part placed without hesitation.",
    ("Assassin",  "Sword"):  "Role: not in the front lines — approaching from behind, the infiltrator at the edge of battle.",
    ("Assassin",  "Tome"):   "Role: forging a document, falsifying a report — signing another's name with cold precision.",
    ("Wise",      "Crown"):  "Role: the grey eminence, royal counselor — the hand that guides the crown from just behind the throne.",
    ("Wise",      "Coin"):   "Role: reading true value in something others have missed — patient assessment that cannot be bribed.",
    ("Wise",      "Hammer"): "Role: the old master who knows every material and technique — deep craft knowledge made physical.",
    ("Wise",      "Sword"):  "Role: observing the battlefield from a vantage point — reading the field with total calm, not fighting.",
    ("Wise",      "Tome"):   "Role: alone in deep solitary study, surrounded by texts — completely absorbed and unhurried.",
    ("Demagogue", "Crown"):  "Role: commanding the court with passionate rhetoric — the crowd of courtiers hanging on every word.",
    ("Demagogue", "Coin"):   "Role: openly exchanging bribes — money changing hands for political loyalty.",
    ("Demagogue", "Hammer"): "Role: riling up the guild workers with fire in the voice — the agitator who moves craftsmen to act.",
    ("Demagogue", "Sword"):  "Role: delivering a war cry to ignite the charge — facing the troops not the enemy, voice raised.",
    ("Demagogue", "Tome"):   "Role: delivering a passionate sermon upward — speaking directly and forcefully to those in power.",
}

# ─────────────────────────────────────────────────────────────
# POWER PROP  (visible at head-and-shoulder level)
# ─────────────────────────────────────────────────────────────
POWER_PROP = {
    "Crown":  "wearing a jewelled crown, richest fabric visible at the shoulder",
    "Coin":   "a heavy gold medallion at the throat, ring visible on one hand at the edge of frame",
    "Hammer": "leather apron strap at the shoulder, soot or forge-dust marks on jaw or collar",
    "Sword":  "armour pauldron at one shoulder, sword pommel or gauntlet visible at the frame edge",
    "Tome":   "scholarly or clerical robe collar visible, ink-stained fingers at the lower edge of frame",
}

# ─────────────────────────────────────────────────────────────
# BACKGROUND  (power setting, softly blurred)
# ─────────────────────────────────────────────────────────────
BACKGROUND = {
    "Crown":  "blurred throne room behind — gilded stone, heraldic banners, torchlight out of focus",
    "Coin":   "blurred counting house behind — stacked coins, balance scales, market window out of focus",
    "Hammer": "blurred forge or workshop behind — anvil, raw ore, tools out of focus",
    "Sword":  "blurred battlefield or fortress wall behind — banners, smoke, ruins out of focus",
    "Tome":   "blurred library or scriptorium behind — manuscripts, candle rows, stone archways out of focus",
}

# ─────────────────────────────────────────────────────────────
# ELEMENT ACCENT  (element visible at face/collar level)
# ─────────────────────────────────────────────────────────────
ELEMENT_ACCENT = {
    "Metal": "cold silver clasps at the collar, frost catching in the hair, breath faintly visible in icy air",
    "Wood":  "a living leaf or vine tucked at the collar, bark-pattern stitching at the neckline, green-dappled light on skin",
    "Earth": "ochre dust on skin and in the hair, a small clay charm at the throat, warm earthy tones at the collar",
    "Water": "mist beading on skin, damp hair touching the cheek, seafoam lacework at the collar edge",
    "Fire":  "forge-soot at the collar edge, faint ember light catching the cheekbone and jaw",
}

# ─────────────────────────────────────────────────────────────
# ELEMENT FACE LIGHT  (archetype × element — light on the face)
#
# Ambiguity rules applied here:
#   Assassin + Fire  → character in cold shadow; fire silhouettes from behind only
#   Wise     + Fire  → single candle on one side; no open blaze
#   Demagogue + Water→ rain-soaked; passion undimmed by hostile cold light
# ─────────────────────────────────────────────────────────────
ELEMENT_FACE_LIGHT = {
    ("Hero",      "Metal"):  "hard cold precise light on face, steel-grey skin tones, sharp crisp shadows — cold clarity",
    ("Hero",      "Wood"):   "warm golden dappled light on face, natural warm skin tone, soft organic shadows",
    ("Hero",      "Earth"):  "warm ochre low-angle light on face, dusty warm atmosphere, honest weathered light",
    ("Hero",      "Water"):  "cool diffused light on face, blue-grey skin tone, mist-soft edges",
    ("Hero",      "Fire"):   "warm amber firelight from below on face, strong upward shadows, intense determined glow",
    ("Trickster", "Metal"):  "cold silver flash of light catching the half-smile, precise glint in the knowing eye",
    ("Trickster", "Wood"):   "dappled warm light half-concealing the face, green-amber tone, natural asymmetric shadow",
    ("Trickster", "Earth"):  "ochre dust-hazed warm light, misdirection in the amber glow, expression half-readable",
    ("Trickster", "Water"):  "slippery diffuse cool light, blue-grey reflective quality, expression impossible to fully read",
    ("Trickster", "Fire"):   "flickering firelight making expression shift — amber and deep unreadable shadow",
    ("Assassin",  "Metal"):  "cold precise single-source light on minimal features, hard clean shadow, everything else dark",
    ("Assassin",  "Wood"):   "dappled natural shadow concealing features, green-brown tones, face merging with environment",
    ("Assassin",  "Earth"):  "ochre dust and earth tones blending into warm haze, face nearly obscured",
    ("Assassin",  "Water"):  "cool blue-grey diffuse light, mist softening edges, face still as standing water",
    ("Assassin",  "Fire"):   "cold shadow on the face, forge glow catching only the hard edge of the jaw and the cold eyes",
    ("Wise",      "Metal"):  "cold precise light on weathered face from one side, silver-grey tones, clean hard shadow",
    ("Wise",      "Wood"):   "warm dappled light on still face, amber glow on deep features, organic softness",
    ("Wise",      "Earth"):  "ochre warm diffused light, ancient dusty weight, timeless warm tone on the face",
    ("Wise",      "Water"):  "cool diffuse blue-grey light, still-water quality in the eyes, mist-soft edges",
    ("Wise",      "Fire"):   "single candle lighting one side of the still face only — controlled warm amber, nothing more",
    ("Demagogue", "Metal"):  "cold sharp silver light on face, pale precise passion — cold as steel but burning inside",
    ("Demagogue", "Wood"):   "warm crowd outdoor light, amber natural warmth on passionate face, energy from behind",
    ("Demagogue", "Earth"):  "ochre dust-raised light, raw warm earth tones on passionate face, weight of crowd behind",
    ("Demagogue", "Water"):  "rain-soaked face, hostile cool blue-grey light, passion undimmed — fire against cold",
    ("Demagogue", "Fire"):   "dramatic upward firelight on face, orange fury, deep shadows above, consuming intensity",
}

# ─────────────────────────────────────────────────────────────
# ELEMENT PALETTE  (full atmosphere — palette, light, texture)
# Anchor colours enforced: Wood must have green, Fire must have red-orange,
# Water must have blue, Metal must have hard grey, Earth must have ochre.
# ─────────────────────────────────────────────────────────────
ELEMENT_PALETTE = {
    "Metal": (
        "Colour palette: silver, cold grey and icy blue — hard sharp surfaces, no warmth. "
        "Lighting: harsh directional light, crisp high-contrast shadows, metallic specular highlights. "
        "Textures: polished plate, sharp edges, rivets, mirror sheen, frost on surfaces. "
        "Atmosphere: cold, precise, unyielding — the air itself feels metallic and sharp."
    ),
    "Wood": (
        "Colour palette: forest green, warm amber and bark brown — living green must be present. "
        "Lighting: dappled organic light, warm and soft, filtering through canopy or lattice. "
        "Textures: aged oak grain, bark patterns, moss and lichen, woven natural fibre. "
        "Atmosphere: alive, breathing, ancient — roots and growth present everywhere."
    ),
    "Earth": (
        "Colour palette: ochre, terracotta, clay and burnt sienna — warm but dusty, no green. "
        "Lighting: warm diffused low-angle light, long brown shadows, dust haze in the air. "
        "Textures: cracked clay, rough sandstone, dry soil, weathered brick, dust on every surface. "
        "Atmosphere: heavy, grounded, immovable — gravity feels stronger here."
    ),
    "Water": (
        "Colour palette: deep teal, slate blue and seafoam — blue tint throughout, no grey. "
        "Lighting: soft diffused cool light, subtle caustic reflections, mist and dissolving edges. "
        "Textures: flowing fabric, rippled reflection, wet stone, seafoam, condensation. "
        "Atmosphere: fluid, deep, mysterious — edges dissolve, reflections multiply."
    ),
    "Fire": (
        "Colour palette: deep crimson, ember orange and char black — red-orange anchoring, no green. "
        "Lighting: dramatic chiaroscuro, warm flickering directional light from below, upward-cast shadows. "
        "Textures: flame patterns, charred surfaces, cinders, heat shimmer, soot streaks. "
        "Atmosphere: volatile, urgent, consuming — the air trembles with destructive energy."
    ),
}

# ─────────────────────────────────────────────────────────────
# ELEMENT PALETTE OVERRIDES
# Applied when standard palette triggers content filters for specific
# archetype + element combinations. Affects all genders equally —
# already-generated male cards are skipped by generate_images.sh.
# ─────────────────────────────────────────────────────────────
ELEMENT_PALETTE_OVERRIDE = {
    # Assassin + Fire: cold stillness + volatile consuming fire triggers filters.
    # Replace with controlled forge-heat — warm but purposeful, not destructive.
    ("Assassin", "Fire"): (
        "Colour palette: deep amber, dark ochre and char grey — warm controlled forge tones. "
        "Lighting: steady amber glow from a single forge source, hard shadow to one side. "
        "Textures: heat-darkened metal, soot-streaked stone, worn workshop surfaces. "
        "Atmosphere: quiet controlled intensity — the patience of someone who works in heat without flinching."
    ),
}

# ─────────────────────────────────────────────────────────────
# STYLE TAIL
# ─────────────────────────────────────────────────────────────
TAIL = (
    "digital painting, fantasy portrait card art, extreme close-up headshot, "
    "painterly detailed illustration, dramatic lighting, "
    "fully clothed, no nudity, no cleavage, no bare skin below the collarbone, "
    "no text, no borders, no UI elements, no numbers, no watermarks."
)

# ─────────────────────────────────────────────────────────────
# PROMPT ASSEMBLY
# ─────────────────────────────────────────────────────────────
def build_prompt(power: str, archetype: str, element: str, gender: str) -> str:
    palette = ELEMENT_PALETTE_OVERRIDE.get((archetype, element), ELEMENT_PALETTE[element])
    parts = [
        FRAMING[gender] + ",",
        FACE[(archetype, gender)] + ",",
        ELEMENT_ACCENT[element] + ".",
        GAZE[archetype] + ".",
        EXPRESSION[archetype],
        ROLE[(archetype, power)],
        POWER_PROP[power] + ".",
        BACKGROUND[power] + ".",
        ELEMENT_FACE_LIGHT[(archetype, element)] + ".",
        palette,
        TAIL,
    ]
    return " ".join(parts)

# ─────────────────────────────────────────────────────────────
# CARD GENERATION  (250 cards)
# ─────────────────────────────────────────────────────────────
def generate_all_cards():
    cards = []
    for power, archetype, element, gender in itertools.product(
        POWERS, ARCHETYPES, ELEMENTS, GENDERS
    ):
        cid            = card_id(power, archetype, element, gender)
        partner_gender = "female" if gender == "male" else "male"
        cards.append({
            "id":        cid,
            "power":     power,
            "archetype": archetype,
            "element":   element,
            "gender":    gender,
            "couple_id": card_id(power, archetype, element, partner_gender),
            "prompt":    build_prompt(power, archetype, element, gender),
        })
    return cards

# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = Path(__file__).parent.parent
    out  = root / "resources" / "data"
    out.mkdir(exist_ok=True)

    cards = generate_all_cards()

    csv_path = out / "all_cards_v3.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["id", "power", "archetype", "element", "gender", "couple_id", "prompt"],
        )
        w.writeheader()
        w.writerows(cards)

    print(f"Written : {csv_path}")
    print(f"Cards   : {len(cards)}  ({len(cards)//2} male + {len(cards)//2} female)")
    print(f"Couples : {len(cards)//2} pairs")

    # ── Spot checks — ambiguity-rule combinations ──────────────────────────────
    spot = [
        ("Hammer",  "Assassin",  "Fire",  "male"),    # trap maker — fire not open flame
        ("Sword",   "Wise",      "Metal", "female"),  # battle plan — frost not weapons
        ("Crown",   "Trickster", "Water", "male"),    # talks to other royal — mist/rain
        ("Tome",    "Demagogue", "Fire",  "female"),  # higher-ups — candle not blaze
        ("Hammer",  "Trickster", "Wood",  "male"),    # clever smith — green anchors Wood
        ("Sword",   "Hero",      "Fire",  "female"),  # hero + fire — warm upward light, contrast with Assassin+Fire
    ]
    print("\nSPOT CHECKS (ambiguity-rule combinations):\n" + "─" * 60)
    for pw, ar, el, ge in spot:
        cid   = card_id(pw, ar, el, ge)
        match = next(c for c in cards if c["id"] == cid)
        print(f"\n{cid}  [{pw} · {ar} · {el} · {ge}]")
        print(f"  {match['prompt'][:320]}…")
