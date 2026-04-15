# MysteryCards — CLAUDE.md

## What this project is

A card game where players learn to identify winning cards purely from visual imagery.
Cards have no visible numbers or stats. The player must read the images to understand
the underlying trait system. Built with C++17, Qt 6.8.3, Qt Quick / QML.

Primary deployment target: **WebAssembly → GitHub Pages** (desktop + mobile browser).
Also builds natively on Windows, macOS, Linux.

---

## Game design in one paragraph

250 cards (125 male + 125 female). Every card encodes three traits — one from each of
three independent 5-way dominance systems. The player is shown two cards and must pick
the winner, or pass. Rounds played advance the level regardless of outcome. Currency
(coins) is lives only — zero ends the run. Levels restrict the card pool so the player
learns one visual axis at a time before all three are unlocked at level 7 (Mastery).
The rarest event is a **couple**: two cards with identical traits but opposite gender.
Picking either is always wrong — the correct play is to pass, earning a bonus.

---

## The three trait systems

Every card has exactly one trait from each system. Systems resolve independently.
Left card score minus right card score determines the winner (majority of 3 axes).

### System 1 — Power Structures (drives: setting, iconography, props)
Dominance cycle (each beats the next two):
`Crown → Coin → Hammer → Sword → Tome → Crown`

### System 2 — Narrative Archetypes (drives: pose, expression, costume)
Dominance cycle:
`Trickster → Wise → Assassin → Hero → Demagogue → Trickster`

### System 3 — Five Elements (drives: colour palette, light, texture)
Dominance cycle:
`Metal → Wood → Earth → Water → Fire → Metal`

**Cycle rule:** trait at index `i` beats `(i+1)%5` and `(i+2)%5`.
Shared trait on an axis = tie on that axis (contributes 0 to either side).

### The Couple
Two cards with identical Power + Archetype + Element but opposite gender.
`Card.coupleId` holds the partner's ID. `ComparisonEngine::compare()` detects
a couple when `left.coupleId == right.id`. All three axes tie. Player must pass.

---

## Card data

**File:** `resources/data/all_cards_v3.csv`
**Columns:** `id, power, archetype, element, gender, couple_id, prompt`
**250 rows** — 125 male (`_M` suffix) + 125 female (`_F` suffix).

**ID format:** `POW_ARC_ELE_G` e.g. `CRO_HER_MET_M`
- First 3 chars: Power abbreviated (CRO/COI/HAM/SWO/TOM)
- Next 3 chars: Archetype abbreviated (TRI/WIS/ASS/HER/DEM)
- Next 3 chars: Element abbreviated (MET/WOO/EAR/WAT/FIR)
- Last char: gender (M/F)

**Image path convention (when images exist):**
`resources/images/<id>.jpg` — e.g. `CRO_HER_MET_M.jpg`
CardView has `imageReady: bool` and `imagePath: string` properties.
When `imageReady` is false, a dark placeholder rectangle with text is shown.
Swapping in real images requires only setting these two properties.

---

## Level configuration

**File:** `resources/data/levels.json`

| Level | Axes varying | Rounds to advance | Fixed axes |
|-------|-------------|-------------------|------------|
| 1 | 1 (Element) | 5 | Power + Archetype |
| 2 | 1 (Archetype) | 5 | Power + Element |
| 3 | 1 (Power) | 5 | Archetype + Element |
| 4 | 2 (Element + Archetype) | 5 | Power |
| 5 | 2 (Power + Archetype) | 5 | Element |
| 6 | 2 (Power + Element) | 5 | Archetype |
| 7 | 3 (all) | never | none |

**Fixed traits are chosen randomly at the start of each level**, not hardcoded.
`PairSelector.selectFixedTraits()` picks the trait group (from the full deck) that
the player has seen least, breaking ties at random. This ensures players are always
directed toward unfamiliar cards first.

### Currency (lives) per level

Starting currency: **50**

| Level | Correct pick | Wrong pick | Pass (non-couple) | Couple found |
|-------|-------------|------------|-------------------|--------------|
| 1 | +10 | −5 | 0 | +30 |
| 2 | +10 | −10 | 0 | +30 |
| 3 | +10 | −15 | 0 | +30 |
| 4 | +20 | −25 | 0 | +60 |
| 5 | +20 | −35 | 0 | +60 |
| 6 | +20 | −50 | 0 | +60 |
| 7 | +40 | −80 | 0 | +120 |

Pass on a non-couple costs 0 and advances the round counter. It is a neutral
progression tool, not a penalty. Currency never goes below 0.

---

## Project structure

```
MysteryCards/
├── CMakeLists.txt
├── CLAUDE.md
├── src/
│   ├── main.cpp                    — app entry, registers GameSession as "game"
│   └── core/
│       ├── Card.h                  — plain struct, no Qt dependency
│       ├── CardDeck.cpp/h          — CSV loader, cardsForLevel() filter
│       ├── LevelConfig.cpp/h       — JSON loader, LevelData struct
│       ├── ComparisonEngine.cpp/h  — pure stateless compare(), no Qt state
│       ├── PairSelector.cpp/h      — seen-tracking, pool shuffling, pair selection
│       └── GameSession.cpp/h       — QObject, owns all mutable game state
├── qml/
│   ├── Colors.qml                  — singleton colour palette (pragma Singleton)
│   ├── Main.qml                    — ApplicationWindow, screen router via Loader
│   ├── GameScreen.qml              — main battle screen, portrait/landscape layout
│   ├── CardView.qml                — card display (placeholder + image-ready)
│   ├── HUD.qml                     — currency + level + seen counter
│   ├── ControlBar.qml              — Pick Left / Skip / Pick Right buttons
│   ├── ResultOverlay.qml           — per-round result panel
│   ├── GameOverScreen.qml          — zero currency end screen
│   └── MasteryScreen.qml          — level 7 first-reach celebration
└── resources/
    ├── data/
    │   ├── all_cards_v3.csv
    │   └── levels.json
    └── images/                     — populate with <id>.jpg as generated
```

---

## Architecture decisions

### C++ → QML boundary
`GameSession` is exposed to QML as a context property named `game`:
```cpp
engine.rootContext()->setContextProperty("game", &session);
```
All QML files access it directly as `game.currency`, `game.pickLeft()`, etc.
No QML singleton, no model — single object is sufficient for this game loop.

### State machine
`game.state` drives which screen is loaded:
- `"playing"` — GameScreen, awaiting player input
- `"result"` — GameScreen + ResultOverlay visible on top
- `"gameover"` — GameOverScreen
- `"mastery_unlock"` — MasteryScreen (shown once per run on first reaching L7)

Transitions: `pickLeft()`, `pickRight()`, `pass()` → `"result"`.
`nextRound()` → checks end conditions, then back to `"playing"`.

### Responsive layout
`GameScreen.qml` uses a single `isLandscape` boolean (`width > height * 1.2`).
Cards animate between portrait (top/bottom) and landscape (left/right) positions
using `Behavior on x/y` with `InOutCubic` easing. All sizes derive from `cardSize`
which is computed from screen geometry — no fixed pixel values anywhere.

### Seen-card persistence
`PairSelector` loads/saves seen card IDs via `QSettings`.
On WASM this maps automatically to `localStorage`.
Key: `MysteryCards/MysteryCards/seenCards` (QStringList).
Seen state persists across sessions. Currency and level reset each run (rogue-lite).

### Winning card stays
After a round resolves, `m_lastWinnerSide` is `"left"`, `"right"`, or `"both"`.
`advancePairAfterResult()` replaces only the losing side's card.
On pass, couple, or non-couple tie: both cards are replaced.
Fine-grained signals `leftCardReplaced`, `rightCardReplaced`, `bothCardsReplaced`
trigger `CardView.flash()` animations on the replaced slot(s) only.

### Couple eligibility
Couples only appear at **levels 5 and 6**, and only **once per game**.
`PairSelector.isCoupleEligible()` returns true when `m_currentLevel == 5 || 6`
and `!m_coupleUsedThisGame`. When eligible, there is a 10% chance per
`selectPair()` call of returning a couple. `markCoupleUsed()` is called by
`GameSession` on resolution, preventing a second couple in the same run.

### Non-couple tie avoidance
`PairSelector.isValidPair()` rejects pairs where `ComparisonEngine::compare()`
returns `Outcome::Tied` on a non-couple. The player is never shown an undecidable
pair in normal gameplay.

---

## Building

### Desktop (debug)
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build
```

### WebAssembly
```bash
# Requires Qt WASM toolchain and emsdk activated
qt-cmake -B build-wasm \
  -DCMAKE_TOOLCHAIN_FILE=$EMSDK/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake \
  -DCMAKE_BUILD_TYPE=Release
cmake --build build-wasm
```

### GitHub Pages deploy
The WASM build output lands in
`build/WebAssembly_Qt_6_8_3_single_threaded-Release/`.
Commit that directory to the repo; `index.html` at the root redirects to
`MysteryCards.html` inside it. No server-side code needed.

### Known build requirements
- Qt 6.8.3 with `Quick`, `QuickControls2`, `Qml` modules
- C++17 (structured bindings used in GameSession)
- Emscripten 3.1.x for WASM (check Qt 6.8 compatibility matrix)

---

## Key files to edit for common tasks

| Task | File(s) |
|------|---------|
| Change dominance order | `ComparisonEngine.cpp` — `s_powerOrder`, `s_archetypeOrder`, `s_elementOrder` |
| Tune currency rewards | `resources/data/levels.json` |
| Tune level thresholds | `resources/data/levels.json` — `rounds_to_advance` |
| Add real card images | Set `CardView.imageReady: true` + `imagePath`; populate `resources/images/` |
| Change colour scheme | `qml/Colors.qml` |
| Adjust layout breakpoint | `GameScreen.qml` — `isLandscape` expression |
| Adjust couple probability | `PairSelector.h` — `k_coupleChance` |
| Adjust couple eligibility | `PairSelector.h` — `isCoupleEligible()` |
| Add a new screen | Add QML file, register in CMakeLists, add state value, handle in `Main.qml` |

---

## Open questions

- Physical card printing format not yet decided
- Multiplayer not planned for current scope
- Campaign / story mode not planned for current scope
