// Écran de veille XadupiOS « Moderne » (inspiré de macOS, création originale) :
// photos qui se fondent avec un lent zoom/panoramique, grande horloge fine, date.
// Une fenêtre plein écran par écran ; une touche, un clic ou un mouvement ferme tout.
import QtQuick
import QtQuick.Window

QtObject {
    id: root
    // Photos : Montagnes jour (6 h–19 h) / nuit, puis les fonds Moderne en vagues
    readonly property string base: "file:///usr/share/wallpapers/"
    function photos() {
        const h = new Date().getHours(), day = h >= 6 && h < 19
        const m = base + "XadupiMontagnes/contents/" + (day ? "images" : "images_dark") + "/2688x1512.jpg"
        const args = Qt.application.arguments
        const extra = args.filter(a => a.startsWith("/") && /\.(jpe?g|png|webp|svg)$/i.test(a)).map(a => "file://" + a)
        // --only : seulement les images données (fonds d'écran, dossier perso) ; --shuffle : ordre aléatoire
        let l = args.indexOf("--only") >= 0 && extra.length ? extra : [m].concat(extra)
        if (args.indexOf("--shuffle") >= 0) l = l.map(v => [Math.random(), v]).sort((a, b) => a[0] - b[0]).map(v => v[1])
        return l
    }
    readonly property int every: {
        const a = Qt.application.arguments.find(x => x.startsWith("--interval="))
        return a ? Math.max(5, parseInt(a.substring(11))) * 1000 : 30000
    }
    property var list: photos()
    property int idx: 0
    property var wins: []
    function quit() { Qt.quit() }

    property Component win: Window {
        id: w
        flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
        color: "black"
        title: "XADUPI-SS-MODERNE"
        visibility: Window.FullScreen
        property int mouseMoves: 0

        // deux calques d'image qui se fondent
        Repeater {
            model: 2
            Image {
                id: img
                anchors.fill: parent
                fillMode: Image.PreserveAspectCrop
                asynchronous: true
                source: root.list[(root.idx + index) % root.list.length]
                opacity: index === 0 ? 1 : 0
                transformOrigin: index === 0 ? Item.TopLeft : Item.BottomRight
                SequentialAnimation on scale {
                    loops: Animation.Infinite
                    NumberAnimation { from: 1.04; to: 1.16; duration: 40000; easing.type: Easing.InOutSine }
                    NumberAnimation { from: 1.16; to: 1.04; duration: 40000; easing.type: Easing.InOutSine }
                }
                SequentialAnimation on x {
                    loops: Animation.Infinite
                    NumberAnimation { from: 0; to: -w.width * 0.04; duration: 60000; easing.type: Easing.InOutSine }
                    NumberAnimation { from: -w.width * 0.04; to: 0; duration: 60000; easing.type: Easing.InOutSine }
                }
            }
        }
        // voile en dégradé pour lire l'horloge
        Rectangle {
            anchors.fill: parent
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#59000000" }
                GradientStop { position: 0.35; color: "#00000000" }
                GradientStop { position: 0.75; color: "#00000000" }
                GradientStop { position: 1.0; color: "#73000000" }
            }
        }
        Column {
            id: clock
            anchors.horizontalCenter: parent.horizontalCenter
            y: parent.height * 0.12
            spacing: 0
            property date now: new Date()
            Text { renderType: Text.CurveRendering;
                anchors.horizontalCenter: parent.horizontalCenter
                text: { const t = clock.now.toLocaleDateString(Qt.locale(Qt.locale().name.startsWith("en") || Qt.locale().name === "C" ? "fr_FR" : Qt.locale().name), "dddd d MMMM"); return t.charAt(0).toUpperCase() + t.slice(1) }
                color: "#f2ffffff"; font.family: "Inter"; font.pixelSize: w.height * 0.032; font.weight: Font.DemiBold
                style: Text.Raised; styleColor: "#33000000"
            }
            Text { renderType: Text.CurveRendering;
                anchors.horizontalCenter: parent.horizontalCenter
                text: Qt.formatTime(clock.now, "HH:mm")
                color: "#e6ffffff"; font.family: "Inter"; font.pixelSize: w.height * 0.2; font.weight: Font.Bold
                font.letterSpacing: -w.height * 0.004
                style: Text.Raised; styleColor: "#26000000"
            }
            Timer { interval: 1000; running: true; repeat: true; onTriggered: clock.now = new Date() }
        }
        Row {
            anchors { bottom: parent.bottom; horizontalCenter: parent.horizontalCenter; bottomMargin: w.height * 0.05 }
            spacing: 10
            Image { source: "file:///usr/share/icons/hicolor/scalable/apps/xadupios.svg"; width: 28; height: 28; sourceSize: Qt.size(56, 56); opacity: 0.9 }
            Text { renderType: Text.CurveRendering; text: "XadupiOS"; color: "#d9ffffff"; font.family: "Inter"; font.pixelSize: 18; font.weight: Font.Medium; anchors.verticalCenter: parent.verticalCenter }
        }
        // apparition en fondu
        Rectangle { id: fade; anchors.fill: parent; color: "black"; NumberAnimation on opacity { from: 1; to: 0; duration: 1500 } }

        MouseArea {
            anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.BlankCursor
            onPositionChanged: if (++w.mouseMoves > 3) root.quit()
            onPressed: root.quit()
            onWheel: root.quit()
        }
        Item { anchors.fill: parent; focus: true; Keys.onPressed: root.quit() }
    }

    // changement de photo toutes les 30 s (seulement s'il y en a plusieurs)
    property Timer cycle: Timer {
        interval: root.every; repeat: true; running: root.list.length > 1
        onTriggered: root.idx = (root.idx + 1) % root.list.length
    }
    Component.onCompleted: {
        for (let i = 0; i < Qt.application.screens.length; i++)
            wins.push(win.createObject(null, { screen: Qt.application.screens[i] }))
    }
}
