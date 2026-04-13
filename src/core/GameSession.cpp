#include "GameSession.h"
#include <QDebug>

GameSession::GameSession(QObject* parent) : QObject(parent) {}

// ── Init ──────────────────────────────────────────────────────────────────────

bool GameSession::initialize() {
    if (!m_deck.loadFromResource(QStringLiteral(":/data/all_cards_v2.csv"))) {
        qCritical() << "GameSession: failed to load card deck";
        return false;
    }
    if (!m_levelConfig.loadFromResource(QStringLiteral(":/data/levels.json"))) {
        qCritical() << "GameSession: failed to load level config";
        return false;
    }

    m_pairSelector = new PairSelector(m_deck, m_levelConfig, this);
    m_pairSelector->init();
    m_pairSelector->buildPoolForLevel(m_currentLevel);

    const auto [l, r] = m_pairSelector->selectPair();
    m_pairSelector->markSeen(l, r);
    setCards(l, r);

    qDebug() << "GameSession: initialized. Cards:" << m_deck.count()
             << "Seen:" << seenCount();
    return true;
}

// ── Property helpers ──────────────────────────────────────────────────────────

int GameSession::roundsToAdvance() const {
    return m_levelConfig.level(m_currentLevel).roundsToAdvance;
}

int GameSession::seenCount() const {
    if (!m_pairSelector) return 0;
    return static_cast<int>(m_pairSelector->seenRatio() * m_deck.count());
}

void GameSession::setState(const QString& s) {
    if (m_state == s) return;
    m_state = s;
    emit stateChanged();
}

void GameSession::setCards(const Card& left, const Card& right) {
    m_leftCard  = left.toVariantMap();
    m_rightCard = right.toVariantMap();
    emit leftCardChanged();
    emit rightCardChanged();
}

void GameSession::setLeftCard(const Card& c) {
    m_leftCard = c.toVariantMap();
    emit leftCardChanged();
}

void GameSession::setRightCard(const Card& c) {
    m_rightCard = c.toVariantMap();
    emit rightCardChanged();
}

// ── Player actions ────────────────────────────────────────────────────────────

void GameSession::pickLeft()  { resolve(true,  false, false); }
void GameSession::pickRight() { resolve(false, true,  false); }
void GameSession::pass()      { resolve(false, false, true);  }

void GameSession::resolve(bool pickedLeft, bool pickedRight, bool passed) {
    if (m_state != QStringLiteral("playing")) return;

    const Card left  = Card::fromVariantMap(m_leftCard);
    const Card right = Card::fromVariantMap(m_rightCard);
    const auto cr    = ComparisonEngine::compare(left, right);
    const LevelData& lvl = m_levelConfig.level(m_currentLevel);

    // ── Progression: every action counts as a round ───────────────────────────
    m_roundsThisLevel++;
    m_totalRounds++;
    emit roundsThisLevelChanged();
    emit totalRoundsChanged();

    // ── Score (lives) calculation ─────────────────────────────────────────────
    int     delta         = 0;
    bool    playerCorrect = false;
    QString outcome;

    const bool leftActuallyWins =
        cr.outcome == ComparisonEngine::CompareResult::Outcome::LeftWins;

    if (cr.isCouple) {
        if (passed) {
            delta         = lvl.coupleBonus;
            playerCorrect = true;
            outcome       = QStringLiteral("couple_win");
        } else {
            delta   = -lvl.lose;
            outcome = QStringLiteral("couple_miss");
        }
        m_lastWinnerSide = QStringLiteral("both");

    } else if (cr.outcome == ComparisonEngine::CompareResult::Outcome::Tied) {
        // Non-couple tie (PairSelector avoids these, fallback only)
        delta            = 0;
        outcome          = QStringLiteral("tied");
        m_lastWinnerSide = QStringLiteral("both");

    } else {
        if (passed) {
            // Pass on a decidable pair: no currency change (neither reward nor penalty)
            // Rounds still count → player can skip to higher levels, just won't score
            delta   = 0;
            outcome = QStringLiteral("passed");
            m_lastWinnerSide = QStringLiteral("both");
        } else {
            const bool pickedWinner = (pickedLeft  && leftActuallyWins)
                                   || (pickedRight && !leftActuallyWins);
            if (pickedWinner) {
                delta         = lvl.earn;
                playerCorrect = true;
                outcome       = QStringLiteral("win");
            } else {
                delta   = -lvl.lose;
                outcome = QStringLiteral("lose");
            }
            m_lastWinnerSide = leftActuallyWins
                               ? QStringLiteral("right")   // left won → replace right
                               : QStringLiteral("left");   // right won → replace left
        }
    }

    m_currency = qMax(0, m_currency + delta);

    m_lastResult = QVariantMap {
        { "outcome",         outcome         },
        { "playerCorrect",   playerCorrect   },
        { "isCouple",        cr.isCouple     },
        { "currencyDelta",   delta           },
        { "leftWins",        leftActuallyWins },
        { "rightWins",       !leftActuallyWins &&
                              cr.outcome == ComparisonEngine::CompareResult::Outcome::RightWins },
        { "powerResult",     cr.powerAxisStr()     },
        { "archetypeResult", cr.archetypeAxisStr() },
        { "elementResult",   cr.elementAxisStr()   },
        { "winnerSide",      m_lastWinnerSide      },
        { "roundsThisLevel", m_roundsThisLevel     },
        { "roundsToAdvance", roundsToAdvance()     },
    };

    emit currencyChanged();
    emit lastResultChanged();
    emit seenCountChanged();
    setState(QStringLiteral("result"));
}

// ── Next round ────────────────────────────────────────────────────────────────

void GameSession::nextRound() {
    if (m_state != QStringLiteral("result")) return;

    // Check level advance first (so the new pair is drawn from the right pool)
    checkLevelAdvance();

    // Then check end conditions
    if (m_currency <= 0) {
        setState(QStringLiteral("gameover"));
        return;
    }
    if (m_masteryJustUnlocked) {
        m_masteryJustUnlocked = false;
        setState(QStringLiteral("mastery_unlock"));
        return;
    }

    advancePairAfterResult();
    setState(QStringLiteral("playing"));
}

void GameSession::advancePairAfterResult() {
    if (m_lastWinnerSide == QStringLiteral("left")) {
        // Right card won — replace left
        const Card keepCard = Card::fromVariantMap(m_rightCard);
        const Card newCard  = m_pairSelector->selectReplacement(keepCard);
        m_pairSelector->markSeen(newCard.id);
        setLeftCard(newCard);
        emit leftCardReplaced();

    } else if (m_lastWinnerSide == QStringLiteral("right")) {
        // Left card won — replace right
        const Card keepCard = Card::fromVariantMap(m_leftCard);
        const Card newCard  = m_pairSelector->selectReplacement(keepCard);
        m_pairSelector->markSeen(newCard.id);
        setRightCard(newCard);
        emit rightCardReplaced();

    } else {
        // Both replaced (pass, couple, or tied)
        const auto [l, r] = m_pairSelector->selectPair();
        m_pairSelector->markSeen(l, r);
        setCards(l, r);
        emit bothCardsReplaced();
    }
}

void GameSession::checkLevelAdvance() {
    if (m_currentLevel >= m_levelConfig.maxLevel()) return;

    const LevelData& lvl = m_levelConfig.level(m_currentLevel);
    if (lvl.roundsToAdvance < 0)                          return;  // -1 = never advance
    if (m_roundsThisLevel < lvl.roundsToAdvance)          return;  // not yet

    const int prevLevel = m_currentLevel;
    m_currentLevel++;
    m_roundsThisLevel = 0;   // reset counter for the new level

    emit currentLevelChanged();
    emit roundsThisLevelChanged();
    qDebug() << "GameSession: advanced from level" << prevLevel << "to" << m_currentLevel;

    if (m_currentLevel == m_levelConfig.maxLevel())
        m_masteryJustUnlocked = true;

    m_pairSelector->buildPoolForLevel(m_currentLevel);
}

// ── New game ──────────────────────────────────────────────────────────────────

void GameSession::newGame() {
    m_currency            = k_startingCurrency;
    m_currentLevel        = 1;
    m_roundsThisLevel     = 0;
    m_totalRounds         = 0;
    m_masteryJustUnlocked = false;
    m_lastWinnerSide      = QStringLiteral("both");

    m_pairSelector->buildPoolForLevel(1);
    const auto [l, r] = m_pairSelector->selectPair();
    m_pairSelector->markSeen(l, r);
    setCards(l, r);

    emit currencyChanged();
    emit currentLevelChanged();
    emit roundsThisLevelChanged();
    emit totalRoundsChanged();
    emit seenCountChanged();
    emit bothCardsReplaced();
    setState(QStringLiteral("playing"));
}
