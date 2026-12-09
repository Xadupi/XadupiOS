// En-tête de page : grande icône + titre + description
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

RowLayout {
    id: ph
    property string icon: ""
    property string title: ""
    property string subtitle: ""
    Layout.fillWidth: true
    Layout.bottomMargin: Kirigami.Units.smallSpacing
    spacing: Kirigami.Units.largeSpacing
    Kirigami.Icon { visible: ph.icon !== ""; source: ph.icon; implicitWidth: Kirigami.Units.iconSizes.large; implicitHeight: implicitWidth; Layout.alignment: Qt.AlignTop }
    ColumnLayout {
        spacing: Kirigami.Units.smallSpacing / 2
        Layout.fillWidth: true
        Kirigami.Heading { text: ph.title; level: 1; Layout.fillWidth: true; wrapMode: Text.Wrap }
        QQC2.Label { visible: text !== ""; text: ph.subtitle; wrapMode: Text.Wrap; opacity: 0.75; Layout.fillWidth: true }
    }
}
