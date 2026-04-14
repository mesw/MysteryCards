import QtQuick
import QtQuick.Controls.Basic
import MysteryCards

// ─────────────────────────────────────────────────────────────────────────────
// GameScreen — the main battle screen.
//
// Layout switches between portrait (cards stacked vertically) and
// landscape (cards side by side) based on aspect ratio.
// All sizes are derived from cardSize, which is computed from screen geometry.
// ─────────────────────────────────────────────────────────────────────────────

Item {
    id: root
    anchors.fill: parent

    readonly property bool isLandscape: width > height * 1.2

    // Card size: largest square that fits given the layout
    readonly property real hudHeight:     Math.max(44, root.height * 0.08)
    readonly property real controlHeight: Math.max(54, root.height * 0.10)
    readonly property real cardAreaH:     root.height - hudHeight - controlHeight
    readonly property real cardAreaW:     root.width

    readonly property real cardSize: isLandscape
        ? Math.min(cardAreaW * 0.44, cardAreaH * 0.92)
        : Math.min(cardAreaW * 0.82, cardAreaH * 0.45)

    // ── HUD ───────────────────────────────────────────────────────────────────
    HUD {
        id: hud
        anchors { top: parent.top; left: parent.left; right: parent.right }
        height: root.hudHeight
    }

    // ── Card area ─────────────────────────────────────────────────────────────
    Item {
        id: cardArea
        anchors {
            top:    hud.bottom
            bottom: controlBar.top
            left:   parent.left
            right:  parent.right
        }

        // Progress bar — rounds at this level
        Item {
            id: progressRow
            anchors { top: parent.top; left: parent.left; right: parent.right }
            height: 20

            Rectangle {
                anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: 16 }
                height: 3
                color:  Colors.border
                radius: 2

                Rectangle {
                    width: {
                        const rta = game.roundsToAdvance
                        if (rta <= 0) return parent.width   // mastery — full bar
                        return parent.width * Math.min(1.0, game.roundsThisLevel / rta)
                    }
                    height:  parent.height
                    color:   Colors.purple
                    radius:  2
                    Behavior on width { NumberAnimation { duration: 300; easing.type: Easing.OutCubic } }
                }
            }

            Text {
                anchors { right: parent.right; verticalCenter: parent.verticalCenter; rightMargin: 16 }
                text: {
                    const rta = game.roundsToAdvance
                    if (rta <= 0) return "MASTERY"
                    return game.roundsThisLevel + " / " + rta
                }
                color: Colors.textMuted
                font { pixelSize: 9; letterSpacing: 1.5 }
            }
        }

        // ── Card pair ─────────────────────────────────────────────────────────
        // Cards animate between portrait/landscape positions with Behavior
        Item {
            id: cardPair
            anchors { top: progressRow.bottom; bottom: parent.bottom; left: parent.left; right: parent.right }

            // Computed card positions
            readonly property real cx: cardPair.width  / 2
            readonly property real cy: cardPair.height / 2
            readonly property real gap: root.isLandscape
                ? Math.max(12, root.cardSize * 0.06)
                : Math.max(10, root.cardSize * 0.05)

            readonly property real leftX: root.isLandscape
                ? cx - root.cardSize - gap / 2
                : cx - root.cardSize / 2
            readonly property real rightX: root.isLandscape
                ? cx + gap / 2
                : cx - root.cardSize / 2

            readonly property real topY: root.isLandscape
                ? cy - root.cardSize / 2
                : cy - root.cardSize - gap / 2
            readonly property real bottomY: root.isLandscape
                ? cy - root.cardSize / 2
                : cy + gap / 2

            // ── Left / Top card ───────────────────────────────────────────────
            CardView {
                id: leftCard
                width:    root.cardSize
                height:   root.cardSize
                cardData: game.leftCard

                x: cardPair.leftX
                y: cardPair.topY
                Behavior on x { NumberAnimation { duration: 320; easing.type: Easing.InOutCubic } }
                Behavior on y { NumberAnimation { duration: 320; easing.type: Easing.InOutCubic } }

                // "LEFT" / "TOP" label
                Text {
                    anchors { bottom: parent.top; horizontalCenter: parent.horizontalCenter; bottomMargin: 4 }
                    text:  root.isLandscape ? "LEFT" : "TOP"
                    color: Colors.crimson
                    font { pixelSize: 10; letterSpacing: 2; bold: true }
                }

                Connections {
                    target: game
                    function onLeftCardReplaced()  { leftCard.flash() }
                    function onBothCardsReplaced() { leftCard.flash() }
                }
            }

            // ── Right / Bottom card ───────────────────────────────────────────
            CardView {
                id: rightCard
                width:    root.cardSize
                height:   root.cardSize
                cardData: game.rightCard

                x: cardPair.rightX
                y: cardPair.bottomY
                Behavior on x { NumberAnimation { duration: 320; easing.type: Easing.InOutCubic } }
                Behavior on y { NumberAnimation { duration: 320; easing.type: Easing.InOutCubic } }

                // "RIGHT" / "BOTTOM" label
                Text {
                    anchors { bottom: parent.top; horizontalCenter: parent.horizontalCenter; bottomMargin: 4 }
                    text:  root.isLandscape ? "RIGHT" : "BOTTOM"
                    color: Colors.purple
                    font { pixelSize: 10; letterSpacing: 2; bold: true }
                }

                Connections {
                    target: game
                    function onRightCardReplaced() { rightCard.flash() }
                    function onBothCardsReplaced() { rightCard.flash() }
                }
            }

            // VS badge (centre, visible only while playing)
            Rectangle {
                anchors.centerIn: parent
                width:  32; height: 32
                radius: 16
                color:  Colors.surface
                border { color: Colors.border; width: 1 }
                visible: game.state === "playing"

                Text {
                    anchors.centerIn: parent
                    text:  "VS"
                    color: Colors.textMuted
                    font { pixelSize: 9; bold: true; letterSpacing: 1 }
                }
            }
        }
    }

    // ── Control bar ───────────────────────────────────────────────────────────
    ControlBar {
        id: controlBar
        anchors { bottom: parent.bottom; left: parent.left; right: parent.right }
        height: root.controlHeight
        isLandscape: root.isLandscape
    }

    // ── Result handling — no overlay, just card animations + auto-advance ─────

    // Auto-advance to next round after the result animations finish
    Timer {
        id: resultTimer
        interval: 750
        onTriggered: game.nextRound()
    }

    Connections {
        target: game
        function onStateChanged() {
            if (game.state !== "result") return
            const r = game.lastResult
            if (r.leftWins) {
                leftCard.glow()
                rightCard.shrink()
            } else if (r.rightWins) {
                rightCard.glow()
                leftCard.shrink()
            } else if (r.outcome === "couple_win") {
                leftCard.glow()
                rightCard.glow()
            } else {
                // pass on normal pair, couple_miss, or tied
                leftCard.shrink()
                rightCard.shrink()
            }
            resultTimer.restart()
        }
    }
}
