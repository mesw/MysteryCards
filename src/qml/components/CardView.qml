import QtQuick
import MysteryCards

// ─────────────────────────────────────────────────────────────────────────────
// CardView — displays one card.
//
// Placeholder mode (imageReady: false):
//   Dark rectangle with card ID in monospace + trait labels.
//
// Image mode (imageReady: true):
//   Replaces placeholder with a square Image loaded from imagePath.
//   The swap is a one-line change — no other code needs to change.
//
// Call flash() to animate a card replacement.
// ─────────────────────────────────────────────────────────────────────────────

Rectangle {
    id: root

    property var    cardData:   ({})    // QVariantMap from GameSession
    property bool   imageReady: false
    property string imagePath:  ""

    // Aspect ratio is always 1:1 (square) — set width and height externally
    color:        Colors.surface
    border.color: Colors.elementColor(cardData.element || "")
    border.width: 1
    radius:       4

    // ── Flash animation on card replacement ───────────────────────────────────
    function flash() { flashAnim.restart() }

    SequentialAnimation {
        id: flashAnim
        NumberAnimation { target: root; property: "opacity"; to: 0.0; duration: 130; easing.type: Easing.InQuad }
        NumberAnimation { target: root; property: "opacity"; to: 1.0; duration: 200; easing.type: Easing.OutQuad }
    }

    // ── Image mode ────────────────────────────────────────────────────────────
    Image {
        anchors.fill: parent
        source:       root.imagePath
        fillMode:     Image.PreserveAspectCrop
        visible:      root.imageReady
        smooth:       true
    }

    // ── Placeholder mode ──────────────────────────────────────────────────────
    Column {
        anchors {
            fill:    parent
            margins: Math.max(8, root.width * 0.05)
        }
        spacing: root.height * 0.03
        visible: !root.imageReady

        // Card ID — primary identifier, monospace
        Text {
            width: parent.width
            text:  root.cardData.id || "—"
            color: Colors.textPrimary
            font {
                family:    "Courier New, Courier, monospace"
                pixelSize: Math.max(10, root.width * 0.07)
                bold:      true
            }
            elide: Text.ElideRight
        }

        // Divider
        Rectangle {
            width:  parent.width
            height: 1
            color:  Colors.border
        }

        // Trait rows
        TraitLabel { width: parent.width; axis: "POWER";     value: root.cardData.power     || "—"; accentColor: Colors.amber  }
        TraitLabel { width: parent.width; axis: "ARCHETYPE"; value: root.cardData.archetype || "—"; accentColor: Colors.purple }
        TraitLabel {
            width:       parent.width
            axis:        "ELEMENT"
            value:       root.cardData.element || "—"
            accentColor: Colors.elementColor(root.cardData.element || "")
        }

        // Divider
        Rectangle {
            width:  parent.width
            height: 1
            color:  Colors.border
        }

        // Gender — subtle, bottom
        Text {
            text:  (root.cardData.gender || "").toUpperCase()
            color: Colors.textMuted
            font {
                pixelSize:   Math.max(8, root.width * 0.05)
                letterSpacing: 1.5
            }
        }
    }

    // ── Inline component: trait row ───────────────────────────────────────────
    component TraitLabel: Item {
        property string axis:        ""
        property string value:       ""
        property color  accentColor: Colors.textDim

        height: Math.max(14, root.height * 0.1)

        Text {
            anchors { left: parent.left; verticalCenter: parent.verticalCenter }
            text:  axis
            color: Colors.textMuted
            font {
                pixelSize:   Math.max(7, root.width * 0.045)
                letterSpacing: 1
            }
        }
        Text {
            anchors { right: parent.right; verticalCenter: parent.verticalCenter }
            text:  value
            color: accentColor
            font {
                pixelSize: Math.max(8, root.width * 0.055)
                bold:      true
            }
            elide: Text.ElideRight
        }
    }
}
