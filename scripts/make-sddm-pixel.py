#!/usr/bin/env python3
"""Écrans de connexion SDDM « Pixel » (style Material, création originale) : un thème par couleur,
xadupi-pixel-<couleur>, fond = XadupiPixel-Formes-<Couleur> nocturne rendu en PNG (rsvg-convert).
Couleurs lues dans les schémas XadupiPixel<Couleur>Sombre (lancer make-pixel.py avant)."""
import re, shutil, subprocess
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share"
COULEURS = ["Bleu", "Vert", "Rose", "Sable", "Violet"]


def lit(scheme, groupe):
    t = (R / f"color-schemes/{scheme}.colors").read_text()
    bloc = t.split(f"[Colors:{groupe}]")[1]
    r, g, b = map(int, re.search(r"^BackgroundNormal=(\d+),(\d+),(\d+)", bloc, re.M).groups())
    return (r, g, b)


hexa = lambda c: "#%02x%02x%02x" % c
mix = lambda a, b, t: tuple(round(x + (y - x) * t) for x, y in zip(a, b))

QML = r'''// Écran de connexion XadupiOS « Pixel » (style Material, création originale)
import QtQuick
import QtQuick.Controls
import QtQuick.Effects

Rectangle {
    id: root
    width: 1920; height: 1080; color: config.surface
    readonly property string ui: "Roboto"
    readonly property real s: Math.min(width / 1920, height / 1080)
    property int userIdx: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
    property int sessionIdx: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property bool failed: false
    function u(role) { return userModel.data(userModel.index(userIdx, 0), Qt.UserRole + role) || "" }
    Connections {
        target: sddm
        function onLoginFailed() { root.failed = true; pw.text = ""; pw.forceActiveFocus(); shake.start() }
    }

    Image { anchors.fill: parent; source: config.background; fillMode: Image.PreserveAspectCrop; smooth: true }
    Rectangle { anchors.fill: parent; color: config.surface; opacity: 0.35 }

    // horloge empilée (heures / minutes) en deux tons, comme le widget Pixel
    Column {
        id: clk; property date now: new Date()
        anchors.left: parent.left; anchors.leftMargin: root.width * 0.1
        anchors.verticalCenter: parent.verticalCenter
        spacing: -root.s * 60
        Timer { interval: 1000; running: true; repeat: true; onTriggered: clk.now = new Date() }
        Text { renderType: Text.CurveRendering; text: Qt.formatTime(clk.now, "HH"); color: config.accent
               font.family: root.ui; font.pixelSize: root.s * 260; font.weight: Font.Normal }
        Text { renderType: Text.CurveRendering; text: Qt.formatTime(clk.now, "mm"); color: config.onsurface
               font.family: root.ui; font.pixelSize: root.s * 260; font.weight: Font.Light }
        Item { width: 1; height: 140 * root.s }   // écart entre les minutes et la date
        Rectangle {
            width: dt.implicitWidth + 40 * root.s; height: 52 * root.s; radius: height / 2; color: config.container
            Text { renderType: Text.CurveRendering; id: dt; anchors.centerIn: parent; color: config.oncontainer; font.family: root.ui; font.pixelSize: 22 * root.s
                   text: { const t = clk.now.toLocaleDateString(Qt.locale("fr_FR"), "dddd d MMMM"); return t.charAt(0).toUpperCase() + t.slice(1) } }
        }
    }

    // carte de connexion très arrondie
    Rectangle {
        id: card
        width: 440 * root.s; height: col.implicitHeight + 72 * root.s; radius: 36 * root.s
        anchors.right: parent.right; anchors.rightMargin: root.width * 0.1
        anchors.verticalCenter: parent.verticalCenter
        color: config.card
        SequentialAnimation on anchors.rightMargin {
            id: shake; running: false
            NumberAnimation { to: root.width * 0.1 - 14; duration: 50 } NumberAnimation { to: root.width * 0.1 + 14; duration: 70 }
            NumberAnimation { to: root.width * 0.1 - 6; duration: 60 } NumberAnimation { to: root.width * 0.1; duration: 50 }
        }
        Column {
            id: col; anchors.centerIn: parent; width: parent.width - 72 * root.s; spacing: 18 * root.s
            Item {
                width: 112 * root.s; height: width; anchors.horizontalCenter: parent.horizontalCenter
                Rectangle { anchors.fill: parent; radius: width / 2; color: config.container }
                Text { renderType: Text.CurveRendering; anchors.centerIn: parent; visible: face.status !== Image.Ready; text: (root.u(2) || root.u(1)).charAt(0).toUpperCase()
                       color: config.oncontainer; font.family: root.ui; font.pixelSize: 48 * root.s }
                Image { id: face; anchors.fill: parent; anchors.margins: 4 * root.s
                        property int tryIdx: 0
                        readonly property var candidates: [root.u(4), "/var/lib/AccountsService/icons/" + root.u(1),
                                                           "/usr/share/sddm/faces/" + root.u(1) + ".face.icon"].filter(x => x && x.indexOf("/") === 0)
                        onCandidatesChanged: tryIdx = 0
                        source: candidates.length ? "file://" + candidates[Math.min(tryIdx, candidates.length - 1)] : ""
                        sourceSize: Qt.size(224, 224); fillMode: Image.PreserveAspectCrop; visible: false
                        onStatusChanged: if (status === Image.Error && tryIdx < candidates.length - 1) tryIdx++ }
                MultiEffect { anchors.fill: parent; anchors.margins: 4 * root.s; source: face; visible: face.status === Image.Ready
                              maskEnabled: true; maskSource: mask; maskThresholdMin: 0.5; maskSpreadAtMin: 1.0 }
                Rectangle { id: mask; anchors.fill: parent; anchors.margins: 4 * root.s; radius: width / 2; visible: false; antialiasing: true
                            layer.enabled: true; layer.smooth: true; layer.textureSize: Qt.size(width * 2, height * 2) }
            }
            Row {
                anchors.horizontalCenter: parent.horizontalCenter; spacing: 16 * root.s
                Text { renderType: Text.CurveRendering; visible: userModel.count > 1; text: "‹"; color: config.onsurface; font.pixelSize: 30 * root.s
                       MouseArea { anchors.fill: parent; onClicked: root.userIdx = (root.userIdx + userModel.count - 1) % userModel.count } }
                Text { renderType: Text.CurveRendering; text: root.u(2) || root.u(1); color: config.onsurface; font.family: root.ui; font.pixelSize: 28 * root.s }
                Text { renderType: Text.CurveRendering; visible: userModel.count > 1; text: "›"; color: config.onsurface; font.pixelSize: 30 * root.s
                       MouseArea { anchors.fill: parent; onClicked: root.userIdx = (root.userIdx + 1) % userModel.count } }
            }
            TextField { renderType: Text.CurveRendering;
                id: pw
                width: parent.width; height: 60 * root.s
                echoMode: TextInput.Password; placeholderText: "Mot de passe"
                color: config.onsurface; placeholderTextColor: config.muted; font.family: root.ui; font.pixelSize: 19 * root.s
                leftPadding: 26 * root.s; rightPadding: 70 * root.s
                background: Rectangle { radius: height / 2; color: config.field
                                        border.color: pw.activeFocus ? config.accent : "transparent"; border.width: 2 }
                focus: true
                Component.onCompleted: forceActiveFocus()
                Keys.onReturnPressed: root.login(); Keys.onEnterPressed: root.login()
                onTextChanged: root.failed = false
                Rectangle {
                    anchors.right: parent.right; anchors.rightMargin: 7 * root.s; anchors.verticalCenter: parent.verticalCenter
                    width: 46 * root.s; height: width; radius: width / 2; color: pw.text ? config.accent : config.container
                    Text { renderType: Text.CurveRendering; anchors.centerIn: parent; text: "→"; color: pw.text ? config.onaccent : config.oncontainer; font.pixelSize: 22 * root.s }
                    MouseArea { anchors.fill: parent; onClicked: root.login() }
                }
            }
            Text { renderType: Text.CurveRendering;
                anchors.horizontalCenter: parent.horizontalCenter
                text: root.failed ? "Mot de passe incorrect" : (sessionModel.data(sessionModel.index(root.sessionIdx, 0), Qt.UserRole + 4) || "")
                color: root.failed ? "#ffb4ab" : config.muted; font.family: root.ui; font.pixelSize: 16 * root.s
                MouseArea { anchors.fill: parent; enabled: !root.failed && sessionModel.count > 1; cursorShape: Qt.PointingHandCursor
                            onClicked: root.sessionIdx = (root.sessionIdx + 1) % sessionModel.count }
            }
        }
    }

    // boutons d'alimentation : pastilles tonales
    Row {
        anchors.right: parent.right; anchors.rightMargin: root.width * 0.1
        anchors.bottom: parent.bottom; anchors.bottomMargin: 48 * root.s
        spacing: 14 * root.s
        Repeater {
            model: [ { t: "Veille", g: "☾", a: "s", ok: sddm.canSuspend }, { t: "Redémarrer", g: "↻", a: "r", ok: sddm.canReboot },
                     { t: "Éteindre", g: "⏻", a: "p", ok: sddm.canPowerOff } ]
            Rectangle {
                visible: modelData.ok
                width: lb.implicitWidth + 64 * root.s; height: 48 * root.s; radius: height / 2
                color: pm.containsMouse ? config.accent : config.container
                Row { anchors.centerIn: parent; spacing: 10 * root.s
                      Text { renderType: Text.CurveRendering; text: modelData.g; color: pm.containsMouse ? config.onaccent : config.oncontainer; font.pixelSize: 18 * root.s }
                      Text { renderType: Text.CurveRendering; id: lb; text: modelData.t; color: pm.containsMouse ? config.onaccent : config.oncontainer; font.family: root.ui; font.pixelSize: 16 * root.s } }
                MouseArea { id: pm; anchors.fill: parent; hoverEnabled: true
                    onClicked: modelData.a === "s" ? sddm.suspend() : modelData.a === "r" ? sddm.reboot() : sddm.powerOff() }
            }
        }
    }
    function login() { if (root.u(1)) sddm.login(root.u(1), pw.text, root.sessionIdx) }
}
'''

for c in COULEURS:
    acc = lit(f"XadupiPixel{c}Sombre", "Selection")
    bg = lit(f"XadupiPixel{c}Sombre", "Window")
    d = R / f"sddm/themes/xadupi-pixel-{c.lower()}"
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    (d / "Main.qml").write_text(QML)
    subprocess.run(["rsvg-convert", "-w", "1920", "-h", "1080", "-o", str(d / "fond.png"),
                    str(R / f"wallpapers/XadupiPixel-Formes-{c}/contents/images_dark/3840x2160.svg")], check=True)
    conf = {"background": "fond.png", "accent": hexa(acc), "onaccent": hexa(mix(acc, (0, 0, 0), .72)),
            "surface": hexa(bg), "onsurface": hexa(mix(acc, (255, 255, 255), .82)),
            "card": hexa(mix(bg, acc, .08)), "field": hexa(mix(bg, acc, .16)),
            "container": hexa(mix(acc, bg, .7)), "oncontainer": hexa(mix(acc, (255, 255, 255), .55)),
            "muted": hexa(mix(acc, bg, .4))}
    (d / "theme.conf").write_text("[General]\n" + "".join(f"{k}={v}\n" for k, v in conf.items()))
    (d / "metadata.desktop").write_text(f"""[SddmGreeterTheme]
Name=XadupiOS Pixel {c}
Description=Écran de connexion XadupiOS, style Pixel (Material), couleur {c.lower()}
Author=XadupiOS
License=GPL-3.0
Type=sddm-theme
Version=1.0
MainScript=Main.qml
ConfigFile=theme.conf
QtVersion=6
""")
    print("ok", d.name)
