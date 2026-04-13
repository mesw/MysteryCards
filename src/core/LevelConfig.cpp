#include "LevelConfig.h"
#include <QFile>
#include <QJsonDocument>
#include <QJsonObject>
#include <QJsonArray>
#include <QDebug>

bool LevelConfig::loadFromResource(const QString& path) {
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly)) {
        qWarning() << "LevelConfig: cannot open" << path;
        return false;
    }

    QJsonParseError err;
    const QJsonDocument doc = QJsonDocument::fromJson(file.readAll(), &err);
    if (err.error != QJsonParseError::NoError) {
        qWarning() << "LevelConfig: JSON parse error:" << err.errorString();
        return false;
    }

    const QJsonObject root    = doc.object();
    const QJsonObject levels  = root["levels"].toObject();

    for (auto it = levels.constBegin(); it != levels.constEnd(); ++it) {
        const int          n   = it.key().toInt();
        const QJsonObject  obj = it.value().toObject();

        LevelData d;
        d.level       = n;
        d.axesVarying = obj["axes_varying"].toInt();
        d.earn        = obj["earn"].toInt(10);
        d.lose        = obj["lose"].toInt(5);
        d.passWrong   = obj["pass_wrong"].toInt(15);
        d.coupleBonus = obj["couple_bonus"].toInt(30);
        d.roundsToAdvance = obj["rounds_to_advance"].toInt(-1);
        d.label       = obj["label"].toString();

        const QJsonObject fixedObj = obj["fixed"].toObject();
        for (auto fi = fixedObj.constBegin(); fi != fixedObj.constEnd(); ++fi)
            d.fixed[fi.key()] = fi.value().toString();

        const QJsonArray varyingArr = obj["varying"].toArray();
        for (const auto& v : varyingArr)
            d.varying << v.toString();

        m_levels[n] = d;
    }

    qDebug() << "LevelConfig: loaded" << m_levels.size() << "levels";
    return true;
}

const LevelData& LevelConfig::level(int n) const {
    auto it = m_levels.constFind(n);
    if (it == m_levels.constEnd()) {
        qWarning() << "LevelConfig: level" << n << "not found";
        return m_invalid;
    }
    return it.value();
}
