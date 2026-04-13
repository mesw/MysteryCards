# Trait Clash — Open Questions

## Thematic Systems
- Which 3 (or more?) of the 10 systems do we combine?
- Do mixed-system traits on a single card need to feel narratively coherent, or is the combination itself the character-building device?
- Do all cards draw from the same pool of systems, or does each faction/deck use a fixed subset?

## Card Design
- How many traits per card? (Currently 3 — one per group. With 5 groups, still 3 or more?)
- Which 3 of 5 groups does a card cover? Is the missing 2 a deliberate blind spot, or does the player choose?
- Do cards have a rarity/power tier, or are all cards equal in base stats?
- Is there a fixed card roster or procedural/AI-generated card creation?

## Image Generation
- Which image API? Options: Cloudflare Workers AI (already connected, free tier), Stability AI / fal.ai (higher quality, needs key), DALL-E 3 (strong prompt following, needs key)
- Visual style: unified across all cards, per thematic group, or per card?
- Art direction: tarot, oil painting, woodcut, ukiyo-e, concept art, pixel art — or a mixture?
- Is the image prompt crafted by Claude from the card's traits/lore, or user-specified?
- Card generator tool (standalone) vs. image generation baked into the live game?

## Game Mechanics
- Is the game 1v1 (player vs. AI) only, or multiplayer?
- Is each round a blind simultaneous pick, or is there information/bluffing?
- Can traits be exhausted (used once per match) to add resource management?
- Environmental rounds that boost or penalise certain groups?
- Card affinities or immunities (e.g. "this card's Grief ignores Joy's counter")?
- Deck-building: fixed decks, drafted decks, or open construction?

## Format
- Digital only, or designed with physical card printing in mind?
- If physical: standard poker size, tarot size, or custom?
- Campaign/story mode, or pure skirmish?

## Unresolved from Prototype
- 3-group (Might/Shadow/Virtue) vs. 5-group system — which becomes the base?
- Sub-cycle tiebreaker within same group: keep it, or use a simpler tiebreak (e.g. coin flip, initiative)?
- Score over fixed rounds (currently 5) vs. first to N wins vs. elimination?
