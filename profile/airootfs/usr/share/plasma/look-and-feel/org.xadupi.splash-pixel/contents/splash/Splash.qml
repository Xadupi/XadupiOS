import QtQuick
import QtQuick.Effects
import org.kde.kirigami as Kirigami

// Même dessin que le thème Plymouth « xadupi-pixel », aux couleurs du thème actif (style Material).
Rectangle {
    id: root
    property int stage
    readonly property color acc: Kirigami.Theme.highlightColor
    readonly property bool dark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
    color: Kirigami.Theme.backgroundColor
    // pastille tonale : accent mêlé au fond
    readonly property color pastille: Qt.tint(color, Qt.rgba(acc.r, acc.g, acc.b, dark ? 0.28 : 0.22))
    readonly property color ton: dark ? acc : Qt.darker(acc, 1.3)

    Item {
        id: content
        anchors.centerIn: parent
        anchors.verticalCenterOffset: -30
        width: 170; height: 170
        opacity: 0
        Rectangle { anchors.fill: parent; radius: width / 2; color: root.pastille }
        Image {
            id: logo
            anchors.centerIn: parent
            width: parent.width * 0.62; height: width
            source: "images/logo.png"; fillMode: Image.PreserveAspectFit; smooth: true
            visible: false
        }
        MultiEffect { anchors.fill: logo; source: logo; colorization: 1; colorizationColor: root.ton; brightness: root.dark ? -0.15 : -0.45 }
        OpacityAnimator on opacity { from: 0; to: 1; duration: 600; easing.type: Easing.InOutQuad }
    }

    // quatre points qui ondulent (indicateur de chargement Material)
    Row {
        id: dots
        anchors.top: content.bottom; anchors.topMargin: 36
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 12
        opacity: content.opacity
        property real t: 0
        NumberAnimation on t { from: 0; to: Math.PI * 2; duration: 1400; loops: Animation.Infinite }
        Repeater {
            model: 4
            Item {
                width: 20; height: 20
                readonly property real k: Math.max(0, Math.sin(dots.t * 2 - index * 0.9))
                Rectangle {
                    anchors.centerIn: parent
                    width: 20 * (0.45 + 0.55 * parent.k); height: width; radius: width / 2
                    color: root.ton; opacity: 0.45 + 0.55 * parent.k
                }
            }
        }
    }

    // fin du chargement : fondu
    OpacityAnimator { id: fin; target: root; from: 1; to: 0; duration: 500 }
    onStageChanged: if (stage === 6) fin.start()
}
