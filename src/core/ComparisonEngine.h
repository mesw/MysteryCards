#pragma once
#include "Card.h"
#include <QString>

namespace ComparisonEngine {

// Outcome of a single trait axis (from left card's perspective)
enum class AxisOutcome { Win, Lose, Tie };

struct CompareResult {
    AxisOutcome powerAxis     = AxisOutcome::Tie;
    AxisOutcome archetypeAxis = AxisOutcome::Tie;
    AxisOutcome elementAxis   = AxisOutcome::Tie;

    enum class Outcome { LeftWins, RightWins, Tied };
    Outcome outcome  = Outcome::Tied;
    bool    isCouple = false;   // true iff both cards share all 3 traits (differ only in gender)

    // Convenience string helpers for QML / result display
    QString powerAxisStr()     const { return axisStr(powerAxis);     }
    QString archetypeAxisStr() const { return axisStr(archetypeAxis); }
    QString elementAxisStr()   const { return axisStr(elementAxis);   }
    QString outcomeStr()       const;

private:
    static QString axisStr(AxisOutcome o) {
        switch (o) {
            case AxisOutcome::Win:  return QStringLiteral("win");
            case AxisOutcome::Lose: return QStringLiteral("lose");
            default:                return QStringLiteral("tie");
        }
    }
};

// Compare left vs right.  Pure function — no side effects.
CompareResult compare(const Card& left, const Card& right);

} // namespace ComparisonEngine
