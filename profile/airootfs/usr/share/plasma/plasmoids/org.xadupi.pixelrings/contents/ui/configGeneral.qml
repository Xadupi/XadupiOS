import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property string cfg_forme
    property string cfg_style
    property alias cfg_infos: extraBox.checked
    readonly property var formes: [ { k: "Theme", t: "Comme le thème" }, { k: "Cercle", t: "Cercle" }, { k: "Carre", t: "Carré arrondi" },
                                    { k: "Fleur", t: "Fleur" }, { k: "Goutte", t: "Goutte" } ]
    readonly property var styles: [ { k: "Anneaux", t: "Anneaux" }, { k: "Barres", t: "Barres" } ]
    Kirigami.FormLayout {
        GridLayout {
            Kirigami.FormData.label: "Forme :"
            columns: 3; columnSpacing: Kirigami.Units.largeSpacing; rowSpacing: Kirigami.Units.largeSpacing
            Repeater {
                model: formes
                QQC2.Button {
                    checkable: true; checked: cfg_forme === modelData.k
                    implicitWidth: Kirigami.Units.gridUnit * 6; implicitHeight: Kirigami.Units.gridUnit * 5.5
                    onClicked: cfg_forme = modelData.k
                    contentItem: ColumnLayout {
                        Item {
                            Layout.alignment: Qt.AlignHCenter; Layout.preferredWidth: Kirigami.Units.gridUnit * 3; Layout.preferredHeight: width
                            Forme { anchors.fill: parent; visible: modelData.k !== "Theme"; forme: modelData.k; couleur: Kirigami.Theme.highlightColor }
                            Kirigami.Icon { anchors.fill: parent; visible: modelData.k === "Theme"; source: "preferences-desktop-theme" }
                        }
                        QQC2.Label { Layout.alignment: Qt.AlignHCenter; text: modelData.t }
                    }
                }
            }
        }
        QQC2.ComboBox {
            Kirigami.FormData.label: "Style :"
            model: styles.map(x => x.t)
            currentIndex: Math.max(0, styles.findIndex(x => x.k === cfg_style))
            onActivated: (i) => cfg_style = styles[i].k
        }
        QQC2.CheckBox { id: extraBox; text: "Afficher réseau, mémoire et durée d'allumage" }
    }
}
