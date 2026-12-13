// Menu démarrer XadupiOS : épinglées, recherche, toutes les applications, session.
// Les couleurs viennent du thème (Kirigami.Theme) : il suit Terminal comme Moderne.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.kirigami as Kirigami
import org.kde.coreaddons as KCoreAddons
import org.kde.plasma.private.kicker as Kicker
import org.kde.plasma.private.sessions as Sessions
import org.kde.plasma.plasma5support as P5S
import org.kde.plasma.extras as PlasmaExtras

PlasmoidItem {
    // remplit toute l'épaisseur de la barre, comme la liste des tâches (sinon icône plus petite)
    Plasmoid.constraintHints: Plasmoid.CanFillArea
    id: root
    switchWidth: Kirigami.Units.gridUnit * 10
    switchHeight: Kirigami.Units.gridUnit * 10
    preferredRepresentation: compactRepresentation
    Plasmoid.icon: Plasmoid.configuration.icon || "xadupios"
    toolTipMainText: "Applications"
    toolTipSubText: "Lancer une application, chercher, éteindre"

    readonly property real radius: Kirigami.Units.cornerRadius * 2

    KCoreAddons.KUser { id: user }
    Sessions.SessionManagement { id: session }

    Kicker.RootModel {
        id: rootModel
        autoPopulate: false
        appletInterface: root
        flat: true
        sorted: true
        showSeparators: false
        showAllApps: true
        showAllAppsCategorized: false
        showTopLevelItems: false
        showRecentApps: false
        showRecentDocs: false
        showRecentFolders: false
        showPowerSession: false
        showFavoritesPlaceholder: false
        Component.onCompleted: {
            favoritesModel.initForClient("org.xadupi.menu.favorites.instance-" + Plasmoid.id)
            if (!Plasmoid.configuration.favoritesInit) {
                favoritesModel.favorites = ["applications:org.xadupi.settings.desktop", "preferred://browser",
                    "preferred://filemanager", "applications:org.kde.konsole.desktop", "applications:org.kde.discover.desktop"]
                Plasmoid.configuration.favoritesInit = true
            }
            refresh()
        }
    }
    readonly property var favs: rootModel.favoritesModel
    readonly property var allApps: rootModel.count > 0 ? rootModel.modelForRow(0) : null

    Kicker.RunnerModel {
        id: runner
        appletInterface: root
        favoritesModel: root.favs
        mergeResults: true
        runners: ["krunner_services", "krunner_systemsettings", "calculator", "unitconverter", "baloosearch", "locations", "krunner_shell"]
    }
    readonly property var results: runner.count > 0 ? runner.modelForRow(0) : null

    // Remise à zéro faite dans fullRepresentation (le champ « search » n'est pas visible d'ici) ;
    // ici seulement la page, pour qu'elle soit déjà sur l'accueil à la prochaine ouverture.
    onExpandedChanged: if (!expanded) page = 0
    property int page: 0          // 0 = épinglées, 1 = toutes les applications

    function launch(model, row) { model.trigger(row, "", null); root.expanded = false }

    compactRepresentation: MouseArea {
        hoverEnabled: true
        Layout.minimumWidth: Kirigami.Units.iconSizes.medium
        Layout.preferredWidth: Math.max(Kirigami.Units.iconSizes.medium, height)
        onClicked: root.expanded = !root.expanded
        Kirigami.Icon {
            anchors.centerIn: parent
            // la barre « pilule » a une marge transparente : icône à la taille de celles des tâches
            width: parent.height * 0.62; height: width
            roundToIconSize: false
            source: Plasmoid.icon
            active: parent.containsMouse || root.expanded
        }
    }

    // Une case d'application (grille des épinglées)
    component Tuile: QQC2.AbstractButton {
        id: t
        property var mdl
        property int row
        property string label
        property var deco
        property bool pinned: true
        property var actions: []
        property string url: ""
        width: grid.cellWidth; height: grid.cellHeight
        hoverEnabled: true
        onClicked: root.launch(mdl, row)
        background: Rectangle {
            radius: root.radius
            color: t.hovered || t.activeFocus ? Qt.alpha(Kirigami.Theme.highlightColor, 0.22) : "transparent"
            border.width: t.activeFocus ? 1 : 0; border.color: Kirigami.Theme.highlightColor
        }
        contentItem: Item {
            Kirigami.Icon {
                id: ic; source: t.deco
                width: Kirigami.Units.iconSizes.large; height: width
                anchors { top: parent.top; topMargin: Kirigami.Units.largeSpacing; horizontalCenter: parent.horizontalCenter }
            }
            QQC2.Label {
                anchors { top: ic.bottom; topMargin: Kirigami.Units.smallSpacing; left: parent.left; right: parent.right; leftMargin: 2; rightMargin: 2 }
                text: t.label; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignTop
                elide: Text.ElideRight; maximumLineCount: 2; wrapMode: Text.Wrap; font.pointSize: Kirigami.Theme.smallFont.pointSize + 1
            }
        }
        TapHandler { acceptedButtons: Qt.RightButton; onTapped: (ev) => pinMenu.openFor(t, ev.position, t.mdl, t.row, true, "", t.actions, t.url) }
    }
    // Une ligne d'application (liste, résultats)
    component Ligne: QQC2.ItemDelegate {
        id: l
        property var mdl
        property int row
        property string nom: ""
        property var deco
        property string desc: ""
        property string favoriteId: ""
        property var actions: []
        property string url: ""
        width: ListView.view.width
        highlighted: ListView.isCurrentItem
        onClicked: root.launch(mdl, row)
        background: Rectangle {
            radius: root.radius
            color: l.hovered || l.highlighted ? Qt.alpha(Kirigami.Theme.highlightColor, l.highlighted ? 0.32 : 0.2) : "transparent"
        }
        contentItem: RowLayout {
            spacing: Kirigami.Units.largeSpacing
            Kirigami.Icon { source: l.deco; Layout.preferredWidth: Kirigami.Units.iconSizes.medium; Layout.preferredHeight: width }
            ColumnLayout {
                spacing: 0; Layout.fillWidth: true
                QQC2.Label { text: l.nom; Layout.fillWidth: true; elide: Text.ElideRight }
                QQC2.Label { text: l.desc; visible: text !== "" && text !== l.nom; opacity: 0.6; Layout.fillWidth: true; elide: Text.ElideRight; font: Kirigami.Theme.smallFont }
            }
        }
        TapHandler { acceptedButtons: Qt.RightButton; onTapped: (ev) => pinMenu.openFor(l, ev.position, l.mdl, l.row, false, l.favoriteId, l.actions, l.url) }
    }

    // Menu clic droit : menu Plasma natif (vraie fenêtre, ouvre sous le curseur, au-dessus du menu démarrer).
    // Ouvrir, Épingler/Détacher, puis les actions de l'application fournies par Kicker
    // (raccourcis de l'appli, ajouter au bureau/à la barre, modifier, désinstaller…).
    Component { id: menuItemComp; PlasmaExtras.MenuItem {} }
    PlasmaExtras.Menu {
        id: pinMenu
        property var mdl; property int row; property string fid
        function add(props, cb) {
            const it = menuItemComp.createObject(pinMenu, props)
            if (cb) it.clicked.connect(cb)
            addMenuItem(it)
        }
        function openFor(item, pos, m, r, isFav, f, actions, url) {
            clearMenuItems()
            mdl = m; row = r
            fid = isFav ? "#" + r : (f || "")
            add({ text: "Ouvrir", icon: "system-run" }, () => root.launch(m, r))
            if (isFav || fid !== "") {
                const pinned = isFav || root.favs.isFavorite(fid)
                add({ text: pinned ? "Détacher" : "Épingler", icon: pinned ? "window-unpin" : "pin" }, () => {
                    if (isFav) root.favs.removeFavorite(root.favs.favorites[r])
                    else if (root.favs.isFavorite(f)) root.favs.removeFavorite(f)
                    else root.favs.addFavorite(f, -1)
                })
            }
            // Raccourci sur le bureau : copie du .desktop dans le dossier Bureau, rendu exécutable (= de confiance)
            const path = (url || "").replace(/^file:\/\//, "")
            if (path.endsWith(".desktop")) {
                const q = "'" + decodeURIComponent(path).replace(/'/g, "'\\''") + "'"
                add({ text: "Épingler au bureau", icon: "user-desktop" }, () => {
                    exec.connectSource('d="$(xdg-user-dir DESKTOP)"; mkdir -p "$d"; f="$d/$(basename ' + q + ')"; cp -L --remove-destination ' + q + ' "$f" && chmod +x "$f"')
                })
            }
            let sep = true
            for (const a of (actions || [])) {
                if (!a || (a.actionId || "").startsWith("_kicker_favorite")) continue
                if (a.type === "separator" || a.type === "title") { sep = true; continue }
                if (!a.text) continue
                if (sep) { add({ separator: true }); sep = false }
                add({ text: a.text, icon: a.icon || "", enabled: !a.disabled },
                    () => { m.trigger(r, a.actionId, a.actionArgument); root.expanded = false })
            }
            visualParent = item
            open(pos.x, pos.y)
        }
    }

    fullRepresentation: Item {
        id: fullRep
        Layout.preferredWidth: Kirigami.Units.gridUnit * 34
        Layout.preferredHeight: Kirigami.Units.gridUnit * 30
        Layout.minimumWidth: Kirigami.Units.gridUnit * 26
        Layout.minimumHeight: Kirigami.Units.gridUnit * 22

        Keys.forwardTo: [search]

        // À chaque ouverture : accueil, recherche vide, listes en haut, et clavier dans la recherche.
        // La fenêtre popup n'est pas toujours active au moment où « expanded » passe à vrai :
        // on redonne le focus quelques fois pendant ~0,5 s jusqu'à ce qu'il tienne.
        function resetMenu() {
            search.text = ""
            root.page = 0
            grid.currentIndex = -1; grid.positionViewAtBeginning()
            appsView.currentIndex = -1; appsView.positionViewAtBeginning()
            resultsView.currentIndex = 0
        }
        Connections {
            target: root
            function onExpandedChanged() {
                if (root.expanded) { fullRep.resetMenu(); focusTimer.tries = 0; focusTimer.restart() }
                else { focusTimer.stop(); fullRep.resetMenu() }
            }
        }
        Timer {
            id: focusTimer
            property int tries: 0
            interval: 60; repeat: true
            onTriggered: {
                search.forceActiveFocus()
                if (search.activeFocus && Window.window && Window.window.active) { if (++tries > 2) stop() }
                else if (++tries > 10) stop()
            }
        }
        Component.onCompleted: if (root.expanded) { resetMenu(); focusTimer.restart() }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: Kirigami.Units.largeSpacing
            spacing: Kirigami.Units.largeSpacing

            // ---- recherche ----
            Kirigami.SearchField {
                id: search
                Layout.fillWidth: true
                placeholderText: "Rechercher une application, un réglage, un fichier…"
                onTextChanged: { runner.query = text; resultsView.currentIndex = 0 }
                Keys.onDownPressed: (searching ? resultsView : (root.page === 0 ? grid : appsView)).forceActiveFocus()
                Keys.onReturnPressed: if (searching && root.results && root.results.count > 0) root.launch(root.results, Math.max(0, resultsView.currentIndex))
                Keys.onEscapePressed: if (text) text = ""; else root.expanded = false
                readonly property bool searching: text.length > 0
            }

            // ---- en-tête de section ----
            RowLayout {
                visible: !search.searching
                Layout.fillWidth: true
                Kirigami.Heading { level: 4; text: root.page === 0 ? "Épinglées" : "Toutes les applications"; Layout.fillWidth: true }
                QQC2.Button {
                    flat: true
                    text: root.page === 0 ? "Toutes les applications" : "Retour"
                    icon.name: root.page === 0 ? "go-next" : "go-previous"
                    LayoutMirroring.enabled: root.page === 0
                    onClicked: root.page = 1 - root.page
                }
            }

            // ---- contenu ----
            StackLayout {
                Layout.fillWidth: true; Layout.fillHeight: true
                currentIndex: search.searching ? 2 : root.page

                GridView {
                    id: grid
                    clip: true
                    cellWidth: Math.floor(width / 5); cellHeight: Kirigami.Units.gridUnit * 5.5
                    model: root.favs
                    keyNavigationWraps: true
                    delegate: Tuile { mdl: root.favs; row: index; label: model.display; deco: model.decoration; actions: model.actionList || []; url: model.url ? model.url.toString() : "" }
                    Keys.onReturnPressed: if (currentIndex >= 0) root.launch(root.favs, currentIndex)
                    QQC2.Label {
                        anchors.centerIn: parent; visible: grid.count === 0; opacity: 0.6
                        text: "Clic droit sur une application pour l'épingler ici."
                    }
                }
                ListView {
                    id: appsView
                    clip: true; spacing: 2
                    model: root.allApps
                    section.property: "display"
                    section.criteria: ViewSection.FirstCharacter
                    section.delegate: Kirigami.ListSectionHeader { width: ListView.view.width; text: section.toUpperCase() }
                    delegate: Ligne { mdl: root.allApps; row: index; nom: model.display || ""; deco: model.decoration; desc: model.description || ""; favoriteId: model.favoriteId || ""; actions: model.actionList || []; url: model.url ? model.url.toString() : "" }
                    Keys.onReturnPressed: if (currentIndex >= 0) root.launch(root.allApps, currentIndex)
                    QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
                }
                ListView {
                    id: resultsView
                    clip: true; spacing: 2
                    model: root.results
                    delegate: Ligne { mdl: root.results; row: index; nom: model.display || ""; deco: model.decoration; desc: model.description || ""; favoriteId: model.favoriteId || ""; actions: model.actionList || []; url: model.url ? model.url.toString() : "" }
                    Keys.onReturnPressed: if (currentIndex >= 0) root.launch(root.results, currentIndex)
                    QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
                    QQC2.Label {
                        anchors.centerIn: parent; opacity: 0.6
                        visible: resultsView.count === 0 && !runner.querying
                        text: "Aucun résultat"
                    }
                }
            }

            // ---- pied : utilisateur et session ----
            Kirigami.Separator { Layout.fillWidth: true }
            RowLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.smallSpacing
                QQC2.AbstractButton {
                    id: me
                    hoverEnabled: true
                    Layout.fillWidth: true
                    onClicked: { root.expanded = false; exec.connectSource("setsid xadupi-settings comptes >/dev/null 2>&1 &") }
                    QQC2.ToolTip.visible: hovered; QQC2.ToolTip.text: "Mon compte et les réglages"
                    background: Rectangle { radius: root.radius; color: me.hovered ? Qt.alpha(Kirigami.Theme.highlightColor, 0.18) : "transparent" }
                    contentItem: RowLayout {
                        spacing: Kirigami.Units.largeSpacing
                        Kirigami.Avatar {
                            Layout.preferredWidth: Kirigami.Units.iconSizes.medium; Layout.preferredHeight: width
                            source: user.faceIconUrl; name: user.fullName || user.loginName
                        }
                        QQC2.Label { text: user.fullName || user.loginName; font.bold: true; elide: Text.ElideRight; Layout.fillWidth: true }
                    }
                }
                Repeater {
                    model: [
                        { t: "Verrouiller", i: "system-lock-screen", f: () => session.lock(), ok: session.canLock },
                        { t: "Veille", i: "system-suspend", f: () => session.suspend(), ok: session.canSuspend },
                        { t: "Se déconnecter", i: "system-log-out", f: () => session.requestLogout(0), ok: session.canLogout },
                        { t: "Redémarrer", i: "system-reboot", f: () => session.requestReboot(0), ok: session.canReboot },
                        { t: "Éteindre", i: "system-shutdown", f: () => session.requestShutdown(0), ok: session.canShutdown }
                    ]
                    QQC2.ToolButton {
                        required property var modelData
                        visible: modelData.ok
                        icon.name: modelData.i
                        display: QQC2.AbstractButton.IconOnly
                        text: modelData.t
                        QQC2.ToolTip.visible: hovered; QQC2.ToolTip.text: modelData.t; QQC2.ToolTip.delay: 300
                        onClicked: { root.expanded = false; modelData.f() }
                    }
                }
            }
        }
    }
    P5S.DataSource { id: exec; engine: "executable"; onNewData: (src) => disconnectSource(src) }
}
