#pragma once
#include "CardDeck.h"
#include "LevelConfig.h"
#include "ComparisonEngine.h"
#include "PairSelector.h"
#include <QObject>
#include <QVariantMap>

// ─────────────────────────────────────────────────────────────────────────────
// GameSession — owns all mutable game state.
//
// Progression: levels advance by rounds played (picks + passes), never by score.
// Score / currency is lives only: zero → game over.
//
// State machine:
//   "playing"        — awaiting player input
//   "result"         — round resolved, overlay visible
//   "gameover"       — currency hit 0 (shown after result dismissed)
//   "mastery_unlock" — just reached level 7 for the first time this run
// ─────────────────────────────────────────────────────────────────────────────

class GameSession : public QObject {
    Q_OBJECT

    Q_PROPERTY(QVariantMap leftCard         READ leftCard         NOTIFY leftCardChanged)
    Q_PROPERTY(QVariantMap rightCard        READ rightCard        NOTIFY rightCardChanged)
    Q_PROPERTY(int         currency         READ currency         NOTIFY currencyChanged)
    Q_PROPERTY(int         currentLevel     READ currentLevel     NOTIFY currentLevelChanged)
    Q_PROPERTY(int         roundsThisLevel  READ roundsThisLevel  NOTIFY roundsThisLevelChanged)
    Q_PROPERTY(int         roundsToAdvance  READ roundsToAdvance  NOTIFY currentLevelChanged)
    Q_PROPERTY(int         totalRounds      READ totalRounds      NOTIFY totalRoundsChanged)
    Q_PROPERTY(QString     state            READ state            NOTIFY stateChanged)
    Q_PROPERTY(QVariantMap lastResult       READ lastResult       NOTIFY lastResultChanged)
    Q_PROPERTY(int         seenCount        READ seenCount        NOTIFY seenCountChanged)
    Q_PROPERTY(int         totalCards       READ totalCards       CONSTANT)
    Q_PROPERTY(int         totalEarned      READ totalEarned      NOTIFY totalEarnedChanged)
    Q_PROPERTY(QVariantMap highScore        READ highScore        NOTIFY highScoreChanged)
    Q_PROPERTY(bool        newBest          READ newBest          NOTIFY newBestChanged)

public:
    static constexpr int k_startingCurrency = 50;

    explicit GameSession(QObject* parent = nullptr);

    bool initialize();

    // ── Property getters ────────────────────────────────────────────────────
    QVariantMap leftCard()        const { return m_leftCard;        }
    QVariantMap rightCard()       const { return m_rightCard;       }
    int         currency()        const { return m_currency;        }
    int         currentLevel()    const { return m_currentLevel;    }
    int         roundsThisLevel() const { return m_roundsThisLevel; }
    int         roundsToAdvance() const;   // from level config; -1 if mastery
    int         totalRounds()     const { return m_totalRounds;     }
    QString     state()           const { return m_state;           }
    QVariantMap lastResult()      const { return m_lastResult;      }
    int         seenCount()       const;
    int         totalCards()      const { return m_deck.count();    }
    int         totalEarned()     const { return m_totalEarned;     }
    QVariantMap highScore()       const { return m_highScore;       }
    bool        newBest()         const { return m_newBest;         }

    // ── Player actions ──────────────────────────────────────────────────────
    Q_INVOKABLE void pickLeft();
    Q_INVOKABLE void pickRight();
    Q_INVOKABLE void pass();
    Q_INVOKABLE void nextRound();
    Q_INVOKABLE void newGame();

signals:
    void leftCardChanged();
    void rightCardChanged();
    void currencyChanged();
    void currentLevelChanged();
    void roundsThisLevelChanged();
    void totalRoundsChanged();
    void stateChanged();
    void lastResultChanged();
    void seenCountChanged();
    void totalEarnedChanged();
    void highScoreChanged();
    void newBestChanged();

    void leftCardReplaced();
    void rightCardReplaced();
    void bothCardsReplaced();

private:
    void resolve(bool pickedLeft, bool pickedRight, bool passed);
    void advancePairAfterResult();
    void checkLevelAdvance();
    void loadHighScore();
    void checkAndSaveHighScore();
    void setState(const QString& s);
    void setCards(const Card& left, const Card& right);
    void setLeftCard(const Card& c);
    void setRightCard(const Card& c);

    CardDeck      m_deck;
    LevelConfig   m_levelConfig;
    PairSelector* m_pairSelector = nullptr;

    QVariantMap   m_leftCard;
    QVariantMap   m_rightCard;
    QVariantMap   m_lastResult;

    int         m_currency           = k_startingCurrency;
    int         m_currentLevel       = 1;
    int         m_roundsThisLevel    = 0;
    int         m_totalRounds        = 0;
    int         m_totalEarned        = 0;   // sum of all positive deltas this run
    QString     m_state              = QStringLiteral("playing");
    QString     m_lastWinnerSide     = QStringLiteral("both");
    bool        m_masteryJustUnlocked = false;
    QVariantMap m_highScore;
    bool        m_newBest            = false;
};
