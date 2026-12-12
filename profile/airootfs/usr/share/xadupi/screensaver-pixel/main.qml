// Écran de veille XadupiOS « Pixel » (style Material, création originale) : grandes formes colorées qui
// dérivent lentement, horloge empilée en deux tons (comme le widget Pixel), date en pastille.
// Couleurs passées par le lanceur : --accent=#rrggbb --fond=#rrggbb --texte=#rrggbb
// Une fenêtre plein écran par écran ; une touche, un clic ou un mouvement ferme tout.
import QtQuick
import QtQuick.Window

QtObject {
    id: root
    function arg(k, d) { const a = Qt.application.arguments.find(x => x.startsWith("--" + k + "=")); return a ? a.split("=")[1] : d }
    readonly property color accent: arg("accent", "#b8c3ff")
    readonly property color fond: arg("fond", "#1b1b22")
    readonly property color texte: arg("texte", "#e5e2ee")
    function teinte(dh, s, l, a) { return Qt.hsla(((root.accent.hslHue + dh / 360) % 1 + 1) % 1, s, l, a) }
    property var wins: []
    function quit() { Qt.quit() }

    property Component win: Window {
        id: w
        flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
        color: root.fond
        title: "XADUPI-SS-PIXEL"
        visibility: Window.FullScreen
        property int mouseMoves: 0

        // formes qui dérivent (cercles, pilule, carré très arrondi), en tons de la couleur du thème
        Repeater {
            model: [ { x: .12, y: .18, s: .55, r: .5, dh: 0, d: 52000 }, { x: .62, y: .5, s: .7, r: .5, dh: 25, d: 61000 },
                     { x: .7, y: .05, s: .32, r: .28, dh: -30, d: 47000 }, { x: .25, y: .7, s: .42, r: .5, dh: 55, d: 70000 },
                     { x: .45, y: .3, s: .2, r: .5, dh: -60, d: 39000 } ]
            Rectangle {
                width: w.height * modelData.s; height: width * (index === 1 ? 0.55 : 1); radius: height * modelData.r
                color: root.teinte(modelData.dh, 0.45, 0.42, 0.55)
                property real dx: 0
                property real dy: 0
                x: w.width * (modelData.x + 0.06 * dx); y: w.height * (modelData.y - 0.05 * dy)
                rotation: index * 17
                SequentialAnimation on dx { loops: Animation.Infinite
                    NumberAnimation { to: 1; duration: modelData.d; easing.type: Easing.InOutSine }
                    NumberAnimation { to: 0; duration: modelData.d; easing.type: Easing.InOutSine } }
                SequentialAnimation on dy { loops: Animation.Infinite
                    NumberAnimation { to: 1; duration: modelData.d * 0.8; easing.type: Easing.InOutSine }
                    NumberAnimation { to: 0; duration: modelData.d * 0.8; easing.type: Easing.InOutSine } }
                NumberAnimation on rotation { from: index * 17; to: index * 17 + 360; duration: modelData.d * 6; loops: Animation.Infinite }
            }
        }
        Rectangle { anchors.fill: parent; color: root.fond; opacity: 0.35 }

        Column {
            id: clock
            anchors.centerIn: parent
            spacing: -w.height * 0.06
            property date now: new Date()
            Timer { interval: 1000; running: true; repeat: true; onTriggered: clock.now = new Date() }
            Text { renderType: Text.CurveRendering; anchors.horizontalCenter: parent.horizontalCenter; text: Qt.formatTime(clock.now, "HH")
                   color: root.accent; font.family: "Roboto"; font.pixelSize: w.height * 0.27 }
            Text { renderType: Text.CurveRendering; anchors.horizontalCenter: parent.horizontalCenter; text: Qt.formatTime(clock.now, "mm")
                   color: root.texte; font.family: "Roboto"; font.weight: Font.Light; font.pixelSize: w.height * 0.27 }
            Item { width: 1; height: w.height * 0.16 }   // écart entre les minutes et la date
            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter
                width: dt.implicitWidth + w.height * 0.05; height: w.height * 0.055; radius: height / 2
                color: root.teinte(0, 0.35, 0.28, 1)
                Text { renderType: Text.CurveRendering; id: dt; anchors.centerIn: parent; color: root.texte; font.family: "Roboto"; font.pixelSize: w.height * 0.024
                       text: { const t = clock.now.toLocaleDateString(Qt.locale("fr_FR"), "dddd d MMMM"); return t.charAt(0).toUpperCase() + t.slice(1) } }
            }
        }
        Rectangle { anchors.fill: parent; color: root.fond; NumberAnimation on opacity { from: 1; to: 0; duration: 1500 } }

        MouseArea {
            anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.BlankCursor
            onPositionChanged: if (++w.mouseMoves > 3) root.quit()
            onPressed: root.quit()
            onWheel: root.quit()
        }
        Item { anchors.fill: parent; focus: true; Keys.onPressed: root.quit() }
    }
    Component.onCompleted: {
        for (let i = 0; i < Qt.application.screens.length; i++)
            wins.push(win.createObject(null, { screen: Qt.application.screens[i] }))
    }
}
