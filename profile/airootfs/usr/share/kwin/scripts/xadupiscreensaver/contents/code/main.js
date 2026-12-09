// Fenêtre dont le titre contient XADUPI-SS-<n> -> plein écran sur l'écran n (1 = premier).
function place(w) {
    var m = /XADUPI-SS-(\d+)/.exec(w.caption || "");
    if (!m) return;
    var outs = workspace.screens;
    var o = outs[Math.min(parseInt(m[1]) - 1, outs.length - 1)];
    if (w.output !== o) {
        w.fullScreen = false;
        workspace.sendClientToScreen(w, o);
    }
    w.fullScreen = true;
    w.keepAbove = true;
}
workspace.windowAdded.connect(function (w) {
    place(w);
    w.captionChanged.connect(function () { place(w); });
});
