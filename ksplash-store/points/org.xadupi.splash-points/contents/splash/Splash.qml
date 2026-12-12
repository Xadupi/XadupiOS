import QtQuick
Rectangle {
    id: root; color: "black"; property int stage
    Row {
        anchors.centerIn: parent; spacing: 18
        Repeater { model: 3
            Rectangle { width: 14; height: 14; radius: 7; color: "white"
                SequentialAnimation on y { loops: Animation.Infinite
                    PauseAnimation { duration: index * 150 }
                    NumberAnimation { to: -16; duration: 300; easing.type: Easing.OutQuad }
                    NumberAnimation { to: 0; duration: 300; easing.type: Easing.InQuad }
                    PauseAnimation { duration: (2 - index) * 150 } } } }
    }
}