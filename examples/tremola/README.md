# Tremola GT: Demo-Landingpage nach dem Ferrari-DESIGN.md

Zeigt, was aus [`design-md/ferrari/DESIGN.md`](../../design-md/ferrari/DESIGN.md) entsteht, wenn man die Datei als Vorgabe nimmt. Die Marke Albula ist erfunden und hat keine Verbindung zu Ferrari.

**Ansehen:** `index.html` im Browser öffnen. Kein Build, keine externen Abhängigkeiten.

| Ordner | Inhalt |
|---|---|
| `index.html` | Seite mit Tokens, Layout und Logik in einer Datei |
| `assets/` | Renderings als WebP, `turn/` enthält 72 Winkel für drei Lacke, je sechs pro Bild, dazu Inter (SIL OFL) |
| `blender/` | Fahrzeugmodell und Szenen als Python für Blender 5, `render.sh` erzeugt alle Bilder neu |

## Ergänzt, weil es im DESIGN.md fehlt

- **Bewegung:** Hero setzt sich in 1.8 s, das Auto dreht sich einmal ein, Lackwechsel blendet in 280 ms über, Dämmerung und Nacht in 900 ms. Bei `prefers-reduced-motion` entfällt alles.
- **Hover:** Buttons nutzen `primary-hover`, Outline-Buttons kehren sich um.
- **Kleine Bildschirme:** Zwischen- und Mobilgrössen für `number-display`.
- **Schrift:** Inter statt FerrariSans, wie im DESIGN.md als Ersatz genannt.
