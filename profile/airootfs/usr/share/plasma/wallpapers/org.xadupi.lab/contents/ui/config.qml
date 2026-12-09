import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: page
    property string cfg_Design
    property string cfg_Color
    property alias cfg_Animated: anim.checked

    readonly property var designs: [["Terminal", "Terminal (chat d'origine)"], ["Labo", "Salle de test"], ["Plan", "Plan technique"],
                                    ["Danger", "Zone expérimentale"], ["Console", "Console centrale"]]
    readonly property var colors: [["Auto", "Suivre le thème"], ["Ambre", "Ambre"], ["Phosphore", "Vert phosphore"],
                                   ["Glace", "Cyan glacé"], ["Cobalt", "Bleu cobalt"], ["Neon", "Magenta néon"],
                                   ["Alerte", "Rouge alerte"], ["Mono", "Gris monochrome"]]
    function idx(list, v) { for (var i = 0; i < list.length; i++) if (list[i][0] === v) return i; return 0 }

    QQC2.ComboBox {
        Kirigami.FormData.label: "Décor :"
        model: page.designs.map(function (d) { return d[1] })
        currentIndex: page.idx(page.designs, page.cfg_Design)
        onActivated: page.cfg_Design = page.designs[currentIndex][0]
    }
    QQC2.ComboBox {
        Kirigami.FormData.label: "Couleur :"
        model: page.colors.map(function (d) { return d[1] })
        currentIndex: page.idx(page.colors, page.cfg_Color)
        onActivated: page.cfg_Color = page.colors[currentIndex][0]
    }
    QQC2.CheckBox { id: anim; text: "Animations" }
}
