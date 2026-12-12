// Écran de connexion XadupiOS (SDDM, Qt 6) — création originale
import QtQuick
import QtQuick.Controls
import QtQuick.Effects

Rectangle {
    id: root
    width: 1920; height: 1080
    color: "#0a0c0a"
    readonly property color accent: config.accent || "#ffb000"
    readonly property color txt: "#ece2d0"
    readonly property string mono: "JetBrains Mono"
    property int userIdx: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
    property int sessionIdx: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property string error: ""

    Connections {
        target: sddm
        function onLoginFailed() { root.error = "Mot de passe incorrect"; pw.text = ""; pw.forceActiveFocus(); shake.start() }
        function onLoginSucceeded() { root.error = "" }
    }

    Image {
        id: bg; anchors.fill: parent; source: config.background; fillMode: Image.PreserveAspectCrop; visible: false
    }
    MultiEffect { anchors.fill: bg; source: bg; blurEnabled: true; blur: 0.55; blurMax: 48; brightness: -0.12 }
    Rectangle { anchors.fill: parent; color: "#000"; opacity: 0.25 }

    // Horloge
    Column {
        anchors.horizontalCenter: parent.horizontalCenter
        y: parent.height * 0.1
        property date now: new Date()
        id: clk
        Timer { interval: 1000; running: true; repeat: true; onTriggered: clk.now = new Date() }
        Text { renderType: Text.CurveRendering;
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatTime(clk.now, "HH:mm"); color: root.txt
            font.family: root.mono; font.pixelSize: root.height * 0.11; font.weight: Font.Bold
        }
        Text { renderType: Text.CurveRendering;
            anchors.horizontalCenter: parent.horizontalCenter
            text: { const t = clk.now.toLocaleDateString(Qt.locale("fr_FR"), "dddd d MMMM"); return t.charAt(0).toUpperCase() + t.slice(1) }
            color: root.accent; font.family: root.mono; font.pixelSize: root.height * 0.024
        }
    }

    // Carte de connexion
    Rectangle {
        id: card
        width: Math.min(440, root.width * 0.8); height: col.implicitHeight + 56
        anchors.centerIn: parent; anchors.verticalCenterOffset: root.height * 0.08
        radius: 18; color: "#cc111311"; border.color: Qt.rgba(1, 0.69, 0, 0.45); border.width: 1
        SequentialAnimation on anchors.horizontalCenterOffset {
            id: shake; running: false
            NumberAnimation { to: -14; duration: 50 } NumberAnimation { to: 14; duration: 70 }
            NumberAnimation { to: -8; duration: 60 } NumberAnimation { to: 0; duration: 50 }
        }
        Column {
            id: col; anchors.centerIn: parent; width: parent.width - 56; spacing: 14
            Image {
                anchors.horizontalCenter: parent.horizontalCenter
                source: "file:///usr/share/icons/Xadupi/scalable/apps/xadupios.svg"
                width: 84; height: 84; sourceSize: Qt.size(168, 168)
            }
            // utilisateur (flèches pour changer s'il y en a plusieurs)
            Row {
                anchors.horizontalCenter: parent.horizontalCenter; spacing: 12
                Text { renderType: Text.CurveRendering; visible: userModel.count > 1; text: "‹"; color: root.accent; font.pixelSize: 26
                       MouseArea { anchors.fill: parent; onClicked: root.userIdx = (root.userIdx + userModel.count - 1) % userModel.count } }
                Text { renderType: Text.CurveRendering;
                    id: uname
                    property string login: userModel.data(userModel.index(root.userIdx, 0), Qt.UserRole + 1) || ""
                    property string real: userModel.data(userModel.index(root.userIdx, 0), Qt.UserRole + 2) || ""
                    text: real || login; color: root.txt; font.family: root.mono; font.pixelSize: 22; font.weight: Font.DemiBold
                }
                Text { renderType: Text.CurveRendering; visible: userModel.count > 1; text: "›"; color: root.accent; font.pixelSize: 26
                       MouseArea { anchors.fill: parent; onClicked: root.userIdx = (root.userIdx + 1) % userModel.count } }
            }
            TextField { renderType: Text.CurveRendering;
                id: pw
                width: parent.width; height: 44
                echoMode: TextInput.Password; placeholderText: "Mot de passe"
                color: root.txt; placeholderTextColor: "#80ece2d0"; font.family: root.mono; font.pixelSize: 16
                horizontalAlignment: TextInput.AlignHCenter
                background: Rectangle { radius: 10; color: "#0e0e0e"; border.color: pw.activeFocus ? root.accent : "#6e5028"; border.width: 1 }
                focus: true
                Keys.onReturnPressed: root.login()
                Keys.onEnterPressed: root.login()
                Component.onCompleted: forceActiveFocus()
            }
            Text { renderType: Text.CurveRendering; width: parent.width; horizontalAlignment: Text.AlignHCenter; visible: root.error !== ""
                   text: root.error; color: "#ff5c5c"; font.family: root.mono; font.pixelSize: 13 }
            Rectangle {
                width: parent.width; height: 44; radius: 10
                color: ma.pressed ? "#3a2a08" : (ma.containsMouse ? "#2a2010" : "transparent")
                border.color: root.accent; border.width: 1
                Text { renderType: Text.CurveRendering; anchors.centerIn: parent; text: "Se connecter  ›"; color: root.accent; font.family: root.mono; font.pixelSize: 15; font.weight: Font.DemiBold }
                MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true; onClicked: root.login() }
            }
            // session
            Row {
                anchors.horizontalCenter: parent.horizontalCenter; spacing: 10
                Text { renderType: Text.CurveRendering; text: "Session :"; color: "#968c78"; font.family: root.mono; font.pixelSize: 13 }
                Text { renderType: Text.CurveRendering;
                    text: (sessionModel.data(sessionModel.index(root.sessionIdx, 0), Qt.UserRole + 4) || "?") + (sessionModel.count > 1 ? "  ▾" : "")
                    color: root.txt; font.family: root.mono; font.pixelSize: 13
                    MouseArea { anchors.fill: parent; enabled: sessionModel.count > 1; cursorShape: Qt.PointingHandCursor
                                onClicked: root.sessionIdx = (root.sessionIdx + 1) % sessionModel.count }
                }
            }
        }
    }

    // Alimentation
    Row {
        anchors { bottom: parent.bottom; right: parent.right; margins: 28 }
        spacing: 22
        Repeater {
            model: [ { t: "Veille", a: "s", ok: sddm.canSuspend }, { t: "Redémarrer", a: "r", ok: sddm.canReboot }, { t: "Éteindre", a: "p", ok: sddm.canPowerOff } ]
            Text { renderType: Text.CurveRendering;
                visible: modelData.ok; text: modelData.t; color: pm.containsMouse ? root.accent : root.txt
                font.family: root.mono; font.pixelSize: 14
                MouseArea { id: pm; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                    onClicked: modelData.a === "s" ? sddm.suspend() : modelData.a === "r" ? sddm.reboot() : sddm.powerOff() }
            }
        }
    }
    Text { renderType: Text.CurveRendering;
        anchors { bottom: parent.bottom; left: parent.left; margins: 28 }
        text: "XADUPI//OS"; color: root.accent; opacity: 0.8; font.family: root.mono; font.pixelSize: 14; font.weight: Font.Bold
    }

    function login() {
        if (!uname.login) return
        root.error = ""
        sddm.login(uname.login, pw.text, root.sessionIdx)
    }
}
