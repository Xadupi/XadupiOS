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
    readonly property var cats: ["Apparence", "Réseau", "Matériel", "Sécurité", "Système"]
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
    }
    Timer {
        id: poll; interval: 120; repeat: true
        onTriggered: {
            let left = 0
            for (const k in app._pending) {
                const rc = app._get(app.bridge + "/" + k + ".rc")
                if (rc === null || rc === "") { left++; continue }
                const cb = app._pending[k]; delete app._pending[k]
                if (cb) cb((app._get(app.bridge + "/" + k + ".out") || "").trim(), parseInt(rc), (app._get(app.bridge + "/" + k + ".err") || "").trim())
            }
            if (!left) stop()
        }
    }
    function q(s) { return "'" + String(s).replace(/'/g, "'\\''") + "'" }
    function toast(t) { showPassiveNotification(t, 4000) }

    // ---------- navigation ----------
    // Entrées du menu, groupées par catégorie (comme Configuration du système).
    // page = page de l'appli ; kcm = module KDE chargé DANS l'appli (objet Kcm, C++) ;
    // cmd = autre application (seulement Discover)
    readonly property var pages: [
        { cat: "",          name: "Accueil",          icon: "go-home",                         page: homePage },
        { cat: "Apparence", name: "Thème",            icon: "preferences-desktop-color",       page: themePage },
        { cat: "Apparence", name: "Flou",             icon: "preferences-desktop-effects",     page: blurPage },
        { cat: "Apparence", name: "Icônes",           icon: "preferences-desktop-icons",       page: iconsPage },
        { cat: "Apparence", name: "Fond d'écran",     icon: "preferences-desktop-wallpaper",   page: wallPage },
        { cat: "Apparence", name: "Bureau",           icon: "preferences-desktop-plasma",      page: deskPage },
        { cat: "Apparence", name: "Écran de veille",  icon: "preferences-desktop-screensaver", page: ssPage },
        { cat: "Apparence", name: "Effets du bureau", icon: "preferences-desktop-effects",     kcm: "kcm_kwin_effects" },
        { cat: "Réseau",    name: "Connexions",       icon: "preferences-system-network",      kcm: "kcm_networkmanagement" },
        { cat: "Réseau",    name: "WireGuard",        icon: "network-vpn",                     page: wgPage },
        { cat: "Réseau",    name: "4G / WWAN",        icon: "network-mobile",                  page: wwanPage },
        { cat: "Réseau",    name: "Bluetooth",        icon: "preferences-system-bluetooth",    kcm: "kcm_bluetooth" },
        { cat: "Matériel",  name: "Écrans",           icon: "preferences-desktop-display",     kcm: "kcm_kscreen" },
        { cat: "Matériel",  name: "Son",              icon: "preferences-desktop-sound",       kcm: "kcm_pulseaudio" },
        { cat: "Matériel",  name: "Énergie",          icon: "preferences-system-power-management", kcm: "kcm_powerdevilprofilesconfig" },
        { cat: "Matériel",  name: "Clavier",          icon: "preferences-desktop-keyboard",    kcm: "kcm_keyboard" },
        { cat: "Matériel",  name: "Souris",           icon: "preferences-desktop-mouse",       kcm: "kcm_mouse" },
        { cat: "Matériel",  name: "Pavé tactile",     icon: "input-touchpad",                  kcm: "kcm_touchpad" },
        { cat: "Matériel",  name: "Imprimantes",      icon: "printer",                         kcm: "kcm_printer_manager" },
        { cat: "Sécurité",  name: "Authentification", icon: "preferences-desktop-user-password", page: authPage },
        { cat: "Sécurité",  name: "Utilisateurs",     icon: "system-users",                    kcm: "kcm_users" },
        { cat: "Système",   name: "Snapshots",        icon: "document-save-all",               page: snapPage },
        { cat: "Système",   name: "Mises à jour",     icon: "system-software-update",          page: updPage },
        { cat: "Système",   name: "Date et heure",    icon: "preferences-system-time",         kcm: "kcm_clock" },
        { cat: "Système",   name: "Langue et région", icon: "preferences-desktop-locale",      kcm: "kcm_regionandlang" },
        { cat: "Système",   name: "Notifications",    icon: "preferences-desktop-notification", kcm: "kcm_notifications" },
        { cat: "Système",   name: "Démarrage auto",   icon: "system-run",                      kcm: "kcm_autostart" },
        { cat: "Système",   name: "Applis par défaut", icon: "preferences-desktop-default-applications", kcm: "kcm_componentchooser" },
        { cat: "Système",   name: "Raccourcis",       icon: "preferences-desktop-keyboard-shortcut", kcm: "kcm_keys" },
        { cat: "Système",   name: "Tous les réglages", icon: "systemsettings",               page: allPage },
        { cat: "Système",   name: "À propos",         icon: "help-about",                      page: aboutPage }
    ]
    function openEntry(i) {
        const e = pages[i]
        if (e.page) { current = i; pageStack.clear(); pageStack.push(e.page); Kcm.close() }
        else if (e.kcm) { current = i; openKcm(e.kcm) }
        else app.run("setsid " + e.cmd + " >/dev/null 2>&1 &")
    }
    // Module de réglage KDE affiché dans la fenêtre de l'appli
    function openKcm(id) {
        const k = pages.findIndex(p => p.kcm === id); current = k >= 0 ? k : pages.findIndex(p => p.page === allPage)
        const item = Kcm.open(id)
        if (item) { pageStack.clear(); pageStack.push(item) }
        else if (Kcm.error) { toast(Kcm.error); Kcm.error = "" }
    }
    Connections {
        target: Kcm.module
        ignoreUnknownSignals: true
        function onPagePushed(page) { app.pageStack.push(page) }
        function onPageRemoved() { app.pageStack.pop() }
    }
    // Boutons Appliquer / Annuler / Par défaut des modules KDE
    footer: QQC2.ToolBar {
        visible: Kcm.module !== null && !Kcm.module.supportsInstantApply
        background: Rectangle { color: Qt.rgba(0, 0, 0, 0.2) }
        contentItem: RowLayout {
            QQC2.Button { text: "Par défaut"; icon.name: "document-revert"; enabled: Kcm.module && !Kcm.module.representsDefaults; onClicked: Kcm.defaults() }
            Item { Layout.fillWidth: true }
            QQC2.Button { text: "Annuler"; icon.name: "edit-undo"; enabled: Kcm.module && Kcm.module.needsSave; onClicked: Kcm.load() }
            QQC2.Button { text: "Appliquer"; icon.name: "dialog-ok-apply"; enabled: Kcm.module && Kcm.module.needsSave; onClicked: Kcm.save() }
        }
    }
    property int current: 0

    globalDrawer: Kirigami.GlobalDrawer {
        modal: false
        collapsible: false
        width: Kirigami.Units.gridUnit * 13
        background: Rectangle { color: Qt.rgba(0, 0, 0, 0.25) }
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
                model: app.pages.length
                section.property: "cat"
                section.criteria: ViewSection.FullString
                section.delegate: Kirigami.ListSectionHeader { width: nav.width; text: section; visible: section !== ""; height: visible ? implicitHeight : 0 }
                // ListView ne lit les sections que dans un vrai modèle : on passe par un ListModel
                Component.onCompleted: {
                    const m = Qt.createQmlObject("import QtQuick; ListModel {}", nav)
                    app.pages.forEach((p, i) => m.append({ cat: p.cat, name: p.name, icon: p.icon, idx: i,
                                                           ext: !!p.cmd }))
                    model = m
                }
                delegate: QQC2.ItemDelegate {
                    width: nav.width
                    highlighted: app.current === model.idx
                    icon.name: model.icon
                    text: model.name
                    contentItem: RowLayout {
                        spacing: Kirigami.Units.smallSpacing
                        Kirigami.Icon { source: model.icon; implicitWidth: Kirigami.Units.iconSizes.smallMedium; implicitHeight: implicitWidth }
                        QQC2.Label { text: model.name; Layout.fillWidth: true; elide: Text.ElideRight }
                        Kirigami.Icon { visible: model.ext; source: "window-new"; opacity: 0.5; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                    }
                    onClicked: app.openEntry(model.idx)
                }
            }
        }
    }
    pageStack.initialPage: homePage
    Component.onCompleted: {
        run("cat ~/.config/xadupi/blur 2>/dev/null", o => opacityBg = (o === "fort") ? 0.5 : 0.72)
        const i = startPage ? pages.findIndex(p => p.name.toLowerCase().startsWith(startPage.toLowerCase())) : -1
        if (startPage.startsWith("kcm_")) openKcm(startPage)
        else if (i > 0) openEntry(i)
    }
    pageStack.globalToolBar.style: Kirigami.ApplicationHeaderStyle.None

    // ================= Accueil =================
    Component {
        id: homePage
        Kirigami.ScrollablePage {
            background: null
            id: hp
            title: "Accueil"
            property string info: ""
            property string theme: ""
            property string blur: ""
            property string user: ""
            Component.onCompleted: {
                app.run(". /etc/os-release; echo \"$PRETTY_NAME · noyau $(uname -r | cut -d- -f1) · Plasma $(plasmashell --version 2>/dev/null | cut -d' ' -f2)\"", o => info = o)
                app.run("kreadconfig6 --file kdeglobals --group General --key ColorScheme | sed 's/XadupiTerminal//; s/^Xadupi//'", o => theme = o || "Ambre")
                app.run("cat ~/.config/xadupi/blur 2>/dev/null || echo faible", o => blur = o)
                app.run("getent passwd $USER | cut -d: -f5 | cut -d, -f1; echo $USER", o => user = o.split("\n").filter(x => x)[0] || "")
            }
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing * 1.5
                // en-tête
                RowLayout {
                    spacing: Kirigami.Units.largeSpacing
                    Kirigami.Icon { source: "xadupi-settings"; implicitWidth: Kirigami.Units.iconSizes.huge; implicitHeight: implicitWidth }
                    ColumnLayout {
                        spacing: 0
                        Kirigami.Heading { text: hp.user ? "Bonjour " + hp.user : "Paramètres XadupiOS"; level: 1 }
                        QQC2.Label { text: hp.info; opacity: 0.7 }
                        QQC2.Label { text: "Thème " + hp.theme + " · flou " + hp.blur; opacity: 0.7 }
                    }
                }
                // recherche
                Kirigami.SearchField {
                    id: search
                    Layout.fillWidth: true
                    placeholderText: "Rechercher un réglage…"
                    onAccepted: { const r = results.model; if (r.length) app.openEntry(r[0]) }
                }
                Flow {
                    visible: search.text.length > 0
                    Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
                    Repeater {
                        id: results
                        model: { const t = search.text.toLowerCase(); return app.pages.map((p, i) => i).filter(i => i > 0 && t && (app.pages[i].name.toLowerCase().includes(t) || app.pages[i].cat.toLowerCase().includes(t))) }
                        delegate: QQC2.Button { text: app.pages[modelData].name; icon.name: app.pages[modelData].icon; onClicked: app.openEntry(modelData) }
                    }
                }
                QQC2.Label { visible: search.text.length > 0 && results.count === 0; text: "Aucun réglage trouvé."; opacity: 0.6 }
                // raccourcis rapides
                Kirigami.Heading { text: "Accès rapide"; level: 2; visible: !search.text }
                Flow {
                    visible: !search.text
                    Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
                    Repeater {
                        model: ["Thème", "Flou", "Fond d'écran", "WireGuard", "Connexions", "Son", "Écrans", "Mises à jour"]
                        delegate: QQC2.Button {
                            readonly property int idx: app.pages.findIndex(p => p.name === modelData)
                            text: modelData; icon.name: app.pages[idx].icon
                            onClicked: app.openEntry(idx)
                        }
                    }
                }
                // catégories
                GridLayout {
                    visible: !search.text
                    Layout.fillWidth: true
                    columns: Math.max(1, Math.floor(width / (Kirigami.Units.gridUnit * 16)))
                    columnSpacing: Kirigami.Units.largeSpacing; rowSpacing: Kirigami.Units.largeSpacing
                    Repeater {
                        model: app.cats
                        delegate: Kirigami.AbstractCard {
                            Layout.fillWidth: true
                            Layout.alignment: Qt.AlignTop
                            readonly property string cat: modelData
                            header: Kirigami.Heading { text: cat; level: 3 }
                            contentItem: ColumnLayout {
                                spacing: 0
                                Repeater {
                                    model: app.pages.map((p, i) => i).filter(i => app.pages[i].cat === cat)
                                    delegate: QQC2.ItemDelegate {
                                        Layout.fillWidth: true
                                        contentItem: RowLayout {
                                            Kirigami.Icon { source: app.pages[modelData].icon; implicitWidth: Kirigami.Units.iconSizes.smallMedium; implicitHeight: implicitWidth }
                                            QQC2.Label { text: app.pages[modelData].name; Layout.fillWidth: true; elide: Text.ElideRight }
                                            Kirigami.Icon { visible: !!app.pages[modelData].cmd; source: "window-new"; opacity: 0.5; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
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

    // ================= Thème =================
    Component {
        id: themePage
        Kirigami.ScrollablePage {
            id: tp
            background: null
            title: "Thème"
            property string cur: ""
            Component.onCompleted: app.run("kreadconfig6 --file kdeglobals --group General --key ColorScheme", out => cur = out.replace("XadupiTerminal", "").replace("Xadupi", "") || "Ambre")
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Thème"; level: 1 }
                QQC2.Label {
                    text: "Le thème change les couleurs, les fenêtres, les boutons, les terminaux et Konsole. Les applis déjà ouvertes changent de style quand on les relance."
                    wrapMode: Text.Wrap; Layout.fillWidth: true; opacity: 0.8
                }
                Repeater {
                    model: [
                        { t: "Terminal", d: "Style console de labo : fond noir, liserés lumineux, police à chasse fixe. Choisis la couleur des accents.",
                          items: [ { n: "Ambre", l: "Ambre" }, { n: "Phosphore", l: "Vert phosphore" }, { n: "Glace", l: "Cyan glacé" },
                                   { n: "Cobalt", l: "Bleu cobalt" }, { n: "Neon", l: "Magenta néon" }, { n: "Alerte", l: "Rouge alerte" },
                                   { n: "Mono", l: "Gris" } ] },
                        { t: "Moderne", d: "Style macOS : coins arrondis, boutons de fenêtre ronds à gauche, police Inter, icônes Breeze, fond Montagnes (jour ou nuit).",
                          items: [ { n: "ModerneClair", l: "Clair" }, { n: "ModerneSombre", l: "Sombre" } ] }
                    ]
                    delegate: ColumnLayout {
                        Layout.fillWidth: true
                        spacing: Kirigami.Units.smallSpacing
                        readonly property var grp: modelData
                        Kirigami.Heading { text: grp.t; level: 2; Layout.topMargin: Kirigami.Units.largeSpacing }
                        QQC2.Label { text: grp.d; wrapMode: Text.Wrap; Layout.fillWidth: true; opacity: 0.7 }
                        GridLayout {
                            id: grid
                            Layout.fillWidth: true
                            readonly property int cardW: Kirigami.Units.gridUnit * 12
                            columns: Math.max(1, Math.floor((tp.width - tp.leftPadding - tp.rightPadding - Kirigami.Units.gridUnit * 2 + columnSpacing) / (cardW + columnSpacing)))
                            columnSpacing: Kirigami.Units.largeSpacing; rowSpacing: Kirigami.Units.largeSpacing
                            Repeater {
                                model: grp.items
                                delegate: QQC2.ItemDelegate {
                                    id: card
                                    readonly property bool on: cur === modelData.n
                                    Layout.fillWidth: true
                                    Layout.maximumWidth: Kirigami.Units.gridUnit * 18
                                    padding: Kirigami.Units.smallSpacing
                                    background: Rectangle {
                                        radius: Kirigami.Units.cornerRadius
                                        color: card.hovered ? Qt.rgba(1, 1, 1, 0.06) : "transparent"
                                        border.width: card.on ? 2 : 1
                                        border.color: card.on ? Kirigami.Theme.highlightColor : Qt.rgba(0.5, 0.5, 0.5, 0.35)
                                    }
                                    contentItem: ColumnLayout {
                                        spacing: Kirigami.Units.smallSpacing
                                        Image {
                                            Layout.fillWidth: true
                                            Layout.preferredHeight: width * 300 / 480
                                            source: Qt.resolvedUrl("themes/" + modelData.n + ".png")
                                            fillMode: Image.PreserveAspectFit
                                            smooth: true; mipmap: true
                                        }
                                        RowLayout {
                                            Layout.fillWidth: true
                                            QQC2.Label { text: modelData.l; font.bold: card.on; wrapMode: Text.Wrap; Layout.fillWidth: true }
                                            Kirigami.Icon { source: "checkmark"; visible: card.on; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                                        }
                                    }
                                    onClicked: {
                                        cur = modelData.n
                                        app.run("xadupi-theme " + modelData.n,
                                                (o, code, err) => app.toast(code === 0 ? "Thème " + grp.t + " " + modelData.l.toLowerCase() + " appliqué. Relance les applis pour leurs widgets."
                                                                                       : "Échec : " + (err || o)))
                                    }
                                }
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
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Flou derrière les fenêtres"; level: 1 }
                QQC2.Label {
                    Layout.fillWidth: true; wrapMode: Text.Wrap; opacity: 0.8
                    text: "Le flou est adaptatif : il s'assombrit sur un fond clair et s'éclaircit sur un fond sombre. Il est toujours au maximum dans KWin ; le niveau règle la transparence des fenêtres, menus et panneaux."
                }
                Repeater {
                    model: [
                        { k: "faible", t: "Faible", d: "Plus lisible — fenêtres 30 %, menus 20 %, panneaux 45 % transparents." },
                        { k: "fort",   t: "Fort",   d: "Plus transparent — fenêtres 45 %, menus 35 %, panneaux 62 % transparents." }
                    ]
                    delegate: QQC2.RadioDelegate {
                        Layout.fillWidth: true
                        checked: cur === modelData.k
                        contentItem: ColumnLayout {
                            QQC2.Label { text: modelData.t; font.bold: true; leftPadding: Kirigami.Units.gridUnit * 2 }
                            QQC2.Label { text: modelData.d; opacity: 0.75; wrapMode: Text.Wrap; Layout.fillWidth: true; leftPadding: Kirigami.Units.gridUnit * 2 }
                        }
                        onClicked: {
                            cur = modelData.k
                            app.opacityBg = modelData.k === "fort" ? 0.5 : 0.72
                            app.run("xadupi-blur " + modelData.k + " --quiet", () => app.toast("Flou " + modelData.t.toLowerCase() + " appliqué. Rouvre les applis pour voir le changement."))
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
            background: null
            title: "Icônes"
            property string cur: ""
            Component.onCompleted: app.run("kreadconfig6 --file kdeglobals --group Icons --key Theme", out => cur = out)
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Pack d'icônes"; level: 1 }
                Repeater {
                    model: [
                        { k: "Xadupi", t: "Xadupi", d: "Néon, une icône par appli, aux couleurs du thème." },
                        { k: "Xadupi-Slot", t: "Xadupi Slot", d: "Slot Dark + logo et alertes XadupiOS, icônes de paquets (.pkg, Flatpak, AppImage…)." }
                    ]
                    delegate: QQC2.RadioDelegate {
                        Layout.fillWidth: true
                        checked: cur === modelData.k
                        contentItem: ColumnLayout {
                            QQC2.Label { text: modelData.t; font.bold: true; leftPadding: Kirigami.Units.gridUnit * 2 }
                            QQC2.Label { text: modelData.d; opacity: 0.75; wrapMode: Text.Wrap; Layout.fillWidth: true; leftPadding: Kirigami.Units.gridUnit * 2 }
                        }
                        onClicked: { cur = modelData.k; app.run("xadupi-theme --icons " + modelData.k, () => app.toast("Icônes " + modelData.t + " appliquées.")) }
                    }
                }
            }
        }
    }

    // ================= WireGuard =================
    Component {
        id: wgPage
        Kirigami.ScrollablePage {
            background: null
            id: wg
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
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Tunnels WireGuard"; level: 1 }
                QQC2.Label { visible: wg.tunnels.length === 0; text: "Aucun tunnel pour l'instant."; opacity: 0.7 }
                Repeater {
                    model: wg.tunnels
                    delegate: RowLayout {
                        Layout.fillWidth: true
                        Kirigami.Icon { source: modelData.active ? "network-vpn" : "network-vpn-disconnected"; implicitWidth: Kirigami.Units.iconSizes.smallMedium; implicitHeight: implicitWidth }
                        QQC2.Label { text: modelData.name; Layout.fillWidth: true; font.bold: modelData.active }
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
                Kirigami.Separator { Layout.fillWidth: true }
                Kirigami.Heading { text: "Ajouter un tunnel"; level: 2 }
                QQC2.Label { text: "Colle la configuration (fichier .conf de ton serveur ou fournisseur VPN) :"; wrapMode: Text.Wrap; Layout.fillWidth: true }
                QQC2.TextArea {
                    id: conf
                    Layout.fillWidth: true
                    Layout.preferredHeight: Kirigami.Units.gridUnit * 10
                    font.family: "monospace"
                    placeholderText: "[Interface]\nPrivateKey = …\nAddress = 10.0.0.2/32\nDNS = 1.1.1.1\n\n[Peer]\nPublicKey = …\nEndpoint = serveur:51820\nAllowedIPs = 0.0.0.0/0"
                }
                RowLayout {
                    QQC2.Label { text: "Nom :" }
                    QQC2.TextField { id: nom; text: "wg0"; maximumLength: 15; Layout.preferredWidth: Kirigami.Units.gridUnit * 10 }
                    QQC2.CheckBox { id: up; text: "Connecter maintenant"; checked: true }
                    QQC2.CheckBox { id: auto; text: "Au démarrage" }
                }
                RowLayout {
                    QQC2.Button {
                        text: "Ajouter"; icon.name: "list-add"
                        enabled: conf.text.indexOf("[Interface]") >= 0 && nom.text.length > 0
                        onClicked: {
                            const f = "${XDG_RUNTIME_DIR:-/tmp}/xadupi-wg-$$.conf"
                            app.run("umask 077; printf %s " + Qt.btoa(conf.text) + " | base64 -d > " + f +
                                    "; xadupi-wireguard --import " + f + " " + app.q(nom.text) +
                                    (up.checked ? " --up" : "") + (auto.checked ? " --auto" : "") + "; r=$?; rm -f " + f + "; exit $r",
                                    (out, code) => { app.toast(out || (code === 0 ? "Ajouté." : "Échec")); if (code !== 1) conf.text = ""; wg.refresh() })
                        }
                    }
                    QQC2.Button {
                        text: "Depuis un fichier…"; icon.name: "document-open"
                        onClicked: app.run("xadupi-wireguard", () => wg.refresh())
                    }
                }
            }
        }
    }

    // ================= Fond d'écran =================
    Component {
        id: wallPage
        Kirigami.ScrollablePage {
            background: null
            id: wp
            title: "Fond d'écran"
            property string decor: "Terminal"
            property string couleur: "Thème"
            function apply() {
                if (decor === "Animé") {
                    app.run("qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript " +
                            app.q('desktops().forEach(function(d){d.wallpaperPlugin="org.xadupi.lab"})'),
                            () => app.toast("Fond animé appliqué (réglages : clic droit sur le bureau)."))
                    return
                }
                const c = couleur === "Thème" ? "$(kreadconfig6 --file kdeglobals --group General --key ColorScheme | sed 's/XadupiTerminal//')" : (couleur === "Ambre" ? "" : couleur)
                const base = decor === "Terminal" ? "XadupiOS" : "XadupiOS-" + decor
                app.run("c=" + c + "; [ -n \"$c\" ] && [ \"$c\" != Ambre ] && w=" + base + "-$c || w=" + base +
                        "; plasma-apply-wallpaperimage /usr/share/wallpapers/$w && echo $w",
                        (out, code) => app.toast(code === 0 ? "Fond " + out.split("\n").pop() + " appliqué." : "Échec"))
            }
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Décor"; level: 1 }
                Flow {
                    Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
                    Repeater {
                        model: ["Terminal", "Labo", "Plan", "Danger", "Console", "Animé"]
                        delegate: QQC2.Button { text: modelData; checkable: true; checked: wp.decor === modelData; onClicked: wp.decor = modelData }
                    }
                }
                Kirigami.Heading { text: "Couleur"; level: 2; visible: wp.decor !== "Animé" }
                Flow {
                    visible: wp.decor !== "Animé"
                    Layout.fillWidth: true; spacing: Kirigami.Units.smallSpacing
                    Repeater {
                        model: ["Thème", "Ambre", "Phosphore", "Glace", "Cobalt", "Neon", "Alerte", "Mono"]
                        delegate: QQC2.Button { text: modelData === "Thème" ? "Suivre le thème" : modelData; checkable: true; checked: wp.couleur === modelData; onClicked: wp.couleur = modelData }
                    }
                }
                QQC2.Button { text: "Appliquer"; icon.name: "dialog-ok-apply"; onClicked: wp.apply() }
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
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Widgets XadupiOS"; level: 1 }
                QQC2.Label { text: "Ils prennent la couleur d'accent du thème. Pour les retirer : clic droit dessus > Supprimer."; wrapMode: Text.Wrap; Layout.fillWidth: true; opacity: 0.8 }
                RowLayout {
                    QQC2.Button { text: "Ajouter l'horloge"; icon.name: "preferences-system-time"; onClicked: addWidget("org.xadupi.clock", 60, 200) }
                    QQC2.Button { text: "Ajouter le moniteur de ressources"; icon.name: "utilities-system-monitor"; onClicked: addWidget("org.xadupi.monitor", 290, 270) }
                }
                Kirigami.Separator { Layout.fillWidth: true }
                Kirigami.Heading { text: "Terminal"; level: 2 }
                QQC2.Label { text: "kitty et Konsole suivent automatiquement la couleur du thème."; opacity: 0.8 }
                QQC2.Button { text: "Ouvrir un terminal"; icon.name: "utilities-terminal"; onClicked: app.run("setsid kitty >/dev/null 2>&1 &") }
            }
        }
    }

    // ================= Snapshots =================
    Component {
        id: snapPage
        Kirigami.ScrollablePage {
            background: null
            id: sp
            title: "Snapshots"
            property string list: ""
            function refresh() { app.run("snapper -c root list --columns number,date,description 2>&1 | tail -n 15", out => list = out) }
            Component.onCompleted: refresh()
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Snapshots du système (btrfs)"; level: 1 }
                QQC2.Label {
                    text: "Un snapshot est pris avant et après chaque mise à jour. Si une mise à jour casse le système, choisis un snapshot dans le sous-menu des snapshots de GRUB au démarrage."
                    wrapMode: Text.Wrap; Layout.fillWidth: true; opacity: 0.8
                }
                QQC2.Label { text: sp.list || "…"; font.family: "monospace"; Layout.fillWidth: true; wrapMode: Text.NoWrap }
                RowLayout {
                    QQC2.Button {
                        text: "Créer un snapshot maintenant"; icon.name: "list-add"
                        onClicked: app.run("pkexec snapper -c root create -d 'Manuel (Paramètres XadupiOS)'",
                                           (o, code, err) => { app.toast(code === 0 ? "Snapshot créé." : (err || "Annulé")); sp.refresh() })
                    }
                    QQC2.Button { text: "Actualiser"; icon.name: "view-refresh"; onClicked: sp.refresh() }
                    QQC2.Button {
                        text: "Activer les snapshots"; icon.name: "configure"
                        onClicked: app.run("pkexec xadupi-snapper-setup", (o, code, err) => { app.toast(code === 0 ? "Snapshots activés." : (err || "Annulé")); sp.refresh() })
                    }
                }
            }
        }
    }

    // ================= 4G =================
    Component {
        id: wwanPage
        Kirigami.ScrollablePage {
            background: null
            id: ww
            title: "4G / WWAN"
            property string state: ""
            function refresh() { app.run("mmcli -L 2>&1; systemctl is-active ModemManager 2>&1", out => state = out) }
            Component.onCompleted: refresh()
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Modem 4G"; level: 1 }
                QQC2.Label {
                    text: "Pour les modems SIM des ThinkPad (Quectel, Fibocom) : active ModemManager et le déblocage FCC. Active aussi « Wireless WAN » dans le BIOS. Ensuite, la connexion se règle dans Réseau."
                    wrapMode: Text.Wrap; Layout.fillWidth: true; opacity: 0.8
                }
                QQC2.Label { text: ww.state || "…"; font.family: "monospace"; Layout.fillWidth: true; wrapMode: Text.Wrap }
                RowLayout {
                    QQC2.Button {
                        text: "Activer la 4G"; icon.name: "network-mobile"
                        onClicked: app.run("pkexec xadupi-wwan", (o, code, err) => { app.toast(code === 0 ? "4G activée." : (err || "Annulé")); ww.refresh() })
                    }
                    QQC2.Button { text: "Actualiser"; icon.name: "view-refresh"; onClicked: ww.refresh() }
                    QQC2.Button { text: "Réglages réseau…"; icon.name: "preferences-system-network"; onClicked: app.openKcm("kcm_networkmanagement") }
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
            readonly property string envf: "~/.config/plasma-workspace/env/xadupi-screensaver.sh"
            Component.onCompleted: app.run("sed -n 's/.*XADUPI_SCREENSAVER_DELAY=\\([0-9]*\\).*/\\1/p' " + envf + " 2>/dev/null", out => { if (out) delay = Math.round(parseInt(out) / 60) })
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Écran de veille XadupiOS"; level: 1 }
                QQC2.Label { text: "Horloge, processus, journal système et logo 3D, un panneau par écran."; opacity: 0.8; wrapMode: Text.Wrap; Layout.fillWidth: true }
                RowLayout {
                    QQC2.Label { text: "Se lance après" }
                    QQC2.SpinBox { id: sb; from: 1; to: 120; value: delay }
                    QQC2.Label { text: "minutes d'inactivité" }
                    QQC2.Button {
                        text: "Enregistrer"; icon.name: "document-save"
                        onClicked: app.run("mkdir -p ~/.config/plasma-workspace/env && echo 'export XADUPI_SCREENSAVER_DELAY=" + sb.value * 60 + "' > " + envf,
                                           () => app.toast("Délai enregistré (pris en compte à la prochaine connexion)."))
                    }
                }
                RowLayout {
                    QQC2.Button { text: "Tester maintenant"; icon.name: "media-playback-start"; onClicked: app.run("setsid xadupi-screensaver-launch >/dev/null 2>&1 &") }
                    QQC2.Button { text: "Démo « erreur »"; onClicked: app.run("XADUPI_SS_DEMO=erreur setsid xadupi-screensaver-launch >/dev/null 2>&1 &") }
                }
                QQC2.Label { text: "Pour le désactiver : Démarrage automatique > « Écran de veille XadupiOS »."; opacity: 0.6; wrapMode: Text.Wrap; Layout.fillWidth: true }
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
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Déverrouillage"; level: 1 }
                QQC2.Label { text: "Ordre essayé : visage → empreinte → mot de passe (session, sudo, fenêtres d'administration)."; wrapMode: Text.Wrap; Layout.fillWidth: true; opacity: 0.8 }
                QQC2.Button { text: "Reconnaissance faciale…"; icon.name: "camera-web"; onClicked: app.run("setsid xadupi-face-gui >/dev/null 2>&1 &") }
                QQC2.Button { text: "Empreintes digitales…"; icon.name: "fingerprint"; onClicked: app.openKcm("kcm_users") }
                Kirigami.Separator { Layout.fillWidth: true }
                RowLayout {
                    QQC2.Button {
                        text: "Activer visage/empreinte partout"; icon.name: "security-high"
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

    // ================= Mises à jour de XadupiOS (GitHub) =================
    Component {
        id: updPage
        Kirigami.ScrollablePage {
            background: null
            id: up
            title: "Mises à jour"
            property string installed: ""
            property string latest: ""
            property string changes: ""
            property string log: ""
            property bool busy: false
            property bool checking: false
            property real pct: 0
            property string step: ""
            readonly property string progFile: app.bridge + "/update.progress"
            Timer {
                interval: 400; repeat: true; running: up.busy
                onTriggered: {
                    const t = app._get(up.progFile)
                    if (!t) return
                    const i = t.indexOf("|"); const v = parseInt(t.substring(0, i))
                    if (!isNaN(v) && v >= 0) up.pct = v / 100
                    up.step = t.substring(i + 1).trim()
                }
            }
            property bool auto: true
            readonly property bool available: latest !== "" && latest !== installed
            readonly property string api: "https://api.github.com/repos/Xadupi/XadupiOS"
            function check() {
                checking = true
                app.run("cat /etc/xadupi/version 2>/dev/null; echo; curl -fsSL --max-time 20 -H 'Accept: application/vnd.github.sha' " + api + "/commits/main",
                        (o, code) => {
                    const l = o.split("\n"); installed = (l[0] || "").trim(); latest = code === 0 ? (l[l.length - 1] || "").trim() : ""
                    checking = false
                    if (code !== 0) { changes = "GitHub injoignable."; return }
                    if (!available) { changes = ""; return }
                    const url = installed ? api + "/compare/" + installed + "...main" : api + "/commits?per_page=10"
                    app.run("curl -fsSL --max-time 20 " + app.q(url) + " | jq -r '(.commits // .) | reverse | .[] | \"• \" + (.commit.message | split(\"\\n\")[0])' | head -n 30",
                            o2 => changes = o2 || "(détail indisponible)")
                })
            }
            Component.onCompleted: {
                check()
                app.run("systemctl --user is-enabled xadupi-update-check.timer 2>/dev/null", o => auto = (o === "enabled"))
            }
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Mises à jour de XadupiOS"; level: 1 }
                QQC2.Label {
                    Layout.fillWidth: true; wrapMode: Text.Wrap; opacity: 0.8
                    text: "XadupiOS se met à jour depuis GitHub : fichiers du système, thèmes, outils, puis paquets Arch. Un snapshot est pris avant, restaurable depuis GRUB."
                }
                Kirigami.FormLayout {
                    Layout.fillWidth: true
                    QQC2.Label { Kirigami.FormData.label: "Version installée :"; text: up.installed ? up.installed.substring(0, 7) : "inconnue (jamais mise à jour)"; font.family: "monospace" }
                    QQC2.Label { Kirigami.FormData.label: "Dernière version :"; text: up.checking ? "recherche…" : (up.latest ? up.latest.substring(0, 7) : "—"); font.family: "monospace" }
                    QQC2.Label {
                        Kirigami.FormData.label: "État :"
                        text: up.checking ? "…" : (up.available ? "Mise à jour disponible" : (up.latest ? "À jour" : "Inconnu"))
                        color: up.available ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.textColor
                        font.bold: up.available
                    }
                }
                Kirigami.Heading { text: "Nouveautés"; level: 2; visible: up.available && up.changes !== "" }
                QQC2.Label { visible: up.available && up.changes !== ""; text: up.changes; wrapMode: Text.Wrap; Layout.fillWidth: true }
                RowLayout {
                    QQC2.Button {
                        text: up.busy ? "Mise à jour en cours…" : "Mettre à jour maintenant"
                        icon.name: "system-software-update"
                        enabled: !up.busy
                        highlighted: up.available
                        onClicked: {
                            up.busy = true; up.log = ""; up.pct = 0; up.step = "Demande d'autorisation…"
                            app.run("rm -f " + up.progFile + "; f=$(mktemp); pkexec /usr/local/bin/xadupi-update --progress " + up.progFile + " >$f 2>&1; rc=$?; sed 's/\\x1b\\[[0-9;]*m//g' $f; rm -f $f; exit $rc",
                                    (o, code) => {
                                up.busy = false; up.log = o
                                app.toast(code === 0 ? "XadupiOS est à jour." : (code === 126 || code === 127 ? "Annulé." : "La mise à jour a échoué (voir le journal)."))
                                up.check()
                            })
                        }
                    }
                    QQC2.Button { text: "Vérifier"; icon.name: "view-refresh"; enabled: !up.busy && !up.checking; onClicked: up.check() }
                    QQC2.BusyIndicator { running: up.busy || up.checking; visible: running; implicitHeight: Kirigami.Units.iconSizes.medium }
                }
                ColumnLayout {
                    visible: up.busy || (up.pct > 0 && up.log !== "")
                    Layout.fillWidth: true
                    spacing: Kirigami.Units.smallSpacing
                    QQC2.ProgressBar { Layout.fillWidth: true; from: 0; to: 1; value: up.pct; indeterminate: up.busy && up.pct === 0 }
                    QQC2.Label { text: up.step + (up.busy ? "" : "") + "  —  " + Math.round(up.pct * 100) + " %"; opacity: 0.8; Layout.fillWidth: true; elide: Text.ElideRight }
                }
                QQC2.CheckBox {
                    text: "Vérifier chaque jour et me prévenir par une notification"
                    checked: up.auto
                    onToggled: app.run("systemctl --user " + (checked ? "enable --now" : "disable --now") + " xadupi-update-check.timer", () => up.auto = checked)
                }
                Kirigami.Heading { text: "Journal"; level: 2; visible: up.log !== "" }
                QQC2.TextArea {
                    visible: up.log !== ""; readOnly: true; text: up.log; font.family: "monospace"
                    Layout.fillWidth: true; Layout.preferredHeight: Kirigami.Units.gridUnit * 14; wrapMode: Text.Wrap
                }
                Kirigami.Separator { Layout.fillWidth: true }
                RowLayout {
                    QQC2.Label { text: "Applications (Flatpak, logiciels) :"; opacity: 0.8 }
                    QQC2.Button { text: "Ouvrir Discover"; icon.name: "plasmadiscover"; onClicked: app.run("setsid plasma-discover --mode update >/dev/null 2>&1 &") }
                }
            }
        }
    }

    // ================= Tous les réglages (modules KDE, dans l'appli) =================
    Component {
        id: allPage
        Kirigami.ScrollablePage {
            background: null
            id: ap
            title: "Tous les réglages"
            readonly property var all: Kcm.list().sort((a, b) => a.name.localeCompare(b.name))
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Heading { text: "Tous les réglages"; level: 1 }
                Kirigami.SearchField { id: f; Layout.fillWidth: true; placeholderText: "Filtrer…" }
                Repeater {
                    model: ap.all.filter(m => !f.text || (m.name + " " + m.description).toLowerCase().includes(f.text.toLowerCase()))
                    delegate: QQC2.ItemDelegate {
                        Layout.fillWidth: true
                        contentItem: RowLayout {
                            Kirigami.Icon { source: modelData.icon; implicitWidth: Kirigami.Units.iconSizes.smallMedium; implicitHeight: implicitWidth }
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

    // ================= À propos =================
    Component {
        id: aboutPage
        Kirigami.ScrollablePage {
            background: null
            title: "À propos"
            property string info: ""
            Component.onCompleted: app.run(". /etc/os-release; echo \"$PRETTY_NAME\"; echo \"Noyau $(uname -r)\"; echo \"Plasma $(plasmashell --version 2>/dev/null | cut -d' ' -f2)\"; echo \"Session $XDG_SESSION_TYPE\"", out => info = out)
            ColumnLayout {
                spacing: Kirigami.Units.largeSpacing
                Kirigami.Icon { source: "xadupios"; Layout.preferredWidth: Kirigami.Units.iconSizes.enormous; Layout.preferredHeight: Layout.preferredWidth; Layout.alignment: Qt.AlignHCenter }
                QQC2.Label { text: info; font.family: "monospace"; Layout.alignment: Qt.AlignHCenter; horizontalAlignment: Text.AlignHCenter }
            }
        }
    }
}
