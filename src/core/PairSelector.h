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

    // Returns a valid, non-trivially-tied pair that hasn't been shown before this level.
    // Couples are returned only when couple-eligible (seenRatio > threshold).
    QPair<Card, Card> selectPair();

    // Select a single replacement card for the "winning card stays" mechanic.
    // The (keepCard, replacement) pair will not have been shown before.
    Card selectReplacement(const Card& keepCard);

    // Mark a card as seen (persisted) and a pair as shown (run-local).
    void markSeen(const QString& id);
    void markSeen(const Card& a, const Card& b);
    void markPairShown(const QString& idA, const QString& idB);

    double seenRatio()        const;
    // Couples only appear in levels 5 and 6, and at most once per game.
    bool   isCoupleEligible() const {
        return (m_currentLevel == 5 || m_currentLevel == 6) && !m_coupleUsedThisGame;
    }

    void markCoupleUsed();   // called by GameSession when a couple round resolves
    void resetForNewGame();  // called by GameSession::newGame()

private:
    const CardDeck&    m_deck;
    const LevelConfig& m_config;

    QSet<QString>  m_seenCards;
    QSet<QString>  m_shownPairs;    // canonical pair keys shown this level; resets on level change
    QVector<Card>  m_pool;          // shuffled pool for current level
    int            m_poolIdx = 0;
    int            m_currentLevel = 1;

    std::mt19937   m_rng;
    bool           m_coupleUsedThisGame = false;

    // Pick the next card from the pool, preferring unseen cards.
    Card pickNext();

    // Check whether this pair is acceptable (not a non-couple tie, respects couple rules).
    bool isValidPair(const Card& a, const Card& b) const;

    // Dynamically choose the fixed trait values for a level by finding the
    // combo (of the axes not in varying) with fewest seen cards.
    struct FixedTraits {
        QString power;      // empty = axis is varying (not fixed)
        QString archetype;
        QString element;
    };
    FixedTraits selectFixedTraits(int level);

    static constexpr int    k_maxAttempts   = 20;
    static constexpr double k_coupleChance  = 0.10;   // 10% when eligible
};
