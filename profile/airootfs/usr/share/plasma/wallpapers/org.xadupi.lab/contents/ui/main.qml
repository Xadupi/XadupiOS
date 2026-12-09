// Fond d'écran animé XadupiOS Lab : image SVG de base + animations QML calées dessus.
import QtQuick
import QtQuick.Shapes
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import "palette.js" as Pal

WallpaperItem {
    id: root
    readonly property string design: root.configuration.Design || "Terminal"
    readonly property bool animated: root.configuration.Animated !== false
    readonly property string colorName: {
        var c = root.configuration.Color || "Auto"
        if (c !== "Auto") return c
        // couleur d'accent du thème -> variante la plus proche
        var f = Kirigami.Theme.focusColor
        if (f.hsvSaturation < 0.25) return "Mono"
        var h = f.hsvHue * 360, best = "Ambre", bd = 999
        var hues = { "Ambre": 41, "Phosphore": 125, "Glace": 190, "Neon": 300, "Alerte": 2, "Cobalt": 220 }
        for (var k in hues) { var d = Math.abs(h - hues[k]); d = Math.min(d, 360 - d); if (d < bd) { bd = d; best = k } }
        return best
    }
    readonly property var pal: Pal.colors[colorName] || Pal.colors["Ambre"]
    readonly property color accent: pal.accent

    Rectangle { anchors.fill: parent; color: "#0b0a08" }

    // scène 3840x2160 mise à l'échelle comme « remplir en recadrant »
    Item {
        id: scene
        width: 3840; height: 2160
        anchors.centerIn: parent
        scale: Math.max(root.width / 3840, root.height / 2160)

        Image {
            anchors.fill: parent
            source: Qt.resolvedUrl("../images/" + root.design + "-" + root.colorName + ".svg")
            sourceSize: Qt.size(Math.min(3840, root.width * 1.5), Math.min(2160, root.height * 1.5))
            smooth: true; asynchronous: true
        }

        Loader { anchors.fill: parent; active: root.animated; sourceComponent: ({
            "Terminal": terminal, "Labo": labo, "Plan": plan, "Danger": danger, "Console": consoleAnim })[root.design] }

        // bande de balayage CRT, commune à tous les décors
        Rectangle {
            visible: root.animated
            width: parent.width; height: 260
            gradient: Gradient {
                GradientStop { position: 0; color: "transparent" }
                GradientStop { position: 0.5; color: Qt.rgba(1, 1, 1, 0.035) }
                GradientStop { position: 1; color: "transparent" }
            }
            NumberAnimation on y { from: -260; to: 2160; duration: 9000; loops: Animation.Infinite; running: root.animated }
        }
    }

    // ------------------------------------------------------------ Terminal (fond d'origine)
    Component {
        id: terminal
        Item {
            Image {   // le chat « respire » : la même image, plus lumineuse, en fondu
                anchors.fill: parent
                source: Qt.resolvedUrl("../images/Terminal-" + root.colorName + ".svg")
                sourceSize: Qt.size(Math.min(3840, root.width * 1.5), Math.min(2160, root.height * 1.5))
                SequentialAnimation on opacity {
                    loops: Animation.Infinite
                    NumberAnimation { from: 0; to: 0.55; duration: 3200; easing.type: Easing.InOutSine }
                    NumberAnimation { from: 0.55; to: 0; duration: 3200; easing.type: Easing.InOutSine }
                }
            }
            Rectangle {   // scintillement CRT occasionnel
                anchors.fill: parent; color: "black"; opacity: 0
                SequentialAnimation on opacity {
                    loops: Animation.Infinite
                    PauseAnimation { duration: 7000 }
                    NumberAnimation { to: 0.18; duration: 40 } NumberAnimation { to: 0.02; duration: 60 }
                    NumberAnimation { to: 0.12; duration: 40 } NumberAnimation { to: 0; duration: 120 }
                    PauseAnimation { duration: 4000 }
                }
            }
            Rectangle {   // curseur après « XadupiOS »
                x: 3448; y: 1808; width: 34; height: 62; color: root.accent; opacity: 0.6
                SequentialAnimation on visible { loops: Animation.Infinite
                    PropertyAction { value: true } PauseAnimation { duration: 530 }
                    PropertyAction { value: false } PauseAnimation { duration: 530 } }
            }
        }
    }

    // ------------------------------------------------------------ Labo
    Component {
        id: labo
        Item {
            Repeater {
                model: [[3, 7], [4, 6], [5, 5], [6, 4], [7, 3], [8, 2]]
                Rectangle {
                    x: modelData[0] * 216 + 4; y: modelData[1] * 216 + 4; width: 208; height: 208
                    color: root.accent; opacity: 0
                    SequentialAnimation on opacity {
                        loops: Animation.Infinite
                        PauseAnimation { duration: index * 350 }
                        NumberAnimation { to: 0.45; duration: 300; easing.type: Easing.OutQuad }
                        NumberAnimation { to: 0; duration: 1400; easing.type: Easing.InQuad }
                        PauseAnimation { duration: (5 - index) * 350 + 2200 }
                    }
                }
            }
            Rectangle {   // bande lumineuse : respiration
                x: 2370 - 30; width: 72; height: 2160; color: root.accent
                SequentialAnimation on opacity {
                    loops: Animation.Infinite
                    NumberAnimation { from: 0.05; to: 0.30; duration: 2200; easing.type: Easing.InOutSine }
                    NumberAnimation { from: 0.30; to: 0.05; duration: 2200; easing.type: Easing.InOutSine }
                }
            }
            Rectangle {   // case de progression suivante qui clignote
                x: 2840; y: 850; width: 36; height: 36; color: "#17140f"
                SequentialAnimation on opacity {
                    loops: Animation.Infinite
                    NumberAnimation { to: 1; duration: 80 } PauseAnimation { duration: 700 }
                    NumberAnimation { to: 0; duration: 80 } PauseAnimation { duration: 700 }
                }
            }
        }
    }

    // ------------------------------------------------------------ Plan
    Component {
        id: plan
        Item {
            Item {   // balayage radar
                x: 1920; y: 1060
                Shape {
                    x: -682; y: -682; width: 1364; height: 1364
                    ShapePath {
                        strokeWidth: 0
                        fillGradient: ConicalGradient {
                            centerX: 682; centerY: 682; angle: 0
                            GradientStop { position: 0.0; color: Qt.rgba(root.accent.r, root.accent.g, root.accent.b, 0.28) }
                            GradientStop { position: 0.12; color: "transparent" }
                            GradientStop { position: 1.0; color: "transparent" }
                        }
                        PathAngleArc { centerX: 682; centerY: 682; radiusX: 682; radiusY: 682; startAngle: 0; sweepAngle: 360 }
                    }
                    RotationAnimator on rotation { from: 0; to: 360; duration: 6000; loops: Animation.Infinite }
                }
            }
            Repeater {
                model: [[2180, 700], [2300, 1190], [1880, 1290], [1790, 1050]]
                Rectangle {
                    x: modelData[0] - 22; y: modelData[1] - 22; width: 44; height: 44; radius: 22
                    color: "transparent"; border.color: root.accent; border.width: 4
                    SequentialAnimation on scale {
                        loops: Animation.Infinite
                        PauseAnimation { duration: index * 600 }
                        NumberAnimation { from: 0.4; to: 2.2; duration: 1400; easing.type: Easing.OutQuad }
                        PauseAnimation { duration: (3 - index) * 600 + 400 }
                    }
                    SequentialAnimation on opacity {
                        loops: Animation.Infinite
                        PauseAnimation { duration: index * 600 }
                        NumberAnimation { from: 1; to: 0; duration: 1400 }
                        PauseAnimation { duration: (3 - index) * 600 + 400 }
                    }
                }
            }
        }
    }

    // ------------------------------------------------------------ Danger
    Component {
        id: danger
        Item {
            Repeater {
                model: [0, 2010]
                Item {   // bandes de danger qui défilent
                    y: modelData; width: 3840; height: 150; clip: true
                    Row {
                        id: stripes
                        x: -226
                        Repeater {
                            model: 26
                            Item {
                                width: 226; height: 150
                                Shape {
                                    ShapePath {
                                        fillColor: root.accent; strokeWidth: 0
                                        startX: 0; startY: 150
                                        PathLine { x: 113; y: 0 } PathLine { x: 226; y: 0 } PathLine { x: 113; y: 150 } PathLine { x: 0; y: 150 }
                                    }
                                }
                            }
                        }
                        NumberAnimation on x { from: -226; to: 0; duration: 1600; loops: Animation.Infinite }
                    }
                    Rectangle { anchors.fill: parent; color: "#14110c"; z: -1 }
                }
            }
            Shape {   // gyrophare autour du triangle
                x: 1920 - 1000; y: 980 - 1000; width: 2000; height: 2000
                ShapePath {
                    strokeWidth: 0
                    fillGradient: RadialGradient {
                        centerX: 1000; centerY: 1000; centerRadius: 1000; focalX: 1000; focalY: 1000
                        GradientStop { position: 0; color: Qt.rgba(root.accent.r, root.accent.g, root.accent.b, 0.22) }
                        GradientStop { position: 1; color: "transparent" }
                    }
                    PathAngleArc { centerX: 1000; centerY: 1000; radiusX: 1000; radiusY: 1000; startAngle: 0; sweepAngle: 360 }
                }
                SequentialAnimation on opacity {
                    loops: Animation.Infinite
                    NumberAnimation { from: 0.1; to: 1; duration: 700; easing.type: Easing.OutQuad }
                    NumberAnimation { from: 1; to: 0.1; duration: 1100; easing.type: Easing.InQuad }
                }
            }
        }
    }

    // ------------------------------------------------------------ Console
    Component {
        id: consoleAnim
        Item {
            id: con
            property var words: ["INIT", "SYNC", "CALIBRATE", "SUBJECT", "CHAMBER", "FIELD-GRID", "COOLANT", "PHOSPHOR",
                                 "SENSOR", "RELAY", "OK", "READY", "LOCK", "VECTOR", "FIELD", "MATRIX", "PURGE", "STANDBY"]
            function line() {
                var s = "[" + ("0000" + Math.floor(Math.random() * 99999)).slice(-5) + "." +
                        ("00" + Math.floor(Math.random() * 999)).slice(-3) + "] "
                for (var i = 0, n = 3 + Math.floor(Math.random() * 7); i < n; i++)
                    s += words[Math.floor(Math.random() * words.length)] + " "
                for (i = 0, n = 8 + Math.floor(Math.random() * 32); i < n; i++)
                    s += "0123456789ABCDEF"[Math.floor(Math.random() * 16)]
                return s
            }
            ListModel { id: logs }
            Component.onCompleted: { for (var i = 0; i < 60; i++) logs.append({ t: line(), o: 0.05 + Math.random() * 0.1 }) }
            Timer {
                interval: 260; running: true; repeat: true
                onTriggered: { logs.remove(0); logs.append({ t: con.line(), o: 0.08 + Math.random() * 0.14 }) }
            }
            Column {
                x: 80; y: 34
                Repeater {
                    model: logs
                    Text { height: 36; text: model.t; color: root.accent; opacity: model.o
                           font.family: "JetBrains Mono"; font.pixelSize: 26 }
                }
            }
            // panneau central redessiné par-dessus les journaux (l'image a déjà le panneau)
            Image {
                x: 1120; y: 534; width: 1600; height: 1066
                source: Qt.resolvedUrl("../images/Console-" + root.colorName + ".svg")
                sourceClipRect: Qt.rect(1120, 534, 1600, 1066)
                sourceSize: Qt.size(3840, 2160)
            }
            Repeater {   // barre de progression qui se remplit en boucle
                model: 24
                Rectangle {
                    x: 1120 + 212 + index * 49; y: 560 + 860; width: 38; height: 24
                    color: root.accent; visible: index < con.fill
                }
            }
            property int fill: 0
            Timer { interval: 180; running: true; repeat: true; onTriggered: con.fill = (con.fill + 1) % 30 }
            Rectangle {   // curseur après SYSTEM ONLINE
                x: 2250; y: 1300; width: 36; height: 60; color: root.accent
                SequentialAnimation on opacity { loops: Animation.Infinite
                    NumberAnimation { to: 1; duration: 1 } PauseAnimation { duration: 530 }
                    NumberAnimation { to: 0; duration: 1 } PauseAnimation { duration: 530 } }
            }
        }
    }
}
