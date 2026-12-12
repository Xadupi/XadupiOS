import QtQuick
Rectangle {
    id: root; color: "#f4f4f2"; property int stage
    Image { id: logo; anchors.centerIn: parent; anchors.verticalCenterOffset: -25; source: "images/logo.png"
            width: 120; height: 120; smooth: true; opacity: 0; NumberAnimation on opacity { to: 1; duration: 600 } }
    Rectangle {
        anchors { top: logo.bottom; topMargin: 40; horizontalCenter: parent.horizontalCenter }
        width: 220; height: 6; radius: 3; color: Qt.rgba(0, 0, 0, 0.12)
        Rectangle { height: parent.height; radius: 3; color: "#1c1c1e"
                    width: Math.max(height, parent.width * Math.min(root.stage, 6) / 6)
                    Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } } }
    }
}