import QtQuick

// Même apparence que le thème Plymouth « xadupi-moderne » : la session prend le relais du boot sans saut.
Rectangle {
    id: root
    color: "black"
    property int stage

    Item {
        id: content
        anchors.centerIn: parent
        anchors.verticalCenterOffset: -25
        width: 130; height: 130
        opacity: 0
        Image {
            anchors.centerIn: parent
            source: "images/logo.png"
            smooth: true
        }
        OpacityAnimator on opacity { from: 0; to: 1; duration: 600; easing.type: Easing.InOutQuad }
    }

    Rectangle {
        id: track
        anchors.top: content.bottom
        anchors.topMargin: 40
        anchors.horizontalCenter: parent.horizontalCenter
        width: 220; height: 6; radius: 3
        color: Qt.rgba(1, 1, 1, 0.24)
        opacity: content.opacity
        Rectangle {
            height: parent.height; radius: 3
            color: "white"
            // étapes de démarrage de la session : 1 à 6
            width: Math.max(height, parent.width * Math.min(root.stage, 6) / 6)
            Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } }
        }
    }
}
