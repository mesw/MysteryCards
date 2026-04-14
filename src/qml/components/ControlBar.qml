import QtQuick
import MysteryCards

// Three-button action bar at the bottom of the screen.
// Pick Left/Top (crimson) — Skip (amber) — Pick Right/Bottom (purple)
Item {
    id: root

    property bool isLandscape: true   // set by GameScreen
    readonly property bool interactive: game.state === "playing"

    // ── Top border ────────────────────────────────────────────────────────────
    Rectangle {
        anchors { top: parent.top; left: parent.left; right: parent.right }
        height: 1
        color:  Colors.border
    }

    Row {
        anchors.fill: parent
        spacing: 0

        // ── PICK LEFT ─────────────────────────────────────────────────────────
        ActionButton {
            width:        parent.width * 0.40
            height:       parent.height
            label:        root.isLandscape ? "PICK LEFT" : "PICK TOP"
            accentColor:  Colors.crimson
            dimColor:     Colors.crimsonDim
            enabled:      root.interactive
            onTriggered:  game.pickLeft()

            // Left accent bar
            sideBarSide: "left"
        }

        // ── SKIP ──────────────────────────────────────────────────────────────
        ActionButton {
            width:       parent.width * 0.20
            height:      parent.height
            label:       "SKIP"
            accentColor: Colors.amber
            dimColor:    Colors.amberDim
            enabled:     root.interactive
            onTriggered: game.pass()

            // Amber border all around (distinct shape language)
            allBorder: true
        }

        // ── PICK RIGHT ────────────────────────────────────────────────────────
        ActionButton {
            width:       parent.width * 0.40
            height:      parent.height
            label:       root.isLandscape ? "PICK RIGHT" : "PICK BOTTOM"
            accentColor: Colors.purple
            dimColor:    Colors.purpleDim
            enabled:     root.interactive
            onTriggered: game.pickRight()

            sideBarSide: "right"
        }
    }

    // ── Reusable button component ─────────────────────────────────────────────
    component ActionButton: Item {
        id: btn

        property string label:       ""
        property color  accentColor: "white"
        property color  dimColor:    "#0e0e1a"
        property bool   enabled:     true
        property string sideBarSide: ""    // "left" | "right" | ""
        property bool   allBorder:   false

        signal triggered

        opacity: enabled ? 1.0 : 0.35

        // Background
        Rectangle {
            id: bg
            anchors.fill: parent
            color:        btn.dimColor

            // All-border variant (Skip button)
            border.color: btn.allBorder ? btn.accentColor : "transparent"
            border.width: btn.allBorder ? 1 : 0
        }

        // Left-side accent bar
        Rectangle {
            visible: btn.sideBarSide === "left"
            anchors { left: parent.left; top: parent.top; bottom: parent.bottom }
            width:  3
            color:  btn.accentColor
        }

        // Right-side accent bar
        Rectangle {
            visible: btn.sideBarSide === "right"
            anchors { right: parent.right; top: parent.top; bottom: parent.bottom }
            width:  3
            color:  btn.accentColor
        }

        // Label
        Text {
            anchors.centerIn: parent
            text:             btn.label
            color:            btn.accentColor
            font {
                pixelSize:   Math.max(10, btn.height * 0.28)
                bold:        true
                letterSpacing: 2
            }
        }

        // Hover + press feedback
        Rectangle {
            id: hoverOverlay
            anchors.fill: parent
            color:        btn.accentColor
            opacity:      0
        }

        HoverHandler {
            id: hover
            onHoveredChanged: hoverOverlay.opacity = hovered ? 0.07 : 0
        }

        TapHandler {
            enabled: btn.enabled
            onTapped: {
                pressAnim.restart()
                btn.triggered()
            }
        }

        NumberAnimation {
            id: pressAnim
            target:   btn
            property: "scale"
            from: 0.96; to: 1.0
            duration: 180
            easing.type: Easing.OutBack
        }
    }
}
