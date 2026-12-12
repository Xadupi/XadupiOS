// Fond d'écran animé « Androïde » (création originale XadupiOS) : affichage d'analyse avec les vraies
// données du système. Couleurs = thème KDE actif (accent, clair/sombre).
import QtQuick
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import org.kde.ksysguard.sensors as Sensors

WallpaperItem {
    id: root
    readonly property bool animated: root.configuration.Animated !== false
    readonly property color fondTheme: Kirigami.Theme.backgroundColor
    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 1500 }
    Sensors.Sensor { id: ram; sensorId: "memory/physical/usedPercent"; updateRateLimit: 2000 }
    Sensors.Sensor { id: tmp; sensorId: "cpu/all/averageTemperature"; updateRateLimit: 3000 }
    Sensors.Sensor { id: upt; sensorId: "os/system/uptime"; updateRateLimit: 30000 }
    Rectangle { anchors.fill: parent; color: "#05090d" }
    Hud {
        anchors.centerIn: parent
        scale: Math.max(root.width / 3840, root.height / 2160)
        animated: root.animated
        dark: root.fondTheme.hslLightness < 0.5
        acc: Kirigami.Theme.highlightColor
        txt: Kirigami.Theme.textColor
        dim: Kirigami.Theme.disabledTextColor
        cpu: cpu.value === undefined ? NaN : Number(cpu.value)
        ram: ram.value === undefined ? NaN : Number(ram.value)
        temp: tmp.value === undefined ? NaN : Number(tmp.value)
        uptime: upt.value === undefined ? NaN : Number(upt.value)
    }
}
