#include <QGuiApplication>
#include <QQmlApplicationEngine>
#include <QQmlContext>
#include <QDebug>
#include "core/GameSession.h"

int main(int argc, char* argv[]) {
    QGuiApplication app(argc, argv);
    app.setOrganizationName(QStringLiteral("MysteryCards"));
    app.setApplicationName(QStringLiteral("MysteryCards"));
    app.setApplicationVersion(QStringLiteral("0.1"));

    // ── Game session ──────────────────────────────────────────────────────────
    GameSession session;
    if (!session.initialize()) {
        qCritical() << "Failed to initialize game session";
        return 1;
    }

    // ── QML engine ────────────────────────────────────────────────────────────
    QQmlApplicationEngine engine;

    // Expose session to all QML files as "game"
    engine.rootContext()->setContextProperty(QStringLiteral("game"), &session);

    // Load the root QML file from the compiled module
    engine.loadFromModule(QStringLiteral("MysteryCards"), QStringLiteral("Main"));

    if (engine.rootObjects().isEmpty()) {
        qCritical() << "Failed to load QML";
        return 1;
    }

    return app.exec();
}
