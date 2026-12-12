import QtQuick
Rectangle {
    id: root; color: "#080712"; property int stage
    Repeater {
        model: [["#ff8a3d", 0.2, 0.3], ["#8a5cff", 0.7, 0.35], ["#2fd3c4", 0.5, 0.75]]
        Image {
            source: "images/halo" + index + ".png"; smooth: true
            width: root.width * 0.8; height: width; opacity: 0.55
            x: root.width * modelData[1] - width / 2; y: root.height * modelData[2] - height / 2
            SequentialAnimation on scale { loops: Animation.Infinite
                NumberAnimation { to: 1.15; duration: 3000 + index * 700; easing.type: Easing.InOutSine }
                NumberAnimation { to: 0.9; duration: 3000 + index * 700; easing.type: Easing.InOutSine } }
        }
    }
    Image { anchors.centerIn: parent; source: "images/logo.png"; width: 120; height: 120; smooth: true }
    Row {
        anchors { horizontalCenter: parent.horizontalCenter; top: parent.verticalCenter; topMargin: 110 }
        spacing: 10
        Repeater { model: 6
            Rectangle { width: 10; height: 10; radius: 5; color: "white"; opacity: index < root.stage ? 0.95 : 0.2
                        Behavior on opacity { NumberAnimation { duration: 300 } } } }
    }
}