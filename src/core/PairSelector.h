#pragma once
#include "Card.h"
#include "CardDeck.h"
#include "LevelConfig.h"
#include <QSet>
#include <QVector>
#include <random>

class PairSelector {
public:
    explicit PairSelector(const CardDeck& deck, const LevelConfig& config, QObject* parent = nullptr);

    // Call once at session start — loads persisted seen-set from QSettings
    void init();

    // Rebuild the shuffled pool for a given level.
    // Call when level changes or on session start.
    void buildPoolForLevel(int level);

    // Returns a valid, non-trivially-tied pair.
    // Couples are returned only when couple-eligible (seenRatio > threshold).
    QPair<Card, Card> selectPair();

    // Select a single replacement card for the "winning card stays" mechanic.
    // The replacement will not be excludeId, and won't form a non-couple tie
    // with keepCard if avoidable.
    Card selectReplacement(const Card& keepCard);

    // Mark a card as seen and persist to QSettings.
    void markSeen(const QString& id);
    void markSeen(const Card& a, const Card& b);

    double seenRatio()       const;
    bool   isCoupleEligible() const { return seenRatio() > 0.75; }

private:
    const CardDeck&    m_deck;
    const LevelConfig& m_config;

    QSet<QString>  m_seenCards;
    QVector<Card>  m_pool;          // shuffled pool for current level
    int            m_poolIdx = 0;
    int            m_currentLevel = 1;

    std::mt19937   m_rng;

    // Pick the next card from the pool, preferring unseen cards.
    Card pickNext();

    // Check whether this pair is acceptable (not a non-couple tie, respects couple rules).
    bool isValidPair(const Card& a, const Card& b) const;

    static constexpr int    k_maxAttempts   = 20;
    static constexpr double k_coupleChance  = 0.10;   // 10% when eligible
};
