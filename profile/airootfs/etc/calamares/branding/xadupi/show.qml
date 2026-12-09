import QtQuick 2.15
import calamares.slideshow 1.0

Presentation {
    id: presentation
    property var lines: [
        "> Copie du système en cours...",
        "> Noyau LTS : stabilité avant tout.",
        "> Btrfs + snapshots : chaque mise à jour est réversible depuis GRUB.",
        "> Steam, Gamemode et MangoHud sont déjà prêts pour jouer.",
        "> LibreOffice, Firefox, Thunderbird : bureautique prête à l'emploi.",
        "> Git, Python, Node.js, VS Code : environnement de dev inclus.",
        "> Discover + Flatpak : des milliers d'applis en un clic.",
        "> Laisse ton PC inactif 3 min... surprise dans le terminal."
    ]
    property int idx: 0
    Timer { interval: 6000; running: presentation.activatedInCalamares; repeat: true
            onTriggered: presentation.idx = (presentation.idx + 1) % presentation.lines.length }
    Slide {
        Rectangle {
            anchors.fill: parent; color: "#0a0c0a"
            Image { anchors.fill: parent; source: "welcome.svg"; fillMode: Image.PreserveAspectCrop; opacity: 0.18 }
            Column {
                anchors.centerIn: parent; spacing: 24
                Text { text: "XADUPI//OS"; color: "#ffb000"; font.family: "JetBrains Mono"; font.pixelSize: 44; font.bold: true
                       anchors.horizontalCenter: parent.horizontalCenter }
                Rectangle { width: 640; height: 2; color: "#ffb000"; opacity: 0.5 }
                Text { text: presentation.lines[presentation.idx] + "_"; color: "#ece2d0"; font.family: "JetBrains Mono"; font.pixelSize: 18
                       width: 640; wrapMode: Text.WordWrap; horizontalAlignment: Text.AlignHCenter }
            }
        }
    }
    function onActivate() {}
    function onLeave() {}
}
