import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    property alias cfg_Animated: anim.checked
    QQC2.CheckBox { id: anim; Kirigami.FormData.label: "Animations :"; text: "Anneaux, balayage et pulsations" }
}
