// Grille qui calcule son nombre de colonnes d'après la largeur disponible.
// Même largeur de base pour toutes les cellules, puis étirement à parts égales
// (sans ça, GridLayout élargit les colonnes selon leur contenu).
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
    function sizeCells() {
        for (let i = 0; i < children.length; ++i) {
            const c = children[i]
            if (c instanceof Repeater) continue
            c.Layout.preferredWidth = minCard
            c.Layout.fillWidth = true
        }
    }
    onMinCardChanged: sizeCells()
    onChildrenChanged: sizeCells()
}
