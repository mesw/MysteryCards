#include "CardDeck.h"
#include <QFile>
#include <QTextStream>
#include <QDebug>

// ── CSV parser ────────────────────────────────────────────────────────────────
// Handles fields quoted with double-quotes and embedded commas/newlines.
QStringList CardDeck::parseCSVLine(const QString& line) {
    QStringList fields;
    QString     current;
    bool        inQuotes = false;

    for (int i = 0; i < line.length(); ++i) {
        const QChar ch = line[i];

        if (ch == QLatin1Char('"')) {
            if (inQuotes && i + 1 < line.length() && line[i + 1] == QLatin1Char('"')) {
                current += QLatin1Char('"');   // escaped ""
                ++i;
            } else {
                inQuotes = !inQuotes;
            }
        } else if (ch == QLatin1Char(',') && !inQuotes) {
            fields << current;
            current.clear();
        } else {
            current += ch;
        }
    }
    fields << current;
    return fields;
}

// ── Load ──────────────────────────────────────────────────────────────────────
bool CardDeck::loadFromResource(const QString& path) {
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly | QIODevice::Text)) {
        qWarning() << "CardDeck: cannot open" << path;
        return false;
    }

    QTextStream stream(&file);
    stream.setEncoding(QStringConverter::Utf8);

    // Header: id,power,archetype,element,gender,couple_id,prompt
    const QString header = stream.readLine();
    const QStringList cols = header.split(QLatin1Char(','));

    // Column indices (defensive — find by name)
    const int iId        = cols.indexOf("id");
    const int iPower     = cols.indexOf("power");
    const int iArchetype = cols.indexOf("archetype");
    const int iElement   = cols.indexOf("element");
    const int iGender    = cols.indexOf("gender");
    const int iCouple    = cols.indexOf("couple_id");
    // prompt column deliberately skipped — not needed at runtime

    if (iId < 0 || iPower < 0 || iArchetype < 0 || iElement < 0) {
        qWarning() << "CardDeck: unexpected CSV header:" << header;
        return false;
    }

    int lineNo = 1;
    while (!stream.atEnd()) {
        ++lineNo;
        const QString line = stream.readLine().trimmed();
        if (line.isEmpty()) continue;

        const QStringList f = parseCSVLine(line);
        if (f.size() <= iId) continue;

        Card c;
        c.id        = f.value(iId).trimmed();
        c.power     = f.value(iPower).trimmed();
        c.archetype = f.value(iArchetype).trimmed();
        c.element   = f.value(iElement).trimmed();
        c.gender    = f.value(iGender).trimmed();
        c.coupleId  = (iCouple >= 0) ? f.value(iCouple).trimmed() : QString();

        if (!c.isValid()) continue;

        m_idIndex[c.id] = m_cards.size();
        m_cards << c;
    }

    qDebug() << "CardDeck: loaded" << m_cards.size() << "cards";
    return !m_cards.isEmpty();
}

// ── Lookups ───────────────────────────────────────────────────────────────────
const Card* CardDeck::findById(const QString& id) const {
    auto it = m_idIndex.constFind(id);
    if (it == m_idIndex.constEnd()) return nullptr;
    return &m_cards[it.value()];
}

QVector<Card> CardDeck::cardsForLevel(int level, const LevelConfig& config) const {
    const LevelData& lvl = config.level(level);
    if (!lvl.level) return m_cards;   // invalid level → return all

    QVector<Card> result;
    result.reserve(m_cards.size());

    for (const Card& c : m_cards) {
        bool match = true;

        // Must satisfy every fixed constraint
        if (lvl.fixed.contains("power")     && c.power     != lvl.fixed["power"].toString())     match = false;
        if (lvl.fixed.contains("archetype") && c.archetype != lvl.fixed["archetype"].toString()) match = false;
        if (lvl.fixed.contains("element")   && c.element   != lvl.fixed["element"].toString())   match = false;

        if (match) result << c;
    }

    return result;
}
