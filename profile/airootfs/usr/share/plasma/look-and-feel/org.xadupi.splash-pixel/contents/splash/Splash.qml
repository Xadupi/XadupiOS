import QtQuick
import QtQuick.Effects
import QtQuick.Shapes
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

    // indicateur de chargement Material : une forme qui change en tournant
    Shape {
        id: ind
        anchors.top: content.bottom; anchors.topMargin: 30
        anchors.horizontalCenter: parent.horizontalCenter
        width: 48; height: 48
        opacity: content.opacity
        preferredRendererType: Shape.CurveRenderer
        property real t: 0          // 0 → 5 : une forme par unité
        NumberAnimation on t { from: 0; to: 5; duration: 6000; loops: Animation.Infinite }
        rotation: t * 108
        function r(f, a) {
            switch (f) {
            case 1: return 0.86 + 0.14 * Math.cos(8 * a)                  // fleur
            case 2: return 0.80 + 0.20 * Math.cos(4 * a)                  // trèfle
            case 3: return 0.86 / Math.pow(Math.pow(Math.abs(Math.cos(a)), 4) + Math.pow(Math.abs(Math.sin(a)), 4), 0.25)   // carré
            case 4: return 0.84 + 0.16 * Math.cos(5 * a)                  // pentagone doux
            default: return 1                                             // cercle
            }
        }
        function points() {
            const k = Math.floor(t) % 5, u0 = t - Math.floor(t), u = u0 * u0 * (3 - 2 * u0)
            const R = width / 2 * 0.95, c = width / 2, pts = []
            for (let i = 0; i <= 120; i++) {
                const a = 2 * Math.PI * i / 120
                const rr = R * ((1 - u) * r(k, a) + u * r((k + 1) % 5, a))
                pts.push(Qt.point(c + rr * Math.cos(a), c + rr * Math.sin(a)))
            }
            return pts
        }
        ShapePath {
            strokeWidth: -1; fillColor: root.ton
            PathPolyline { path: ind.points() }
        }
    }

    // fin du chargement : fondu
    OpacityAnimator { id: fin; target: root; from: 1; to: 0; duration: 500 }
    onStageChanged: if (stage === 6) fin.start()
}
