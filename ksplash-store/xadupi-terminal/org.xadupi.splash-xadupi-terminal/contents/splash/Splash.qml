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
}