// Écran de veille « Androïde » (création originale XadupiOS) : le même affichage d'analyse que le fond animé,
// en plein écran sur chaque écran. Couleurs passées par le lanceur : --accent --fond --texte --inactif
// Une touche, un clic ou un mouvement ferme tout.
import QtQuick
import QtQuick.Window
import org.kde.ksysguard.sensors as Sensors

QtObject {
    id: root
    function arg(k, d) { const a = Qt.application.arguments.find(x => x.startsWith("--" + k + "=")); return a ? a.split("=")[1] : d }
    readonly property color accent: arg("accent", "#3fb6e8")
    readonly property color fond: arg("fond", "#0e141b")
    readonly property color texte: arg("texte", "#d8ecf6")
    readonly property color inactif: arg("inactif", "#6f8898")
    property Sensors.Sensor cpu: Sensors.Sensor { sensorId: "cpu/all/usage"; updateRateLimit: 1500 }
    property Sensors.Sensor ram: Sensors.Sensor { sensorId: "memory/physical/usedPercent"; updateRateLimit: 2000 }
    property Sensors.Sensor tmp: Sensors.Sensor { sensorId: "cpu/all/averageTemperature"; updateRateLimit: 3000 }
    property Sensors.Sensor upt: Sensors.Sensor { sensorId: "os/system/uptime"; updateRateLimit: 30000 }
    function v(s) { return s.value === undefined ? NaN : Number(s.value) }
    property var wins: []
    property Component win: Window {
        id: w
        flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
        color: "#05090d"
        title: "XADUPI-SS-ANDROIDE"
        visibility: Window.FullScreen
        property int mouseMoves: 0
        Hud {
            anchors.centerIn: parent
            scale: Math.max(w.width / 3840, w.height / 2160)
            dark: root.fond.hslLightness < 0.5
            acc: root.accent; txt: root.texte; dim: root.inactif
            cpu: root.v(root.cpu); ram: root.v(root.ram); temp: root.v(root.tmp); uptime: root.v(root.upt)
        }
        Rectangle { anchors.fill: parent; color: "#000000"; NumberAnimation on opacity { from: 1; to: 0; duration: 1500 } }
        MouseArea {
            anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.BlankCursor
            onPositionChanged: if (++w.mouseMoves > 3) Qt.quit()
            onPressed: Qt.quit(); onWheel: Qt.quit()
        }
        Item { anchors.fill: parent; focus: true; Keys.onPressed: Qt.quit() }
    }
    Component.onCompleted: {
        for (let i = 0; i < Qt.application.screens.length; i++)
            wins.push(win.createObject(null, { screen: Qt.application.screens[i] }))
    }
}
