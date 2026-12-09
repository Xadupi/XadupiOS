// Tuile d'accès rapide : grande icône + libellé
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

QQC2.AbstractButton {
    id: t
    property string iconName: ""
    readonly property color fg: Kirigami.Theme.textColor
    Layout.fillWidth: true
    hoverEnabled: true
    implicitHeight: Kirigami.Units.gridUnit * 4.5
    background: Rectangle {
        radius: Kirigami.Units.cornerRadius * 2
        // tuile pleine, sans cadre : le survol éclaircit le fond
        color: t.pressed ? Qt.rgba(t.fg.r, t.fg.g, t.fg.b, 0.16) : t.hovered ? Qt.rgba(t.fg.r, t.fg.g, t.fg.b, 0.11) : Qt.rgba(t.fg.r, t.fg.g, t.fg.b, 0.06)
    }
    contentItem: ColumnLayout {
        spacing: Kirigami.Units.smallSpacing
        Kirigami.Icon { source: t.iconName; implicitWidth: Kirigami.Units.iconSizes.medium; implicitHeight: implicitWidth; Layout.alignment: Qt.AlignHCenter }
        QQC2.Label { text: t.text; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; Layout.fillWidth: true; font: Kirigami.Theme.smallFont }
    }
}
