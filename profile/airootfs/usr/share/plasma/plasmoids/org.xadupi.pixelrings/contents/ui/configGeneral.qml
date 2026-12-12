import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property string cfg_forme
    readonly property var formes: [ { k: "Cercle", t: "Cercle" }, { k: "Carre", t: "Carré arrondi" },
                                    { k: "Fleur", t: "Fleur" }, { k: "Goutte", t: "Goutte" } ]
    Kirigami.FormLayout {
        RowLayout {
            Kirigami.FormData.label: "Forme :"
            spacing: Kirigami.Units.largeSpacing
            Repeater {
                model: formes
                QQC2.Button {
                    checkable: true; checked: cfg_forme === modelData.k
                    implicitWidth: Kirigami.Units.gridUnit * 5; implicitHeight: Kirigami.Units.gridUnit * 5.5
                    onClicked: cfg_forme = modelData.k
                    contentItem: ColumnLayout {
                        Forme { Layout.alignment: Qt.AlignHCenter; Layout.preferredWidth: Kirigami.Units.gridUnit * 3
                                Layout.preferredHeight: width; forme: modelData.k; couleur: Kirigami.Theme.highlightColor }
                        QQC2.Label { Layout.alignment: Qt.AlignHCenter; text: modelData.t }
                    }
                }
            }
        }
    }
}
