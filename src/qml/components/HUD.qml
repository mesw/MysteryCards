import QtQuick
import MysteryCards

// Top bar: large currency counter (left) + level tag (right)
Item {
    id: root

    // ── Currency ──────────────────────────────────────────────────────────────
    Item {
        id: currencyBlock
        anchors { left: parent.left; verticalCenter: parent.verticalCenter; leftMargin: 16 }
        width:  currencyText.width + 32
        height: parent.height

        // Subtle glow behind the number
        Rectangle {
            anchors.centerIn: currencyText
            width:  currencyText.width  + 16
            height: currencyText.height + 6
            color:  "transparent"
            border.color: Colors.gold
            border.width: 1
            opacity: 0.25
            radius: 3
        }

        Text {
            id: currencyText
            anchors.centerIn: parent
            text:  game.currency
            color: Colors.gold
            font {
                pixelSize:   Math.max(18, root.height * 0.52)
                bold:        true
                letterSpacing: 1
            }

            // Pop animation on currency change
            NumberAnimation on scale {
                id: currencyPop
                from: 1.25; to: 1.0
                duration: 280
                easing.type: Easing.OutBack
                running: false
            }
        }

        Text {
            anchors { top: currencyText.bottom; horizontalCenter: currencyText.horizontalCenter }
            text:  "COINS"
            color: Colors.textMuted
            font { pixelSize: Math.max(7, root.height * 0.18); letterSpacing: 2 }
        }

        Connections {
            target: game
            function onCurrencyChanged() { currencyPop.restart() }
        }
    }

    // ── Seen counter (centre) ─────────────────────────────────────────────────
    Column {
        anchors.centerIn: parent
        spacing: 2

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text:  game.seenCount + " / " + game.totalCards
            color: Colors.textMuted
            font { pixelSize: Math.max(8, root.height * 0.2); letterSpacing: 1 }
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text:  "SEEN"
            color: Colors.textMuted
            font { pixelSize: Math.max(7, root.height * 0.16); letterSpacing: 2 }
        }
    }

    // ── Level ─────────────────────────────────────────────────────────────────
    Item {
        anchors { right: parent.right; verticalCenter: parent.verticalCenter; rightMargin: 16 }
        width:  levelText.width + 24
        height: parent.height

        Rectangle {
            anchors.centerIn: levelText
            width:  levelText.width  + 16
            height: levelText.height + 6
            color:  Colors.purpleDim
            border.color: Colors.purple
            border.width: 1
            radius: 3
        }

        Text {
            id: levelText
            anchors.centerIn: parent
            text:  "L" + game.currentLevel
            color: Colors.purple
            font {
                pixelSize:   Math.max(14, root.height * 0.4)
                bold:        true
                letterSpacing: 2
            }
        }

        Text {
            anchors { top: levelText.bottom; horizontalCenter: levelText.horizontalCenter }
            text:  "LEVEL"
            color: Colors.textMuted
            font { pixelSize: Math.max(7, root.height * 0.18); letterSpacing: 2 }
        }
    }

    // ── Thin bottom border ────────────────────────────────────────────────────
    Rectangle {
        anchors { bottom: parent.bottom; left: parent.left; right: parent.right }
        height: 1
        color:  Colors.border
    }
}
