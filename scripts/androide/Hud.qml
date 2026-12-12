// Affichage « analyse » du thème Androïde (création originale XadupiOS), commun au fond animé et à
// l'écran de veille. Scène 3840x2160 (mise à l'échelle par le parent) ; image de base = grille d'hexagones.
import QtQuick
import QtQuick.Shapes

Item {
    id: hud
    width: 3840; height: 2160
    property bool dark: true
    property bool animated: true
    property color acc: dark ? "#3fb6e8" : "#1d8fc4"
    property color txt: dark ? "#d8ecf6" : "#0f2230"
    property color dim: dark ? "#6f8898" : "#6f8594"
    // données (0..100, °C, secondes) ; NaN = inconnu
    property real cpu: NaN
    property real ram: NaN
    property real temp: NaN
    property real uptime: NaN
    property date now: new Date()
    Timer { interval: 1000; running: true; repeat: true; onTriggered: hud.now = new Date() }

    function pct(v) { return isNaN(v) ? "—" : Math.round(v) + " %" }
    function duree(s) {
        if (isNaN(s)) return "—"
        const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60)
        return h > 0 ? h + " h " + (m < 10 ? "0" : "") + m : m + " min"
    }
    function hexPts(cx, cy, r) {
        let p = []
        for (let i = 0; i < 6; i++) { const a = Math.PI / 180 * (60 * i + 30); p.push(Qt.point(cx + r * Math.cos(a), cy + r * Math.sin(a))) }
        p.push(p[0]); return p
    }

    // fond : dégradé + grille d'hexagones dessinés dans la couleur du thème (redessinés si elle change)
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0; color: hud.dark ? Qt.darker(Qt.hsla(hud.acc.hslHue, .45, .09, 1), 1) : Qt.hsla(hud.acc.hslHue, .25, .985, 1) }
            GradientStop { position: 1; color: hud.dark ? Qt.hsla(hud.acc.hslHue, .45, .03, 1) : Qt.hsla(hud.acc.hslHue, .28, .91, 1) }
        }
    }
    Canvas {
        id: grid
        anchors.fill: parent
        renderStrategy: Canvas.Cooperative
        onPaint: {
            const g = getContext("2d"); g.reset()
            g.strokeStyle = Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, hud.dark ? .07 : .10); g.lineWidth = 1.5
            const r = 46, dx = r * Math.sqrt(3), dy = r * 1.5
            g.beginPath()
            for (let j = 0; j < 2160 / dy + 2; j++)
                for (let i = 0; i < 3840 / dx + 2; i++) {
                    const cx = i * dx + (j % 2 ? dx / 2 : 0), cy = j * dy
                    for (let k = 0; k <= 6; k++) {
                        const a = Math.PI / 180 * (60 * k + 30), x = cx + (r - 3) * Math.cos(a), y = cy + (r - 3) * Math.sin(a)
                        k ? g.lineTo(x, y) : g.moveTo(x, y)
                    }
                }
            g.stroke()
        }
        Connections { target: hud; function onAccChanged() { grid.requestPaint() } function onDarkChanged() { grid.requestPaint() } }
    }

    // ---- hexagones actifs (pulsation)
    Repeater {
        model: [ [2500, 520, 0], [2580, 655, 900], [1500, 1760, 1700], [1580, 1895, 400], [3300, 1500, 2300], [3220, 1365, 1300] ]
        Shape {
            anchors.fill: parent; preferredRendererType: Shape.CurveRenderer
            property real a: 0.25
            SequentialAnimation on a { running: hud.animated; loops: Animation.Infinite
                PauseAnimation { duration: modelData[2] }
                NumberAnimation { to: 0.9; duration: 1400; easing.type: Easing.InOutSine }
                NumberAnimation { to: 0.2; duration: 2200; easing.type: Easing.InOutSine } }
            ShapePath {
                strokeColor: Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, parent.a); strokeWidth: 2
                fillColor: Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, parent.a * (hud.dark ? 0.3 : 0.22))
                PathPolyline { path: hud.hexPts(modelData[0], modelData[1], 43) }
            }
        }
    }

    // ---- centre d'analyse
    Item {
        id: ctr
        x: 2620; y: 1080
        // graduations (tournent lentement)
        Canvas {
            id: ticks
            x: -640; y: -640; width: 1280; height: 1280
            onPaint: {
                const g = getContext("2d"); g.reset()
                g.strokeStyle = Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, 0.5)
                for (let k = 0; k < 120; k++) {
                    const a = k * 3 * Math.PI / 180, l = k % 10 === 0 ? 28 : 12
                    g.lineWidth = k % 10 === 0 ? 3 : 2
                    g.beginPath(); g.moveTo(640 + 620 * Math.cos(a), 640 + 620 * Math.sin(a))
                    g.lineTo(640 + (620 - l) * Math.cos(a), 640 + (620 - l) * Math.sin(a)); g.stroke()
                }
            }
            Connections { target: hud; function onAccChanged() { ticks.requestPaint() } }
            RotationAnimation on rotation { running: hud.animated; loops: Animation.Infinite; from: 0; to: 360; duration: 240000 }
        }
        Repeater {
            model: [ [620, 2, .35], [560, 1, .22], [300, 1.5, .4], [120, 2, .5] ]
            Rectangle { x: -modelData[0]; y: -modelData[0]; width: modelData[0] * 2; height: width; radius: width / 2
                        color: "transparent"; border.width: modelData[1]
                        border.color: Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, modelData[2]) }
        }
        // anneau en pointillés qui tourne en sens inverse
        Shape {
            x: -400; y: -400; width: 800; height: 800; preferredRendererType: Shape.CurveRenderer
            RotationAnimation on rotation { running: hud.animated; loops: Animation.Infinite; from: 360; to: 0; duration: 90000 }
            ShapePath { strokeColor: Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, .35); strokeWidth: 3; fillColor: "transparent"
                        strokeStyle: ShapePath.DashLine; dashPattern: [6, 10]
                        PathAngleArc { centerX: 400; centerY: 400; radiusX: 390; radiusY: 390; startAngle: 0; sweepAngle: 360 } }
        }
        // arc = utilisation du processeur
        Shape {
            x: -480; y: -480; width: 960; height: 960; preferredRendererType: Shape.CurveRenderer
            ShapePath { strokeColor: Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, .15); strokeWidth: 8; fillColor: "transparent"
                        PathAngleArc { centerX: 480; centerY: 480; radiusX: 470; radiusY: 470; startAngle: 0; sweepAngle: 360 } }
            ShapePath { strokeColor: Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, .8); strokeWidth: 8; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                        PathAngleArc { centerX: 480; centerY: 480; radiusX: 470; radiusY: 470; startAngle: -90
                            sweepAngle: Math.max(2, (isNaN(hud.cpu) ? 0 : hud.cpu) * 3.6)
                            Behavior on sweepAngle { NumberAnimation { duration: 800; easing.type: Easing.OutCubic } } } }
        }
        // balayage radar
        Shape {
            x: -300; y: -300; width: 600; height: 600; visible: hud.animated; preferredRendererType: Shape.CurveRenderer
            RotationAnimation on rotation { running: hud.animated; loops: Animation.Infinite; from: 0; to: 360; duration: 6000 }
            ShapePath { strokeWidth: 0; strokeColor: "transparent"
                fillGradient: ConicalGradient { centerX: 300; centerY: 300; angle: 0
                    GradientStop { position: 0.0; color: Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, .45) }
                    GradientStop { position: 0.12; color: Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, 0) }
                    GradientStop { position: 1.0; color: Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, 0) } }
                startX: 300; startY: 300
                PathAngleArc { centerX: 300; centerY: 300; radiusX: 296; radiusY: 296; startAngle: -45; sweepAngle: 45; moveToStart: false }
                PathLine { x: 300; y: 300 } }
        }
        // viseur + hexagone central
        Shape {
            x: -1000; y: -1000; width: 2000; height: 2000
            ShapePath { strokeColor: Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, .35); strokeWidth: 2; fillColor: "transparent"
                PathMove { x: 100; y: 1000 } PathLine { x: 340; y: 1000 } PathMove { x: 1660; y: 1000 } PathLine { x: 1900; y: 1000 }
                PathMove { x: 1000; y: 100 } PathLine { x: 1000; y: 340 } PathMove { x: 1000; y: 1660 } PathLine { x: 1000; y: 1900 } }
        }
        Shape {
            anchors.centerIn: parent; width: 1; height: 1; preferredRendererType: Shape.CurveRenderer
            scale: 1
            SequentialAnimation on scale { running: hud.animated; loops: Animation.Infinite
                NumberAnimation { to: 1.15; duration: 1600; easing.type: Easing.InOutSine }
                NumberAnimation { to: 1.0; duration: 1600; easing.type: Easing.InOutSine } }
            ShapePath { strokeColor: Qt.rgba(hud.acc.r, hud.acc.g, hud.acc.b, .85); strokeWidth: 3; fillColor: "transparent"
                PathPolyline { path: hud.hexPts(0, 0, 40) } }
        }
        Text { anchors.horizontalCenter: parent.horizontalCenter; y: 150; color: hud.acc; opacity: .85
               font.family: "JetBrains Mono"; font.pixelSize: 30; font.letterSpacing: 6
               text: "CPU " + hud.pct(hud.cpu) }
    }

    // ---- fiche (vraies données)
    Item {
        x: 340; y: 470
        Rectangle { x: 0; y: 100; width: 2; height: 1290; color: hud.acc; opacity: .5 }
        Rectangle { x: 0; y: 100; width: 860; height: 2; color: hud.acc; opacity: .5 }
        Row {
            x: 30; y: 40; spacing: 14
            Text { color: hud.acc; font.family: "JetBrains Mono"; font.pixelSize: 34; font.letterSpacing: 8; text: "ANALYSE EN COURS" }
            Rectangle { width: 20; height: 34; y: 4; color: hud.acc
                SequentialAnimation on opacity { running: hud.animated; loops: Animation.Infinite
                    NumberAnimation { to: 0; duration: 500 } NumberAnimation { to: 1; duration: 500 } } }
        }
        Column {
            x: 40; y: 150; spacing: 22
            Text { color: hud.dim; font.family: "JetBrains Mono"; font.pixelSize: 26; font.letterSpacing: 6; text: "HEURE" }
            Text { color: hud.txt; font.family: "Inter"; font.weight: Font.Light; font.pixelSize: 170; renderType: Text.CurveRendering
                   text: Qt.formatTime(hud.now, "hh:mm") }
            Text { color: hud.txt; opacity: .8; font.family: "Inter"; font.pixelSize: 44; renderType: Text.CurveRendering
                   text: { const t = hud.now.toLocaleDateString(Qt.locale("fr_FR"), "dddd d MMMM yyyy"); return t.charAt(0).toUpperCase() + t.slice(1) } }
            Item { width: 1; height: 30 }
            Repeater {
                model: [ { l: "PROCESSEUR", v: hud.pct(hud.cpu), f: hud.cpu / 100 },
                         { l: "MÉMOIRE", v: hud.pct(hud.ram), f: hud.ram / 100 },
                         { l: "TEMPÉRATURE", v: isNaN(hud.temp) ? "—" : Math.round(hud.temp) + " °C", f: hud.temp / 100 },
                         { l: "EN SERVICE", v: hud.duree(hud.uptime), f: -1 } ]
                Column {
                    spacing: 8
                    Text { color: hud.dim; font.family: "JetBrains Mono"; font.pixelSize: 24; font.letterSpacing: 6; text: modelData.l }
                    Text { color: hud.txt; opacity: .92; font.family: "Inter"; font.weight: Font.Light; font.pixelSize: 60; renderType: Text.CurveRendering; text: modelData.v }
                    Item {
                        width: 600; height: 6
                        Rectangle { anchors.fill: parent; color: hud.acc; opacity: .15 }
                        Rectangle { height: parent.height; color: hud.acc; opacity: .75
                            width: modelData.f < 0 ? parent.width : parent.width * Math.max(0, Math.min(1, isNaN(modelData.f) ? 0 : modelData.f))
                            Behavior on width { NumberAnimation { duration: 600 } } }
                    }
                    Item { width: 1; height: 12 }
                }
            }
        }
    }

    // ---- ligne de balayage horizontale (très discrète)
    Rectangle {
        width: parent.width; height: 3; color: hud.acc; opacity: hud.dark ? .08 : .1; visible: hud.animated
        NumberAnimation on y { running: hud.animated; loops: Animation.Infinite; from: 0; to: 2160; duration: 14000 }
    }
    Text { x: 340; y: 2000; color: hud.dim; font.family: "JetBrains Mono"; font.pixelSize: 24; font.letterSpacing: 5
           text: "UNITÉ XADUPI-07 · EN SERVICE " + hud.duree(hud.uptime) + " · CALIBRATION OK · XADUPIOS" }
}
