// Grille qui calcule son nombre de colonnes d'après la largeur disponible
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

GridLayout {
    property real minCard: Kirigami.Units.gridUnit * 11
    readonly property real avail: parent ? parent.width : width
    Layout.fillWidth: true
    columnSpacing: Kirigami.Units.largeSpacing
    rowSpacing: Kirigami.Units.largeSpacing
    columns: Math.max(1, Math.floor((avail + columnSpacing) / (minCard + columnSpacing)))
}
