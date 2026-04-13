import QtQuick
import QtQuick.Controls.Basic
import MysteryCards

Item {
    anchors.fill: parent

    Column {
        anchors.centerIn: parent
        spacing: 24
        width: Math.min(parent.width * 0.82, 360)

        // Skull glyph
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text:  "☠"
            color: Colors.lose
            font.pixelSize: 64
        }

        // Headline
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text:  "OUT OF COINS"
            color: Colors.lose
            font { pixelSize: 28; bold: true; letterSpacing: 3 }
        }

        // Score + highscore
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            width: parent.width
            height: scoreCol.implicitHeight + 28
            color:  Colors.surface
            border { color: game.newBest ? Colors.gold : Colors.border; width: 1 }
            radius: 6

            Column {
                id: scoreCol
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: 14 }
                spacing: 10

                // New best banner
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    visible: game.newBest
                    text:  "NEW BEST"
                    color: Colors.gold
                    font { pixelSize: 11; bold: true; letterSpacing: 3 }
                }

                StatRow { label: "SCORE";  value: game.totalEarned + " pts"; highlight: true }
                StatRow { label: "ROUNDS"; value: game.totalRounds }
                StatRow { label: "LEVEL";  value: "L" + game.currentLevel }

                Rectangle { width: parent.width; height: 1; color: Colors.border }

                StatRow {
                    label: "BEST"
                    value: {
                        const e = game.highScore.earned || 0
                        return e > 0 ? (e + " pts · " + (game.highScore.rounds || 0) + " rds") : "—"
                    }
                }
            }
        }

        // Play again
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            width: 200; height: 46
            color:  Colors.crimsonDim
            border { color: Colors.crimson; width: 1 }
            radius: 5

            Text {
                anchors.centerIn: parent
                text:  "PLAY AGAIN"
                color: Colors.crimson
                font { pixelSize: 15; bold: true; letterSpacing: 3 }
            }

            Rectangle { anchors.fill: parent; color: Colors.crimson; opacity: 0; id: h1 }
            HoverHandler { onHoveredChanged: h1.opacity = hovered ? 0.08 : 0 }
            TapHandler  { onTapped: game.newGame() }
        }
    }

    // Stat row component
    component StatRow: Item {
        property string label:     ""
        property var    value:     ""
        property bool   highlight: false
        height: 22
        anchors { left: parent ? parent.left : undefined; right: parent ? parent.right : undefined }
        Text {
            anchors { left: parent.left; verticalCenter: parent.verticalCenter }
            text:  label
            color: Colors.textMuted
            font { pixelSize: 11; letterSpacing: 1.5 }
        }
        Text {
            anchors { right: parent.right; verticalCenter: parent.verticalCenter }
            text:  value
            color: highlight ? Colors.gold : Colors.textPrimary
            font { pixelSize: 13; bold: true }
        }
    }
}
