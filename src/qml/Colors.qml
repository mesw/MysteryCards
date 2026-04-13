pragma Singleton
import QtQuick

// Central colour palette — import MysteryCards and use Colors.xxx anywhere.
QtObject {

    // ── Backgrounds ──────────────────────────────────────────────────────────
    readonly property color bg:          "#06060e"   // deepest background
    readonly property color surface:     "#0e0e1a"   // cards, panels
    readonly property color surfaceHigh: "#141422"   // elevated surfaces
    readonly property color border:      "#1e1e2e"   // subtle dividers

    // ── Text ─────────────────────────────────────────────────────────────────
    readonly property color textPrimary: "#d8d0c0"
    readonly property color textDim:     "#7a7090"
    readonly property color textMuted:   "#3a3a50"

    // ── Action accents ────────────────────────────────────────────────────────
    readonly property color crimson:     "#c0392b"   // pick left
    readonly property color crimsonDim:  "#1a0808"
    readonly property color purple:      "#8e44ad"   // pick right
    readonly property color purpleDim:   "#12081a"
    readonly property color amber:       "#d4a017"   // skip
    readonly property color amberDim:    "#1a1000"
    readonly property color gold:        "#f0a040"   // currency

    // ── Result colours ────────────────────────────────────────────────────────
    readonly property color win:         "#4ade80"
    readonly property color lose:        "#f87171"
    readonly property color couple:      "#f0a040"
    readonly property color tieColor:    "#94a3b8"

    // ── Element colours (card borders / labels) ───────────────────────────────
    readonly property color metal: "#9ca3af"
    readonly property color wood:  "#4ade80"
    readonly property color earth: "#b45309"
    readonly property color water: "#22d3ee"
    readonly property color fire:  "#f97316"

    // Helper: element name → colour
    function elementColor(el) {
        switch (el) {
            case "Metal": return metal
            case "Wood":  return wood
            case "Earth": return earth
            case "Water": return water
            case "Fire":  return fire
            default:      return border
        }
    }

    // Helper: axis result string → colour
    function axisColor(result) {
        switch (result) {
            case "win":  return win
            case "lose": return lose
            default:     return tieColor
        }
    }
}
