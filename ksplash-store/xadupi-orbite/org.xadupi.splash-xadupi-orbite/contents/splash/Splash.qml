import QtQuick
Rectangle {
    id: root; color: "#05060a"; property int stage
    Image { anchors.centerIn: parent; source: "images/logo.png"; width: 110; height: 110; smooth: true
            opacity: 0; NumberAnimation on opacity { to: 1; duration: 700 } }
    Item {
        anchors.centerIn: parent; width: 230; height: 230
        RotationAnimator on rotation { from: 0; to: 360; duration: 2600; loops: Animation.Infinite }
        Repeater {
            model: 12
            Rectangle {
                readonly property real a: index / 12 * 2 * Math.PI
                width: 8; height: 8; radius: 4; color: "white"
                x: 115 + 110 * Math.cos(a) - 4; y: 115 + 110 * Math.sin(a) - 4
                opacity: index < root.stage * 2 ? 1 : 0.18
                Behavior on opacity { NumberAnimation { duration: 300 } }
            }
        }
    }
}