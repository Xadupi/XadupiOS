// Quatre anneaux de progression (style Material) dans une carte arrondie tonale.
import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as Plasma5Support
import org.kde.ksysguard.sensors as Sensors

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    // forme : celle du widget, ou celle du thème Pixel (~/.config/xadupi/pixel-forme) si « Comme le thème »
    property string formeTheme: "Cercle"
    Plasma5Support.DataSource {
        engine: "executable"; interval: 5000
        connectedSources: ["cat ~/.config/xadupi/pixel-forme 2>/dev/null"]
        onNewData: (src, data) => { const f = (data.stdout || "").trim(); if (/^(Cercle|Carre|Fleur|Goutte)$/.test(f)) root.formeTheme = f }
    }
    readonly property string forme: /^(Cercle|Carre|Fleur|Goutte)$/.test(Plasmoid.configuration.forme) ? Plasmoid.configuration.forme : formeTheme
    readonly property color acc: Kirigami.Theme.highlightColor
    readonly property bool dark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
    // couleur de la carte, opaque pour la piste des anneaux (pas de surépaisseur claire dans les angles)
    readonly property color carte: dark ? Qt.rgba(0.11, 0.11, 0.14, 0.82) : Qt.rgba(0.96, 0.95, 0.99, 0.88)

    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 1500 }
    Sensors.Sensor { id: ram; sensorId: "memory/physical/usedPercent"; updateRateLimit: 2000 }
    Sensors.Sensor { id: dsk; sensorId: "disk/all/usedPercent"; updateRateLimit: 10000 }
    Sensors.Sensor { id: bat; sensorId: "power/all/chargePercentage"; updateRateLimit: 10000 }
    Sensors.Sensor { id: tmp; sensorId: "cpu/all/averageTemperature"; updateRateLimit: 3000 }
    Sensors.Sensor { id: ramU; sensorId: "memory/physical/used"; updateRateLimit: 3000 }
    Sensors.Sensor { id: ramT; sensorId: "memory/physical/total"; updateRateLimit: 60000 }
    Sensors.Sensor { id: dn; sensorId: "network/all/download"; updateRateLimit: 1500 }
    Sensors.Sensor { id: up; sensorId: "network/all/upload"; updateRateLimit: 1500 }
    Sensors.Sensor { id: upt; sensorId: "os/system/uptime"; updateRateLimit: 60000 }
    function duree(sec) { const h = Math.floor(sec / 3600), m = Math.floor(sec % 3600 / 60); return h >= 24 ? Math.floor(h / 24) + " j " + h % 24 + " h" : h + " h " + (m < 10 ? "0" : "") + m }
    function court(t) { return String(t || "").replace(/\s/g, "") }

    fullRepresentation: Rectangle {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        Layout.minimumHeight: Kirigami.Units.gridUnit * 7
        Layout.preferredWidth: Kirigami.Units.gridUnit * 22
        Layout.preferredHeight: Kirigami.Units.gridUnit * 12
        radius: Math.min(height / 2, Kirigami.Units.gridUnit * 2)
        color: root.carte
        ColumnLayout {
          anchors.fill: parent; anchors.margins: Kirigami.Units.largeSpacing * 1.5
          spacing: Kirigami.Units.largeSpacing
          RowLayout {
            Layout.fillWidth: true; Layout.fillHeight: true
            spacing: Kirigami.Units.largeSpacing
            Repeater {
                model: [
                    { l: "CPU", v: cpu.value, i: "cpu" },
                    { l: "RAM", v: ram.value, i: "memory" },
                    { l: "Disque", v: dsk.value, i: "drive-harddisk" },
                    { l: "Batterie", v: bat.value, i: "battery-good" },
                    { l: "Temp.", v: tmp.value, i: "temperature", u: "°" }
                ].filter(x => x.v !== undefined && !isNaN(x.v))
                Item {
                    Layout.fillWidth: true; Layout.fillHeight: true
                    readonly property real s: Math.min(width, height)
                    readonly property real p: Math.max(0, Math.min(100, modelData.v)) / 100
                    readonly property bool barres: Plasmoid.configuration.style === "Barres"
                    // style Barres : barre arrondie sous la valeur
                    Rectangle {
                        visible: parent.barres
                        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; bottomMargin: parent.height * 0.12 }
                        height: Math.max(6, parent.height * 0.1); radius: height / 2
                        color: Qt.tint(Qt.rgba(root.carte.r, root.carte.g, root.carte.b, 1), Qt.rgba(root.acc.r, root.acc.g, root.acc.b, 0.22))
                        Rectangle { height: parent.height; radius: parent.radius; color: root.acc
                                    width: Math.max(height, parent.width * parent.parent.p) }
                    }
                    Shape {
                        id: sh
                        visible: !parent.barres
                        anchors.centerIn: parent; width: parent.s; height: parent.s
                        preferredRendererType: Shape.CurveRenderer
                        readonly property string forme: root.forme
                        // contour de la forme (rayon 0.42), en partant du haut, sens horaire ; frac = part tracée
                        function contour(frac) {
                            const c = width / 2, r = width * 0.42, n = 240, pts = []
                            const fin = Math.max(1, Math.round(n * frac))
                            for (let i = 0; i <= fin; i++) {
                                const a = -Math.PI / 2 + 2 * Math.PI * i / n
                                let rr = r
                                if (forme === "Fleur") rr = r * (0.9 + 0.1 * Math.cos(8 * (a + Math.PI / 2)))
                                else if (forme === "Carre" || (forme === "Goutte" && a >= 0 && a <= Math.PI / 2)) {
                                    const k = forme === "Carre" ? 4.2 : 6
                                    rr = r / Math.pow(Math.pow(Math.abs(Math.cos(a)), k) + Math.pow(Math.abs(Math.sin(a)), k), 1 / k)
                                }
                                pts.push(Qt.point(c + rr * Math.cos(a), c + rr * Math.sin(a)))
                            }
                            return pts
                        }
                        ShapePath {
                            strokeColor: Qt.tint(Qt.rgba(root.carte.r, root.carte.g, root.carte.b, 1), Qt.rgba(root.acc.r, root.acc.g, root.acc.b, 0.22)); strokeWidth: sh.width * 0.1
                            fillColor: "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin
                            PathPolyline { path: sh.width > 0 ? sh.contour(1) : [] }
                        }
                        ShapePath {
                            strokeColor: root.acc; strokeWidth: sh.width * 0.1
                            fillColor: "transparent"; capStyle: ShapePath.RoundCap; joinStyle: ShapePath.RoundJoin
                            PathPolyline { path: sh.width > 0 ? sh.contour(Math.max(0.01, sh.parent.p)) : [] }
                        }
                    }
                    Column {
                        anchors.centerIn: parent
                        anchors.verticalCenterOffset: parent.barres ? -parent.height * 0.12 : 0
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Math.round(modelData.v) + (modelData.u || "%")
                               color: Kirigami.Theme.textColor; font.family: "Roboto"; font.weight: Font.Medium
                               font.pixelSize: parent.parent.s * 0.22 }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData.l
                               color: Kirigami.Theme.disabledTextColor; font.family: "Roboto"; font.pixelSize: parent.parent.s * 0.13 }
                    }
                }
            }
        }
          // pastilles : réseau, mémoire, durée d'allumage
          GridLayout {
            visible: Plasmoid.configuration.infos
            Layout.fillWidth: true
            columns: 2; rowSpacing: Kirigami.Units.smallSpacing; columnSpacing: Kirigami.Units.smallSpacing * 2
            Repeater {
                model: [ { g: "↓", t: root.court(dn.formattedValue) }, { g: "↑", t: root.court(up.formattedValue) },
                         { g: "RAM", t: root.court(ramU.formattedValue) + " / " + root.court(ramT.formattedValue) },
                         { g: "⏻", t: upt.value ? root.duree(upt.value) : "--" } ]
                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: chip.implicitHeight + Kirigami.Units.smallSpacing * 2
                    radius: height / 2
                    color: Qt.rgba(root.acc.r, root.acc.g, root.acc.b, root.dark ? 0.16 : 0.12)
                    Row {
                        id: chip; anchors.centerIn: parent; spacing: Kirigami.Units.smallSpacing
                        Text { text: modelData.g; color: root.acc; font.family: "Roboto"; font.weight: Font.Medium
                               font.pixelSize: Kirigami.Units.gridUnit * 0.8 }
                        Text { text: modelData.t; color: Kirigami.Theme.textColor; font.family: "Roboto"
                               font.pixelSize: Kirigami.Units.gridUnit * 0.8 }
                    }
                }
            }
          }
        }
    }
}
