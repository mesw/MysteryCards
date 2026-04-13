#pragma once
#include <QMap>
#include <QString>
#include <QStringList>
#include <QVariantMap>

struct LevelData {
    int     level       = 0;
    int     axesVarying = 0;
    int     earn        = 10;
    int     lose        = 5;
    int     passWrong   = 15;
    int     coupleBonus = 30;
    int     roundsToAdvance = -1;  // rounds played at this level before advancing; -1 = never
    QString label;
    QVariantMap fixed;          // e.g. { "power":"Crown", "archetype":"Hero" }
    QStringList varying;        // e.g. ["element"]
};

class LevelConfig {
public:
    bool loadFromResource(const QString& path);

    const LevelData& level(int n) const;
    int  maxLevel()  const { return 7; }
    bool isValid()   const { return !m_levels.isEmpty(); }

private:
    QMap<int, LevelData> m_levels;
    LevelData            m_invalid;   // returned on bad lookups
};
