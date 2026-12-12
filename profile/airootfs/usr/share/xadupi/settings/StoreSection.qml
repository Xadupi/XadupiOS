// Boutique d'une section de personnalisation :
//  - catalogue XadupiOS (store/<catalog>.json du dépôt GitHub), installé sans root dans `dest` ;
//  - boutons KDE Store (KNewStuff, fichiers /usr/share/knsrcfiles/*.knsrc).
// Catalogue : liste de { id, name, description, preview, url } ; url = tar.gz contenant le dossier <id>/.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.newstuff as NewStuff

Section {
    id: st
    property var app                  // fenêtre principale (run, q, toast)
    property string catalog: ""       // nom du catalogue XadupiOS (vide = pas de catalogue)
    property string dest: ""          // dossier d'installation (expression shell)
    property string check: ""         // fichier attendu dans <id>/ après extraction
    property var kde: []              // [{ knsrc: "icons.knsrc", label: "Icônes" }]
    property bool compact: false      // pas de catalogue affiché, seulement les boutons
    signal changed()                  // un élément a été installé ou supprimé

    property var items: []
    property var have: []
    property bool loading: false
    property string busy: ""
    readonly property string base: "https://raw.githubusercontent.com/Xadupi/XadupiOS/main/store/"
    readonly property bool hasCatalog: catalog !== "" && !compact

    title: "Boutique"
    icon: "get-hot-new-stuff"
    subtitle: hasCatalog ? "Thèmes XadupiOS en ligne, puis le KDE Store pour aller plus loin. Tout s'installe pour toi seul, sans mot de passe."
                         : "Télécharge d'autres éléments depuis le KDE Store (installés pour toi seul)."

    function refresh() {
        if (!hasCatalog || !app) return
        loading = true
        app.run("curl -fsSL --max-time 15 " + app.q(base + catalog + ".json"), (out, code) => {
            loading = false
            try { items = code === 0 ? JSON.parse(out) : [] } catch (e) { items = [] }
        })
        app.run("ls -1A \"" + dest + "\" 2>/dev/null", out => have = out.split("\n").filter(x => x))
    }
    function install(t) {
        if (!/^https:\/\/raw\.githubusercontent\.com\/Xadupi\//.test(t.url) || !/^[A-Za-z0-9._-]+$/.test(t.id)) return
        busy = t.id
        app.toast("Téléchargement de « " + t.name + " »…")
        app.run("set -e; d=$(mktemp -d); trap 'rm -rf \"$d\"' EXIT; curl -fsSL --max-time 120 " + app.q(t.url) + " | tar -xz -C \"$d\"; " +
                "[ -e \"$d/" + t.id + "/" + check + "\" ]; mkdir -p \"" + dest + "\"; rm -rf \"" + dest + "/" + t.id + "\"; " +
                "cp -r \"$d/" + t.id + "\" \"" + dest + "/\"", (o, code) => {
            busy = ""
            app.toast(code === 0 ? "« " + t.name + " » installé." : "Installation impossible (réseau ou archive invalide).")
            refresh(); if (code === 0) st.changed()
        })
    }
    function remove(t) {
        if (!/^[A-Za-z0-9._-]+$/.test(t.id)) return
        app.run("rm -rf \"" + dest + "/" + t.id + "\"", () => { app.toast("« " + t.name + " » supprimé."); refresh(); st.changed() })
    }
    Component.onCompleted: refresh()

    RowLayout {
        visible: st.hasCatalog && st.loading
        QQC2.BusyIndicator { running: visible; implicitWidth: Kirigami.Units.iconSizes.smallMedium; implicitHeight: implicitWidth }
        QQC2.Label { text: "Chargement du catalogue…"; opacity: 0.7 }
    }
    QQC2.Label {
        visible: st.hasCatalog && !st.loading && st.items.length === 0
        text: "Rien pour l'instant dans la boutique XadupiOS pour cette section (ou pas de réseau)."
        opacity: 0.7; wrapMode: Text.Wrap; Layout.fillWidth: true
    }
    CardGrid {
        visible: st.hasCatalog && st.items.length > 0
        minCard: Kirigami.Units.gridUnit * 11
        Repeater {
            model: st.hasCatalog ? st.items : []
            delegate: ChoiceCard {
                readonly property bool inst: st.have.indexOf(modelData.id) >= 0
                title: modelData.name + (inst ? " ✓" : "")
                description: inst ? "Installé." : (modelData.description || "")
                image: modelData.preview || ""
                enabled: st.busy === ""
                onClicked: inst ? st.app.toast("Déjà installé : il est dans la liste au-dessus.") : st.install(modelData)
                QQC2.ToolButton {
                    visible: inst; z: 2
                    anchors { top: parent.top; right: parent.right; margins: Kirigami.Units.smallSpacing }
                    icon.name: "edit-delete"; QQC2.ToolTip.text: "Supprimer"; QQC2.ToolTip.visible: hovered
                    onClicked: st.remove(modelData)
                }
            }
        }
    }
    Flow {
        Layout.fillWidth: true
        spacing: Kirigami.Units.largeSpacing
        Repeater {
            model: st.kde
            delegate: NewStuff.Button {
                configFile: "/usr/share/knsrcfiles/" + modelData.knsrc
                text: "KDE Store : " + modelData.label + "…"
                onEntryEvent: (entry, event) => st.changed()
            }
        }
        QQC2.Button {
            visible: st.hasCatalog
            text: "Actualiser"; icon.name: "view-refresh"
            enabled: !st.loading
            onClicked: st.refresh()
        }
    }
}
