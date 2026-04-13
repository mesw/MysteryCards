import QtQuick
import QtQuick.Controls.Basic
import MysteryCards

Item {
    anchors.fill: parent

    // Particle-style ambient glow rectangles
    Repeater {
        model: 6
        Rectangle {
            readonly property real angle: index * 60 * Math.PI / 180
            x: parent.width  / 2 + Math.cos(angle) * parent.width  * 0.35 - width  / 2
            y: parent.height / 2 + Math.sin(angle) * parent.height * 0.30 - height / 2
            width:   40 + index * 12
            height:  width
            radius:  width / 2
            color:   "transparent"
            border {
                color: [Colors.crimson, Colors.purple, Colors.amber,
                        Colors.water,   Colors.win,    Colors.gold][index]
                width: 1
            }
            opacity: 0.18
        }
    }

    Column {
        anchors.centerIn: parent
        spacing: 22
        width: Math.min(parent.width * 0.82, 380)

        // Trophy glyph
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text:  "✦"
            color: Colors.gold
            font.pixelSize: 56

            SequentialAnimation on opacity {
                loops: Animation.Infinite
                NumberAnimation { to: 0.4; duration: 900; easing.type: Easing.InOutSine }
                NumberAnimation { to: 1.0; duration: 900; easing.type: Easing.InOutSine }
            }
        }

        // Headline
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text:  "MASTERY"
            color: Colors.gold
            font { pixelSize: 34; bold: true; letterSpacing: 5 }
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            width: parent.width
            wrapMode: Text.WordWrap
            horizontalAlignment: Text.AlignHCenter
            text:  "You have reached all three axes.\nThe full deck is now open."
            color: Colors.textDim
            font { pixelSize: 13; italic: true; letterSpacing: 1 }
            lineHeight: 1.5
        }

        // Stats
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            width: parent.width
            height: statsCol.implicitHeight + 28
            color:  Colors.surface
            border { color: Colors.gold; width: 1 }
            radius: 6

            Column {
                id: statsCol
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: 14 }
                spacing: 10

                StatRow { label: "ROUNDS PLAYED"; value: game.totalRounds  }
                StatRow { label: "COINS";          value: game.currency     }
                StatRow { label: "CARDS SEEN";     value: game.seenCount + " / " + game.totalCards }
            }
        }

        // Continue button
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            width:  220; height: 48
            color:  Colors.amberDim
            border { color: Colors.amber; width: 1 }
            radius: 5

            Text {
                anchors.centerIn: parent
                text:  "CONTINUE PLAYING"
                color: Colors.amber
                font { pixelSize: 14; bold: true; letterSpacing: 3 }
            }

            Rectangle { anchors.fill: parent; color: Colors.amber; opacity: 0; id: h1 }
            HoverHandler { onHoveredChanged: h1.opacity = hovered ? 0.08 : 0 }
            // Simply go back to playing — game.state will transition to "playing"
            TapHandler { onTapped: game.nextRound() }
        }
    }

    // Stat row component (same as GameOverScreen — could share, keep independent for simplicity)
    component StatRow: Item {
        property string label: ""
        property var    value: ""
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
            color: Colors.gold
            font { pixelSize: 13; bold: true }
        }
    }
}
