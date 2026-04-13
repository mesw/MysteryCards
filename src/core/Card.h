#pragma once
#include <QString>
#include <QVariantMap>

struct Card {
    QString id;
    QString power;
    QString archetype;
    QString element;
    QString gender;
    QString coupleId;

    bool isValid() const { return !id.isEmpty(); }

    QVariantMap toVariantMap() const {
        return {
            { "id",        id        },
            { "power",     power     },
            { "archetype", archetype },
            { "element",   element   },
            { "gender",    gender    },
            { "coupleId",  coupleId  }
        };
    }

    static Card fromVariantMap(const QVariantMap& m) {
        Card c;
        c.id        = m.value("id").toString();
        c.power     = m.value("power").toString();
        c.archetype = m.value("archetype").toString();
        c.element   = m.value("element").toString();
        c.gender    = m.value("gender").toString();
        c.coupleId  = m.value("coupleId").toString();
        return c;
    }
};
