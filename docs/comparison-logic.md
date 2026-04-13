# Mystery Cards — Comparison Logic

## Overview

Every card carries exactly **three traits**, one from each system.
When two cards meet, all three systems resolve simultaneously.
The player never sees the traits — they must read the image.

```
Card = Power trait  ×  Archetype trait  ×  Element trait
```

---

## The Three Systems

Each system is an independent 5-way dominance cycle.
Every trait **beats two others** and **loses to two others**.
When two cards share the same trait on an axis, that axis is a **tie** and contributes nothing.

---

### System 1 — Power Structures

Governs the *setting and iconography* of the card image.

```mermaid
graph LR
  Crown -->|commands| Coin
  Crown -->|censors| Scroll
  Coin -->|buys| Scroll
  Coin -->|funds| Sword
  Scroll -->|directs| Sword
  Scroll -->|undermines| Faith
  Sword -->|crushes| Faith
  Sword -->|deposes| Crown
  Faith -->|delegitimises| Crown
  Faith -->|condemns| Coin
```

| Trait | Beats | Loses to |
|-------|-------|----------|
| Crown | Coin, Scroll | Sword, Faith |
| Coin | Scroll, Sword | Faith, Crown |
| Scroll | Sword, Faith | Crown, Coin |
| Sword | Faith, Crown | Coin, Scroll |
| Faith | Crown, Coin | Scroll, Sword |

---

### System 2 — Narrative Archetypes

Governs the *pose, expression and costume* of the figure.

```mermaid
graph LR
  Hero -->|exposes| Trickster
  Hero -->|confronts| Shadow
  Trickster -->|outwits| Shadow
  Trickster -->|misleads| Sage
  Shadow -->|corrupts| Sage
  Shadow -->|preys on| Innocent
  Sage -->|awakens| Innocent
  Sage -->|guides| Hero
  Innocent -->|inspires| Hero
  Innocent -->|disarms| Trickster
```

| Trait | Beats | Loses to |
|-------|-------|----------|
| Hero | Trickster, Shadow | Sage, Innocent |
| Trickster | Shadow, Sage | Innocent, Hero |
| Shadow | Sage, Innocent | Hero, Trickster |
| Sage | Innocent, Hero | Trickster, Shadow |
| Innocent | Hero, Trickster | Shadow, Sage |

---

### System 3 — Five Elements

Governs the *colour palette, light quality and texture* of the image.

```mermaid
graph LR
  Metal -->|cuts| Wood
  Metal -->|mines| Earth
  Wood -->|roots through| Earth
  Wood -->|absorbs| Water
  Earth -->|dams| Water
  Earth -->|smothers| Fire
  Water -->|quenches| Fire
  Water -->|rusts| Metal
  Fire -->|melts| Metal
  Fire -->|burns| Wood
```

| Trait | Beats | Loses to |
|-------|-------|----------|
| Metal | Wood, Earth | Water, Fire |
| Wood | Earth, Water | Fire, Metal |
| Earth | Water, Fire | Metal, Wood |
| Water | Fire, Metal | Wood, Earth |
| Fire | Metal, Wood | Earth, Water |

---

## Resolution Algorithm

When two cards are compared, each system independently produces one of three outcomes: **Win**, **Lose**, or **Tie** (shared trait). The three results are then summed.

```mermaid
flowchart TD
    A([Two cards presented]) --> B{Are all 3 traits\nidentical?}
    B -- Yes --> C([COUPLE — must PASS to win])
    B -- No --> D[Resolve each system independently]
    D --> E{Power axis}
    D --> F{Archetype axis}
    D --> G{Element axis}
    E --> H[W / T / L]
    F --> I[W / T / L]
    G --> J[W / T / L]
    H & I & J --> K[Count wins vs losses]
    K --> L{Wins > Losses?}
    L -- Yes --> M([WIN])
    L -- No --> N{Wins < Losses?}
    N -- Yes --> O([LOSE])
    N -- No --> P([DRAW — tied score])
```

---

## Result Categories

Depending on how many traits are shared, different score distributions are possible.

### Cards share 0 traits — all 3 axes contested

| Score | Result | Frequency |
|-------|--------|-----------|
| 3 – 0 | Dominant win | Uncommon |
| 2 – 1 | Win | Most common |
| 1 – 2 | Loss | Most common |
| 0 – 3 | Dominant loss | Uncommon |

### Cards share 1 trait — 2 axes contested, 1 tied

| Score | Result |
|-------|--------|
| 2 – 0 | Win |
| 1 – 1 | Draw |
| 0 – 2 | Loss |

### Cards share 2 traits — 1 axis contested, 2 tied

| Score | Result |
|-------|--------|
| 1 – 0 | Win |
| 0 – 1 | Loss |
*(No draw possible — one trait must decide it)*

### Cards share all 3 traits — the Couple

Both cards are identical in traits but differ in gender.
No axis produces a winner. This is the only true draw in the game.

> **The player must PASS (skip) to win this round.**
> Picking either card is always wrong.

---

## Worked Example

**Card A:** `Crown · Shadow · Fire` (Male)
**Card B:** `Scroll · Sage · Water` (Female)

| System | Card A | Card B | Result |
|--------|--------|--------|--------|
| Power | Crown | Scroll | Crown beats Scroll → **A wins** |
| Archetype | Shadow | Sage | Shadow beats Sage → **A wins** |
| Element | Fire | Water | Water beats Fire → **B wins** |

**Score: A 2 – 1 B → Card A wins.**

---

## Distinguishability by Level

The learning curve is built on how many axes vary between the two cards shown.

```mermaid
graph LR
  L1["Level 1–3\n1 axis varies\nLearn one system"] --> L4
  L4["Level 4–6\n2 axes vary\nRead two systems"] --> L7
  L7["Level 7\n3 axes vary\nFull mastery"]

  style L1 fill:#1a1a2e,color:#a5b4fc,stroke:#3730a3
  style L4 fill:#1a1a2e,color:#f9a8d4,stroke:#9d174d
  style L7 fill:#1a1a2e,color:#6ee7b7,stroke:#065f46
```

At **Level 1–3**, the two cards shown always differ on exactly one axis.
The winner is always decided by that single system — no ambiguity.

At **Level 4–6**, two axes vary. The player must read two visual languages
simultaneously. A 1–1 draw on the contested axes is now possible.

At **Level 7**, all three axes can vary. The full 125-card pool is in play,
including the possibility of encountering a couple.

---

## The Couple — Special Case

A couple is the rarest outcome: two cards with identical traits but different genders.
There are exactly **125 couple pairs** in the full deck of 250 cards.

The visual signal is symmetry — two figures who mirror each other in setting,
pose and palette, distinguished only by physical form. Recognising this
requires knowing the visual language well enough to see *through* the gender
difference to the identical trait structure beneath.

| Player action | Situation | Outcome |
|---------------|-----------|---------|
| Pick either card | It's a couple | ❌ LOSE |
| Pass | It's a couple | 🏆 COUPLE WIN — bonus reward |
| Pass | It's not a couple | ❌ LOSE — pass penalty |
| Pick the winning card | It's not a couple | ✅ WIN |

The pass option exists at every level, but its highest-value use is couple recognition.
At Level 7 mastery, a correct couple identification pays **3× the normal win reward**.
