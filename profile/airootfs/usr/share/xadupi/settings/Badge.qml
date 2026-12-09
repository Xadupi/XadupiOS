// Pastille d'état (texte court + couleur)
import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Rectangle {
    property string text: ""
    property color tint: Kirigami.Theme.highlightColor
    implicitWidth: l.implicitWidth + Kirigami.Units.largeSpacing * 2
    implicitHeight: l.implicitHeight + Kirigami.Units.smallSpacing * 1.5
    radius: height / 2
    color: Qt.rgba(tint.r, tint.g, tint.b, 0.18)
    border.width: 1
    border.color: Qt.rgba(tint.r, tint.g, tint.b, 0.55)
    QQC2.Label { id: l; anchors.centerIn: parent; text: parent.text; color: parent.tint; font: Kirigami.Theme.smallFont }
}
