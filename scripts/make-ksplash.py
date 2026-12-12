#!/usr/bin/env python3
"""Boutique d'animations de chargement KDE (ksplash) : génère ksplash-store/<id>/ + <id>.tar.gz
et le catalogue ksplash-store.json, lus par Paramètres > Écran de démarrage.
Chaque paquet est un look-and-feel qui ne contient que contents/splash (installé sans droits root
dans ~/.local/share/plasma/look-and-feel). Aperçus : rendus avec qml6 (QT_QPA_PLATFORM=offscreen)."""
import json, os, shutil, subprocess, tarfile, tempfile
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LNF = f"{R}/profile/airootfs/usr/share/plasma/look-and-feel"
OUT = f"{R}/ksplash-store"
RAW = "https://raw.githubusercontent.com/Xadupi/XadupiOS/main"
LOGO_BLANC = f"{LNF}/org.xadupi.splash-moderne/contents/splash/images/logo.png"
LOGO_AMBRE = f"{LNF}/org.xadupi.splash/contents/splash/images/logo.png"

def teinte(src, rgb, dst):
    im = Image.open(src).convert("RGBA")
    a = im.getchannel("A")
    out = Image.new("RGBA", im.size, rgb + (255,)); out.putalpha(a); out.save(dst)

# Chaque Splash.qml reçoit « stage » (1 à 6) de ksplashqml.
THEMES = {
"xadupi-terminal": ("XadupiOS Terminal", "Journal de démarrage qui défile en ambre, curseur clignotant.", "ambre", r'''
import QtQuick
Rectangle {
    id: root; color: "#0b0906"; property int stage
    readonly property var lignes: ["[ OK ] session : préparation", "[ OK ] kwin : compositeur prêt",
        "[ OK ] plasmashell : bureau", "[ OK ] réseau : connecté", "[ OK ] services utilisateur", "[ OK ] bienvenue"]
    Image { id: logo; source: "images/logo.png"; width: 110; height: 110; smooth: true
            anchors { horizontalCenter: parent.horizontalCenter; bottom: col.top; bottomMargin: 36 } }
    Column {
        id: col; anchors.centerIn: parent; anchors.verticalCenterOffset: 60; width: 360; spacing: 6
        Repeater {
            model: Math.min(root.stage, 6)
            Text { text: root.lignes[index]; color: "#ffb000"; font.family: "JetBrains Mono"; font.pixelSize: 15
                   opacity: 0; NumberAnimation on opacity { to: 1; duration: 250 } }
        }
        Text { text: "▌"; color: "#ffb000"; font.family: "JetBrains Mono"; font.pixelSize: 15
               SequentialAnimation on opacity { loops: Animation.Infinite
                   NumberAnimation { to: 0; duration: 450 } NumberAnimation { to: 1; duration: 450 } } }
    }
}'''),
"xadupi-orbite": ("XadupiOS Orbite", "Logo blanc et points en orbite, l'orbite se remplit au fil du chargement.", "blanc", r'''
import QtQuick
Rectangle {
    id: root; color: "#05060a"; property int stage
    Image { anchors.centerIn: parent; source: "images/logo.png"; width: 110; height: 110; smooth: true
            opacity: 0; NumberAnimation on opacity { to: 1; duration: 700 } }
    Item {
        anchors.centerIn: parent; width: 230; height: 230
        RotationAnimator on rotation { from: 0; to: 360; duration: 2600; loops: Animation.Infinite }
        Repeater {
            model: 12
            Rectangle {
                readonly property real a: index / 12 * 2 * Math.PI
                width: 8; height: 8; radius: 4; color: "white"
                x: 115 + 110 * Math.cos(a) - 4; y: 115 + 110 * Math.sin(a) - 4
                opacity: index < root.stage * 2 ? 1 : 0.18
                Behavior on opacity { NumberAnimation { duration: 300 } }
            }
        }
    }
}'''),
"xadupi-clair": ("XadupiOS Clair", "Fond blanc, logo sombre et barre fine : pour les thèmes clairs.", "sombre", r'''
import QtQuick
Rectangle {
    id: root; color: "#f4f4f2"; property int stage
    Image { id: logo; anchors.centerIn: parent; anchors.verticalCenterOffset: -25; source: "images/logo.png"
            width: 120; height: 120; smooth: true; opacity: 0; NumberAnimation on opacity { to: 1; duration: 600 } }
    Rectangle {
        anchors { top: logo.bottom; topMargin: 40; horizontalCenter: parent.horizontalCenter }
        width: 220; height: 6; radius: 3; color: Qt.rgba(0, 0, 0, 0.12)
        Rectangle { height: parent.height; radius: 3; color: "#1c1c1e"
                    width: Math.max(height, parent.width * Math.min(root.stage, 6) / 6)
                    Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } } }
    }
}'''),
"aurore": ("Aurore", "Halos colorés qui dérivent lentement, logo au centre.", "blanc", r'''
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
}'''),
"points": ("Trois points", "Minimal : trois points qui rebondissent sur fond noir.", None, r'''
import QtQuick
Rectangle {
    id: root; color: "black"; property int stage
    Row {
        anchors.centerIn: parent; spacing: 18
        Repeater { model: 3
            Rectangle { width: 14; height: 14; radius: 7; color: "white"
                SequentialAnimation on y { loops: Animation.Infinite
                    PauseAnimation { duration: index * 150 }
                    NumberAnimation { to: -16; duration: 300; easing.type: Easing.OutQuad }
                    NumberAnimation { to: 0; duration: 300; easing.type: Easing.InQuad }
                    PauseAnimation { duration: (2 - index) * 150 } } } }
    }
}'''),
}

GRAB = r'''import QtQuick
import QtQuick.Window
Window { width: 1280; height: 720; visible: true
  Loader { id: l; anchors.fill: parent; source: Qt.application.arguments[Qt.application.arguments.length - 2]; onLoaded: item.stage = 4 }
  Timer { interval: 2500; running: true; onTriggered: l.grabToImage(r => { r.saveToFile(Qt.application.arguments[Qt.application.arguments.length - 1]); Qt.quit() }) } }
'''

def main():
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    tmp = tempfile.mkdtemp(); grab = f"{tmp}/grab.qml"; open(grab, "w").write(GRAB)
    cat = []
    for tid, (name, desc, logo, qml) in THEMES.items():
        pid = f"org.xadupi.splash-{tid}"
        d = f"{OUT}/{tid}/{pid}"; os.makedirs(f"{d}/contents/splash/images"); os.makedirs(f"{d}/contents/previews")
        open(f"{d}/contents/splash/Splash.qml", "w").write(qml.lstrip())
        img = f"{d}/contents/splash/images/logo.png"
        if logo == "blanc": shutil.copy(LOGO_BLANC, img)
        elif logo == "ambre": shutil.copy(LOGO_AMBRE, img)
        elif logo == "sombre": teinte(LOGO_BLANC, (28, 28, 30), img)
        if tid == "aurore":   # halos dégradés (un cercle plein faisait des bords durs)
            import numpy as np
            y, x = np.mgrid[-1:1:256j, -1:1:256j]; a = np.clip(1 - np.hypot(x, y), 0, 1) ** 2
            for i, c in enumerate([(255, 138, 61), (138, 92, 255), (47, 211, 196)]):
                h = np.zeros((256, 256, 4), np.uint8); h[..., :3] = c; h[..., 3] = (a * 255).astype(np.uint8)
                Image.fromarray(h, "RGBA").save(f"{d}/contents/splash/images/halo{i}.png")
        json.dump({"KPackageStructure": "Plasma/LookAndFeel",
                   "KPlugin": {"Authors": [{"Name": "XadupiOS"}], "Description": desc, "Id": pid,
                               "License": "GPL-2.0-or-later", "Name": name, "Version": "1.0"},
                   "X-Plasma-APIVersion": "2"}, open(f"{d}/metadata.json", "w"), ensure_ascii=False, indent=4)
        prev = f"{d}/contents/previews/splash.png"
        subprocess.run(["qml6", grab, "--", f"{d}/contents/splash/Splash.qml", prev], timeout=20,
                       env=dict(os.environ, QT_QPA_PLATFORM="offscreen"), stderr=subprocess.DEVNULL)
        im = Image.open(prev); im.thumbnail((640, 360)); im.save(f"{OUT}/{tid}/preview.png")
        with tarfile.open(f"{OUT}/{tid}.tar.gz", "w:gz") as t: t.add(d, arcname=pid)
        cat.append({"id": pid, "name": name, "description": desc,
                    "preview": f"{RAW}/ksplash-store/{tid}/preview.png", "url": f"{RAW}/ksplash-store/{tid}.tar.gz"})
    json.dump(cat, open(f"{R}/ksplash-store.json", "w"), ensure_ascii=False, indent=2)
    shutil.rmtree(tmp); print(len(cat), "animations")

main()
