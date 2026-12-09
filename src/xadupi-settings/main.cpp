// Lanceur de « Paramètres XadupiOS » : charge l'interface QML et demande à KWin
// le flou + l'effet de contraste adaptatif derrière la fenêtre (comme Kvantum).
// Donne aussi le vrai identifiant d'appli (org.xadupi.settings → icône dans la barre).
//   xadupi-settings-ui FICHIER.qml -- PAGE DOSSIER_PONT
#include <QApplication>
#include <QFile>
#include <QIcon>
#include <QQmlApplicationEngine>
#include <QQuickWindow>
#include <QSurfaceFormat>
#include <KWindowEffects>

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
    QQmlApplicationEngine engine;
    engine.load(QUrl::fromLocalFile(qml));
    if (engine.rootObjects().isEmpty())
        return 1;

    if (auto *w = qobject_cast<QQuickWindow *>(engine.rootObjects().first())) {
        auto apply = [w] {
            // Même réglage que le thème Plasma XadupiOS : contraste négatif = teinte
            // sombre sur fond clair, claire sur fond sombre.
            KWindowEffects::enableBlurBehind(w, true);
            KWindowEffects::enableBackgroundContrast(w, true, -0.6, 1.0, 1.2);
        };
        if (w->isVisible()) apply();
        QObject::connect(w, &QWindow::visibleChanged, w, [apply](bool v) { if (v) apply(); });
    }
    return app.exec();
}
