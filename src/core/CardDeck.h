#pragma once
#include "Card.h"
#include "LevelConfig.h"
#include <QVector>
#include <QHash>

class CardDeck {
public:
    bool loadFromResource(const QString& path);

    const QVector<Card>& allCards()                                           const { return m_cards; }
    const Card*          findById(const QString& id)                          const;
    QVector<Card>        cardsForLevel(int level, const LevelConfig& config)  const;

    int  count()   const { return m_cards.size(); }
    bool isValid() const { return !m_cards.isEmpty(); }

private:
    QVector<Card>        m_cards;
    QHash<QString, int>  m_idIndex;   // id → index in m_cards

    static QStringList parseCSVLine(const QString& line);
};
