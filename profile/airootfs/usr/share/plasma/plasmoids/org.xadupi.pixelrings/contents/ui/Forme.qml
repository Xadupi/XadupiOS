// Forme pleine du thème Pixel (mêmes formes que les icônes : Cercle, Carre, Fleur, Goutte)
import QtQuick
import QtQuick.Shapes

Shape {
    id: f
    property string forme: "Cercle"
    property color couleur: "gray"
    preferredRendererType: Shape.CurveRenderer
    function points() {
        const s = Math.min(width, height), c = s / 2, r = s / 2, pts = []
        for (let i = 0; i <= 240; i++) {
            const a = 2 * Math.PI * i / 240
            let rr = r
            if (forme === "Fleur") rr = r * (0.92 + 0.08 * Math.cos(8 * a))
            else if (forme === "Carre" || (forme === "Goutte" && a <= Math.PI / 2)) {
                const n = forme === "Carre" ? 4.2 : 6
                rr = r / Math.pow(Math.pow(Math.abs(Math.cos(a)), n) + Math.pow(Math.abs(Math.sin(a)), n), 1 / n)
            }
            pts.push(Qt.point((width - s) / 2 + c + rr * Math.cos(a), (height - s) / 2 + c + rr * Math.sin(a)))
        }
        return pts
    }
    ShapePath {
        strokeWidth: -1; fillColor: f.couleur
        PathPolyline { path: f.width > 0 ? f.points() : [] }
    }
}
