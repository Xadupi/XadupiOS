import QtQuick

Rectangle {
    id: root
    color: "#060606"
    property int stage

    Component.onCompleted: introAnimation.running = true

    Item {
        id: content
        anchors.centerIn: parent
        width: Math.min(root.width, root.height) * 0.42
        height: width
        opacity: 0

        Image {
            id: gear
            anchors.fill: parent
            source: "images/gear.png"
            sourceSize.width: width; sourceSize.height: height
            smooth: true
            RotationAnimator on rotation {
                from: 0; to: 360; duration: 6000
                loops: Animation.Infinite; running: true
            }
        }
        Image {
            anchors.fill: parent
            source: "images/logo.png"
            sourceSize.width: width; sourceSize.height: height
            smooth: true
        }
    }

    Text {
        id: title
        anchors.top: content.bottom
        anchors.topMargin: content.height * 0.04
        anchors.horizontalCenter: parent.horizontalCenter
        text: "XADUPI//OS"
        color: "#ffb000"
        font.family: "JetBrains Mono"
        font.pixelSize: content.height * 0.07
        font.letterSpacing: 4
        opacity: content.opacity
    }

    Row {
        id: bar
        anchors.top: title.bottom
        anchors.topMargin: content.height * 0.06
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 4
        opacity: content.opacity
        Repeater {
            model: 20
            Rectangle {
                width: 8; height: 18
                // bleu -> vert, allumé selon l'étape de démarrage (1 à 6)
                color: index < Math.round(root.stage / 6 * 20)
                       ? Qt.rgba((30 + 100 * index / 19) / 255, (150 + 80 * index / 19) / 255, (235 - 145 * index / 19) / 255, 1)
                       : "#28323c"
                Behavior on color { ColorAnimation { duration: 300 } }
            }
        }
    }

    OpacityAnimator {
        id: introAnimation
        running: false
        target: content
        from: 0; to: 1
        duration: 800
        easing.type: Easing.InOutQuad
    }
}
