#include "ComparisonEngine.h"
#include <QStringList>

namespace ComparisonEngine {

// ── Dominance order ─────────────────────────────────────────────────────────
// Element at index i beats (i+1)%5 and (i+2)%5.
// This gives a balanced 5-way cycle where every trait beats 2 and loses to 2.

static const QStringList s_powerOrder     = { "Crown", "Coin", "Hammer", "Sword", "Tome"      };
static const QStringList s_archetypeOrder = { "Trickster", "Wise", "Assassin", "Hero", "Demagogue" };
static const QStringList s_elementOrder   = { "Metal", "Wood",  "Earth",  "Water", "Fire"      };

static AxisOutcome compareAxis(const QString& a, const QString& b, const QStringList& order) {
    if (a == b) return AxisOutcome::Tie;
    const int ia = order.indexOf(a);
    const int ib = order.indexOf(b);
    if (ia < 0 || ib < 0) return AxisOutcome::Tie; // unknown trait — treat as tie
    // a wins if b is 1 or 2 steps ahead in the cycle
    if ((ia + 1) % 5 == ib || (ia + 2) % 5 == ib) return AxisOutcome::Win;
    return AxisOutcome::Lose;
}

// ── Public API ───────────────────────────────────────────────────────────────

CompareResult compare(const Card& left, const Card& right) {
    CompareResult r;

    // Couple check: same traits, different gender
    r.isCouple = (left.coupleId == right.id);

    if (r.isCouple) {
        // All axes tie — the pair is a mirror image
        r.powerAxis     = AxisOutcome::Tie;
        r.archetypeAxis = AxisOutcome::Tie;
        r.elementAxis   = AxisOutcome::Tie;
        r.outcome       = CompareResult::Outcome::Tied;
        return r;
    }

    r.powerAxis     = compareAxis(left.power,     right.power,     s_powerOrder);
    r.archetypeAxis = compareAxis(left.archetype, right.archetype, s_archetypeOrder);
    r.elementAxis   = compareAxis(left.element,   right.element,   s_elementOrder);

    const int lw = (r.powerAxis     == AxisOutcome::Win  ? 1 : 0)
                 + (r.archetypeAxis == AxisOutcome::Win  ? 1 : 0)
                 + (r.elementAxis   == AxisOutcome::Win  ? 1 : 0);
    const int rw = (r.powerAxis     == AxisOutcome::Lose ? 1 : 0)
                 + (r.archetypeAxis == AxisOutcome::Lose ? 1 : 0)
                 + (r.elementAxis   == AxisOutcome::Lose ? 1 : 0);

    if      (lw > rw) r.outcome = CompareResult::Outcome::LeftWins;
    else if (rw > lw) r.outcome = CompareResult::Outcome::RightWins;
    else              r.outcome = CompareResult::Outcome::Tied;

    return r;
}

QString CompareResult::outcomeStr() const {
    if (isCouple)                          return QStringLiteral("couple");
    if (outcome == Outcome::LeftWins)  return QStringLiteral("left");
    if (outcome == Outcome::RightWins) return QStringLiteral("right");
    return QStringLiteral("tied");
}

} // namespace ComparisonEngine
