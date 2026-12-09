// Moniteur de ressources XadupiOS : console de labo, couleur d'accent du thème.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.ksysguard.sensors as Sensors

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    readonly property color accent: Kirigami.Theme.focusColor
    readonly property color dim: Qt.rgba(accent.r, accent.g, accent.b, 0.45)
    readonly property color text: Kirigami.Theme.textColor
    readonly property color alert: Kirigami.Theme.negativeTextColor
    // thème Moderne (police Inter) : carte arrondie translucide, police du système ; sinon console de labo
    readonly property bool moderne: Kirigami.Theme.defaultFont.family.indexOf("JetBrains") < 0
    readonly property string mono: moderne ? Kirigami.Theme.defaultFont.family : "JetBrains Mono"
    property var hist: []
    property var histDn: []
    property var histUp: []

    Sensors.Sensor { id: cpu;  sensorId: "cpu/all/usage";              updateRateLimit: 1000 }
    Sensors.Sensor { id: ram;  sensorId: "memory/physical/usedPercent"; updateRateLimit: 1000 }
    Sensors.Sensor { id: ramU; sensorId: "memory/physical/used";        updateRateLimit: 2000 }
    Sensors.Sensor { id: ramT; sensorId: "memory/physical/total";       updateRateLimit: 10000 }
    Sensors.Sensor { id: dsk;  sensorId: "disk/all/usedPercent";        updateRateLimit: 5000 }
    Sensors.Sensor { id: tmp;  sensorId: "cpu/all/averageTemperature";  updateRateLimit: 2000 }
    Sensors.Sensor { id: dn;   sensorId: "network/all/download";        updateRateLimit: 1000 }
    Sensors.Sensor { id: up;   sensorId: "network/all/upload";          updateRateLimit: 1000 }
    Sensors.Sensor { id: upt;  sensorId: "os/system/uptime";            updateRateLimit: 30000 }

    Timer {   // historique CPU (60 s)
        interval: 1000; running: true; repeat: true
        onTriggered: {
            var h = root.hist.slice(-59); h.push(cpu.value || 0); root.hist = h
            var d = root.histDn.slice(-59); d.push(dn.value || 0); root.histDn = d
            var u = root.histUp.slice(-59); u.push(up.value || 0); root.histUp = u
        }
    }

    function pct(v) { return (v === undefined || isNaN(v)) ? 0 : Math.max(0, Math.min(100, v)) }
    function bar(v, n) {   // barre en blocs, comme l'écran de veille
        var f = Math.round(pct(v) / 100 * n); return "█".repeat(f) + "·".repeat(n - f)
    }
    function hms(s) {
        s = Math.floor(s || 0); var d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60)
        return (d ? d + "j " : "") + ("0" + h).slice(-2) + ":" + ("0" + m).slice(-2)
    }

    fullRepresentation: Item {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 16
        Layout.minimumHeight: Kirigami.Units.gridUnit * 12
        Layout.preferredWidth: Kirigami.Units.gridUnit * 22
        Layout.preferredHeight: Kirigami.Units.gridUnit * 16

        Canvas {
            anchors.fill: parent
            property color c: root.accent
            onCChanged: requestPaint()
            property bool m: root.moderne; onMChanged: requestPaint(); onWidthChanged: requestPaint(); onHeightChanged: requestPaint()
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
                g.reset(); g.beginPath()
                g.moveTo(b, 1); g.lineTo(w - 1, 1); g.lineTo(w - 1, h - b)
                g.lineTo(w - b, h - 1); g.lineTo(1, h - 1); g.lineTo(1, b); g.closePath()
                g.fillStyle = Qt.rgba(0.05, 0.05, 0.045, 0.72); g.fill()
                g.lineWidth = 1.5; g.strokeStyle = c; g.stroke()
                g.fillStyle = Qt.rgba(0.05, 0.05, 0.045, 1); g.fillRect(22, 0, 112, 3)
            }
        }
        Text { x: root.moderne ? 18 : 26; y: root.moderne ? 10 : -height / 2 + 1; text: root.moderne ? "Ressources" : " RESOURCES "
               color: root.accent; font.family: root.mono; font.pixelSize: 12; font.bold: true }
        Text { anchors { right: parent.right; rightMargin: 14; top: parent.top; topMargin: 8 }
               text: "UP " + root.hms(upt.value); color: root.dim; font.family: root.mono; font.pixelSize: 10 }

        ColumnLayout {
            anchors { fill: parent; margins: 18; topMargin: 22 }
            spacing: 4

            // courbe CPU
            Canvas {
                id: spark
                Layout.fillWidth: true; Layout.preferredHeight: parent.height * 0.2
                property var data: root.hist
                property color c: root.accent
                onDataChanged: requestPaint()
                onPaint: {
                    var g = getContext("2d"), w = width, h = height; g.reset()
                    g.strokeStyle = Qt.rgba(c.r, c.g, c.b, 0.18); g.lineWidth = 1
                    for (var y = 0; y <= 4; y++) { g.beginPath(); g.moveTo(0, y * h / 4); g.lineTo(w, y * h / 4); g.stroke() }
                    if (data.length < 2) return
                    var step = w / 59, x0 = w - (data.length - 1) * step
                    g.beginPath(); g.moveTo(x0, h)
                    for (var i = 0; i < data.length; i++) g.lineTo(x0 + i * step, h - data[i] / 100 * h)
                    g.lineTo(w, h); g.closePath(); g.fillStyle = Qt.rgba(c.r, c.g, c.b, 0.15); g.fill()
                    g.beginPath()
                    for (i = 0; i < data.length; i++) g.lineTo(x0 + i * step, h - data[i] / 100 * h)
                    g.strokeStyle = c; g.lineWidth = 1.5; g.stroke()
                }
            }

            Repeater {
                model: [
                    { l: "CPU ", s: cpu, v: function () { return Math.round(root.pct(cpu.value)) + " %" } },
                    { l: "RAM ", s: ram, v: function () { return ramU.formattedValue.replace(/ /g, "") + "/" + ramT.formattedValue.replace(/ /g, "") } },
                    { l: "DISK", s: dsk, v: function () { return Math.round(root.pct(dsk.value)) + " %" } }
                ]
                delegate: RowLayout {
                    Layout.fillWidth: true; spacing: 8
                    Text { text: modelData.l; color: root.accent; font.family: root.mono; font.pixelSize: 12; font.bold: true }
                    Text {
                        Layout.fillWidth: true; clip: true
                        text: root.bar(modelData.s.value, 22)
                        color: root.pct(modelData.s.value) > 90 ? root.alert : root.accent
                        font.family: root.mono; font.pixelSize: 12
                    }
                    Text { text: modelData.v(); color: root.text; font.family: root.mono; font.pixelSize: 12
                           Layout.minimumWidth: 90; horizontalAlignment: Text.AlignRight }
                }
            }
            // réseau : même courbe que le CPU (descente pleine, montée en trait)
            RowLayout {
                Layout.fillWidth: true; Layout.topMargin: 6
                Text { text: "NET "; color: root.accent; font.family: root.mono; font.pixelSize: 12; font.bold: true }
                Item { Layout.fillWidth: true }
                Text { text: "↓" + dn.formattedValue.replace(/\s/g, ""); color: root.text; font.family: root.mono; font.pixelSize: 12 }
                Text { text: " ↑" + up.formattedValue.replace(/\s/g, ""); color: root.dim; font.family: root.mono; font.pixelSize: 12 }
            }
            Canvas {
                Layout.fillWidth: true; Layout.preferredHeight: spark.height   // même hauteur que la courbe CPU
                property var dn: root.histDn
                property var upd: root.histUp
                property color c: root.accent
                onDnChanged: requestPaint()
                onPaint: {
                    var g = getContext("2d"), w = width, h = height; g.reset()
                    g.strokeStyle = Qt.rgba(c.r, c.g, c.b, 0.18); g.lineWidth = 1
                    for (var y = 0; y <= 4; y++) { g.beginPath(); g.moveTo(0, y * h / 4); g.lineTo(w, y * h / 4); g.stroke() }
                    if (dn.length < 2) return
                    var peak = 1024
                    for (var i = 0; i < dn.length; i++) peak = Math.max(peak, dn[i] || 0, upd[i] || 0)
                    var step = w / 59, x0 = w - (dn.length - 1) * step
                    function yv(v) { return h - (v || 0) / peak * (h - 2) }
                    g.beginPath(); g.moveTo(x0, h)
                    for (i = 0; i < dn.length; i++) g.lineTo(x0 + i * step, yv(dn[i]))
                    g.lineTo(w, h); g.closePath(); g.fillStyle = Qt.rgba(c.r, c.g, c.b, 0.15); g.fill()
                    g.beginPath()
                    for (i = 0; i < dn.length; i++) g.lineTo(x0 + i * step, yv(dn[i]))
                    g.strokeStyle = c; g.lineWidth = 1.5; g.stroke()
                    g.beginPath()
                    for (i = 0; i < upd.length; i++) g.lineTo(x0 + i * step, yv(upd[i]))
                    g.strokeStyle = Qt.rgba(c.r, c.g, c.b, 0.5); g.lineWidth = 1; g.setLineDash([4, 3]); g.stroke()
                }
            }
            Item { Layout.fillHeight: true }
            RowLayout {
                Layout.fillWidth: true
                Text { text: "TEMP " + (tmp.value ? Math.round(tmp.value) + "°C" : "--")
                       color: tmp.value > 85 ? root.alert : root.text; font.family: root.mono; font.pixelSize: 11 }
                Item { Layout.fillWidth: true }
            }
        }
    }
}
