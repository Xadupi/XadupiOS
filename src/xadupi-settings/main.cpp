// Lanceur de « Paramètres XadupiOS » : charge l'interface QML et demande à KWin
// le flou + l'effet de contraste adaptatif derrière la fenêtre (comme Kvantum).
// Donne aussi le vrai identifiant d'appli (org.xadupi.settings → icône dans la barre).
// Les modules de réglage KDE (KCM) sont chargés DANS l'appli (objet QML « Kcm ») :
// aucun réglage ne s'ouvre dans systemsettings ou kcmshell6.
//   xadupi-settings-ui FICHIER.qml -- PAGE DOSSIER_PONT
#include <QApplication>
#include <QFile>
#include <QIcon>
#include <QJSEngine>
#include <QPointer>
#include <QQmlApplicationEngine>
#include <QQmlContext>
#include <QQuickItem>
#include <QQuickWindow>
#include <QSurfaceFormat>
#include <QTimer>
#include <KCMultiDialog>
#include <KLocalizedContext>
#include <KLocalizedString>
#include <KPluginMetaData>
#include <KQuickConfigModule>
#include <KQuickConfigModuleLoader>
#include <KWindowEffects>
#include <memory>

static const QString QML_KCMS = QStringLiteral("plasma/kcms/systemsettings");
static const QString WIDGET_KCMS = QStringLiteral("plasma/kcms/systemsettings_qwidgets");

class Kcm : public QObject
{
    Q_OBJECT
    Q_PROPERTY(QObject *module READ module NOTIFY moduleChanged)
public:
    explicit Kcm(std::shared_ptr<QQmlEngine> engine) : m_engine(std::move(engine)) {}
    QObject *module() const { return m_module; }

    // Tous les modules installés : [{id, name, icon, category, widget, keywords}]
    Q_INVOKABLE QVariantList list() const
    {
        QVariantList out;
        for (const auto &[ns, widget] : {std::pair{QML_KCMS, false}, std::pair{WIDGET_KCMS, true}}) {
            for (const KPluginMetaData &md : KPluginMetaData::findPlugins(ns)) {
                if (md.isHidden() || md.name().isEmpty()) continue;
                const QJsonObject raw = md.rawData();
                out << QVariantMap{
                    {QStringLiteral("id"), md.pluginId()},
                    {QStringLiteral("name"), md.name()},
                    {QStringLiteral("icon"), md.iconName()},
                    {QStringLiteral("description"), md.description()},
                    {QStringLiteral("category"), raw.value(QStringLiteral("X-KDE-System-Settings-Parent-Category")).toString()},
                    {QStringLiteral("widget"), widget}};
            }
        }
        return out;
    }

    // Charge un module QML : renvoie sa page principale (à pousser dans le pageStack),
    // ou null si c'est un module à widgets (ouvert alors dans une boîte de l'appli).
    Q_INVOKABLE QQuickItem *open(const QString &id, const QVariantList &args = {})
    {
        close();
        KPluginMetaData md = KPluginMetaData::findPluginById(QML_KCMS, id);
        if (md.isValid()) {
            auto res = KQuickConfigModuleLoader::loadModule(md, this, args, m_engine);
            if (!res) { m_error = res.errorString; Q_EMIT errorChanged(); return nullptr; }
            m_module = res.plugin;
            // Comme System Settings : l'interface d'abord, puis load() (kcm_regionandlang plante sinon)
            QQuickItem *ui = m_module->mainUi();
            if (!ui) { m_error = QStringLiteral("Le module « %1 » n'a pas d'interface.").arg(id); Q_EMIT errorChanged(); close(); return nullptr; }
            m_module->load();
            Q_EMIT moduleChanged();
            return ui;
        }
        md = KPluginMetaData::findPluginById(WIDGET_KCMS, id);
        if (md.isValid()) {
            // Module à widgets (ancien style) : fenêtre de dialogue de CETTE appli
            auto *dlg = new KCMultiDialog;
            dlg->setAttribute(Qt::WA_DeleteOnClose);
            dlg->setWindowTitle(md.name());
            dlg->setWindowIcon(QIcon::fromTheme(md.iconName()));
            dlg->addModule(md, args);
            dlg->resize(900, 640);
            dlg->show();
            return nullptr;
        }
        m_error = QStringLiteral("Module « %1 » introuvable.").arg(id);
        Q_EMIT errorChanged();
        return nullptr;
    }
    Q_INVOKABLE void close()
    {
        if (m_module) { m_module->deleteLater(); m_module = nullptr; Q_EMIT moduleChanged(); }
    }
    Q_INVOKABLE void save() { if (m_module) m_module->save(); }
    Q_INVOKABLE void load() { if (m_module) m_module->load(); }
    Q_INVOKABLE void defaults() { if (m_module) m_module->defaults(); }
    Q_PROPERTY(QString error MEMBER m_error NOTIFY errorChanged)
Q_SIGNALS:
    void moduleChanged();
    void errorChanged();

private:
    std::shared_ptr<QQmlEngine> m_engine;
    QPointer<KQuickConfigModule> m_module;
    QString m_error;
};

int main(int argc, char **argv)
{
    QSurfaceFormat fmt = QSurfaceFormat::defaultFormat();   // fenêtre avec canal alpha
    fmt.setAlphaBufferSize(8);
    QSurfaceFormat::setDefaultFormat(fmt);
    QApplication app(argc, argv);
    app.setOrganizationDomain(QStringLiteral("xadupi.org"));
    app.setApplicationName(QStringLiteral("xadupi-settings"));
    app.setApplicationDisplayName(QStringLiteral("Paramètres XadupiOS"));
    app.setDesktopFileName(QStringLiteral("org.xadupi.settings"));
    app.setWindowIcon(QIcon::fromTheme(QStringLiteral("xadupi-settings")));

    const QString qml = argc > 1 ? QString::fromLocal8Bit(argv[1])
                                 : QStringLiteral("/usr/share/xadupi/settings/main.qml");
    auto engine = std::make_shared<QQmlApplicationEngine>();
    Kcm kcm(engine);
    // i18n()/i18nd() pour les composants KDE (KDE Store / KNewStuff) : sans ça, leurs fenêtres échouent
    KLocalizedString::setApplicationDomain("xadupi-settings");
    engine->rootContext()->setContextObject(new KLocalizedContext(engine.get()));
    engine->rootContext()->setContextProperty(QStringLiteral("Kcm"), &kcm);
    engine->load(QUrl::fromLocalFile(qml));
    if (engine->rootObjects().isEmpty())
        return 1;

    if (auto *w = qobject_cast<QQuickWindow *>(engine->rootObjects().first())) {
        auto apply = [w] {
            // Même réglage que le thème Plasma XadupiOS : contraste négatif = teinte
            // sombre sur fond clair, claire sur fond sombre.
            KWindowEffects::enableBlurBehind(w, true);
            KWindowEffects::enableBackgroundContrast(w, true, -0.6, 1.0, 1.2);
        };
        if (w->isVisible()) apply();
        QObject::connect(w, &QWindow::visibleChanged, w, [apply](bool v) { if (v) apply(); });
        // Test : XADUPI_SETTINGS_SHOT=fichier.png [XADUPI_SETTINGS_SHOT_MS=4000] enregistre la fenêtre puis quitte
        const QString shot = qEnvironmentVariable("XADUPI_SETTINGS_SHOT");
        if (!shot.isEmpty()) {
            const int ms = qEnvironmentVariableIntValue("XADUPI_SETTINGS_SHOT_MS");
            QTimer::singleShot(ms > 0 ? ms : 4000, w, [w, shot] { w->grabWindow().save(shot); QCoreApplication::quit(); });
        }
    }
    const int rc = app.exec();
    kcm.close();
    return rc;
}

#include "main.moc"
