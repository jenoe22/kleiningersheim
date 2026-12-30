# Kleiningersheim zum Begehen

Das Weindorf Kleiningersheim am Neckar als 3D-Welt im Browser: zu Fuß durch den Ortskern
spazieren oder mit dem Fahrrad durch Weinberge und Neckartal fahren.

![Ortsmitte am Kelterbrunnen](bilder/ortsmitte.jpg)

| Schönblick | Neckar |
|---|---|
| ![Festplatz am Schönblick](bilder/schoenblick.jpg) | ![Mühle am Neckar](bilder/muehle.jpg) |

- **Echte Grundlage:** Gelände, Gebäude und Luftbild vom Landesamt für Geoinformation, Wege aus
  OpenStreetMap, einzelne Fassaden aus freien Fotos
- **Zu Fuß oder auf dem Rad:** mit Physik je nach Belag, Schräglage und Hindernissen
- **Es lebt:** Brunnen, Autos, Menschen, Tiere, Schiffe, Kirchturmuhr, Tag und Nacht
- **Raumklang:** Schritte, Glocken, Wasser und Verkehr kommen aus ihrer Richtung
- **Ein verstecktes Easteregg** gibt es auch

> **Nicht alles ist echt.** Privates Fanprojekt ohne Verbindung zur Gemeinde, zu Vereinen oder
> Gaststätten. Viele Fassaden, Farben, Gärten, Schilder, Spielgeräte, das Dorffest, Menschen und
> Verkehr sind erfunden, auch bei Gebäuden mit echtem Namen. Nicht als Karte oder amtliche
> Auskunft verwenden.

## Loslegen

**Fertige Datei:** `Kleiningersheim.html` unter
[Releases](https://github.com/jenoe22/kleiningersheim/releases/latest) herunterladen und
doppelklicken. Läuft ohne Installation und ohne Internet, am besten am PC mit eigener Grafik.

**Aus den Quellen** (Python nötig, three.js kommt aus dem Internet):

    python -m http.server 8437 -d kleiningersheim

Dann http://localhost:8437 öffnen.

| Taste | Wirkung |
|---|---|
| W A S D, Pfeiltasten | bewegen |
| Maus | umschauen |
| Umschalt | schneller |
| Leertaste | springen oder klingeln |
| E | aufs Rad, vom Rad |
| V / M / T | Ansicht / Karte / Tageszeit |

Auf dem Handy: links lenken, rechts umschauen.

## Mitmachen und verändern

Verändere und verbessere das Projekt, wie du magst, und gib es weiter, auch kommerziell.
**Bedingung: Nenne jenoe22.** Verbesserungen sind als Pull Request willkommen, Fehler und Wünsche
als Issue. Steuere bitte nur Dinge bei, die du selbst gemacht hast oder die frei lizenziert sind,
und trage fremde Quellen in [LIZENZEN.md](LIZENZEN.md) ein.

| Ordner | Inhalt |
|---|---|
| `kleiningersheim/` | die Welt: Programm (`js/`), Texturen (`tex/`), Gelände- und Modelldaten |
| `werkzeuge/` | Skripte, mit denen Daten, Texturen und Modelle erzeugt wurden |
| `zwischendaten/` | Zwischenergebnisse der Skripte (Gebäude, Figuren, Autos, Blender-Teile) |

Eine neue Einzeldatei packen (Node.js nötig):

    node werkzeuge/pack.mjs kleiningersheim werkzeuge/lib/three.module.min.js Kleiningersheim.html LICENSE werkzeuge/lib/LICENSE-three.txt LICENSES/OFL-1.1-Barlow.txt

Die Skripte sind Arbeitsstände und bilden keine durchgehende Baukette. Die Rohdaten (rund 2,4 GB)
fehlen, zum Ändern der Welt braucht man sie nicht.

## Lizenz

- **Programm:** [MIT](LICENSE), © 2026 jenoe22
- **Eigene Inhalte:** [CC BY 4.0](LICENSES/CC-BY-4.0.txt), © 2026 jenoe22
- **Fremde Bestandteile:** behalten ihre Lizenz. Fassaden nach Fotos von Sukram7 und Roman Eisele
  stehen unter CC BY-SA 4.0, die Kartendaten unter ODbL.

Alle Quellen, Namen und eine fertige Quellenangabe zum Kopieren: [LIZENZEN.md](LIZENZEN.md)

Entstanden mit Unterstützung von Claude (Anthropic).

---

**English:** Walk or cycle through the German wine village of Kleiningersheim in your browser. Built
with three.js from open geodata and freely licensed photos; many details are fictional. Download
`Kleiningersheim.html` from [Releases](https://github.com/jenoe22/kleiningersheim/releases/latest)
and open it. You may use, change and share it if you credit **jenoe22**. Code is MIT, original
content CC BY 4.0, third-party parts keep their own licenses (see [LIZENZEN.md](LIZENZEN.md)).
