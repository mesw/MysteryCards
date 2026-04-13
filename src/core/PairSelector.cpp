#include "PairSelector.h"
#include "ComparisonEngine.h"
#include <QSettings>
#include <QDebug>
#include <algorithm>
#include <chrono>

PairSelector::PairSelector(const CardDeck& deck, const LevelConfig& config, QObject* parent)
    : m_deck(deck)
    , m_config(config)
{
    // Seed RNG from system clock
    const auto seed = static_cast<uint32_t>(
        std::chrono::steady_clock::now().time_since_epoch().count());
    m_rng.seed(seed);
}

void PairSelector::init() {
    QSettings settings(QStringLiteral("MysteryCards"), QStringLiteral("MysteryCards"));
    const QStringList list = settings.value(QStringLiteral("seenCards")).toStringList();
    m_seenCards = QSet<QString>(list.cbegin(), list.cend());
    qDebug() << "PairSelector: loaded" << m_seenCards.size() << "seen cards";
}

void PairSelector::buildPoolForLevel(int level) {
    m_currentLevel = level;
    QVector<Card> all = m_deck.cardsForLevel(level, m_config);

    // Partition: unseen first, then seen — both partitions internally shuffled
    QVector<Card> unseen, seen;
    for (const Card& c : all) {
        if (m_seenCards.contains(c.id)) seen   << c;
        else                             unseen << c;
    }

    std::shuffle(unseen.begin(), unseen.end(), m_rng);
    std::shuffle(seen.begin(),   seen.end(),   m_rng);

    m_pool    = unseen + seen;
    m_poolIdx = 0;

    qDebug() << "PairSelector: level" << level
             << "pool" << m_pool.size() << "cards,"
             << unseen.size() << "unseen";
}

// ── Core selection ────────────────────────────────────────────────────────────

Card PairSelector::pickNext() {
    if (m_pool.isEmpty()) return Card{};

    // Wrap around when we exhaust the pool — reshuffle to vary order
    if (m_poolIdx >= m_pool.size()) {
        std::shuffle(m_pool.begin(), m_pool.end(), m_rng);
        m_poolIdx = 0;
    }
    return m_pool[m_poolIdx++];
}

bool PairSelector::isValidPair(const Card& a, const Card& b) const {
    if (!a.isValid() || !b.isValid()) return false;
    if (a.id == b.id)                 return false;

    auto result = ComparisonEngine::compare(a, b);

    if (result.isCouple)
        return isCoupleEligible();   // couples only when player has seen enough

    // Exclude non-couple ties (1-1 split) — they're undecidable
    return result.outcome != ComparisonEngine::CompareResult::Outcome::Tied;
}

QPair<Card, Card> PairSelector::selectPair() {
    // Randomly decide whether to attempt a couple this round
    const bool tryCouple = isCoupleEligible() &&
                           (std::uniform_real_distribution<double>(0.0, 1.0)(m_rng) < k_coupleChance);

    Card cardA = pickNext();
    if (!cardA.isValid()) return {};

    if (tryCouple) {
        const Card* couple = m_deck.findById(cardA.coupleId);
        if (couple && couple->isValid())
            return { cardA, *couple };
    }

    // Find a valid non-couple partner
    for (int attempt = 0; attempt < k_maxAttempts; ++attempt) {
        Card cardB = pickNext();
        if (!cardB.isValid()) break;
        if (cardB.id == cardA.id) continue;
        // Skip the couple of cardA unless we're eligible
        if (!isCoupleEligible() && cardB.id == cardA.coupleId) continue;
        if (isValidPair(cardA, cardB)) return { cardA, cardB };
    }

    // Fallback: scan pool for any valid partner
    for (const Card& cardB : m_pool) {
        if (cardB.id == cardA.id) continue;
        if (!isCoupleEligible() && cardB.id == cardA.coupleId) continue;
        if (isValidPair(cardA, cardB)) return { cardA, cardB };
    }

    // Last resort: return whatever we have (shouldn't happen with a 250-card deck)
    qWarning() << "PairSelector: could not find valid pair for" << cardA.id;
    for (const Card& cardB : m_pool) {
        if (cardB.id != cardA.id) return { cardA, cardB };
    }
    return { cardA, cardA };  // degenerate
}

Card PairSelector::selectReplacement(const Card& keepCard) {
    for (int attempt = 0; attempt < k_maxAttempts; ++attempt) {
        Card candidate = pickNext();
        if (!candidate.isValid())            continue;
        if (candidate.id == keepCard.id)     continue;
        if (!isCoupleEligible() && candidate.id == keepCard.coupleId) continue;
        if (isValidPair(keepCard, candidate)) return candidate;
    }

    // Fallback scan
    for (const Card& candidate : m_pool) {
        if (candidate.id == keepCard.id)     continue;
        if (!isCoupleEligible() && candidate.id == keepCard.coupleId) continue;
        if (isValidPair(keepCard, candidate)) return candidate;
    }

    qWarning() << "PairSelector: no replacement found for keep=" << keepCard.id;
    for (const Card& c : m_pool) {
        if (c.id != keepCard.id) return c;
    }
    return keepCard;  // degenerate
}

// ── Seen tracking ─────────────────────────────────────────────────────────────

void PairSelector::markSeen(const QString& id) {
    if (m_seenCards.contains(id)) return;
    m_seenCards.insert(id);

    QSettings settings(QStringLiteral("MysteryCards"), QStringLiteral("MysteryCards"));
    settings.setValue(QStringLiteral("seenCards"),
                      QStringList(m_seenCards.cbegin(), m_seenCards.cend()));
}

void PairSelector::markSeen(const Card& a, const Card& b) {
    markSeen(a.id);
    markSeen(b.id);
}

double PairSelector::seenRatio() const {
    const int total = m_deck.count();
    return total > 0 ? static_cast<double>(m_seenCards.size()) / total : 0.0;
}
