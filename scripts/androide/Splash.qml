// Chargement de session « Androïde » (création originale XadupiOS) : anneau segmenté qui tourne,
// hexagone qui pulse, barre d'initialisation fine. Couleur = accent du thème KDE.
import QtQuick
import QtQuick.Shapes
import org.kde.kirigami as Kirigami

Rectangle {
    id: root
    property int stage
    readonly property color acc: Kirigami.Theme.highlightColor
    gradient: Gradient {
        GradientStop { position: 0; color: Qt.hsla(root.acc.hslHue, .45, .08, 1) }
        GradientStop { position: 1; color: Qt.hsla(root.acc.hslHue, .45, .025, 1) }
    }
    function hexPts(r) {
        let p = []
        for (let i = 0; i < 6; i++) { const a = Math.PI / 180 * (60 * i + 30); p.push(Qt.point(100 + r * Math.cos(a), 100 + r * Math.sin(a))) }
        p.push(p[0]); return p
    }
    Item {
        id: c
        anchors.centerIn: parent; anchors.verticalCenterOffset: -40
        opacity: 0
        OpacityAnimator on opacity { from: 0; to: 1; duration: 600 }
        Repeater {
            model: 24
            Shape {
                width: 200; height: 200; x: -100; y: -100
                rotation: index * 15
                RotationAnimation on rotation { loops: Animation.Infinite; from: index * 15; to: index * 15 + 360; duration: 9000 }
                ShapePath {
                    strokeColor: Qt.rgba(root.acc.r, root.acc.g, root.acc.b, 0.2 + 0.8 * index / 23); strokeWidth: 4
                    fillColor: "transparent"; capStyle: ShapePath.FlatCap
                    PathAngleArc { centerX: 100; centerY: 100; radiusX: 78; radiusY: 78; startAngle: 0; sweepAngle: 11 }
                }
            }
        }
        Shape {
            width: 200; height: 200; x: -100; y: -100
            SequentialAnimation on opacity { loops: Animation.Infinite
                NumberAnimation { to: 0.35; duration: 900; easing.type: Easing.InOutSine }
                NumberAnimation { to: 1; duration: 900; easing.type: Easing.InOutSine } }
            ShapePath { strokeColor: root.acc; strokeWidth: 3
                fillColor: Qt.rgba(root.acc.r, root.acc.g, root.acc.b, .15)
                PathPolyline { path: root.hexPts(34) } }
        }
    }
    Text {
        anchors.horizontalCenter: parent.horizontalCenter; y: c.y + 130
        color: root.acc; opacity: c.opacity * 0.9
        font.family: "JetBrains Mono"; font.pixelSize: 14; font.letterSpacing: 6
        text: "INITIALISATION DE LA SESSION"
    }
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter; y: c.y + 160
        width: 240; height: 2; color: Qt.rgba(root.acc.r, root.acc.g, root.acc.b, .25); opacity: c.opacity
        Rectangle { height: 2; color: root.acc
            width: Math.max(2, parent.width * Math.min(root.stage, 6) / 6)
            Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } } }
    }
}
