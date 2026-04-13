import QtQuick
import MysteryCards

// Semi-transparent overlay shown when game.state === "result".
// Cards remain faintly visible behind it.
Item {
    id: root
    anchors.fill: parent

    visible: game.state === "result"

    // ── Dim background ────────────────────────────────────────────────────────
    Rectangle {
        anchors.fill: parent
        color:   Colors.bg
        opacity: 0.82
    }

    // ── Result panel ──────────────────────────────────────────────────────────
    Rectangle {
        id: panel
        anchors.centerIn: parent
        width:   Math.min(parent.width  * 0.88, 400)
        height:  contentCol.implicitHeight + 40
        color:   Colors.surface
        border {
            color: panelBorderColor()
            width: 1
        }
        radius: 6

        function panelBorderColor() {
            const o = game.lastResult.outcome || ""
            if (o === "couple_win")  return Colors.couple
            if (o === "win")         return Colors.win
            if (o === "lose" || o === "couple_miss" || o === "wrong_pass")
                                     return Colors.lose
            return Colors.border
        }

        // Fade + rise in
        opacity:  0
        y:        parent.height * 0.5 + 12
        Component.onCompleted: {
            panelFade.start()
            panelRise.start()
        }
        NumberAnimation { id: panelFade; target: panel; property: "opacity"; to: 1; duration: 220; easing.type: Easing.OutQuad }
        NumberAnimation { id: panelRise; target: panel; property: "y";       to: parent.height * 0.5 - panel.height * 0.5; duration: 220; easing.type: Easing.OutQuad }

        Column {
            id: contentCol
            anchors { left: parent.left; right: parent.right; top: parent.top; margins: 20 }
            spacing: 14

            // ── Outcome headline ─────────────────────────────────────────────
            Text {
                width: parent.width
                horizontalAlignment: Text.AlignHCenter
                text:  outcomeLabel()
                color: outcomeColor()
                font { pixelSize: 26; bold: true; letterSpacing: 2 }

                function outcomeLabel() {
                    switch (game.lastResult.outcome) {
                        case "win":        return "✓  CORRECT"
                        case "lose":       return "✗  WRONG"
                        case "couple_win": return "✦  COUPLE FOUND"
                        case "couple_miss":return "✗  MISSED COUPLE"
                        case "wrong_pass": return "✗  NOT A COUPLE"
                        case "tied":       return "—  UNDECIDED"
                        default:           return "—"
                    }
                }

                function outcomeColor() {
                    switch (game.lastResult.outcome) {
                        case "win":
                        case "couple_win": return Colors.win
                        default:           return Colors.lose
                    }
                }
            }

            // ── Currency delta ────────────────────────────────────────────────
            Text {
                width: parent.width
                horizontalAlignment: Text.AlignHCenter
                text: {
                    const d = game.lastResult.currencyDelta || 0
                    return (d >= 0 ? "+" : "") + d + " coins"
                }
                color: (game.lastResult.currencyDelta || 0) >= 0 ? Colors.gold : Colors.lose
                font { pixelSize: 18; bold: true }
            }

            // ── Divider ───────────────────────────────────────────────────────
            Rectangle { width: parent.width; height: 1; color: Colors.border }

            // ── Axis breakdown ────────────────────────────────────────────────
            Row {
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: 20

                AxisChip { axis: "POWER";     result: game.lastResult.powerResult     || "tie" }
                AxisChip { axis: "ARCHETYPE"; result: game.lastResult.archetypeResult || "tie" }
                AxisChip { axis: "ELEMENT";   result: game.lastResult.elementResult   || "tie" }
            }

            // ── Who actually won ──────────────────────────────────────────────
            Text {
                width:               parent.width
                horizontalAlignment: Text.AlignHCenter
                visible:             !game.lastResult.isCouple
                text: {
                    if (game.lastResult.leftWins)  return "LEFT card wins"
                    if (game.lastResult.rightWins) return "RIGHT card wins"
                    return "No winner"
                }
                color: Colors.textDim
                font { pixelSize: 12; letterSpacing: 1 }
            }

            // ── Couple note ───────────────────────────────────────────────────
            Text {
                width:               parent.width
                horizontalAlignment: Text.AlignHCenter
                visible:             game.lastResult.isCouple === true
                text:  "These two cards are a matched pair"
                color: Colors.couple
                font { pixelSize: 12; letterSpacing: 1; italic: true }
            }

            // ── Divider ───────────────────────────────────────────────────────
            Rectangle { width: parent.width; height: 1; color: Colors.border }

            // ── Next round button ─────────────────────────────────────────────
            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter
                width:  160; height: 40
                color:  Colors.surfaceHigh
                border { color: Colors.amber; width: 1 }
                radius: 4

                Text {
                    anchors.centerIn: parent
                    text:  nextButtonLabel()
                    color: Colors.amber
                    font { pixelSize: 13; bold: true; letterSpacing: 2 }

                    function nextButtonLabel() {
                        if (game.currency <= 0)         return "GAME OVER"
                        if (game.currentLevel >= 7 &&
                            game.lastResult.outcome === "win") return "CONTINUE"
                        return "NEXT ROUND"
                    }
                }

                // Hover glow
                Rectangle { anchors.fill: parent; color: Colors.amber; opacity: 0; id: btnHover }
                HoverHandler { onHoveredChanged: btnHover.opacity = hovered ? 0.08 : 0 }
                TapHandler  { onTapped: game.nextRound() }
            }

            Item { height: 0 }  // bottom padding
        }
    }

    // ── Inline component: axis chip ───────────────────────────────────────────
    component AxisChip: Column {
        property string axis:   ""
        property string result: "tie"   // "win" | "lose" | "tie"

        spacing: 4

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text:  resultGlyph()
            color: Colors.axisColor(result)
            font { pixelSize: 18; bold: true }

            function resultGlyph() {
                switch (result) {
                    case "win":  return "W"
                    case "lose": return "L"
                    default:     return "="
                }
            }
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text:  axis
            color: Colors.textMuted
            font { pixelSize: 9; letterSpacing: 1.5 }
        }
    }
}
