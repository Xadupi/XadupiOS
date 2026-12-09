// Horloge de bureau XadupiOS : console de labo, couleur d'accent du thème.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    property date now: new Date()
    readonly property color accent: Kirigami.Theme.focusColor
    readonly property color dim: Qt.rgba(accent.r, accent.g, accent.b, 0.45)
    readonly property color text: Kirigami.Theme.textColor
    // thème Moderne (police Inter) : carte arrondie translucide, police du système ; sinon console de labo
    readonly property bool moderne: Kirigami.Theme.defaultFont.family.indexOf("JetBrains") < 0
    readonly property string mono: moderne ? Kirigami.Theme.defaultFont.family : "JetBrains Mono"

    Timer { interval: 1000; running: true; repeat: true; triggeredOnStart: true
            onTriggered: root.now = new Date() }

    fullRepresentation: Item {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 16
        Layout.minimumHeight: Kirigami.Units.gridUnit * 8
        Layout.preferredWidth: Kirigami.Units.gridUnit * 22
        Layout.preferredHeight: Kirigami.Units.gridUnit * 10

        // cadre biseauté + fond sombre translucide
        Canvas {
            id: frame
            anchors.fill: parent
            property color c: root.accent
            onCChanged: requestPaint()
            property bool m: root.moderne; onMChanged: requestPaint()
            onWidthChanged: requestPaint(); onHeightChanged: requestPaint()
            onPaint: {
                var g = getContext("2d"), w = width, h = height, b = 14
                if (root.moderne) {   // carte arrondie translucide, liseré discret
                    var r = 18; g.reset(); g.beginPath()
                    g.moveTo(r, 0.5); g.arcTo(w - 0.5, 0.5, w - 0.5, h - 0.5, r); g.arcTo(w - 0.5, h - 0.5, 0.5, h - 0.5, r)
                    g.arcTo(0.5, h - 0.5, 0.5, 0.5, r); g.arcTo(0.5, 0.5, w - 0.5, 0.5, r); g.closePath()
                    var bg = Kirigami.Theme.backgroundColor, t = Kirigami.Theme.textColor
                    g.fillStyle = Qt.rgba(bg.r, bg.g, bg.b, 0.55); g.fill()
                    g.lineWidth = 1; g.strokeStyle = Qt.rgba(t.r, t.g, t.b, 0.14); g.stroke()
                    return
                }
                g.reset()
                g.beginPath()
                g.moveTo(b, 1); g.lineTo(w - 1, 1); g.lineTo(w - 1, h - b)
                g.lineTo(w - b, h - 1); g.lineTo(1, h - 1); g.lineTo(1, b); g.closePath()
                g.fillStyle = Qt.rgba(0.05, 0.05, 0.045, 0.72); g.fill()
                g.lineWidth = 1.5; g.strokeStyle = c; g.stroke()
                // titre dans la bordure
                g.fillStyle = Qt.rgba(0.05, 0.05, 0.045, 1)
                g.fillRect(22, 0, 70, 3)
            }
        }
        Text {
            x: root.moderne ? 18 : 26; y: root.moderne ? 10 : -height / 2 + 1
            text: root.moderne ? "Horloge" : " CLOCK "
            color: root.accent; font.family: root.mono; font.pixelSize: 12; font.bold: true
        }
        Text {
            anchors { right: parent.right; rightMargin: 14; top: parent.top; topMargin: 8 }
            text: "● SYNC"; visible: !root.moderne
            color: root.dim; font.family: root.mono; font.pixelSize: 10
        }

        ColumnLayout {
            anchors { fill: parent; margins: 18; topMargin: 16 }
            spacing: 2
            RowLayout {
                spacing: 6
                Text {
                    id: hm
                    text: Qt.locale().toString(root.now, "HH:mm")
                    color: root.accent; font.family: root.mono; font.bold: true
                    font.pixelSize: Math.max(32, parent.parent.height * 0.42)
                    style: Text.Outline; styleColor: Qt.rgba(root.accent.r, root.accent.g, root.accent.b, 0.18)
                }
                Text {
                    Layout.alignment: Qt.AlignBottom; Layout.bottomMargin: hm.font.pixelSize * 0.16
                    text: Qt.locale().toString(root.now, "ss")
                    color: root.dim; font.family: root.mono; font.pixelSize: hm.font.pixelSize * 0.38
                }
            }
            Text {
                text: Qt.locale().toString(root.now, "dddd d MMMM yyyy").toUpperCase()
                color: root.text; font.family: root.mono; font.pixelSize: Math.max(11, hm.font.pixelSize * 0.2)
                font.letterSpacing: 1.5
            }
            Item { Layout.fillHeight: true }
            Row {
                spacing: 0
                Text { text: root.moderne ? "Semaine " + weekNumber(root.now) + "  ·  jour " + dayOfYear(root.now) : "> week " + weekNumber(root.now) + "  ·  day " + dayOfYear(root.now)
                       color: root.dim; font.family: root.mono; font.pixelSize: 11 }
                Text { visible: !root.moderne; text: root.now.getSeconds() % 2 ? "█" : " "
                       color: root.accent; font.family: root.mono; font.pixelSize: 11 }
            }
        }
    }

    function dayOfYear(d) {
        return Math.floor((d - new Date(d.getFullYear(), 0, 0)) / 86400000)
    }
    function weekNumber(d) {   // ISO 8601
        var t = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()))
        var n = t.getUTCDay() || 7; t.setUTCDate(t.getUTCDate() + 4 - n)
        return Math.ceil(((t - new Date(Date.UTC(t.getUTCFullYear(), 0, 1))) / 86400000 + 1) / 7)
    }
}
