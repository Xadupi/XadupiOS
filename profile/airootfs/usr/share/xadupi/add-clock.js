// Ajoute l'horloge et le moniteur XadupiOS à droite de chaque bureau (une seule fois).
desktops().forEach(function (d) {
    var g = screenGeometry(d.screen), w = 440;
    if (!d.widgets("org.xadupi.clock").length)
        d.addWidget("org.xadupi.clock", g.width - w - 60, 60, w, 200);
    if (!d.widgets("org.xadupi.monitor").length)
        d.addWidget("org.xadupi.monitor", g.width - w - 60, 290, w, 270);
});
