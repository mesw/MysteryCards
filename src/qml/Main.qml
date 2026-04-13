import QtQuick
import QtQuick.Controls.Basic
import MysteryCards

ApplicationWindow {
    id: window
    visible: true
    title: "Mystery Cards"

    // Sensible desktop default; WASM fills the browser viewport automatically
    width:  800
    height: 600

    color: Colors.bg

    // ── Keyboard shortcuts (desktop / physical keyboard only) ─────────────────
    // Shortcut operates at window level — no focus needed, no mobile keyboard triggered.
    Shortcut {
        sequence:    "Left"
        enabled:     game.state === "playing"
        onActivated: game.pickLeft()
    }
    Shortcut {
        sequence:    "Right"
        enabled:     game.state === "playing"
        onActivated: game.pickRight()
    }
    Shortcut {
        sequence:    "Up"
        enabled:     game.state === "playing"
        onActivated: game.pass()
    }

    // ── Screen router ─────────────────────────────────────────────────────────
    // Watches game.state and swaps the active screen.
    Loader {
        id: screenLoader
        anchors.fill: parent

        // Map game state → QML source
        function sourceForState(s) {
            if (s === "gameover")       return "GameOverScreen.qml"
            if (s === "mastery_unlock") return "MasteryScreen.qml"
            return "GameScreen.qml"
        }

        source: sourceForState(game.state)

        // Fade between screens
        opacity: 1.0
        Behavior on opacity { NumberAnimation { duration: 220 } }

        Connections {
            target: game
            function onStateChanged() {
                screenLoader.opacity = 0
                screenTimer.restart()
            }
        }

        Timer {
            id: screenTimer
            interval: 220
            onTriggered: {
                screenLoader.source = screenLoader.sourceForState(game.state)
                screenLoader.opacity = 1
            }
        }
    }
}
