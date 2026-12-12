// Paramètres XadupiOS : regroupe les réglages propres à XadupiOS.
// Lancé par /usr/local/bin/xadupi-settings (runtime qml de Qt 6).
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Kirigami.ApplicationWindow {
    id: app
    title: "Paramètres XadupiOS"
    width: Kirigami.Units.gridUnit * 50
    height: Kirigami.Units.gridUnit * 34
    minimumWidth: Kirigami.Units.gridUnit * 34
    minimumHeight: Kirigami.Units.gridUnit * 24

    // Transparence (le flou derrière est demandé à KWin par xadupi-settings-ui) :
    // suit le réglage Flou de XadupiOS (faible / fort)
    property real opacityBg: 0.72
    readonly property color bg: Kirigami.Theme.backgroundColor
    color: Qt.rgba(bg.r, bg.g, bg.b, opacityBg)

    // ---------- exécution de commandes ----------
    property var _cbs: ({})
    property int _n: 0
    // Pont vers le shell : xadupi-settings lance un petit exécuteur bash qui surveille
    // ce dossier (N.req → N.out / N.err / N.rc). Le moteur « executable » de Plasma
    // ne fonctionne pas hors de plasmashell.
    readonly property var _args: Qt.application.arguments
    readonly property var cats: ["Personnalisation", "Fenêtres et bureau", "Réseau", "Écrans et son", "Périphériques", "Accessibilité", "Applications", "Comptes et sécurité", "Système"]
    readonly property string bridge: _args[_args.length - 1]
    readonly property string startPage: _args[_args.length - 2]
    property var _pending: ({})
    // PUT synchrone n'écrit rien sur file:// (Qt 6) : écriture asynchrone, puis suite
    function _put(path, text, done) {
        const x = new XMLHttpRequest()
        x.onreadystatechange = () => { if (x.readyState === XMLHttpRequest.DONE && done) done() }
        x.open("PUT", "file://" + path); x.send(text)
    }
    function _get(path) {
        const x = new XMLHttpRequest(); x.open("GET", "file://" + path, false)
        try { x.send() } catch (e) { return null }
        return x.responseText === undefined ? null : x.responseText
    }
    function run(cmd, cb) {
        const n = ++_n
        _pending[n] = cb || null
        _put(bridge + "/" + n + ".cmd", cmd, () =>          // marqueur écrit une fois la commande complète
            _put(bridge + "/" + n + ".req", "1", () => poll.start()))
        return n
    }
    Timer {
        id: poll; interval: 120; repeat: true
        onTriggered: {
            let left = 0
            for (const k in app._pending) {
                const rc = app._get(app.bridge + "/" + k + ".rc")
                if (rc === null || rc === "") { left++; continue }
                const cb = app._pending[k]; delete app._pending[k]
                // page déjà fermée quand la réponse arrive : on ignore
                if (cb) try { cb((app._get(app.bridge + "/" + k + ".out") || "").trim(), parseInt(rc), (app._get(app.bridge + "/" + k + ".err") || "").trim()) } catch (e) {}
            }
            if (!left) stop()
        }
    }
    function q(s) { return "'" + String(s).replace(/'/g, "'\\''") + "'" }
    function toast(t) { showPassiveNotification(t, 4000) }
    function openByName(n) { const i = pages.findIndex(p => p.name === n); if (i >= 0) openEntry(i) }
    function themeLabel(s) {
        const m = { "ModerneClair": "Moderne clair", "ModerneSombre": "Moderne sombre", "Neon": "Néon" }
        const n = String(s).replace("XadupiTerminal", "").replace(/^Xadupi/, "") || "Ambre"
        return m[n] || n
    }
    readonly property var catIcons: ({ "Personnalisation": "preferences-desktop-theme", "Fenêtres et bureau": "preferences-system-windows",
        "Réseau": "preferences-system-network", "Écrans et son": "preferences-desktop-display", "Périphériques": "input-keyboard",
        "Accessibilité": "preferences-desktop-accessibility", "Applications": "applications-other",
        "Comptes et sécurité": "security-high", "Système": "preferences-system" })

    // ---------- navigation ----------
    // Entrées du menu, groupées par catégorie (comme Configuration du système).
    // page = page de l'appli ; kcm = module KDE chargé DANS l'appli (objet Kcm, C++) ;
    // cmd = autre application (seulement Discover)
    readonly property var pages: [
        { cat: "", sub: "", name: "Accueil",         icon: "go-home",                        page: homePage },
        { cat: "Personnalisation", sub: "Style", name: "Thème",           icon: "preferences-desktop-color",      page: themePage },
        { cat: "Personnalisation", sub: "Style", name: "Flou",            icon: "preferences-desktop-effects",    page: blurPage },
        { cat: "Personnalisation", sub: "Style", name: "Icônes",          icon: "preferences-desktop-icons",      page: iconsPage },
        { cat: "Personnalisation", sub: "Style", name: "Couleurs", icon: "preferences-desktop-color", kcm: "kcm_colors" },
        { cat: "Personnalisation", sub: "Style", name: "Polices", icon: "preferences-desktop-font", kcm: "kcm_fonts" },
        { cat: "Personnalisation", sub: "Style", name: "Curseur", icon: "preferences-desktop-cursors", kcm: "kcm_cursortheme" },
        { cat: "Personnalisation", sub: "Bureau", name: "Fond d'écran",    icon: "preferences-desktop-wallpaper",  page: wallPage },
        { cat: "Personnalisation", sub: "Bureau", name: "Bureau",          icon: "preferences-desktop-plasma",     page: deskPage },
        { cat: "Personnalisation", sub: "Bureau", name: "Écran de veille", icon: "preferences-desktop-screensaver", page: ssPage },
        { cat: "Personnalisation", sub: "Démarrage et sons", name: "Écran de démarrage", icon: "preferences-desktop-splash", page: plymouthPage },
        { cat: "Personnalisation", sub: "Démarrage et sons", name: "Sons du système", icon: "preferences-desktop-sound", kcm: "kcm_soundtheme" },
        { cat: "Fenêtres et bureau", sub: "Fenêtres", name: "Comportement des fenêtres", icon: "preferences-system-windows-actions", kcm: "kcm_kwinoptions" },
        { cat: "Fenêtres et bureau", sub: "Fenêtres", name: "Règles des fenêtres", icon: "preferences-system-windows-actions", kcm: "kcm_kwinrules" },
        { cat: "Fenêtres et bureau", sub: "Fenêtres", name: "Changement de fenêtre", icon: "preferences-system-tabbox", kcm: "kcm_kwintabbox" },
        { cat: "Fenêtres et bureau", sub: "Espace de travail", name: "Bureaux virtuels", icon: "preferences-desktop-virtual", kcm: "kcm_kwin_virtualdesktops" },
        { cat: "Fenêtres et bureau", sub: "Espace de travail", name: "Activités", icon: "preferences-activities", kcm: "kcm_activities" },
        { cat: "Fenêtres et bureau", sub: "Espace de travail", name: "Bords de l'écran", icon: "preferences-desktop-screen-edges", kcm: "kcm_kwinscreenedges" },
        { cat: "Fenêtres et bureau", sub: "Espace de travail", name: "Comportement général", icon: "preferences-desktop", kcm: "kcm_workspace" },
        { cat: "Fenêtres et bureau", sub: "Effets", name: "Effets du bureau", icon: "preferences-desktop-effects",    kcm: "kcm_kwin_effects" },
        { cat: "Fenêtres et bureau", sub: "Effets", name: "Animations", icon: "preferences-desktop-animations", kcm: "kcm_animations" },
        { cat: "Fenêtres et bureau", sub: "Effets", name: "Scripts KWin", icon: "preferences-system-windows-script-test", kcm: "kcm_kwin_scripts" },
        { cat: "Réseau", sub: "Internet", name: "Connexions",      icon: "preferences-system-network",     kcm: "kcm_networkmanagement" },
        { cat: "Réseau", sub: "Internet", name: "4G / WWAN",       icon: "network-mobile",                 page: wwanPage },
        { cat: "Réseau", sub: "Internet", name: "Point d'accès", icon: "network-wireless-hotspot", kcm: "kcm_mobile_hotspot" },
        { cat: "Réseau", sub: "Sécurité et accès", name: "WireGuard",       icon: "network-vpn",                    page: wgPage },
        { cat: "Réseau", sub: "Sécurité et accès", name: "Proxy", icon: "preferences-system-network-proxy", kcm: "kcm_proxy" },
        { cat: "Réseau", sub: "Sécurité et accès", name: "Bureau à distance", icon: "krfb", kcm: "kcm_krdpserver" },
        { cat: "Réseau", sub: "Sans fil", name: "Bluetooth",       icon: "preferences-system-bluetooth",   kcm: "kcm_bluetooth" },
        { cat: "Écrans et son", sub: "Affichage", name: "Écrans",          icon: "preferences-desktop-display",    kcm: "kcm_kscreen" },
        { cat: "Écrans et son", sub: "Affichage", name: "Éclairage nocturne", icon: "redshift-status-on", kcm: "kcm_nightlight" },
        { cat: "Écrans et son", sub: "Audio", name: "Son",             icon: "preferences-desktop-sound",      kcm: "kcm_pulseaudio" },
        { cat: "Périphériques", sub: "Saisie", name: "Clavier",         icon: "preferences-desktop-keyboard",   kcm: "kcm_keyboard" },
        { cat: "Périphériques", sub: "Saisie", name: "Souris",          icon: "preferences-desktop-mouse",      kcm: "kcm_mouse" },
        { cat: "Périphériques", sub: "Saisie", name: "Pavé tactile",    icon: "input-touchpad",                 kcm: "kcm_touchpad" },
        { cat: "Périphériques", sub: "Saisie", name: "Écran tactile", icon: "input-touchscreen", kcm: "kcm_touchscreen" },
        { cat: "Périphériques", sub: "Saisie", name: "Tablette graphique", icon: "input-tablet", kcm: "kcm_tablet" },
        { cat: "Périphériques", sub: "Saisie", name: "Manettes", icon: "input-gamepad", kcm: "kcm_gamecontroller" },
        { cat: "Périphériques", sub: "Branchements", name: "Imprimantes",     icon: "printer",                        kcm: "kcm_printer_manager" },
        { cat: "Périphériques", sub: "Branchements", name: "Supports amovibles", icon: "drive-removable-media", kcm: "kcm_device_automounter" },
        { cat: "Périphériques", sub: "Branchements", name: "Actions des périphériques", icon: "device-notifier", kcm: "kcm_solid_actions" },
        { cat: "Périphériques", sub: "Branchements", name: "Thunderbolt", icon: "preferences-desktop-thunderbolt", kcm: "kcm_bolt" },
        { cat: "Périphériques", sub: "Alimentation", name: "Énergie",         icon: "preferences-system-power-management", kcm: "kcm_powerdevilprofilesconfig" },
        { cat: "Accessibilité", sub: "Aides", name: "Accessibilité", icon: "preferences-desktop-accessibility", kcm: "kcm_access" },
        { cat: "Accessibilité", sub: "Aides", name: "Clavier virtuel", icon: "input-keyboard-virtual", kcm: "kcm_virtualkeyboard" },
        { cat: "Applications", sub: "Choix", name: "Applis par défaut", icon: "preferences-desktop-default-applications", kcm: "kcm_componentchooser" },
        { cat: "Applications", sub: "Choix", name: "Associations de fichiers", icon: "preferences-desktop-filetype-association", kcm: "kcm_filetypes" },
        { cat: "Applications", sub: "Choix", name: "Autorisations des applis", icon: "preferences-security", kcm: "kcm_app-permissions" },
        { cat: "Applications", sub: "Démarrage", name: "Démarrage auto",  icon: "system-run",                     kcm: "kcm_autostart" },
        { cat: "Applications", sub: "Démarrage", name: "Services d'arrière-plan", icon: "preferences-system-session-services", kcm: "kcm_kded" },
        { cat: "Applications", sub: "Démarrage", name: "Session", icon: "system-log-out", kcm: "kcm_smserver" },
        { cat: "Applications", sub: "Recherche et fichiers", name: "Recherche de fichiers", icon: "baloo", kcm: "kcm_baloofile" },
        { cat: "Applications", sub: "Recherche et fichiers", name: "Recherche du menu", icon: "preferences-desktop-search", kcm: "kcm_plasmasearch" },
        { cat: "Applications", sub: "Recherche et fichiers", name: "Fichiers récents", icon: "document-open-recent", kcm: "kcm_recentFiles" },
        { cat: "Applications", sub: "Recherche et fichiers", name: "Dossiers personnels", icon: "folder-home", kcm: "kcm_desktoppaths" },
        { cat: "Applications", sub: "Recherche et fichiers", name: "Correcteur orthographique", icon: "tools-check-spelling", kcm: "kcm_spellchecking" },
        { cat: "Comptes et sécurité", sub: "Comptes", name: "Comptes",         icon: "system-users",                   page: usersPage },
        { cat: "Comptes et sécurité", sub: "Comptes", name: "Comptes en ligne", icon: "applications-internet", kcm: "kcm_kaccounts" },
        { cat: "Comptes et sécurité", sub: "Connexion", name: "Authentification", icon: "preferences-desktop-user-password", page: authPage },
        { cat: "Comptes et sécurité", sub: "Connexion", name: "Empreintes (KDE)", icon: "fingerprint",                    kcm: "kcm_users" },
        { cat: "Comptes et sécurité", sub: "Connexion", name: "Verrouillage de l'écran", icon: "preferences-desktop-user-password", kcm: "kcm_screenlocker" },
        { cat: "Comptes et sécurité", sub: "Protection", name: "Pare-feu", icon: "security-high", kcm: "kcm_firewall" },
        { cat: "Comptes et sécurité", sub: "Protection", name: "Portefeuille KDE", icon: "kwalletmanager", kcm: "kcm_kwallet" },
        { cat: "Comptes et sécurité", sub: "Protection", name: "Retours d'utilisation", icon: "preferences-desktop-feedback", kcm: "kcm_feedback" },
        { cat: "Système", sub: "Maintenance", name: "Mises à jour",    icon: "system-software-update",         page: updPage },
        { cat: "Système", sub: "Maintenance", name: "Snapshots",       icon: "document-save-all",              page: snapPage },
        { cat: "Système", sub: "Maintenance", name: "Sauvegardes", icon: "kup", kcm: "kcm_kup" },
        { cat: "Système", sub: "Préférences", name: "Date et heure",   icon: "preferences-system-time",        kcm: "kcm_clock" },
        { cat: "Système", sub: "Préférences", name: "Langue et région", icon: "preferences-desktop-locale",     kcm: "kcm_regionandlang" },
        { cat: "Système", sub: "Préférences", name: "Notifications",   icon: "preferences-desktop-notification", kcm: "kcm_notifications" },
        { cat: "Système", sub: "Préférences", name: "Raccourcis",      icon: "preferences-desktop-keyboard-shortcut", kcm: "kcm_keys" },
        { cat: "Système", sub: "Plus", name: "Tous les réglages", icon: "systemsettings",              page: allPage },
        { cat: "Système", sub: "Plus", name: "À propos",        icon: "help-about",                     page: aboutPage }
    ]
    // stack = true : ouvert depuis une page de catégorie -> empilé (bouton retour vers la catégorie)
    function openEntry(i, stack) {
        const e = pages[i]
        currentCat = e.cat
        if (e.page) {
            current = i; Kcm.close()
            toCat(e.cat)
            pageStack.push(e.page)
        }
        else if (e.kcm) { current = i; openKcm(e.kcm, stack) }
        else app.run("setsid " + e.cmd + " >/dev/null 2>&1 &")
    }
    property string currentCat: ""
    // laisse seulement la page de la catégorie dans la pile (le bouton retour y ramène)
    function toCat(c) {
        if (pageStack.depth >= 1 && pageStack.items[0].cat === c) { while (pageStack.depth > 1) pageStack.pop() }
        else { pageStack.clear(); if (c) pageStack.push(catPage, { cat: c }) }
    }
    function openCat(c) {
        Kcm.close(); current = -1; currentCat = c
        pageStack.clear()
        if (c === "") { current = 0; pageStack.push(homePage) }
        else pageStack.push(catPage, { cat: c })
    }
    // Module de réglage KDE affiché dans la fenêtre de l'appli
    function openKcm(id, stack) {
        const k = pages.findIndex(p => p.kcm === id); current = k >= 0 ? k : pages.findIndex(p => p.page === allPage)
        currentCat = pages[current] ? pages[current].cat : currentCat
        const item = Kcm.open(id)
        if (item) {
            toCat(pages[current] ? pages[current].cat : "")
            pageStack.push(item)
        }
        else if (Kcm.error) { toast(Kcm.error); Kcm.error = "" }
    }
    Connections {
        target: Kcm.module
        ignoreUnknownSignals: true
        function onPagePushed(page) { app.pageStack.push(page) }
        function onPageRemoved() { app.pageStack.pop() }
    }
    // Boutons Appliquer / Annuler / Par défaut des modules KDE
    // (n'existe que pour un module KDE sans application immédiate : pas de bande vide sinon)
    footer: Loader {
        active: !!Kcm.module && !Kcm.module.supportsInstantApply
        visible: active
        sourceComponent: QQC2.ToolBar {
            background: Rectangle { color: Qt.rgba(0, 0, 0, 0.2) }
            contentItem: RowLayout {
                QQC2.Button { text: "Par défaut"; icon.name: "document-revert"; enabled: !Kcm.module.representsDefaults; onClicked: Kcm.defaults() }
                Item { Layout.fillWidth: true }
                QQC2.Button { text: "Annuler"; icon.name: "edit-undo"; enabled: Kcm.module.needsSave; onClicked: Kcm.load() }
                QQC2.Button { text: "Appliquer"; icon.name: "dialog-ok-apply"; enabled: Kcm.module.needsSave; highlighted: true; onClicked: Kcm.save() }
            }
        }
    }
    property int current: 0
    readonly property var catDesc: ({
        "Personnalisation": "Thème, flou, icônes, couleurs, polices, curseur, fond d'écran, widgets, écran de veille, démarrage et sons.",
        "Fenêtres et bureau": "Comportement des fenêtres, bureaux virtuels, activités, bords de l'écran, effets et animations.",
        "Réseau": "Wi-Fi et câble, 4G, point d'accès, VPN WireGuard, proxy, bureau à distance et Bluetooth.",
        "Écrans et son": "Écrans, éclairage nocturne et son.",
        "Périphériques": "Clavier, souris, pavé tactile, tablette, manettes, imprimantes, clés USB et énergie.",
        "Accessibilité": "Aides visuelles, sonores et de saisie, clavier virtuel.",
        "Applications": "Applis par défaut, types de fichiers, autorisations, démarrage auto, recherche et dossiers.",
        "Comptes et sécurité": "Comptes, visage, empreintes, verrouillage, pare-feu et mots de passe enregistrés.",
        "Système": "Mises à jour, snapshots, sauvegardes, date, langue, notifications et raccourcis." })
    function catSubs(c) { const r = []; pages.forEach(p => { if (p.cat === c && p.sub && r.indexOf(p.sub) < 0) r.push(p.sub) }); return r }

    globalDrawer: Kirigami.GlobalDrawer {
        modal: false
        collapsible: false
        width: Kirigami.Units.gridUnit * 13
        background: Rectangle { color: Qt.rgba(0, 0, 0, 0.22) }
        leftPadding: 0; rightPadding: 0; topPadding: 0; bottomPadding: 0
        header: Kirigami.AbstractApplicationHeader {
            contentItem: RowLayout {
                anchors.fill: parent; anchors.margins: Kirigami.Units.smallSpacing
                Kirigami.Icon { source: "xadupi-settings"; implicitWidth: Kirigami.Units.iconSizes.medium; implicitHeight: implicitWidth }
                Kirigami.Heading { text: "XadupiOS"; level: 2; Layout.fillWidth: true }
            }
        }
        QQC2.ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            ListView {
                id: nav
                clip: true
                model: [""].concat(app.cats)
                delegate: QQC2.ItemDelegate {
                    readonly property bool sel: app.currentCat === modelData
                    width: nav.width
                    highlighted: sel
                    background: Rectangle {
                        anchors.fill: parent
                        anchors.leftMargin: Kirigami.Units.smallSpacing; anchors.rightMargin: Kirigami.Units.smallSpacing
                        anchors.topMargin: 1; anchors.bottomMargin: 1
                        radius: Kirigami.Units.cornerRadius * 1.5
                        color: parent.sel ? Kirigami.Theme.highlightColor
                             : parent.hovered ? Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.08) : "transparent"
                        opacity: parent.sel ? 0.9 : 1
                    }
                    contentItem: RowLayout {
                        spacing: Kirigami.Units.largeSpacing
                        Kirigami.Icon { source: modelData === "" ? "go-home" : app.catIcons[modelData]
                                        implicitWidth: Kirigami.Units.iconSizes.medium; implicitHeight: implicitWidth }
                        ColumnLayout {
                            spacing: 0; Layout.fillWidth: true
                            QQC2.Label { text: modelData === "" ? "Accueil" : modelData; Layout.fillWidth: true; elide: Text.ElideRight
                                         font.weight: Font.DemiBold
                                         color: sel ? Kirigami.Theme.highlightedTextColor : Kirigami.Theme.textColor }
                            QQC2.Label { visible: modelData !== ""; Layout.fillWidth: true; elide: Text.ElideRight
                                         text: app.catSubs(modelData).join(", ")
                                         font.pointSize: Kirigami.Theme.smallFont.pointSize; opacity: 0.65
                                         color: sel ? Kirigami.Theme.highlightedTextColor : Kirigami.Theme.textColor }
                        }
                    }
                    onClicked: app.openCat(modelData)
                }
            }
        }
    }
    pageStack.initialPage: homePage
    Component.onCompleted: {
        run("cat ~/.config/xadupi/blur 2>/dev/null", o => opacityBg = (o === "fort") ? 0.5 : 0.72)
        const i = startPage ? pages.findIndex(p => p.name.toLowerCase().startsWith(startPage.toLowerCase())) : -1
        const c = startPage ? cats.find(x => x.toLowerCase().startsWith(startPage.toLowerCase())) : undefined
        if (startPage.startsWith("kcm_")) openKcm(startPage)
        else if (i > 0 && (!c || pages[i].name.toLowerCase() === startPage.toLowerCase() || c.toLowerCase() !== startPage.toLowerCase())) openEntry(i)
        else if (c) openCat(c)
        else if (i > 0) openEntry(i)
        else currentCat = ""
    }
    // Nos pages ont leur propre en-tête ; les modules KDE, eux, mettent leurs boutons (« + Ajouter une
    // imprimante », etc.) dans la barre de la page : elle doit être affichée pour eux.
    pageStack.globalToolBar.style: (Kcm.module || pageStack.depth > 1) ? Kirigami.ApplicationHeaderStyle.ToolBar : Kirigami.ApplicationHeaderStyle.None
    pageStack.globalToolBar.showNavigationButtons: Kirigami.ApplicationHeaderStyle.ShowBackButton

    // ================= Page d'une catégorie : tous ses réglages, par sous-catégorie =================
    Component {
        id: catPage
        Kirigami.ScrollablePage {
            id: cp
            property string cat: ""
            background: null
            title: cat
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: app.catIcons[cp.cat] || ""; title: cp.cat; subtitle: app.catDesc[cp.cat] || "" }
                Repeater {
                    model: app.catSubs(cp.cat)
                    delegate: Section {
                        readonly property string sub: modelData
                        title: sub
                        CardGrid {
                            minCard: Kirigami.Units.gridUnit * 13
                            Repeater {
                                model: app.pages.map((p, i) => i).filter(i => app.pages[i].cat === cp.cat && app.pages[i].sub === sub)
                                delegate: QQC2.ItemDelegate {
                                    Layout.fillWidth: true
                                    implicitHeight: Kirigami.Units.gridUnit * 3
                                    background: Rectangle {
                                        radius: Kirigami.Units.cornerRadius * 2
                                        color: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, parent.hovered ? 0.12 : 0.06)
                                    }
                                    contentItem: RowLayout {
                                        spacing: Kirigami.Units.largeSpacing
                                        Kirigami.Icon { source: app.pages[modelData].icon; implicitWidth: Kirigami.Units.iconSizes.medium; implicitHeight: implicitWidth }
                                        QQC2.Label { text: app.pages[modelData].name; Layout.fillWidth: true; elide: Text.ElideRight; font.weight: Font.DemiBold }
                                        Kirigami.Icon { source: "go-next"; opacity: 0.4; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                                    }
                                    onClicked: app.openEntry(modelData, true)
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    // ================= Accueil =================
    Component {
        id: homePage
        Kirigami.ScrollablePage {
            id: hp
            background: null
            title: "Accueil"
            property string info: ""
            property string theme: ""
            property string blur: ""
            property string user: ""
            property string version: ""
            property bool updAvail: false
            Component.onCompleted: {
                app.run(". /etc/os-release; echo \"$PRETTY_NAME · noyau $(uname -r | cut -d- -f1) · Plasma $(plasmashell --version 2>/dev/null | cut -d' ' -f2)\"", o => info = o)
                app.run("kreadconfig6 --file kdeglobals --group General --key ColorScheme", o => theme = app.themeLabel(o))
                app.run("cat ~/.config/xadupi/blur 2>/dev/null || echo faible", o => blur = o)
                app.run("getent passwd $USER | cut -d: -f5 | cut -d, -f1; echo $USER", o => user = o.split("\n").filter(x => x)[0] || "")
                app.run("(. /etc/xadupi/release 2>/dev/null && echo \"$VERSION « $CODENAME »\") || cut -c1-7 /etc/xadupi/version 2>/dev/null", o => version = o)
                app.run("/usr/local/bin/xadupi-update --check >/dev/null 2>&1", (o, code) => updAvail = (code === 0))
                loadFace()
            }
            property string face: ""
            property int faceRev: 0
            function loadFace() {   // photo du compte (AccountsService, sinon ~/.face)
                app.run("f=/var/lib/AccountsService/icons/$USER; [ -s $f ] || f=$HOME/.face; [ -s $f ] && echo $f", o => { face = o; faceRev++ })
            }
            function pickFace() {
                app.run("kdialog --title 'Photo de profil' --getopenfilename ~/Images 'image/png image/jpeg image/webp image/gif' 2>/dev/null", o => {
                    if (o) { faceSrc.source = ""; faceSrc.source = "file://" + o }   // → réduite par faceSrc ci-dessous
                })
            }
            function saveFace(png) {   // le système refuse les icônes de plus de ~1 Mo : on donne un PNG 512 px
                app.run("cp " + app.q(png) + " ~/.face && cp " + app.q(png) + " ~/.face.icon && "
                      + "busctl call org.freedesktop.Accounts /org/freedesktop/Accounts/User$(id -u) org.freedesktop.Accounts.User SetIconFile s " + app.q(png),
                        (o, code, err) => { app.toast(code === 0 ? "Photo de profil changée." : "Échec : " + err); loadFace() })
            }
            // recadrage carré 512 px de la photo choisie (hors de l'écran), puis enregistrement
            Image {
                id: faceSrc
                parent: hp.contentItem; x: -4000; y: 0; width: 512; height: 512
                fillMode: Image.PreserveAspectCrop; sourceSize.width: 1024; sourceSize.height: 1024
                autoTransform: true; asynchronous: true; cache: false
                onStatusChanged: if (status === Image.Ready && source != "") {
                    const out = app.bridge + "/face-" + Date.now() + ".png"
                    grabToImage(r => { r.saveToFile(out); hp.saveFace(out) }, Qt.size(512, 512))
                } else if (status === Image.Error) app.toast("Image illisible.")
            }
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                // en-tête
                Section {
                    RowLayout {
                        spacing: Kirigami.Units.largeSpacing * 1.5
                        // photo de profil ronde : clic pour la changer
                        QQC2.AbstractButton {
                            id: faceBtn
                            implicitWidth: Kirigami.Units.iconSizes.huge * 1.25; implicitHeight: implicitWidth
                            hoverEnabled: true
                            onClicked: hp.pickFace()
                            QQC2.ToolTip.visible: hovered; QQC2.ToolTip.text: "Changer la photo de profil"
                            contentItem: Item {
                                Kirigami.Avatar {   // rond, initiales si pas de photo
                                    anchors.fill: parent
                                    name: hp.user
                                    source: hp.face ? "file://" + hp.face + "?" + hp.faceRev : ""
                                    cache: false
                                }
                                Rectangle {   // pastille « modifier »
                                    width: parent.width * 0.32; height: width; radius: width / 2
                                    anchors { right: parent.right; bottom: parent.bottom }
                                    color: Kirigami.Theme.highlightColor; opacity: faceBtn.hovered ? 1 : 0.85
                                    Kirigami.Icon { anchors.centerIn: parent; width: parent.width * 0.6; height: width; source: "document-edit"; color: "white"; isMask: true }
                                }
                            }
                        }
                        ColumnLayout {
                            spacing: Kirigami.Units.smallSpacing
                            Layout.fillWidth: true
                            Kirigami.Heading { text: hp.user ? "Bonjour " + hp.user : "Paramètres XadupiOS"; level: 1 }
                            QQC2.Label { text: hp.info; opacity: 0.7; wrapMode: Text.Wrap; Layout.fillWidth: true }
                            Flow {
                                Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
                                Badge { text: "Thème " + hp.theme }
                                Badge { text: "Flou " + hp.blur; tint: Kirigami.Theme.neutralTextColor }
                                Badge { visible: hp.version !== ""; text: "XadupiOS " + hp.version; tint: Kirigami.Theme.disabledTextColor }
                                Badge {
                                    visible: hp.updAvail; text: "Mise à jour disponible"; tint: Kirigami.Theme.positiveTextColor
                                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: app.openByName("Mises à jour") }
                                }
                            }
                        }
                    }
                }
                Kirigami.SearchField {
                    id: search
                    Layout.fillWidth: true
                    placeholderText: "Rechercher un réglage…"
                    onAccepted: { const r = results.model; if (r.length) app.openEntry(r[0]) }
                }
                CardGrid {
                    visible: search.text.length > 0
                    minCard: Kirigami.Units.gridUnit * 7
                    Repeater {
                        id: results
                        model: { const t = search.text.toLowerCase(); return app.pages.map((p, i) => i).filter(i => i > 0 && t && (app.pages[i].name.toLowerCase().includes(t) || app.pages[i].cat.toLowerCase().includes(t) || (app.pages[i].sub || "").toLowerCase().includes(t))) }
                        delegate: Tile { text: app.pages[modelData].name; iconName: app.pages[modelData].icon; onClicked: app.openEntry(modelData) }
                    }
                }
                QQC2.Label { visible: search.text.length > 0 && results.count === 0; text: "Aucun réglage trouvé."; opacity: 0.6 }
                Kirigami.Heading { text: "Accès rapide"; level: 2; visible: !search.text }
                CardGrid {
                    visible: !search.text
                    minCard: Kirigami.Units.gridUnit * 7
                    Repeater {
                        model: ["Thème", "Fond d'écran", "Flou", "Connexions", "Son", "Écrans", "WireGuard", "Mises à jour"]
                        delegate: Tile {
                            readonly property int idx: app.pages.findIndex(p => p.name === modelData)
                            text: modelData; iconName: app.pages[idx].icon
                            onClicked: app.openEntry(idx)
                        }
                    }
                }
                CardGrid {
                    visible: !search.text
                    minCard: Kirigami.Units.gridUnit * 15
                    Repeater {
                        model: app.cats
                        delegate: Section {
                            Layout.alignment: Qt.AlignTop
                            readonly property string cat: modelData
                            title: cat
                            icon: app.catIcons[cat]
                            ColumnLayout {
                                spacing: 0
                                Layout.fillWidth: true
                                Repeater {
                                    model: app.pages.map((p, i) => i).filter(i => app.pages[i].cat === cat)
                                    delegate: ColumnLayout {
                                        Layout.fillWidth: true
                                        spacing: 0
                                        readonly property var pg: app.pages[modelData]
                                        QQC2.Label {
                                            visible: index === 0 || app.pages[modelData - 1].sub !== pg.sub
                                            text: pg.sub || ""
                                            Layout.topMargin: index === 0 ? 0 : Kirigami.Units.smallSpacing
                                            Layout.leftMargin: Kirigami.Units.smallSpacing
                                            font.pointSize: Kirigami.Theme.smallFont.pointSize; opacity: 0.6
                                        }
                                        QQC2.ItemDelegate {
                                            Layout.fillWidth: true
                                            contentItem: RowLayout {
                                                Kirigami.Icon { source: pg.icon; implicitWidth: Kirigami.Units.iconSizes.smallMedium; implicitHeight: implicitWidth }
                                                QQC2.Label { text: pg.name; Layout.fillWidth: true; elide: Text.ElideRight }
                                                Kirigami.Icon { source: "go-next"; opacity: 0.4; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                                            }
                                            onClicked: app.openEntry(modelData)
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    // ================= Thème =================
    Component {
        id: themePage
        Kirigami.ScrollablePage {
            background: null
            title: "Thème"
            property string cur: ""
            property string dm: ""
            // couleur du thème Pixel actif (sinon bleu) pour l'écran de connexion Pixel
            property string pixelCoul: "bleu"
            Component.onCompleted: { app.run("sed -n 's/^Current=//p' /etc/sddm.conf.d/xadupi.conf 2>/dev/null", o => dm = o)
                                     app.run("kreadconfig6 --file kdeglobals --group General --key ColorScheme", o => {
                                         const m = /^XadupiPixel(Bleu|Vert|Rose|Sable|Violet)/.exec(o.trim()); if (m) pixelCoul = m[1].toLowerCase() })
                                     load(); loadAutres(); checkModerne() }
            // Moderne (style macOS) n'est plus dans l'ISO : paquet « moderne » de la boutique
            property var installes: []
            // Désinstaller un thème de la boutique (paquet « home ») : retour au thème Ambre s'il est actif
            function desinstaller(nom, actif) {
                const id = nom.toLowerCase()
                const l = "${XDG_DATA_HOME:-$HOME/.local/share}/xadupi/store/" + id + ".list"
                app.run("if [ ! -f \"" + l + "\" ]; then mkdir -p \"${l%/*}\"; t=$(mktemp -d); " +
                        "curl -fsL https://raw.githubusercontent.com/Xadupi/XadupiOS/main/store/" + id + ".tar.gz | tar -xz -C \"$t\" " + id + "/manifest && cp \"$t/" + id + "/manifest\" \"" + l + "\"; rm -rf \"$t\"; fi; " +
                        "[ -f \"" + l + "\" ] || exit 3; " + (actif ? "xadupi-theme Ambre >/dev/null 2>&1; " : "") +
                        "grep -vE '(^/|(^|/)\\.\\.(/|$))' \"" + l + "\" | while IFS= read -r f; do [ -n \"$f\" ] && rm -rf \"$HOME/$f\"; done; rm -f \"" + l + "\"",
                        (o, code) => {
                    app.toast(code === 0 ? "Thème « " + nom + " » désinstallé." : code === 3 ? "Impossible de récupérer la liste des fichiers du thème (connexion Internet ?)." : "Échec de la désinstallation.")
                    load(); checkModerne()
                })
            }
            function checkModerne() {
                // (l'un OU l'autre : un thème de la boutique n'est que dans le dossier personnel)
                app.run("for t in Moderne Androide; do { [ -f /usr/share/color-schemes/Xadupi${t}Clair.colors ] || [ -f ${XDG_DATA_HOME:-$HOME/.local/share}/color-schemes/Xadupi${t}Clair.colors ]; } && echo $t; done",
                        o => installes = o.split("\n").filter(x => x))
            }
            property var autres: []
            property string lnf: ""
            function loadAutres() {
                app.run("kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage", o => lnf = o.trim())
                app.run("for d in ${XDG_DATA_HOME:-$HOME/.local/share}/plasma/look-and-feel/*/; do d=${d%/}; id=${d##*/}; case $id in org.xadupi.*) continue;; esac; " +
                        "[ -d \"$d/contents/defaults\" ] || [ -d \"$d/contents/layouts\" ] || continue; " +
                        "n=$(python3 -c \"import json,sys; print(json.load(open(sys.argv[1]))['KPlugin']['Name'])\" \"$d/metadata.json\" 2>/dev/null); " +
                        "img=; for f in fullscreenpreview.jpg preview.png fullscreenpreview.png; do [ -f \"$d/contents/previews/$f\" ] && { img=$d/contents/previews/$f; break; }; done; echo \"$id|${n:-$id}|$img\"; done",
                        out => autres = out.split("\n").filter(x => x).map(x => { const f = x.split("|"); return { id: f[0], name: f[1], img: f[2] || "" } }))
            }
            function load() { app.run("kreadconfig6 --file kdeglobals --group General --key ColorScheme", out => cur = out.replace("XadupiTerminal", "").replace("Xadupi", "") || "Ambre") }
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader {
                    icon: "preferences-desktop-color"; title: "Thème"
                    subtitle: "Couleurs, fenêtres, boutons, applis GTK, terminaux et Konsole. Les applis déjà ouvertes changent de style quand on les relance."
                }
                // un thème = une section ; ses versions claire et sombre ensemble (choix Sombre / Clair)
                Repeater {
                    model: [
                        { t: "Terminal", d: "Console de labo : liserés lumineux, police à chasse fixe, fond noir ou clair. Choisis la couleur des accents.",
                          items: [ { s: "Ambre", c: "AmbreClair", l: "Ambre" }, { s: "Phosphore", c: "PhosphoreClair", l: "Vert phosphore" },
                                   { s: "Glace", c: "GlaceClair", l: "Cyan glacé" }, { s: "Cobalt", c: "CobaltClair", l: "Bleu cobalt" },
                                   { s: "Neon", c: "NeonClair", l: "Magenta néon" }, { s: "Alerte", c: "AlerteClair", l: "Rouge alerte" },
                                   { s: "Mono", c: "MonoClair", l: "Gris" } ] },
                        { t: "Pixel", d: "Style Material des téléphones Android récents : couleurs tonales, grands arrondis, police Roboto, grosse horloge, icônes et boutons à la forme choisie (page Icônes).",
                          items: ["Bleu", "Vert", "Rose", "Sable", "Violet"].map(c => ({ s: "Pixel" + c + "Sombre", c: "Pixel" + c + "Clair", l: c })) },
                        { t: "Androïde", store: "Androide", d: "Interface d'unité synthétique : filets fins, boutons hexagonaux, fond animé d'analyse qui affiche l'heure et les ressources (thème de la boutique).",
                          items: [ { s: "AndroideSombre", c: "AndroideClair", l: "Glace" } ].concat(
                                 ["Vert", "Violet", "Rose", "Rouge", "Ambre"].map(c => ({ s: "Androide" + c + "Sombre", c: "Androide" + c + "Clair", l: c }))) },
                        { t: "Moderne", store: "Moderne", d: "Style macOS : coins arrondis, boutons de fenêtre ronds, police Inter, icônes Breeze, fond Montagnes (jour ou nuit).",
                          items: [ { s: "ModerneSombre", c: "ModerneClair", l: "Bleu" } ].concat(
                                 ["Violet", "Rose", "Rouge", "Orange", "Vert", "Graphite"].map(c => ({ s: "Moderne" + c + "Sombre", c: "Moderne" + c + "Clair", l: c }))) }
                    ]
                    delegate: Section {
                        id: fam
                        readonly property var grp: modelData
                        readonly property bool actif: grp.items.some(x => x.s === cur || x.c === cur)
                        visible: !grp.store || installes.indexOf(grp.store) >= 0     // thème de la boutique : seulement s'il est installé
                        property bool clair: actif && cur.endsWith("Clair")
                        onActifChanged: if (actif) clair = cur.endsWith("Clair")
                        title: grp.t; subtitle: grp.d
                        function appliquer(it) {
                            const n = clair ? it.c : it.s
                            cur = n
                            app.run("xadupi-theme " + n, (o, code, err) => app.toast(code === 0
                                ? "Thème " + grp.t + " " + (grp.items.length > 1 ? it.l.toLowerCase() + " " : "") + (clair ? "clair" : "sombre") + " appliqué. Relance les applis pour leurs widgets."
                                : "Échec : " + (err || o)))
                        }
                        RowLayout {
                            QQC2.ButtonGroup { id: mode }
                            QQC2.Button { text: "Sombre"; icon.name: "weather-clear-night"; checkable: true; checked: !fam.clair; QQC2.ButtonGroup.group: mode
                                onClicked: { fam.clair = false; const it = fam.grp.items.find(x => x.c === cur); if (it) fam.appliquer(it) } }
                            QQC2.Button { text: "Clair"; icon.name: "weather-clear"; checkable: true; checked: fam.clair; QQC2.ButtonGroup.group: mode
                                onClicked: { fam.clair = true; const it = fam.grp.items.find(x => x.s === cur); if (it) fam.appliquer(it) } }
                            Item { Layout.fillWidth: true }
                            QQC2.Button {
                                visible: !!fam.grp.store
                                text: "Désinstaller"; icon.name: "edit-delete"
                                onClicked: desinstaller(fam.grp.store, fam.actif)
                            }
                        }
                        CardGrid {
                            Repeater {
                                model: fam.grp.items
                                delegate: ChoiceCard {
                                    title: modelData.l
                                    image: Qt.resolvedUrl("themes/" + (fam.clair ? modelData.c : modelData.s) + ".png")
                                    ratio: 300 / 480
                                    selected: cur === modelData.s || cur === modelData.c
                                    onClicked: fam.appliquer(modelData)
                                }
                            }
                        }
                    }
                }
                // Thèmes globaux installés par l'utilisateur (KDE Store ou boutique XadupiOS)
                Section {
                    title: "Autres thèmes installés"
                    subtitle: "Thèmes globaux KDE téléchargés. Ils remplacent couleurs, fenêtres et icônes ; reviens à un thème XadupiOS ci-dessus quand tu veux."
                    visible: autres.length > 0
                    CardGrid {
                        Repeater {
                            model: autres
                            delegate: ChoiceCard {
                                title: modelData.name
                                image: modelData.img ? "file://" + modelData.img : ""
                                ratio: 300 / 480
                                selected: lnf === modelData.id
                                onClicked: app.run("plasma-apply-lookandfeel -a " + app.q(modelData.id), (o, code) => {
                                    if (code === 0) { lnf = modelData.id; app.toast("Thème « " + modelData.name + " » appliqué.") } else app.toast("Échec de l'application.") })
                            }
                        }
                    }
                }
                StoreSection {
                    host: app
                    title: "Boutique de thèmes"
                    catalog: "themes"; dest: "${XDG_DATA_HOME:-$HOME/.local/share}/plasma/look-and-feel"; check: "metadata.json"
                    kde: [ { knsrc: "lookandfeel.knsrc", label: "thèmes globaux" }, { knsrc: "colorschemes.knsrc", label: "couleurs" },
                           { knsrc: "window-decorations.knsrc", label: "décorations de fenêtres" }, { knsrc: "plasma-themes.knsrc", label: "styles Plasma" },
                           { knsrc: "gtk_themes.knsrc", label: "thèmes GTK" } ]
                    onChanged: { loadAutres(); checkModerne() }
                }
                Section {
                    title: "Écran de connexion"
                    subtitle: "Ce qui s'affiche au démarrage pour taper ton mot de passe (demande le mot de passe administrateur)."
                    CardGrid {
                        Repeater {
                            model: [ { k: "xadupi", t: "Terminal", d: "Carte ambre, logo chat, police à chasse fixe." },
                                     { k: "xadupi-moderne", t: "Moderne", d: "Style macOS : fond flouté, grande heure, photo ronde." },
                                     { k: "xadupi-pixel-" + pixelCoul, t: "Pixel", d: "Style Material : grande heure en deux tons, carte arrondie, couleur du thème Pixel." } ]
                            delegate: ChoiceCard {
                                title: modelData.t; description: modelData.d
                                image: Qt.resolvedUrl("art/sddm-" + (modelData.k === "xadupi" ? "terminal" : modelData.k.startsWith("xadupi-pixel") ? "pixel" : "moderne") + ".png")
                                ratio: 270 / 480
                                selected: dm === modelData.k || (modelData.t === "Pixel" && dm.startsWith("xadupi-pixel"))
                                onClicked: app.run("pkexec sed -i 's/^Current=.*/Current=" + modelData.k + "/' /etc/sddm.conf.d/xadupi.conf",
                                                   (o, code, err) => { if (code === 0) { dm = modelData.k; app.toast("Écran de connexion « " + modelData.t + " » choisi.") }
                                                                       else app.toast(err || "Annulé") })
                            }
                        }
                    }
                }
            }
        }
    }

    // ================= Flou =================
    Component {
        id: blurPage
        Kirigami.ScrollablePage {
            background: null
            title: "Flou"
            property string cur: "faible"
            Component.onCompleted: app.run("cat ~/.config/xadupi/blur 2>/dev/null || echo faible", out => cur = out)
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader {
                    icon: "preferences-desktop-effects"; title: "Flou derrière les fenêtres"
                    subtitle: "Le flou est adaptatif : il s'assombrit sur un fond clair et s'éclaircit sur un fond sombre. Le niveau règle la transparence des fenêtres, menus et panneaux."
                }
                Section {
                    title: "Niveau"
                    CardGrid {
                        minCard: Kirigami.Units.gridUnit * 13
                        Repeater {
                            model: [
                                { k: "faible", t: "Faible", d: "Plus lisible : fenêtres 30 %, menus 20 %, panneaux 45 % transparents." },
                                { k: "fort",   t: "Fort",   d: "Plus transparent : fenêtres 45 %, menus 35 %, panneaux 62 % transparents." }
                            ]
                            delegate: ChoiceCard {
                                title: modelData.t; description: modelData.d
                                image: Qt.resolvedUrl("art/flou-" + modelData.k + ".png")
                                selected: cur === modelData.k
                                onClicked: {
                                    cur = modelData.k
                                    app.opacityBg = modelData.k === "fort" ? 0.5 : 0.72
                                    app.run("xadupi-blur " + modelData.k + " --quiet", () => app.toast("Flou " + modelData.t.toLowerCase() + " appliqué. Relance les applis pour voir le changement."))
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    // ================= Icônes =================
    Component {
        id: iconsPage
        Kirigami.ScrollablePage {
            id: ip
            background: null
            title: "Icônes"
            property string cur: ""
            property var samples: ({})
            property var themes: []          // tous les thèmes d'icônes installés (système + ~/.local/share/icons)
            readonly property var known: ({
                "Xadupi": "Néon, une icône par appli, aux couleurs du thème Terminal.",
                "Xadupi-Slot": "Slot Dark + logo et alertes XadupiOS, icônes de paquets (.pkg, Flatpak, AppImage…).",
                "Xadupi-Moderne": "Tuiles arrondies façon macOS (d'après Slot), pour le thème Moderne clair.",
                "Xadupi-Moderne-Sombre": "Mêmes tuiles, symboles Breeze sombre : pour le thème Moderne sombre.",
                "breeze": "Icônes plates et claires de KDE.",
                "breeze-dark": "Icônes plates de KDE pour fonds sombres."
            })
            readonly property var order: ["Xadupi", "Xadupi-Slot", "Xadupi-Moderne", "Xadupi-Moderne-Sombre", "breeze", "breeze-dark"]
            readonly property string userDir: "${XDG_DATA_HOME:-$HOME/.local/share}/icons"
            readonly property var lightBg: ["breeze", "Xadupi-Moderne"]
            function load() {
                app.run("kreadconfig6 --file kdeglobals --group Icons --key Theme", out => cur = out)
                // id|nom|1 si installé par l'utilisateur. On ignore les thèmes de curseurs et ceux sans dossiers d'icônes.
                app.run("for b in /usr/share/icons " + userDir + "; do for t in \"$b\"/*/index.theme; do [ -f \"$t\" ] || continue; " +
                        "grep -q '^Directories=.' \"$t\" || continue; grep -qi '^Hidden=true' \"$t\" && continue; d=${t%/index.theme}; id=${d##*/}; " +
                        "[ -d \"$d/cursors\" ] && ! grep -q '^Directories=.*[a-z]' \"$t\" && continue; " +
                        "n=$(sed -n 's/^Name=//p' \"$t\" | head -1); u=0; [ \"$b\" = /usr/share/icons ] || u=1; echo \"$id|${n:-$id}|$u\"; done; done | sort -u -t'|' -k1,1", out => {
                    const list = out.split("\n").filter(x => x).map(l => { const f = l.split("|"); return { k: f[0], t: f[1], user: f[2] === "1" } })
                        .filter(x => x.k !== "hicolor" && x.k !== "default" && x.k !== "locolor")
                    list.sort((a, b) => {
                        const ia = order.indexOf(a.k), ib = order.indexOf(b.k)
                        return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib) || a.t.localeCompare(b.t)
                    })
                    themes = list
                    loadSamples(list.map(x => x.k))
                })
            }
            // quelques vraies icônes de chaque thème pour l'aperçu, en cache tant que les dossiers d'icônes ne changent pas
            function loadSamples(ids) {
                const names = "folder user-home firefox utilities-terminal system-file-manager preferences-system multimedia-audio-player accessories-text-editor"
                app.run("c=${XDG_CACHE_HOME:-$HOME/.cache}/xadupi-settings/icon-samples2; u=" + userDir + "; ids=" + app.q(ids.join(" ")) + "; " +
                        "if [ -s \"$c\" ] && [ \"$c\" -nt /usr/share/icons ] && { [ ! -d \"$u\" ] || [ \"$c\" -nt \"$u\" ]; } && [ \"$(head -1 \"$c\")\" = \"#$ids\" ]; then tail -n +2 \"$c\"; exit; fi; mkdir -p \"${c%/*}\"; " +
                        "names='" + names + "'; expr=; for n in $names; do expr=\"$expr -o -name $n.svg -o -name $n.png\"; done; expr=${expr# -o}; " +
                        "dir() { [ -d \"$u/$1\" ] && echo \"$u/$1\" || echo \"/usr/share/icons/$1\"; }; " +
                        "{ echo \"#$ids\"; for p in $ids; do " +
                        "l=; for t in $p $(sed -n 's/^Inherits=//p' \"$(dir $p)/index.theme\" 2>/dev/null | tr , ' '); do " +
                        "l=\"$l$(find -L \"$(dir $t)\" \\( $expr \\) -not -path '*/16/*' -not -path '*/22/*' -not -path '*/24/*' -not -path '*symbolic*' 2>/dev/null | sort -r)\n\"; done; " +
                        "for n in $names; do f=$(printf '%s' \"$l\" | grep -m1 -E \"/$n\\.(svg|png)$\"); [ -n \"$f\" ] && echo \"$p|$f\"; done; " +
                        "done; } > \"$c.t\" && mv \"$c.t\" \"$c\" && tail -n +2 \"$c\"", out => {
                    const m = {}
                    out.split("\n").forEach(l => { const [p, f] = l.split("|"); if (f) (m[p] = m[p] || []).push(f) })
                    samples = m
                })
            }
            function installPack() {
                app.run("kdialog --title 'Installer un pack d’icônes' --getopenfilename ~/Téléchargements 'application/x-compressed-tar application/x-xz-compressed-tar application/x-bzip-compressed-tar application/x-zstd-compressed-tar application/zip application/x-tar' 2>/dev/null", f => {
                    if (!f) return
                    // décompresse à part, puis copie chaque dossier contenant un index.theme dans ~/.local/share/icons
                    app.run("u=" + userDir + "; t=$(mktemp -d); trap 'rm -rf \"$t\"' EXIT; f=" + app.q(f) + "; " +
                            "case \"$f\" in *.zip) unzip -q \"$f\" -d \"$t\" ;; *) tar -xf \"$f\" -C \"$t\" --no-same-owner ;; esac || exit 2; " +
                            "n=0; mkdir -p \"$u\"; for i in $(find \"$t\" -name index.theme -not -path '*/.*'); do d=${i%/index.theme}; " +
                            "grep -q '^Directories=.' \"$i\" || continue; rm -rf \"$u/${d##*/}\"; cp -r \"$d\" \"$u/\"; n=$((n+1)); echo \"${d##*/}\"; done; " +
                            "[ $n -gt 0 ] || exit 3", (o, code) => {
                        if (code === 0) { app.toast("Pack installé : " + o.split("\n").join(", ")); load() }
                        else app.toast(code === 3 ? "Aucun thème d'icônes dans cette archive (pas de fichier index.theme)." : "Archive illisible.")
                    })
                })
            }
            Component.onCompleted: load()
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: "preferences-desktop-icons"; title: "Pack d'icônes"; subtitle: "Le thème Moderne passe automatiquement en Xadupi Moderne ; en revenant à un thème Terminal, ton pack précédent revient." }
                RowLayout {
                    QQC2.Button { text: "Installer un pack (archive)…"; icon.name: "list-add"; onClicked: ip.installPack() }
                }
                Section {
                    id: formeSec
                    title: "Forme des icônes (thème Pixel)"
                    subtitle: "Forme des pastilles d'icônes, des boutons de fenêtre et des widgets Pixel. Les icônes sont refaites dans la couleur du thème (quelques secondes)."
                    property string forme: "Cercle"
                    Component.onCompleted: app.run("cat ~/.config/xadupi/pixel-forme 2>/dev/null", o => forme = o.trim() || "Cercle")
                    CardGrid {
                        minCard: Kirigami.Units.gridUnit * 7
                        Repeater {
                            model: [ { k: "Cercle", l: "Cercle" }, { k: "Carre", l: "Carré arrondi" }, { k: "Fleur", l: "Fleur" }, { k: "Goutte", l: "Goutte" } ]
                            delegate: ChoiceCard {
                                title: modelData.l
                                image: Qt.resolvedUrl("art/forme-" + modelData.k + ".png")
                                ratio: 1
                                selected: formeSec.forme === modelData.k
                                onClicked: {
                                    formeSec.forme = modelData.k
                                    app.toast("Création des icônes " + modelData.l.toLowerCase() + "…")
                                    app.run("xadupi-pixel --forme " + modelData.k, (o, code, err) => app.toast(code === 0 ? o.trim() : "Échec : " + (err || o)))
                                }
                            }
                        }
                    }
                }
                CardGrid {
                    minCard: Kirigami.Units.gridUnit * 13
                    Repeater {
                        model: ip.themes
                        delegate: ChoiceCard {
                            title: modelData.t; description: ip.known[modelData.k] || (modelData.user ? "Installé par toi." : "")
                            selected: ip.cur === modelData.k
                            ratio: 0.32
                            Rectangle {
                                anchors.fill: parent
                                radius: Kirigami.Units.cornerRadius
                                color: ip.lightBg.indexOf(modelData.k) >= 0 || /light|clair/i.test(modelData.k) ? "#eff0f1" : "#16181c"
                                Flow {
                                    anchors.centerIn: parent
                                    width: parent.width - Kirigami.Units.largeSpacing * 2
                                    spacing: Kirigami.Units.smallSpacing
                                    Repeater {
                                        model: (ip.samples[modelData.k] || []).slice(0, 8)
                                        delegate: Image { source: "file://" + modelData; width: Kirigami.Units.iconSizes.medium; height: width; sourceSize.width: width * 2; sourceSize.height: width * 2; smooth: true; asynchronous: true }
                                    }
                                }
                            }
                            QQC2.ToolButton {
                                visible: modelData.user
                                anchors.top: parent.top; anchors.right: parent.right
                                icon.name: "edit-delete"; display: QQC2.AbstractButton.IconOnly
                                QQC2.ToolTip.text: "Désinstaller ce pack"; QQC2.ToolTip.visible: hovered
                                onClicked: app.run("rm -rf " + app.q(modelData.k).replace(/^/, ip.userDir + "/"), () => ip.load())
                            }
                            onClicked: { ip.cur = modelData.k; app.run("xadupi-theme --icons " + app.q(modelData.k), () => app.toast("Icônes " + modelData.t + " appliquées.")) }
                        }
                    }
                }
                StoreSection {
                    host: app; title: "Boutique d'icônes et de curseurs"
                    catalog: "icons"; dest: ip.userDir; check: "index.theme"
                    kde: [ { knsrc: "icons.knsrc", label: "icônes" }, { knsrc: "xcursor.knsrc", label: "curseurs" } ]
                    onChanged: ip.load()
                }
            }
        }
    }

    // ================= Fond d'écran =================
    Component {
        id: wallPage
        Kirigami.ScrollablePage {
            id: wp
            background: null
            title: "Fond d'écran"
            property var groups: []
            property string cur: ""
            readonly property var colors: ["Phosphore", "Glace", "Cobalt", "Neon", "Alerte", "Mono"]
            function load() {
                app.run("grep -h '^Image=' ~/.config/plasma-org.kde.plasma.desktop-appletsrc 2>/dev/null | tail -1 | sed 's#^Image=##; s#^file://##; s#/$##'", o => cur = o)
                app.run("for d in /usr/share/wallpapers/Xadupi*/; do d=${d%/}; f=$(ls \"$d\"/contents/images/* 2>/dev/null | head -1); [ -n \"$f\" ] && echo \"${d##*/}|$d|$f\"; done", out => {
                    const order = ["Terminal", "Labo", "Plan", "Danger", "Console", "TV", "Moderne"]
                    const g = {}
                    out.split("\n").forEach(l => {
                        const [id, dir, img] = l.split("|"); if (!img) return
                        let decor = "Terminal", color = "Ambre"
                        if (id === "XadupiMontagnes") { decor = "Moderne"; color = "Montagnes (jour / nuit)" }
                        else if (id.startsWith("XadupiModerne")) { decor = "Moderne"; color = "Vagues " + id.replace("XadupiModerne", "").toLowerCase() }
                        else {
                            const parts = id.replace(/^XadupiOS-?/, "").split("-").filter(x => x)
                            if (parts.length && wp.colors.includes(parts[parts.length - 1])) color = parts.pop()
                            if (parts.length) decor = parts.join(" ")
                        }
                        (g[decor] = g[decor] || []).push({ id: id, dir: dir, img: img, label: color })
                    })
                    groups = Object.keys(g).sort((a, b) => (order.indexOf(a) + 99 * (order.indexOf(a) < 0)) - (order.indexOf(b) + 99 * (order.indexOf(b) < 0)))
                                   .map(k => ({ name: k, items: g[k] }))
                })
            }
            // Fonds ajoutés par l'utilisateur : ~/.local/share/wallpapers (fichiers image)
            property var mine: []
            readonly property string myDir: "${XDG_DATA_HOME:-$HOME/.local/share}/wallpapers"
            function loadMine() {
                app.run("d=" + myDir + "; mkdir -p \"$d\"; find \"$d\" -maxdepth 1 -type f \\( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.webp' -o -iname '*.avif' -o -iname '*.jxl' \\) -printf '%T@|%p\\n' | sort -rn | cut -d'|' -f2; " +
                        "for p in \"$d\"/*/contents/images; do [ -d \"$p\" ] && ls \"$p\"/* 2>/dev/null | sort -V | tail -1; done",
                        out => mine = out.split("\n").filter(x => x))
            }
            function addMine() {
                app.run("kdialog --title 'Ajouter des fonds d’écran' --multiple --separate-output --getopenfilename ~/Images 'image/png image/jpeg image/webp image/avif image/jxl' 2>/dev/null", files => {
                    const list = files.split("\n").filter(x => x)
                    if (!list.length) return
                    const cmd = "d=" + myDir + "; mkdir -p \"$d\"; " + list.map(f => "cp -n " + app.q(f) + " \"$d/\"").join("; ")
                              + "; plasma-apply-wallpaperimage \"$d/\"" + app.q(list[0].split("/").pop())
                    app.run(cmd, (o, code) => { app.toast(code === 0 ? list.length + " fond(s) ajouté(s), le premier est appliqué." : "Échec de l'ajout."); loadMine() })
                })
            }
            Component.onCompleted: { load(); loadMine() }
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: "preferences-desktop-wallpaper"; title: "Fond d'écran"; subtitle: "Clique sur un fond pour l'appliquer à tous les écrans." }
                Section {
                    title: "Fond animé"; subtitle: "Décor de labo animé qui suit la couleur du thème (réglages : clic droit sur le bureau)."
                    QQC2.Button {
                        text: "Utiliser le fond animé"; icon.name: "media-playback-start"
                        onClicked: app.run("qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript " +
                                           app.q('desktops().forEach(function(d){d.wallpaperPlugin="org.xadupi.lab"})'),
                                           () => app.toast("Fond animé appliqué."))
                    }
                }
                Section {
                    title: "Mes fonds d'écran"
                    subtitle: "Tes propres images (copiées dans ~/.local/share/wallpapers). Clique pour appliquer."
                    QQC2.Button { text: "Ajouter des images…"; icon.name: "list-add"; onClicked: wp.addMine() }
                    CardGrid {
                        visible: wp.mine.length > 0
                        minCard: Kirigami.Units.gridUnit * 9
                        Repeater {
                            model: wp.mine
                            delegate: ChoiceCard {
                                title: modelData.split("/").pop().replace(/\.[^.]+$/, "")
                                image: "file://" + modelData
                                selected: wp.cur === modelData
                                onClicked: app.run("plasma-apply-wallpaperimage " + app.q(modelData), code => { wp.cur = modelData; app.toast("Fond appliqué.") })
                                QQC2.ToolButton {
                                    anchors.top: parent.top; anchors.right: parent.right
                                    icon.name: "edit-delete"; display: QQC2.AbstractButton.IconOnly
                                    QQC2.ToolTip.text: "Retirer ce fond"; QQC2.ToolTip.visible: hovered
                                    onClicked: app.run(modelData.indexOf("/contents/images/") > 0 ? "rm -rf " + app.q(modelData.split("/contents/images/")[0]) : "rm -f " + app.q(modelData), () => wp.loadMine())
                                }
                            }
                        }
                    }
                }
                StoreSection {
                    host: app; title: "Boutique de fonds d'écran"
                    catalog: "wallpapers"; dest: wp.myDir; check: "metadata.json"
                    kde: [ { knsrc: "wallpaper.knsrc", label: "fonds d'écran" }, { knsrc: "wallpaperplugin.knsrc", label: "fonds animés" } ]
                    onChanged: wp.loadMine()
                }
                Repeater {
                    model: wp.groups
                    delegate: Section {
                        readonly property var grp: modelData
                        title: grp.name
                        CardGrid {
                            minCard: Kirigami.Units.gridUnit * 9
                            Repeater {
                                model: grp.items
                                delegate: ChoiceCard {
                                    title: modelData.label
                                    image: "file://" + modelData.img
                                    selected: wp.cur.indexOf(modelData.dir) === 0
                                    onClicked: app.run("plasma-apply-wallpaperimage " + app.q(modelData.dir), (o, code) => {
                                        app.toast(code === 0 ? "Fond « " + grp.name + " " + modelData.label + " » appliqué." : "Échec")
                                        wp.cur = modelData.dir
                                    })
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    // ================= Bureau =================
    Component {
        id: deskPage
        Kirigami.ScrollablePage {
            background: null
            title: "Bureau"
            function addWidget(id, y, h) {
                app.run("qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript " +
                        app.q('desktops().forEach(function(d){var g=screenGeometry(d.screen),w=440;if(!d.widgets("' + id + '").length)d.addWidget("' + id + '",g.width-w-60,' + y + ',w,' + h + ')})'),
                        () => app.toast("Widget ajouté au bureau."))
            }
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: "preferences-desktop-plasma"; title: "Bureau"; subtitle: "Widgets XadupiOS : ils prennent la couleur d'accent du thème. Pour en retirer un : clic droit dessus > Supprimer." }
                CardGrid {
                    minCard: Kirigami.Units.gridUnit * 13
                    Repeater {
                        model: [
                            { id: "org.xadupi.clock", t: "Horloge", d: "Grande horloge avec la date, en haut à droite.", i: "preferences-system-time", y: 60, h: 200 },
                            { id: "org.xadupi.monitor", t: "Moniteur de ressources", d: "Processeur, mémoire, disque, réseau et température.", i: "utilities-system-monitor", y: 290, h: 270 }
                        ]
                        delegate: Section {
                            Layout.alignment: Qt.AlignTop
                            title: modelData.t; subtitle: modelData.d; icon: modelData.i
                            QQC2.Button { text: "Ajouter au bureau"; icon.name: "list-add"; onClicked: addWidget(modelData.id, modelData.y, modelData.h) }
                        }
                    }
                }
                StoreSection {
                    host: app; title: "Boutique de widgets"
                    catalog: "widgets"; dest: "${XDG_DATA_HOME:-$HOME/.local/share}/plasma/plasmoids"; check: "metadata.json"
                    kde: [ { knsrc: "plasmoids.knsrc", label: "widgets" }, { knsrc: "kwineffect.knsrc", label: "effets KWin" }, { knsrc: "kwinscripts.knsrc", label: "scripts KWin" } ]
                }
                Section {
                    title: "Terminal"; icon: "utilities-terminal"
                    subtitle: "kitty et Konsole suivent automatiquement la couleur du thème."
                    QQC2.Button { text: "Ouvrir un terminal"; icon.name: "utilities-terminal"; onClicked: app.run("setsid kitty >/dev/null 2>&1 &") }
                }
            }
        }
    }

    // ================= Écran de veille =================
    Component {
        id: ssPage
        Kirigami.ScrollablePage {
            background: null
            title: "Écran de veille"
            property int delay: 3
            property string ss: "auto"
            property string lk: "auto"
            property string imgs: "xadupi"
            property int every: 30
            property bool shuffle: false
            function setKey(k, v, cb) {   // écrit KEY=valeur dans screensaver.conf
                app.run("mkdir -p ~/.config/xadupi; f=" + conf + "; touch $f; sed -i '/^" + k + "=/d' $f; printf '%s\\n' " + "'" + k + "=\"" + String(v).replace(/'/g, "") + "\"'" + " >> $f", cb)
            }
            readonly property string conf: "~/.config/xadupi/screensaver.conf"
            readonly property var styles: [
                { k: "auto", t: "Automatique", d: "Suit le thème : Terminal, Moderne ou Pixel selon le thème choisi." },
                { k: "terminal", t: "Terminal", d: "Console de labo ambre : horloge, processus, journal, logo 3D." },
                { k: "moderne", t: "Moderne", d: "Style macOS : photo Montagnes, grande heure, date." },
                { k: "pixel", t: "Pixel", d: "Style Material : formes colorées qui dérivent, heure empilée en deux tons." },
                { k: "androide", t: "Androïde", d: "Affichage d'analyse : anneaux, balayage, heure et ressources (thème Androïde de la boutique)." },
                { k: "off", t: "Désactivé", d: "Pas d'écran de veille : l'écran s'éteint seulement selon les réglages d'énergie." } ]
            readonly property string envf: "~/.config/plasma-workspace/env/xadupi-screensaver.sh"
            Component.onCompleted: {
                app.run("sed -n 's/^XADUPI_SS_STYLE=\\([a-z]*\\).*/\\1/p' " + conf + " 2>/dev/null", o => ss = o || "auto")
                app.run("cat ~/.config/xadupi/lockscreen 2>/dev/null", o => lk = o || "auto")
                app.run(". " + conf + " 2>/dev/null; echo \"${XADUPI_SS_IMAGES:-xadupi}|${XADUPI_SS_INTERVAL:-30}|${XADUPI_SS_SHUFFLE:-0}\"", o => {
                    const v = o.split("|"); imgs = v[0] || "xadupi"; every = parseInt(v[1]) || 30; shuffle = v[2] === "1" })
                loadDelay()
            }
            function loadDelay() { app.run("sed -n 's/.*XADUPI_SCREENSAVER_DELAY=\\([0-9]*\\).*/\\1/p' " + envf + " 2>/dev/null", out => { if (out) delay = Math.round(parseInt(out) / 60) }) }
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: "preferences-desktop-screensaver"; title: "Écran de veille XadupiOS"; subtitle: "Horloge, processus, journal système et logo 3D, un panneau par écran." }
                Section {
                    title: "Style de l'écran de veille"
                    CardGrid {
                        minCard: Kirigami.Units.gridUnit * 11
                        Repeater {
                            model: styles
                            delegate: ChoiceCard {
                                title: modelData.t; description: modelData.d; selected: ss === modelData.k
                                onClicked: app.run("mkdir -p ~/.config/xadupi; f=" + conf + "; touch $f; sed -i '/^XADUPI_SS_STYLE=/d' $f; echo 'XADUPI_SS_STYLE=" + modelData.k + "' >> $f",
                                                   () => { ss = modelData.k; app.toast("Écran de veille : " + modelData.t + ".") })
                            }
                        }
                    }
                }
                Section {
                    title: "Images de l'écran de veille Moderne"
                    subtitle: "Photos qui défilent en fondu, derrière l'heure."
                    CardGrid {
                        minCard: Kirigami.Units.gridUnit * 11
                        ChoiceCard { title: "XadupiOS"; description: "Montagnes (jour/nuit) et fonds Moderne."; selected: imgs === "xadupi"
                            onClicked: setKey("XADUPI_SS_IMAGES", "xadupi", () => imgs = "xadupi") }
                        ChoiceCard { title: "Mes fonds d'écran"; description: "Tous les fonds d'écran installés."; selected: imgs === "fonds"
                            onClicked: setKey("XADUPI_SS_IMAGES", "fonds", () => imgs = "fonds") }
                        ChoiceCard { title: "Un dossier"; description: imgs.startsWith("/") ? imgs : "Tes photos (JPEG, PNG, WebP), sous-dossiers compris."
                            selected: imgs.startsWith("/")
                            onClicked: app.run("kdialog --getexistingdirectory ~/Images 2>/dev/null", o => { if (o) setKey("XADUPI_SS_IMAGES", o, () => imgs = o) }) }
                    }
                    RowLayout {
                        spacing: Kirigami.Units.largeSpacing
                        QQC2.Label { text: "Changer d'image toutes les" }
                        QQC2.SpinBox { from: 5; to: 600; stepSize: 5; value: every; editable: true
                            onValueModified: { every = value; setKey("XADUPI_SS_INTERVAL", value) } }
                        QQC2.Label { text: "secondes" }
                        Item { Layout.fillWidth: true }
                        QQC2.Switch { text: "Ordre aléatoire"; checked: shuffle
                            onToggled: { shuffle = checked; setKey("XADUPI_SS_SHUFFLE", checked ? 1 : 0) } }
                    }
                    QQC2.Button { text: "Essayer"; icon.name: "media-playback-start"
                        onClicked: app.run("XADUPI_SS_FORCE=moderne setsid xadupi-screensaver-launch >/dev/null 2>&1 &") }
                }
                Section {
                    title: "Écran de verrouillage"
                    subtitle: "Ce qui s'affiche quand la session est verrouillée (Meta+L), indépendamment de l'écran de veille."
                    CardGrid {
                        minCard: Kirigami.Units.gridUnit * 11
                        Repeater {
                            model: [ styles[0], { k: "terminal", t: "Terminal", d: "Fond XadupiOS ambre, horloge." },
                                     { k: "moderne", t: "Moderne", d: "Style macOS : fond Montagnes flouté, grande heure, photo ronde." } ]
                            delegate: ChoiceCard {
                                title: modelData.t; description: modelData.d; selected: lk === modelData.k
                                onClicked: app.run("xadupi-lockscreen " + modelData.k, () => { lk = modelData.k; app.toast("Écran de verrouillage : " + modelData.t + ".") })
                            }
                        }
                    }
                    QQC2.Button { text: "Verrouiller maintenant pour voir"; icon.name: "system-lock-screen"; onClicked: app.run("loginctl lock-session") }
                }
                Section {
                    title: "Délai"
                    RowLayout {
                        QQC2.Label { text: "Se lance après" }
                        QQC2.SpinBox { id: sb; from: 1; to: 120; value: delay }
                        QQC2.Label { text: "minutes d'inactivité"; Layout.fillWidth: true }
                        QQC2.Button {
                            text: "Enregistrer"; icon.name: "document-save"
                            onClicked: app.run("mkdir -p ~/.config/plasma-workspace/env && echo 'export XADUPI_SCREENSAVER_DELAY=" + sb.value * 60 + "' > " + envf,
                                               () => app.toast("Délai enregistré (pris en compte à la prochaine connexion)."))
                        }
                    }
                }
                Section {
                    title: "Essayer"
                    subtitle: "Une touche ou un mouvement de souris ferme l'écran de veille."
                    RowLayout {
                        QQC2.Button { text: "Tester maintenant"; icon.name: "media-playback-start"; enabled: ss !== "off"
                                      onClicked: app.run("setsid xadupi-screensaver-launch >/dev/null 2>&1 &") }
                        QQC2.Button { text: "Démo « erreur »"; icon.name: "dialog-warning"; onClicked: app.run("XADUPI_SS_DEMO=erreur setsid xadupi-screensaver-launch >/dev/null 2>&1 &") }
                    }
                }
                Kirigami.InlineMessage {
                    Layout.fillWidth: true; visible: true; type: Kirigami.MessageType.Information
                    text: "Pour le désactiver, choisis « Désactivé » dans le style ci-dessus."
                }
            }
        }
    }

    // ================= WireGuard =================
    Component {
        id: wgPage
        Kirigami.ScrollablePage {
            id: wg
            background: null
            title: "WireGuard"
            property var tunnels: []
            function refresh() {
                app.run("nmcli -t -f NAME,TYPE,ACTIVE connection show", out => {
                    tunnels = out.split("\n").map(l => l.split(":")).filter(f => f[1] === "wireguard")
                                 .map(f => ({ name: f[0], active: f[2] === "yes" }))
                })
            }
            Component.onCompleted: refresh()
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: "network-vpn"; title: "WireGuard"; subtitle: "Tunnels VPN WireGuard gérés par NetworkManager." }
                Section {
                    title: "Tunnels"
                    QQC2.Label { visible: wg.tunnels.length === 0; text: "Aucun tunnel pour l'instant."; opacity: 0.7 }
                    Repeater {
                        model: wg.tunnels
                        delegate: RowLayout {
                            Layout.fillWidth: true
                            Kirigami.Icon { source: modelData.active ? "network-vpn" : "network-vpn-disconnected"; implicitWidth: Kirigami.Units.iconSizes.smallMedium; implicitHeight: implicitWidth }
                            QQC2.Label { text: modelData.name; Layout.fillWidth: true; font.bold: modelData.active; elide: Text.ElideRight }
                            Badge { text: modelData.active ? "Connecté" : "Déconnecté"; tint: modelData.active ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.disabledTextColor }
                            QQC2.Switch {
                                checked: modelData.active
                                onToggled: app.run("nmcli connection " + (checked ? "up " : "down ") + app.q(modelData.name),
                                                   (o, code, err) => { if (code !== 0) app.toast(err || "Échec"); wg.refresh() })
                            }
                            QQC2.ToolButton {
                                icon.name: "edit-delete"; QQC2.ToolTip.text: "Supprimer"; QQC2.ToolTip.visible: hovered
                                onClicked: app.run("nmcli connection delete " + app.q(modelData.name), () => { app.toast("« " + modelData.name + " » supprimé."); wg.refresh() })
                            }
                        }
                    }
                }
                Section {
                    title: "Ajouter un tunnel"
                    subtitle: "Colle la configuration (fichier .conf de ton serveur ou fournisseur VPN), ou choisis le fichier."
                    QQC2.TextArea {
                        id: conf
                        Layout.fillWidth: true
                        Layout.preferredHeight: Kirigami.Units.gridUnit * 9
                        font.family: "monospace"
                        placeholderText: "[Interface]\nPrivateKey = …\nAddress = 10.0.0.2/32\nDNS = 1.1.1.1\n\n[Peer]\nPublicKey = …\nEndpoint = serveur:51820\nAllowedIPs = 0.0.0.0/0"
                    }
                    Flow {
                        Layout.fillWidth: true; spacing: Kirigami.Units.largeSpacing
                        RowLayout { QQC2.Label { text: "Nom :" } QQC2.TextField { id: nom; text: "wg0"; maximumLength: 15; Layout.preferredWidth: Kirigami.Units.gridUnit * 8 } }
                        QQC2.CheckBox { id: up; text: "Connecter maintenant"; checked: true }
                        QQC2.CheckBox { id: auto; text: "Au démarrage" }
                    }
                    RowLayout {
                        QQC2.Button {
                            text: "Ajouter"; icon.name: "list-add"; highlighted: true
                            enabled: conf.text.indexOf("[Interface]") >= 0 && nom.text.length > 0
                            onClicked: {
                                const f = "${XDG_RUNTIME_DIR:-/tmp}/xadupi-wg-$$.conf"
                                app.run("umask 077; printf %s " + Qt.btoa(conf.text) + " | base64 -d > " + f +
                                        "; xadupi-wireguard --import " + f + " " + app.q(nom.text) +
                                        (up.checked ? " --up" : "") + (auto.checked ? " --auto" : "") + "; r=$?; rm -f " + f + "; exit $r",
                                        (out, code) => { app.toast(out || (code === 0 ? "Ajouté." : "Échec")); if (code !== 1) conf.text = ""; wg.refresh() })
                            }
                        }
                        QQC2.Button { text: "Depuis un fichier…"; icon.name: "document-open"; onClicked: app.run("xadupi-wireguard", () => wg.refresh()) }
                    }
                }
            }
        }
    }

    // ================= 4G =================
    Component {
        id: wwanPage
        Kirigami.ScrollablePage {
            id: ww
            background: null
            title: "4G / WWAN"
            property bool service: false
            property string modems: ""
            property bool checked: false
            function refresh() {
                app.run("systemctl is-active ModemManager 2>/dev/null", o => service = (o === "active"))
                app.run("mmcli -L 2>/dev/null | grep -o '/Modem/[0-9]*.*' ", o => { modems = o; checked = true })
            }
            Component.onCompleted: refresh()
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: "network-mobile"; title: "Modem 4G"; subtitle: "Pour les modems SIM des ThinkPad (Quectel, Fibocom) : ModemManager et déblocage FCC. Active aussi « Wireless WAN » dans le BIOS." }
                Section {
                    title: "État"
                    Flow {
                        Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
                        Badge { text: ww.service ? "ModemManager actif" : "ModemManager arrêté"; tint: ww.service ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.neutralTextColor }
                        Badge { visible: ww.checked; text: ww.modems ? "Modem détecté" : "Aucun modem détecté"; tint: ww.modems ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.disabledTextColor }
                    }
                    QQC2.Label { visible: ww.modems !== ""; text: ww.modems; font.family: "monospace"; wrapMode: Text.Wrap; Layout.fillWidth: true; opacity: 0.8 }
                    RowLayout {
                        QQC2.Button {
                            text: "Activer la 4G"; icon.name: "network-mobile"; highlighted: !ww.service
                            onClicked: app.run("pkexec xadupi-wwan", (o, code, err) => { app.toast(code === 0 ? "4G activée." : (err || "Annulé")); ww.refresh() })
                        }
                        QQC2.Button { text: "Actualiser"; icon.name: "view-refresh"; onClicked: ww.refresh() }
                        QQC2.Button { text: "Connexions"; icon.name: "preferences-system-network"; onClicked: app.openKcm("kcm_networkmanagement") }
                    }
                }
            }
        }
    }

    // ================= Snapshots =================
    Component {
        id: snapPage
        Kirigami.ScrollablePage {
            id: sp
            background: null
            title: "Snapshots"
            property var rows: []
            property string error: ""
            function parse(out) {
                rows = out.split("\n").map(l => l.split("│").map(x => x.trim())).filter(f => f.length >= 3 && /^\d+$/.test(f[0]) && f[0] !== "0")
                          .reverse().slice(0, 20)
            }
            function refresh(admin) {
                app.run((admin ? "pkexec " : "") + "snapper -c root list --columns number,date,description 2>&1", (o, code) => {
                    if (code === 0) { error = ""; parse(o) }
                    else error = /permission|droits|No permissions|Pas de permission/i.test(o) ? "perm" : (o || "Snapshots non configurés.")
                })
            }
            Component.onCompleted: refresh(false)
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: "document-save-all"; title: "Snapshots du système"; subtitle: "Une photo du système est prise avant et après chaque mise à jour. Si une mise à jour casse quelque chose, choisis un snapshot dans le sous-menu de GRUB au démarrage." }
                Kirigami.InlineMessage {
                    Layout.fillWidth: true
                    visible: sp.error === "perm"
                    type: Kirigami.MessageType.Information
                    text: "La liste des snapshots est réservée à l'administrateur."
                    actions: [ Kirigami.Action { text: "Afficher"; icon.name: "unlock"; onTriggered: sp.refresh(true) } ]
                }
                Kirigami.InlineMessage { Layout.fillWidth: true; visible: sp.error !== "" && sp.error !== "perm"; type: Kirigami.MessageType.Warning; text: sp.error }
                Section {
                    title: "Snapshots récents"
                    visible: sp.rows.length > 0
                    Repeater {
                        model: sp.rows
                        delegate: RowLayout {
                            Layout.fillWidth: true
                            Badge { text: "n° " + modelData[0]; tint: Kirigami.Theme.disabledTextColor; Layout.preferredWidth: Kirigami.Units.gridUnit * 4 }
                            QQC2.Label { text: modelData[1]; opacity: 0.7; Layout.preferredWidth: Kirigami.Units.gridUnit * 12; elide: Text.ElideRight }
                            QQC2.Label { text: modelData[2] || "—"; Layout.fillWidth: true; elide: Text.ElideRight }
                        }
                    }
                }
                Section {
                    title: "Actions"
                    Flow {
                        Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
                        QQC2.Button {
                            text: "Créer un snapshot maintenant"; icon.name: "list-add"; highlighted: true
                            onClicked: app.run("pkexec snapper -c root create -d 'Manuel (Paramètres XadupiOS)'",
                                               (o, code, err) => { app.toast(code === 0 ? "Snapshot créé." : (err || "Annulé")); sp.refresh(sp.error === "perm") })
                        }
                        QQC2.Button { text: "Actualiser"; icon.name: "view-refresh"; onClicked: sp.refresh(false) }
                        QQC2.Button {
                            text: "Activer les snapshots"; icon.name: "configure"
                            onClicked: app.run("pkexec xadupi-snapper-setup", (o, code, err) => { app.toast(code === 0 ? "Snapshots activés." : (err || "Annulé")); sp.refresh(false) })
                        }
                    }
                }
            }
        }
    }

    // ================= Authentification =================
    Component {
        id: authPage
        Kirigami.ScrollablePage {
            background: null
            title: "Authentification"
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: "preferences-desktop-user-password"; title: "Déverrouillage"; subtitle: "Ordre essayé : visage → empreinte → mot de passe (session, sudo, fenêtres d'administration)." }
                CardGrid {
                    minCard: Kirigami.Units.gridUnit * 13
                    Section {
                        Layout.alignment: Qt.AlignTop
                        title: "Reconnaissance faciale"; icon: "camera-web"; subtitle: "Avec une webcam infrarouge (Howdy)."
                        QQC2.Button { text: "Configurer…"; icon.name: "configure"; onClicked: app.run("setsid xadupi-face-gui >/dev/null 2>&1 &") }
                    }
                    Section {
                        Layout.alignment: Qt.AlignTop
                        title: "Empreintes digitales"; icon: "fingerprint"; subtitle: "Enregistre tes doigts dans la page Utilisateurs."
                        QQC2.Button { text: "Utilisateurs…"; icon.name: "system-users"; onClicked: app.openKcm("kcm_users") }
                    }
                }
                Section {
                    title: "Utilisation"
                    Flow {
                        Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
                        QQC2.Button {
                            text: "Activer visage/empreinte partout"; icon.name: "security-high"; highlighted: true
                            onClicked: app.run("pkexec xadupi-auth-pam", (o, code, err) => app.toast(code === 0 ? "Authentification XadupiOS activée." : (err || "Annulé")))
                        }
                        QQC2.Button {
                            text: "Revenir au mot de passe seul"; icon.name: "security-low"
                            onClicked: app.run("pkexec xadupi-auth-pam --remove", (o, code, err) => app.toast(code === 0 ? "Retour aux réglages d'Arch." : (err || "Annulé")))
                        }
                    }
                }
            }
        }
    }

    // ================= Comptes : création, droits, mot de passe, suppression =================
    Component {
        id: usersPage
        Kirigami.ScrollablePage {
            id: up2
            background: null
            title: "Comptes"
            property var users: []
            property string me: ""
            property string busy: ""
            function reload() {
                app.run("id -un", o => me = o)
                app.run("xadupi-users list", (o, code) => {
                    users = code !== 0 ? [] : o.split("\n").filter(l => l).map(l => { const f = l.split(":"); return { name: f[0], full: f[1] || f[0], admin: f[2] === "1", uid: f[3] } })
                })
            }
            // le mot de passe passe par l'entrée standard ; le fichier de commande est effacé ensuite
            function act(cmd, okMsg, pw) {
                busy = cmd
                const full = (pw !== undefined ? "printf '%s\\n' " + app.q(pw) + " | " : "") + "pkexec xadupi-users " + cmd
                const n = app.run(full, (o, code, err) => {
                    busy = ""
                    app.run("rm -f " + app.q(app.bridge + "/" + n + ".run"))
                    app.toast(code === 0 ? okMsg : (err.split("\n").pop() || "Annulé"))
                    reload()
                })
            }
            Component.onCompleted: reload()
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: "system-users"; title: "Comptes"; subtitle: "Les personnes qui peuvent se connecter à cet ordinateur, et leurs droits." }
                Repeater {
                    model: up2.users
                    Section {
                        id: card
                        required property var modelData
                        property bool editPw: false
                        Layout.fillWidth: true
                        title: modelData.full + (modelData.name === up2.me ? "  (toi)" : "")
                        subtitle: modelData.name + " · " + (modelData.admin ? "Administrateur : peut installer des logiciels et changer les réglages du système" : "Standard : ne peut pas modifier le système")
                        icon: modelData.admin ? "user-admin" : "user"
                        Flow {
                            Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
                            QQC2.Switch {
                                text: "Administrateur"; checked: card.modelData.admin
                                onToggled: up2.act("admin " + app.q(card.modelData.name) + (checked ? " 1" : " 0"),
                                                   checked ? "Droits d'administration donnés." : "Droits d'administration retirés.")
                            }
                            QQC2.Button { text: "Mot de passe…"; icon.name: "lock"; onClicked: card.editPw = !card.editPw }
                            QQC2.Button {
                                text: "Renommer…"; icon.name: "edit-rename"
                                onClicked: { renameDlg.user = card.modelData.name; renameField.text = card.modelData.full; renameDlg.open() }
                            }
                            QQC2.Button {
                                text: "Supprimer…"; icon.name: "list-remove-user"; visible: card.modelData.name !== up2.me
                                onClicked: { delDlg.user = card.modelData.name; delDlg.open() }
                            }
                        }
                        RowLayout {
                            visible: card.editPw; Layout.fillWidth: true
                            Kirigami.PasswordField { id: pw1; placeholderText: "Nouveau mot de passe"; Layout.fillWidth: true }
                            Kirigami.PasswordField { id: pw2; placeholderText: "Confirmer"; Layout.fillWidth: true }
                            QQC2.Button {
                                text: "Changer"; highlighted: true; enabled: pw1.text.length > 0 && pw1.text === pw2.text
                                onClicked: { up2.act("passwd " + app.q(card.modelData.name), "Mot de passe changé.", pw1.text); pw1.text = ""; pw2.text = ""; card.editPw = false }
                            }
                        }
                    }
                }
                Section {
                    Layout.fillWidth: true
                    title: "Ajouter un compte"; icon: "list-add-user"
                    subtitle: "Le nouveau compte aura son propre dossier, ses réglages et son bureau."
                    GridLayout {
                        columns: 2; Layout.fillWidth: true
                        QQC2.Label { text: "Nom complet" }
                        QQC2.TextField {
                            id: nFull; Layout.fillWidth: true; placeholderText: "Ex. : Marie Dupont"
                            onTextEdited: if (!nLogin.touched) nLogin.text = text.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().split(" ")[0].replace(/[^a-z0-9_-]/g, "")
                        }
                        QQC2.Label { text: "Identifiant" }
                        QQC2.TextField {
                            id: nLogin; property bool touched: false; Layout.fillWidth: true; placeholderText: "marie"
                            onTextEdited: touched = true
                            validator: RegularExpressionValidator { regularExpression: /[a-z_][a-z0-9_-]{0,31}/ }
                        }
                        QQC2.Label { text: "Mot de passe" }
                        Kirigami.PasswordField { id: nPw; Layout.fillWidth: true }
                        QQC2.Label { text: "Confirmer" }
                        Kirigami.PasswordField { id: nPw2; Layout.fillWidth: true }
                        QQC2.Label { text: "Type" }
                        RowLayout {
                            QQC2.RadioButton { id: nStd; text: "Standard"; checked: true }
                            QQC2.RadioButton { id: nAdm; text: "Administrateur" }
                        }
                    }
                    QQC2.Label {
                        visible: nPw2.text.length > 0 && nPw.text !== nPw2.text
                        text: "Les mots de passe ne correspondent pas."; color: Kirigami.Theme.negativeTextColor
                    }
                    QQC2.Button {
                        text: "Créer le compte"; icon.name: "list-add-user"; highlighted: true
                        enabled: nLogin.acceptableInput && nPw.text.length > 0 && nPw.text === nPw2.text && up2.busy === ""
                        onClicked: {
                            up2.act("add " + app.q(nLogin.text) + " " + app.q(nFull.text || nLogin.text) + (nAdm.checked ? " 1" : " 0"),
                                    "Compte « " + (nFull.text || nLogin.text) + " » créé.", nPw.text)
                            nFull.text = ""; nLogin.text = ""; nLogin.touched = false; nPw.text = ""; nPw2.text = ""; nStd.checked = true
                        }
                    }
                }
            }
            Kirigami.PromptDialog {
                id: delDlg
                property string user: ""
                title: "Supprimer le compte " + user + " ?"
                subtitle: "La personne ne pourra plus se connecter."
                standardButtons: Kirigami.Dialog.NoButton
                customFooterActions: [
                    Kirigami.Action { text: "Garder ses fichiers"; icon.name: "list-remove-user"; onTriggered: { up2.act("del " + app.q(delDlg.user), "Compte supprimé (fichiers gardés dans /home)."); delDlg.close() } },
                    Kirigami.Action { text: "Tout supprimer"; icon.name: "edit-delete"; onTriggered: { up2.act("del " + app.q(delDlg.user) + " --home", "Compte et fichiers supprimés."); delDlg.close() } },
                    Kirigami.Action { text: "Annuler"; icon.name: "dialog-cancel"; onTriggered: delDlg.close() }
                ]
            }
            Kirigami.PromptDialog {
                id: renameDlg
                property string user: ""
                title: "Nom affiché"
                standardButtons: Kirigami.Dialog.Ok | Kirigami.Dialog.Cancel
                QQC2.TextField { id: renameField }
                onAccepted: up2.act("fullname " + app.q(user) + " " + app.q(renameField.text), "Nom changé.")
            }
        }
    }

    // ================= Mises à jour de XadupiOS (GitHub) =================
    Component {
        id: updPage
        Kirigami.ScrollablePage {
            id: up
            background: null
            title: "Mises à jour"
            property string installed: ""
            property string latest: ""
            property string relInstalled: ""
            property string relLatest: ""
            property string changes: ""
            property string log: ""
            property bool busy: false
            property bool done: false      // mise à jour réussie : propose de redémarrer
            property bool checking: false
            property bool auto: true
            property real pct: 0
            property int job: 0
            function finish(o, code) {
                if (!busy) return
                busy = false; job = 0; log = o
                if (code === 0) { pct = 1; step = "Terminé — redémarre pour tout appliquer"; done = true }
                else if (step.indexOf("Erreur") !== 0) step = (code === 126 || code === 127) ? "Annulé" : "Échec"
                app.toast(code === 0 ? "XadupiOS est à jour." : (code === 126 || code === 127 ? "Annulé." : "La mise à jour a échoué (voir le journal)."))
                check()
            }
            property string step: ""
            readonly property string progFile: app.bridge + "/update.progress"
            readonly property bool available: latest !== "" && latest !== installed
            readonly property string api: "https://api.github.com/repos/Xadupi/XadupiOS"
            Timer {
                interval: 400; repeat: true; running: up.busy
                onTriggered: {
                    const t = app._get(up.progFile)
                    // filet de sécurité : la tâche est finie (fichier .rc écrit) → on termine nous-mêmes
                    if (up.job > 0) {
                        const rc = app._get(app.bridge + "/" + up.job + ".rc")
                        if (rc !== null && rc !== "") { up.finish((app._get(app.bridge + "/" + up.job + ".out") || "").trim(), parseInt(rc)); return }
                    }
                    if (!t) return
                    const i = t.indexOf("|"); const v = parseInt(t.substring(0, i))
                    if (!isNaN(v) && v >= 0) up.pct = v / 100
                    up.step = t.substring(i + 1).trim()
                }
            }
            function check() {
                checking = true
                app.run("(. /etc/xadupi/release 2>/dev/null && echo \"$VERSION « $CODENAME »\")", o => relInstalled = o)
                app.run("v=$(curl -fsSL --max-time 15 https://raw.githubusercontent.com/Xadupi/XadupiOS/main/VERSION) && echo \"$v « $(/usr/lib/xadupi/planete $v) »\"", o => relLatest = o)
                app.run("cat /etc/xadupi/version 2>/dev/null; echo; curl -fsSL --max-time 20 -H 'Accept: application/vnd.github.sha' " + api + "/commits/main",
                        (o, code) => {
                    const l = o.split("\n"); installed = (l[0] || "").trim(); latest = code === 0 ? (l[l.length - 1] || "").trim() : ""
                    checking = false
                    if (code !== 0) { changes = ""; return }
                    if (!available) { changes = ""; return }
                    const url = installed ? api + "/compare/" + installed + "...main" : api + "/commits?per_page=10"
                    app.run("curl -fsSL --max-time 20 " + app.q(url) + " | jq -r '(.commits // .) | reverse | .[] | (.commit.message | split(\"\\n\")[0])' | head -n 30",
                            o2 => changes = o2)
                })
            }
            Component.onCompleted: {
                check()
                app.run("systemctl --user is-enabled xadupi-update-check.timer 2>/dev/null", o => auto = (o === "enabled"))
            }
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: "system-software-update"; title: "Mises à jour de XadupiOS"; subtitle: "Fichiers du système, thèmes, outils, puis paquets Arch, depuis GitHub. Un snapshot est pris avant, restaurable depuis GRUB." }
                Section {
                    RowLayout {
                        spacing: Kirigami.Units.largeSpacing * 1.5
                        Kirigami.Icon {
                            source: up.checking ? "view-refresh" : (up.available ? "update-high" : (up.latest ? "checkmark" : "dialog-warning"))
                            implicitWidth: Kirigami.Units.iconSizes.huge; implicitHeight: implicitWidth
                        }
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: Kirigami.Units.smallSpacing
                            Kirigami.Heading {
                                level: 2
                                text: up.checking ? "Recherche…" : up.available ? "Une mise à jour est disponible" : up.latest ? "XadupiOS est à jour" : "GitHub injoignable"
                            }
                            Flow {
                                Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
                                Badge { text: "Installée : " + (up.relInstalled || (up.installed ? up.installed.substring(0, 7) : "inconnue")); tint: Kirigami.Theme.disabledTextColor }
                                Badge { visible: up.latest !== ""; text: "Dernière : " + (up.relLatest && up.relLatest !== up.relInstalled ? up.relLatest + " (" + up.latest.substring(0, 7) + ")" : up.latest.substring(0, 7)); tint: up.available ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.disabledTextColor }
                            }
                        }
                    }
                    ColumnLayout {
                        visible: up.busy || (up.pct > 0 && up.log !== "")
                        Layout.fillWidth: true
                        spacing: Kirigami.Units.smallSpacing
                        // barre dessinée ici : celle du style KDE/Kvantum est trop fine et peu contrastée
                        Rectangle {
                            id: track
                            Layout.fillWidth: true
                            implicitHeight: Kirigami.Units.smallSpacing * 2.5
                            radius: height / 2
                            color: Qt.rgba(Kirigami.Theme.textColor.r, Kirigami.Theme.textColor.g, Kirigami.Theme.textColor.b, 0.15)
                            Rectangle {
                                height: parent.height; radius: parent.radius
                                color: Kirigami.Theme.highlightColor
                                width: up.busy && up.pct === 0 ? parent.width * 0.25 : Math.max(height, parent.width * up.pct)
                                Behavior on width { NumberAnimation { duration: 300; easing.type: Easing.OutCubic } }
                                // pendant l'attente (autorisation, téléchargement sans taille) : va-et-vient
                                SequentialAnimation on x {
                                    running: up.busy && up.pct === 0; loops: Animation.Infinite
                                    NumberAnimation { from: 0; to: track.width * 0.75; duration: 900; easing.type: Easing.InOutQuad }
                                    NumberAnimation { from: track.width * 0.75; to: 0; duration: 900; easing.type: Easing.InOutQuad }
                                }
                                onWidthChanged: if (!(up.busy && up.pct === 0)) x = 0
                            }
                        }
                        QQC2.Label { text: up.step + "  —  " + Math.round(up.pct * 100) + " %"; opacity: 0.8; Layout.fillWidth: true; elide: Text.ElideRight }
                    }
                    Flow {
                        Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
                        QQC2.Button {
                            text: up.busy ? "Mise à jour en cours…" : "Mettre à jour maintenant"
                            icon.name: "system-software-update"
                            enabled: !up.busy
                            highlighted: up.available
                            onClicked: {
                                up.busy = true; up.log = ""; up.pct = 0; up.step = "Demande d'autorisation…"
                                up.job = app.run("rm -f " + up.progFile + "; f=$(mktemp); pkexec /usr/local/bin/xadupi-update --progress " + up.progFile + " >$f 2>&1; rc=$?; sed 's/\\x1b\\[[0-9;]*m//g' $f; rm -f $f; exit $rc",
                                        (o, code) => up.finish(o, code))
                            }
                        }
                        QQC2.Button { text: "Vérifier"; icon.name: "view-refresh"; enabled: !up.busy && !up.checking; onClicked: up.check() }
                        QQC2.Button {
                            visible: up.done
                            text: "Redémarrer"; icon.name: "system-reboot"; highlighted: true
                            // demande de Plasma : enregistre la session et ferme proprement les applis
                            onClicked: app.run("qdbus6 org.kde.Shutdown /Shutdown logoutAndReboot || systemctl reboot")
                        }
                    }
                }
                Section {
                    title: "Nouveautés"
                    visible: up.available && up.changes !== ""
                    Repeater {
                        model: up.changes.split("\n").filter(x => x)
                        delegate: RowLayout {
                            Layout.fillWidth: true
                            Kirigami.Icon { source: "emblem-added"; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth; Layout.alignment: Qt.AlignTop }
                            QQC2.Label { text: modelData; wrapMode: Text.Wrap; Layout.fillWidth: true }
                        }
                    }
                }
                Section {
                    title: "Réglages"
                    QQC2.Switch {
                        text: "Vérifier chaque jour et me prévenir par une notification"
                        checked: up.auto
                        onToggled: app.run("systemctl --user " + (checked ? "enable --now" : "disable --now") + " xadupi-update-check.timer", () => up.auto = checked)
                    }
                    RowLayout {
                        QQC2.Label { text: "Applications (Flatpak, logiciels) :"; opacity: 0.8; Layout.fillWidth: true; wrapMode: Text.Wrap }
                        QQC2.Button { text: "Ouvrir Discover"; icon.name: "plasmadiscover"; onClicked: app.run("setsid plasma-discover --mode update >/dev/null 2>&1 &") }
                    }
                }
                Section {
                    title: "Journal"
                    visible: up.log !== ""
                    QQC2.TextArea {
                        readOnly: true; text: up.log; font.family: "monospace"
                        Layout.fillWidth: true; Layout.preferredHeight: Kirigami.Units.gridUnit * 14; wrapMode: Text.Wrap
                    }
                }
            }
        }
    }

    // ================= Tous les réglages (modules KDE, dans l'appli) =================
    Component {
        id: allPage
        Kirigami.ScrollablePage {
            id: ap
            background: null
            title: "Tous les réglages"
            readonly property var all: Kcm.list().sort((a, b) => a.name.localeCompare(b.name))
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader { icon: "systemsettings"; title: "Tous les réglages"; subtitle: "Tous les modules de réglage installés, ouverts ici même." }
                Kirigami.SearchField { id: f; Layout.fillWidth: true; placeholderText: "Filtrer…" }
                CardGrid {
                    minCard: Kirigami.Units.gridUnit * 14
                    Repeater {
                        model: ap.all.filter(m => !f.text || (m.name + " " + m.description).toLowerCase().includes(f.text.toLowerCase()))
                        delegate: QQC2.ItemDelegate {
                            Layout.fillWidth: true
                            contentItem: RowLayout {
                                Kirigami.Icon { source: modelData.icon; implicitWidth: Kirigami.Units.iconSizes.medium; implicitHeight: implicitWidth }
                                ColumnLayout {
                                    spacing: 0; Layout.fillWidth: true
                                    QQC2.Label { text: modelData.name; Layout.fillWidth: true; elide: Text.ElideRight }
                                    QQC2.Label { text: modelData.description; opacity: 0.6; font: Kirigami.Theme.smallFont; Layout.fillWidth: true; elide: Text.ElideRight }
                                }
                            }
                            onClicked: app.openKcm(modelData.id)
                        }
                    }
                }
            }
        }
    }

    // ================= À propos =================
    Component {
        id: aboutPage
        Kirigami.ScrollablePage {
            id: ab
            background: null
            title: "À propos"
            property var info: []
            property string name: "XadupiOS"
            Component.onCompleted: app.run(
                ". /etc/os-release; echo \"$PRETTY_NAME\"; " +
                "echo \"Version XadupiOS|$( (. /etc/xadupi/release 2>/dev/null && printf '%s « %s » · ' \"$VERSION\" \"$CODENAME\") )$(cut -c1-7 /etc/xadupi/version 2>/dev/null || echo inconnue) ($(cat /etc/xadupi/edition 2>/dev/null || echo desktop))\"; " +
                "echo \"Noyau|$(uname -r)\"; echo \"Plasma|$(plasmashell --version 2>/dev/null | cut -d' ' -f2)\"; " +
                "echo \"Session|$XDG_SESSION_TYPE\"; " +
                "echo \"Processeur|$(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2- | sed 's/^ *//')\"; " +
                "echo \"Mémoire|$(free -h --si | awk '/^(Mem|Mém)/{print $2}')\"; " +
                "echo \"Carte graphique|$(lspci 2>/dev/null | grep -Ei 'vga|3d|display' | head -1 | cut -d: -f3- | sed 's/^ *//')\"; " +
                "echo \"Disque /|$(df -h --output=used,size / | tail -1 | awk '{print $1\" utilisés sur \"$2}')\"; " +
                "echo \"Machine|$(cat /sys/class/dmi/id/product_version 2>/dev/null) $(cat /sys/class/dmi/id/product_name 2>/dev/null)\"",
                out => { const l = out.split("\n"); name = l[0] || name; info = l.slice(1).map(x => x.split("|")).filter(x => x.length === 2 && x[1].trim()) })
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                Section {
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: Kirigami.Units.largeSpacing
                        Kirigami.Icon { source: "xadupios"; Layout.preferredWidth: Kirigami.Units.iconSizes.enormous; Layout.preferredHeight: Layout.preferredWidth; Layout.alignment: Qt.AlignHCenter }
                        Kirigami.Heading { text: ab.name; level: 1; Layout.alignment: Qt.AlignHCenter }
                        QQC2.Label { text: "Distribution basée sur Arch Linux, en français."; opacity: 0.7; Layout.alignment: Qt.AlignHCenter }
                    }
                }
                Section {
                    title: "Système"
                    GridLayout {
                        columns: 2; columnSpacing: Kirigami.Units.largeSpacing * 2; rowSpacing: Kirigami.Units.smallSpacing
                        Layout.fillWidth: true
                        Repeater {
                            model: ab.info.length * 2
                            delegate: QQC2.Label {
                                readonly property var row: ab.info[Math.floor(index / 2)]
                                text: index % 2 === 0 ? row[0] : row[1]
                                opacity: index % 2 === 0 ? 0.65 : 1
                                horizontalAlignment: index % 2 === 0 ? Text.AlignRight : Text.AlignLeft
                                Layout.fillWidth: index % 2 === 1
                                wrapMode: Text.Wrap
                            }
                        }
                    }
                    RowLayout {
                        QQC2.Button {
                            text: "Copier les infos"; icon.name: "edit-copy"
                            onClicked: app.run("printf %s " + app.q(ab.name + "\n" + ab.info.map(r => r[0] + " : " + r[1]).join("\n")) + " | wl-copy", () => app.toast("Infos copiées."))
                        }
                        QQC2.Button { text: "XadupiOS sur GitHub"; icon.name: "internet-web-browser"; onClicked: Qt.openUrlExternally("https://github.com/Xadupi/XadupiOS") }
                    }
                }
            }
        }
    }
    // ================= Écran de démarrage (Plymouth) =================
    Component {
        id: plymouthPage
        Kirigami.ScrollablePage {
            id: pp
            background: null
            title: "Écran de démarrage"
            property string cur: ""
            property var installed: []
            property var store: []
            property bool loadingStore: false
            property string busyTheme: ""
            // même liste que PROTEGES dans xadupi-plymouth
            readonly property var protectedThemes: ["bgrt", "spinner", "details", "text", "tribar", "fade-in", "glow", "script", "solar", "spinfinity", "xadupi", "xadupi-anim", "xadupi-moderne", "xadupi-pixel"]

            // URL du catalogue JSON de ta boutique sur GitHub
            readonly property string storeUrl: "https://raw.githubusercontent.com/Xadupi/XadupiOS/main/plymouth-store.json"

            function refresh() {
                app.run("plymouth-set-default-theme 2>/dev/null || sed -n 's/^Theme=//p' /etc/plymouth/plymouthd.conf 2>/dev/null", o => cur = o.trim())
                app.run("for d in /usr/share/plymouth/themes/*/; do [ -d \"$d\" ] || continue; id=${d%/}; id=${id##*/}; " +
                "[ \"$id\" = \"details\" ] || [ \"$id\" = \"text\" ] && continue; " +
                "name=$(sed -n 's/^Name=//p' \"$d/$id.plymouth\" 2>/dev/null | head -1); " +
                "desc=$(sed -n 's/^Description=//p' \"$d/$id.plymouth\" 2>/dev/null | head -1); " +
                "img=; [ -f \"$d/preview.png\" ] && img=$d/preview.png; " +
                "a=/usr/share/xadupi/settings/art/plymouth/$id.png; [ -z \"$img\" ] && [ -f \"$a\" ] && img=$a; " +
                "echo \"$id|${name:-$id}|$desc|$img\"; done", out => {
                    installed = out.split("\n").filter(l => l).map(l => {
                        const f = l.split("|")
                        return { id: f[0], name: f[1], desc: f[2] || "", img: f[3] || "" }
                    })
                })
            }

            function fetchStore() {
                loadingStore = true
                app.run("curl -fsSL --max-time 15 " + app.q(storeUrl), (out, code) => {
                    loadingStore = false
                    if (code !== 0 || !out) { store = []; return }
                    try { store = JSON.parse(out) } catch (e) { store = [] }
                })
            }

            // Animation de chargement de la session KDE (ksplash), après la connexion
            property var splashes: []
            property string curSplash: ""
            function loadSplashes() {
                app.run("kreadconfig6 --file ksplashrc --group KSplash --key Engine; kreadconfig6 --file ksplashrc --group KSplash --key Theme", o => {
                    const [eng, th] = o.split("\n"); curSplash = eng === "none" ? "none" : (th || "")
                })
                app.run("for d in /usr/share/plasma/look-and-feel/*/ ${XDG_DATA_HOME:-$HOME/.local/share}/plasma/look-and-feel/*/; do [ -f \"$d/contents/splash/Splash.qml\" ] || continue; " +
                        "id=${d%/}; id=${id##*/}; n=$(python3 -c \"import json,sys; print(json.load(open(sys.argv[1]))['KPlugin']['Name'])\" \"$d/metadata.json\" 2>/dev/null); " +
                        "img=; [ -f \"$d/contents/previews/splash.png\" ] && img=$d/contents/previews/splash.png; u=0; case $d in /usr/*) ;; *) u=1;; esac; echo \"$id|${n:-$id}|$img|$u\"; done | sort -u -t'|' -k1,1", out => {
                    const l = out.split("\n").filter(x => x).map(x => { const f = x.split("|"); return { id: f[0], name: f[1], img: f[2] || "", user: f[3] === "1" } })
                    l.sort((a, b) => (b.id.startsWith("org.xadupi") - a.id.startsWith("org.xadupi")) || a.name.localeCompare(b.name))
                    splashes = l.concat([{ id: "none", name: "Aucune", img: "" }])
                })
            }
            // Boutique : paquets look-and-feel (splash seul) installés sans root dans ~/.local/share
            property var splashStore: []
            readonly property string splashStoreUrl: "https://raw.githubusercontent.com/Xadupi/XadupiOS/main/ksplash-store.json"
            function fetchSplashStore() {
                app.run("curl -fsSL --max-time 15 " + app.q(splashStoreUrl), (out, code) => {
                    try { splashStore = code === 0 ? JSON.parse(out) : [] } catch (e) { splashStore = [] }
                })
            }
            function installSplash(t) {
                if (!/^https:\/\/raw\.githubusercontent\.com\/Xadupi\//.test(t.url) || !/^[A-Za-z0-9._-]+$/.test(t.id)) return
                const dst = "${XDG_DATA_HOME:-$HOME/.local/share}/plasma/look-and-feel"
                app.run("set -e; d=$(mktemp -d); trap 'rm -rf \"$d\"' EXIT; curl -fsSL --max-time 60 " + app.q(t.url) + " | tar -xz -C \"$d\"; " +
                        "[ -f \"$d/" + t.id + "/contents/splash/Splash.qml\" ]; mkdir -p \"" + dst + "\"; rm -rf \"" + dst + "/" + t.id + "\"; " +
                        "cp -r \"$d/" + t.id + "\" \"" + dst + "/\"", (o, code) => {
                    if (code === 0) { loadSplashes(); setSplash(t.id) } else app.toast("Installation impossible (réseau ?).")
                })
            }
            function removeSplash(id) {
                if (!/^[A-Za-z0-9._-]+$/.test(id)) return
                app.run("rm -rf \"${XDG_DATA_HOME:-$HOME/.local/share}/plasma/look-and-feel/" + id + "\"", () => {
                    if (curSplash === id) setSplash("org.xadupi.splash"); loadSplashes()
                })
            }
            function setSplash(id) {
                // ~/.config/xadupi/ksplash : choix de l'utilisateur, que xadupi-theme ne remplace plus en changeant de thème
                const cmd = id === "none"
                    ? "kwriteconfig6 --file ksplashrc --group KSplash --key Engine none; kwriteconfig6 --file ksplashrc --group KSplash --key Theme None"
                    : "kwriteconfig6 --file ksplashrc --group KSplash --key Engine KSplashQML; kwriteconfig6 --file ksplashrc --group KSplash --key Theme " + app.q(id)
                app.run(cmd + "; mkdir -p ~/.config/xadupi; echo " + app.q(id) + " > ~/.config/xadupi/ksplash", () => { curSplash = id; app.toast("Animation de chargement choisie (visible à la prochaine connexion).") })
            }
            Component.onCompleted: { refresh(); fetchStore(); loadSplashes(); fetchSplashStore() }

            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                PageHeader {
                    icon: "preferences-desktop-splash"
                    title: "Écran de démarrage (Plymouth)"
                    subtitle: "Animation affichée pendant le chargement du système. L'application reconstruit l'initramfs (mkinitcpio)."
                }

                // --- Thèmes installés ---
                Section {
                    title: "Thèmes installés"
                    CardGrid {
                        minCard: Kirigami.Units.gridUnit * 11
                        Repeater {
                            model: pp.installed
                            delegate: ChoiceCard {
                                title: modelData.name
                                description: modelData.desc
                                image: modelData.img ? "file://" + modelData.img : ""
                                selected: pp.cur === modelData.id
                                // pas d'aperçu fourni par le thème : écran noir + icône, même taille que les autres
                                Rectangle {
                                    anchors.fill: parent
                                    visible: !modelData.img
                                    radius: Kirigami.Units.cornerRadius
                                    color: "#0b0b0c"
                                    Kirigami.Icon {
                                        anchors.centerIn: parent
                                        source: "preferences-desktop-splash"
                                        implicitWidth: Kirigami.Units.iconSizes.large; implicitHeight: implicitWidth
                                        opacity: 0.6
                                    }
                                }
                                enabled: pp.busyTheme === ""
                                onClicked: {
                                    pp.busyTheme = modelData.id
                                    app.toast("Application de « " + modelData.name + " » et reconstruction de l'initramfs…")
                                    app.run("pkexec xadupi-plymouth set " + app.q(modelData.id), (o, code, err) => {
                                        pp.busyTheme = ""
                                        if (code === 0) { pp.cur = modelData.id; app.toast("Écran de démarrage « " + modelData.name + " » appliqué.") }
                                        else app.toast(err || "Échec ou annulé.")
                                    })
                                }
                            }
                        }
                    }
                    RowLayout {
                        QQC2.Button {
                            text: "Supprimer le thème actif"
                            icon.name: "edit-delete"
                            visible: pp.cur !== "" && pp.protectedThemes.indexOf(pp.cur) < 0
                            enabled: pp.busyTheme === ""
                            onClicked: app.run("pkexec xadupi-plymouth remove " + app.q(pp.cur), (o, code, err) => {
                                app.toast(code === 0 ? "Thème supprimé." : (err || "Échec"))
                                pp.refresh()
                            })
                        }
                    }
                }

                // --- Chargement de la session KDE ---
                Section {
                    title: "Chargement de KDE (après la connexion)"
                    subtitle: "Animation affichée pendant que le bureau se prépare. Ton choix est gardé quand tu changes de thème."
                    CardGrid {
                        minCard: Kirigami.Units.gridUnit * 11
                        Repeater {
                            model: pp.splashes
                            delegate: ChoiceCard {
                                title: modelData.name
                                image: modelData.img ? "file://" + modelData.img : ""
                                selected: pp.curSplash === modelData.id
                                onClicked: pp.setSplash(modelData.id)
                                QQC2.ToolButton {
                                    visible: modelData.user; z: 2
                                    anchors { top: parent.top; right: parent.right; margins: Kirigami.Units.smallSpacing }
                                    icon.name: "edit-delete"; QQC2.ToolTip.text: "Supprimer"; QQC2.ToolTip.visible: hovered
                                    onClicked: pp.removeSplash(modelData.id)
                                }
                                Rectangle {
                                    anchors.fill: parent; visible: !modelData.img
                                    radius: Kirigami.Units.cornerRadius; color: "#0b0b0c"
                                    Kirigami.Icon {
                                        anchors.centerIn: parent; opacity: 0.6
                                        source: modelData.id === "none" ? "process-stop" : "preferences-desktop-splash"
                                        implicitWidth: Kirigami.Units.iconSizes.large; implicitHeight: implicitWidth
                                    }
                                }
                            }
                        }
                    }
                }

                Section {
                    title: "Plus d'animations de chargement KDE"
                    subtitle: "Téléchargées depuis le dépôt XadupiOS sur GitHub, installées pour toi seul."
                    visible: pp.splashStore.some(t => !pp.splashes.some(s => s.id === t.id))
                    CardGrid {
                        minCard: Kirigami.Units.gridUnit * 11
                        Repeater {
                            model: pp.splashStore.filter(t => !pp.splashes.some(s => s.id === t.id))
                            delegate: ChoiceCard {
                                title: modelData.name
                                description: modelData.description
                                image: modelData.preview
                                onClicked: pp.installSplash(modelData)
                            }
                        }
                    }
                }

                StoreSection {
                    host: app; compact: true; title: "Plus sur le KDE Store"
                    kde: [ { knsrc: "ksplash.knsrc", label: "animations de chargement" } ]
                    onChanged: pp.loadSplashes()
                }
                // --- Boutique en ligne ---
                Section {
                    title: "Boutique XadupiOS"
                    subtitle: "Télécharge et installe des thèmes Plymouth supplémentaires depuis GitHub."
                    RowLayout {
                        visible: pp.loadingStore
                        QQC2.BusyIndicator { running: true; implicitWidth: Kirigami.Units.iconSizes.smallMedium; implicitHeight: implicitWidth }
                        QQC2.Label { text: "Chargement du catalogue…"; opacity: 0.7 }
                    }
                    QQC2.Label {
                        visible: !pp.loadingStore && pp.store.length === 0
                        text: "Catalogue indisponible ou aucun thème en ligne."
                        opacity: 0.7
                    }
                    CardGrid {
                        minCard: Kirigami.Units.gridUnit * 11
                        visible: pp.store.length > 0
                        Repeater {
                            model: pp.store
                            delegate: ChoiceCard {
                                readonly property bool isInst: pp.installed.some(x => x.id === modelData.id)
                                title: modelData.name + (isInst ? " ✓" : "")
                                description: modelData.description || ""
                                image: modelData.preview || ""
                                selected: pp.cur === modelData.id
                                enabled: pp.busyTheme === ""
                                onClicked: {
                                    if (isInst) {
                                        app.toast("Déjà installé : clique dessus dans « Thèmes installés ».")
                                        return
                                    }
                                    pp.busyTheme = modelData.id
                                    app.toast("Téléchargement de « " + modelData.name + " »…")
                                    app.run("pkexec xadupi-plymouth install " + app.q(modelData.id) + " " + app.q(modelData.url), (o, code, err) => {
                                        pp.busyTheme = ""
                                        if (code === 0) {
                                            app.toast("Thème « " + modelData.name + " » installé !")
                                            pp.refresh()
                                        } else app.toast("Erreur d'installation : " + (err || o))
                                    })
                                }
                            }
                        }
                    }
                    QQC2.Button {
                        text: "Actualiser la boutique"
                        icon.name: "view-refresh"
                        enabled: !pp.loadingStore
                        onClicked: pp.fetchStore()
                    }
                }
            }
        }
    }
}
