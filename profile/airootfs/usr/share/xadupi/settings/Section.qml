// Bloc en carte : titre + sous-titre + contenu
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Rectangle {
    id: s
    property string title: ""
    property string subtitle: ""
    property string icon: ""
    default property alias content: col.data
    readonly property real pad: Kirigami.Units.largeSpacing * 1.5
    readonly property color fg: Kirigami.Theme.textColor
    Layout.fillWidth: true
    implicitHeight: lay.implicitHeight + 2 * pad
    radius: Kirigami.Units.cornerRadius * 2
    color: Qt.rgba(fg.r, fg.g, fg.b, 0.045)
    border.width: 1
    border.color: Qt.rgba(fg.r, fg.g, fg.b, 0.10)
    ColumnLayout {
        id: lay
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: s.pad }
        spacing: Kirigami.Units.largeSpacing
        RowLayout {
            visible: s.title !== ""
            Layout.fillWidth: true
            spacing: Kirigami.Units.largeSpacing
            Kirigami.Icon { visible: s.icon !== ""; source: s.icon; implicitWidth: Kirigami.Units.iconSizes.medium; implicitHeight: implicitWidth }
            ColumnLayout {
                spacing: 0
                Layout.fillWidth: true
                Kirigami.Heading { text: s.title; level: 3; Layout.fillWidth: true; wrapMode: Text.Wrap }
                QQC2.Label { visible: s.subtitle !== ""; text: s.subtitle; wrapMode: Text.Wrap; opacity: 0.7; Layout.fillWidth: true }
            }
        }
        ColumnLayout { id: col; Layout.fillWidth: true; spacing: Kirigami.Units.largeSpacing }
    }
}
