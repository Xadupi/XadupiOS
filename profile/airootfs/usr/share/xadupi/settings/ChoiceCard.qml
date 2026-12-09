// Carte cliquable : aperçu (image ou contenu libre) + titre + description, état « choisi »
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

QQC2.AbstractButton {
    id: c
    property string title: ""
    property string description: ""
    property url image: ""
    property bool selected: false
    property real ratio: 0.5625
    property bool hasPreview: image != "" || pv.children.length > 1
    default property alias preview: pv.data
    readonly property color fg: Kirigami.Theme.textColor
    Layout.fillWidth: true
    Layout.alignment: Qt.AlignTop
    hoverEnabled: true
    padding: Kirigami.Units.smallSpacing
    background: Rectangle {
        radius: Kirigami.Units.cornerRadius * 2
        color: c.pressed ? Qt.rgba(c.fg.r, c.fg.g, c.fg.b, 0.12) : c.hovered ? Qt.rgba(c.fg.r, c.fg.g, c.fg.b, 0.08) : Qt.rgba(c.fg.r, c.fg.g, c.fg.b, 0.035)
        // seul le choix actif a un contour (couleur d'accent)
        border.width: c.selected ? 2 : 0
        border.color: Kirigami.Theme.highlightColor
        Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
    }
    contentItem: ColumnLayout {
        spacing: Kirigami.Units.smallSpacing
        Item {
            id: pv
            visible: c.hasPreview
            Layout.fillWidth: true
            Layout.preferredHeight: width * c.ratio
            clip: true
            Image {
                anchors.fill: parent
                visible: c.image != ""
                source: c.image
                fillMode: Image.PreserveAspectCrop
                sourceSize.width: 480
                asynchronous: true; smooth: true; mipmap: true
            }
        }
        RowLayout {
            Layout.fillWidth: true
            Layout.leftMargin: Kirigami.Units.smallSpacing
            Layout.rightMargin: Kirigami.Units.smallSpacing
            QQC2.Label { text: c.title; font.bold: true; wrapMode: Text.Wrap; Layout.fillWidth: true }
            Kirigami.Icon { source: "checkmark"; visible: c.selected; color: Kirigami.Theme.highlightColor; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
        }
        QQC2.Label {
            visible: c.description !== ""
            text: c.description; wrapMode: Text.Wrap; opacity: 0.7
            font: Kirigami.Theme.smallFont
            Layout.fillWidth: true
            Layout.leftMargin: Kirigami.Units.smallSpacing
            Layout.rightMargin: Kirigami.Units.smallSpacing
            Layout.bottomMargin: Kirigami.Units.smallSpacing
        }
    }
}
