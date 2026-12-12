// Horloge façon écran d'accueil Material : heures et minutes empilées, grosses et arrondies,
// en deux tons de la couleur d'accent, puis la date dans une pastille.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as Plasma5Support

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    // forme : celle du widget, ou celle du thème Pixel (~/.config/xadupi/pixel-forme) si « Comme le thème »
    property string formeTheme: "Cercle"
    Plasma5Support.DataSource {
        engine: "executable"; interval: 5000
        connectedSources: ["cat ~/.config/xadupi/pixel-forme 2>/dev/null"]
        onNewData: (src, data) => { const f = (data.stdout || "").trim(); if (/^(Cercle|Carre|Fleur|Goutte)$/.test(f)) root.formeTheme = f }
    }
    readonly property string forme: /^(Cercle|Carre|Fleur|Goutte)$/.test(Plasmoid.configuration.forme) ? Plasmoid.configuration.forme : formeTheme
    property date now: new Date()
    readonly property color acc: Kirigami.Theme.highlightColor
    readonly property bool dark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
    // deuxième ton : accent éclairci (sombre) ou foncé (clair)
    readonly property color acc2: dark ? Qt.lighter(acc, 1.25) : Qt.darker(acc, 1.35)
    Timer { interval: 1000; running: true; repeat: true; triggeredOnStart: true; onTriggered: root.now = new Date() }

    fullRepresentation: Item {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 10
        Layout.minimumHeight: Kirigami.Units.gridUnit * 12
        Layout.preferredWidth: Kirigami.Units.gridUnit * 14
        Layout.preferredHeight: Kirigami.Units.gridUnit * 18
        // forme tonale derrière l'heure (choisie dans la configuration du widget)
        Forme {
            anchors.horizontalCenter: parent.horizontalCenter
            y: (parent.height - dateBox.height - Kirigami.Units.largeSpacing * 1.5 - height) / 2
            width: Math.min(parent.width, parent.height - dateBox.height); height: width
            visible: Plasmoid.configuration.fond
            forme: root.forme
            // la forme sert de fond, de la couleur de la carte des ressources
            couleur: root.dark ? Qt.rgba(0.11, 0.11, 0.14, 0.82) : Qt.rgba(0.96, 0.95, 0.99, 0.88)
        }
        ColumnLayout {
            anchors.fill: parent
            spacing: 0
            Repeater {
                // style : heures et minutes empilées, ou sur une ligne
                model: Plasmoid.configuration.style === "Ligne" ? [Qt.formatTime(root.now, "HH:mm")]
                                                                 : [Qt.formatTime(root.now, "HH"), Qt.formatTime(root.now, "mm")]
                Text {
                    Layout.alignment: Qt.AlignHCenter
                    Layout.fillHeight: true
                    text: modelData
                    color: index === 0 ? root.acc : root.acc2
                    font.family: "Roboto"; font.weight: Font.Medium
                    font.pixelSize: Plasmoid.configuration.style === "Ligne" ? Math.min(parent.height * 0.4, parent.width * 0.3)
                                                                             : Math.min(parent.height * 0.38, parent.width * 0.6)
                    lineHeight: 0.85
                    verticalAlignment: Text.AlignVCenter
                    style: Text.Raised; styleColor: Qt.rgba(0, 0, 0, root.dark ? 0.35 : 0.06)
                }
            }
            Rectangle {
                id: dateBox
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: Kirigami.Units.largeSpacing * 1.5   // la date ne colle pas aux minutes
                radius: height / 2
                implicitHeight: dateTxt.implicitHeight + Kirigami.Units.largeSpacing
                implicitWidth: dateTxt.implicitWidth + Kirigami.Units.largeSpacing * 3
                color: root.dark ? Qt.rgba(0.11, 0.11, 0.14, 0.82) : Qt.rgba(0.96, 0.95, 0.99, 0.88)
                Text {
                    id: dateTxt; anchors.centerIn: parent
                    text: root.now.toLocaleDateString(Qt.locale(), "dddd d MMMM")
                    color: root.dark ? "white" : Qt.darker(root.acc, 1.8)
                    font.family: "Roboto"; font.pixelSize: Kirigami.Units.gridUnit * 1.05; font.weight: Font.Medium
                }
            }
        }
    }
}
