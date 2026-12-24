# Vela: Sprachassistenten-Kugel (Demo)

Animierte Kugel für Streamer, Gamer und Smarthome. **Ansehen:** `index.html` im Browser öffnen, kein Build nötig.

- **Vier Zustände:** Bereit, Hört zu, Denkt nach, Spricht (auch über die Tasten 1 bis 4)
- **Zwei Profile:** Stream und Zuhause, je drei Begrüssungen und fünf Beispielbefehle
- **Anpassbar:** zwei Farben, drei Formen (Partikel, Fäden, Plasma), Leuchtkraft, Tempo, Namen
- **OBS:** `index.html#overlay` zeigt nur die Kugel mit transparentem Hintergrund. Der Knopf «OBS-Link kopieren» übernimmt Farben und Form.

Geräte, Chat und Werte sind Demo-Daten. Die Sprachausgabe nutzt die Stimmen des Browsers, das Mikrofon steuert nur die Bewegung.

## Anbindung

`orb.js` zeichnet die Kugel (WebGL 2, keine Bibliothek) und weiss nichts vom Assistenten. Ein echter Assistent steuert sie so:

```js
vela.state('listen')            // idle | listen | think | speak
vela.say('Das Licht ist aus.')  // spricht, zeigt den Text und geht zurück auf Bereit
vela.color('#1f8fff', '#c9efff')
```
