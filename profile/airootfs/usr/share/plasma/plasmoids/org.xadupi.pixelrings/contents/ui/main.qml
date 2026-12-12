// Quatre anneaux de progression (style Material) dans une carte arrondie tonale.
import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.ksysguard.sensors as Sensors

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    readonly property color acc: Kirigami.Theme.highlightColor
    readonly property bool dark: Kirigami.Theme.backgroundColor.hslLightness < 0.5

    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 1500 }
    Sensors.Sensor { id: ram; sensorId: "memory/physical/usedPercent"; updateRateLimit: 2000 }
    Sensors.Sensor { id: dsk; sensorId: "disk/all/usedPercent"; updateRateLimit: 10000 }
    Sensors.Sensor { id: bat; sensorId: "power/all/chargePercentage"; updateRateLimit: 10000 }

    fullRepresentation: Rectangle {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        Layout.minimumHeight: Kirigami.Units.gridUnit * 5
        Layout.preferredWidth: Kirigami.Units.gridUnit * 22
        Layout.preferredHeight: Kirigami.Units.gridUnit * 7
        radius: Math.min(height / 2, Kirigami.Units.gridUnit * 2.5)
        color: root.dark ? Qt.rgba(0.11, 0.11, 0.14, 0.82) : Qt.rgba(0.96, 0.95, 0.99, 0.88)
        RowLayout {
            anchors.fill: parent; anchors.margins: Kirigami.Units.largeSpacing * 1.5
            spacing: Kirigami.Units.largeSpacing
            Repeater {
                model: [
                    { l: "CPU", v: cpu.value, i: "cpu" },
                    { l: "RAM", v: ram.value, i: "memory" },
                    { l: "Disque", v: dsk.value, i: "drive-harddisk" },
                    { l: "Batterie", v: bat.value, i: "battery-good" }
                ].filter(x => x.v !== undefined && !isNaN(x.v))
                Item {
                    Layout.fillWidth: true; Layout.fillHeight: true
                    readonly property real s: Math.min(width, height)
                    readonly property real p: Math.max(0, Math.min(100, modelData.v)) / 100
                    Shape {
                        id: sh
                        anchors.centerIn: parent; width: parent.s; height: parent.s
                        preferredRendererType: Shape.CurveRenderer
                        ShapePath {
                            strokeColor: Qt.rgba(root.acc.r, root.acc.g, root.acc.b, 0.22); strokeWidth: sh.width * 0.1
                            fillColor: "transparent"; capStyle: ShapePath.RoundCap
                            PathAngleArc { centerX: sh.width / 2; centerY: sh.height / 2
                                radiusX: sh.width * 0.42; radiusY: radiusX; startAngle: 0; sweepAngle: 360 }
                        }
                        ShapePath {
                            strokeColor: root.acc; strokeWidth: sh.width * 0.1
                            fillColor: "transparent"; capStyle: ShapePath.RoundCap
                            PathAngleArc { centerX: sh.width / 2; centerY: sh.height / 2
                                radiusX: sh.width * 0.42; radiusY: radiusX; startAngle: -90
                                sweepAngle: 360 * Math.max(0.01, sh.parent.p) }
                        }
                    }
                    Column {
                        anchors.centerIn: parent
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: Math.round(modelData.v) + "%"
                               color: Kirigami.Theme.textColor; font.family: "Roboto"; font.weight: Font.Medium
                               font.pixelSize: parent.parent.s * 0.22 }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData.l
                               color: Kirigami.Theme.disabledTextColor; font.family: "Roboto"; font.pixelSize: parent.parent.s * 0.13 }
                    }
                }
            }
        }
    }
}
