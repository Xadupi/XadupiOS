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

    // forme choisie ici = forme du thème Pixel (icônes, boutons, autres widgets) : xadupi-pixel --forme
    Plasma5Support.DataSource { id: exe; engine: "executable"; onNewData: (src) => disconnectSource(src) }
    Connections {
        target: Plasmoid.configuration
        function onFormeChanged() {
            const f = Plasmoid.configuration.forme
            if (/^(Cercle|Carre|Fleur|Goutte)$/.test(f))
                exe.connectSource("[ \"$(cat ~/.config/xadupi/pixel-forme 2>/dev/null)\" = " + f + " ] || xadupi-pixel --forme " + f)
        }
    }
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
        // carte de fond, comme le widget des ressources
        Rectangle {
            anchors.fill: parent
            radius: Kirigami.Units.gridUnit * 2
            color: root.dark ? Qt.rgba(0.11, 0.11, 0.14, 0.82) : Qt.rgba(0.96, 0.95, 0.99, 0.88)
        }
        // forme tonale derrière l'heure (choisie dans la configuration du widget)
        Forme {
            anchors.horizontalCenter: parent.horizontalCenter
            y: (parent.height - dateBox.height - Kirigami.Units.largeSpacing * 1.5 - height) / 2
            width: Math.min(parent.width, parent.height - dateBox.height) * 0.9; height: width
            forme: Plasmoid.configuration.forme || "Cercle"
            couleur: Qt.rgba(root.acc.r, root.acc.g, root.acc.b, root.dark ? 0.2 : 0.14)
        }
        ColumnLayout {
            anchors.fill: parent; anchors.margins: Kirigami.Units.largeSpacing * 1.5
            spacing: 0
            Repeater {
                model: [Qt.formatTime(root.now, "HH"), Qt.formatTime(root.now, "mm")]
                Text {
                    Layout.alignment: Qt.AlignHCenter
                    Layout.fillHeight: true
                    text: modelData
                    color: index === 0 ? root.acc : root.acc2
                    font.family: "Roboto"; font.weight: Font.Medium
                    font.pixelSize: Math.min(parent.height * 0.38, parent.width * 0.6)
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
                color: Qt.rgba(root.acc.r, root.acc.g, root.acc.b, root.dark ? 0.28 : 0.16)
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
