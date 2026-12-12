// Écran de connexion XadupiOS « Moderne » (inspiré de macOS, création originale)
import QtQuick
import QtQuick.Controls
import QtQuick.Effects

Rectangle {
    id: root
    width: 1920; height: 1080; color: "black"
    readonly property string ui: "Inter"
    property int userIdx: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
    property int sessionIdx: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property bool failed: false
    function u(role) { return userModel.data(userModel.index(userIdx, 0), Qt.UserRole + role) || "" }
    Connections {
        target: sddm
        function onLoginFailed() { root.failed = true; pw.text = ""; pw.forceActiveFocus(); shake.start() }
    }

    Image { id: bg; anchors.fill: parent; source: config.background; fillMode: Image.PreserveAspectCrop; visible: false }
    MultiEffect { anchors.fill: bg; source: bg; blurEnabled: true; blur: 0.8; blurMax: 64; brightness: -0.05; saturation: 0.15 }

    // date + heure en haut, comme sur macOS
    Column {
        id: clk; property date now: new Date()
        anchors.horizontalCenter: parent.horizontalCenter; y: root.height * 0.08
        Timer { interval: 1000; running: true; repeat: true; onTriggered: clk.now = new Date() }
        Text { renderType: Text.CurveRendering;
            anchors.horizontalCenter: parent.horizontalCenter
            text: { const t = clk.now.toLocaleDateString(Qt.locale("fr_FR"), "dddd d MMMM"); return t.charAt(0).toUpperCase() + t.slice(1) }
            color: "#eeffffff"; font.family: root.ui; font.pixelSize: root.height * 0.026; font.weight: Font.DemiBold
        }
        Text { renderType: Text.CurveRendering;
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatTime(clk.now, "HH:mm"); color: "#e6ffffff"
            font.family: root.ui; font.pixelSize: root.height * 0.15; font.weight: Font.Bold
        }
    }

    // utilisateur en bas au centre
    Column {
        id: box
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom; anchors.bottomMargin: root.height * 0.12
        spacing: 12
        SequentialAnimation on anchors.horizontalCenterOffset {
            id: shake; running: false
            NumberAnimation { to: -12; duration: 50 } NumberAnimation { to: 12; duration: 70 }
            NumberAnimation { to: -6; duration: 60 } NumberAnimation { to: 0; duration: 50 }
        }
        Item {
            width: 96; height: 96; anchors.horizontalCenter: parent.horizontalCenter
            Rectangle { id: av; anchors.fill: parent; radius: width / 2; color: "#55ffffff"; visible: false }
            // SDDM donne souvent ~/.face.icon, illisible pour l'utilisateur sddm (dossier perso en 700) :
            // on essaie ensuite la copie système (AccountsService, écrite par Paramètres > Comptes), puis le logo.
            Image { id: face; anchors.fill: parent
                    property int tryIdx: 0
                    readonly property var candidates: [root.u(4), "/var/lib/AccountsService/icons/" + root.u(1),
                                                       "/usr/share/sddm/faces/" + root.u(1) + ".face.icon",
                                                       "/usr/share/icons/hicolor/scalable/apps/xadupios.svg"].filter(x => x && x.indexOf("/") === 0)
                    onCandidatesChanged: tryIdx = 0
                    source: "file://" + candidates[Math.min(tryIdx, candidates.length - 1)]
                    sourceSize: Qt.size(192, 192); fillMode: Image.PreserveAspectCrop; visible: false; smooth: true; mipmap: true
                    onStatusChanged: if ((status === Image.Error || (status === Image.Ready && implicitWidth === 0)) && tryIdx < candidates.length - 1) tryIdx++ }
            // Masque rond lissé : sans maskThresholdMin/maskSpreadAtMin, MultiEffect coupe net (bord en escalier).
            MultiEffect { anchors.fill: parent; source: face; maskEnabled: true; maskSource: mask
                          maskThresholdMin: 0.5; maskSpreadAtMin: 1.0 }
            Rectangle { id: mask; anchors.fill: parent; radius: width / 2; visible: false; antialiasing: true
                        layer.enabled: true; layer.smooth: true; layer.textureSize: Qt.size(width * 2, height * 2) }
            Rectangle { anchors.fill: parent; radius: width / 2; color: "transparent"; border.color: "#66ffffff"; border.width: 1 }
        }
        Row {
            anchors.horizontalCenter: parent.horizontalCenter; spacing: 14
            Text { renderType: Text.CurveRendering; visible: userModel.count > 1; text: "‹"; color: "white"; font.pixelSize: 22
                   MouseArea { anchors.fill: parent; onClicked: root.userIdx = (root.userIdx + userModel.count - 1) % userModel.count } }
            Text { renderType: Text.CurveRendering; text: root.u(2) || root.u(1); color: "white"; font.family: root.ui; font.pixelSize: 19; font.weight: Font.DemiBold }
            Text { renderType: Text.CurveRendering; visible: userModel.count > 1; text: "›"; color: "white"; font.pixelSize: 22
                   MouseArea { anchors.fill: parent; onClicked: root.userIdx = (root.userIdx + 1) % userModel.count } }
        }
        TextField { renderType: Text.CurveRendering;
            id: pw
            width: 230; height: 34; anchors.horizontalCenter: parent.horizontalCenter
            echoMode: TextInput.Password; placeholderText: "Saisir le mot de passe"
            color: "white"; placeholderTextColor: "#b3ffffff"; font.family: root.ui; font.pixelSize: 13
            leftPadding: 14; rightPadding: 36
            background: Rectangle { radius: height / 2; color: "#40ffffff"; border.color: "#55ffffff"; border.width: 1 }
            focus: true
            Component.onCompleted: forceActiveFocus()
            Keys.onReturnPressed: root.login(); Keys.onEnterPressed: root.login()
            onTextChanged: root.failed = false
            Rectangle {
                anchors.right: parent.right; anchors.rightMargin: 5; anchors.verticalCenter: parent.verticalCenter
                width: 24; height: 24; radius: 12; color: pw.text ? "#e6ffffff" : "#33ffffff"
                Text { renderType: Text.CurveRendering; anchors.centerIn: parent; text: "→"; color: pw.text ? "#333" : "white"; font.pixelSize: 14; font.bold: true }
                MouseArea { anchors.fill: parent; onClicked: root.login() }
            }
        }
        Text { renderType: Text.CurveRendering;
            anchors.horizontalCenter: parent.horizontalCenter
            text: root.failed ? "Mot de passe incorrect" : (sessionModel.data(sessionModel.index(root.sessionIdx, 0), Qt.UserRole + 4) || "")
            color: root.failed ? "#ffd0d0" : "#ccffffff"; font.family: root.ui; font.pixelSize: 12
            MouseArea { anchors.fill: parent; enabled: !root.failed && sessionModel.count > 1; cursorShape: Qt.PointingHandCursor
                        onClicked: root.sessionIdx = (root.sessionIdx + 1) % sessionModel.count }
        }
    }

    // boutons ronds d'alimentation, en bas
    Row {
        anchors.horizontalCenter: parent.horizontalCenter; anchors.bottom: parent.bottom; anchors.bottomMargin: 28
        spacing: 34
        Repeater {
            model: [ { t: "Suspendre", g: "☾", a: "s", ok: sddm.canSuspend }, { t: "Redémarrer", g: "↻", a: "r", ok: sddm.canReboot },
                     { t: "Éteindre", g: "⏻", a: "p", ok: sddm.canPowerOff } ]
            Column {
                visible: modelData.ok; spacing: 6
                Rectangle {
                    width: 38; height: 38; radius: 19; anchors.horizontalCenter: parent.horizontalCenter
                    color: pm.containsMouse ? "#66ffffff" : "#33ffffff"
                    Text { renderType: Text.CurveRendering; anchors.centerIn: parent; text: modelData.g; color: "white"; font.pixelSize: 18 }
                    MouseArea { id: pm; anchors.fill: parent; hoverEnabled: true
                        onClicked: modelData.a === "s" ? sddm.suspend() : modelData.a === "r" ? sddm.reboot() : sddm.powerOff() }
                }
                Text { renderType: Text.CurveRendering; text: modelData.t; color: "#ddffffff"; font.family: root.ui; font.pixelSize: 11; anchors.horizontalCenter: parent.horizontalCenter }
            }
        }
    }
    function login() { if (root.u(1)) sddm.login(root.u(1), pw.text, root.sessionIdx) }
}
