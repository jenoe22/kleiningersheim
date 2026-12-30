# Lizenzen und Quellen

**Kleiningersheim zum Begehen, © 2026 jenoe22**

Du darfst das Projekt nutzen, verändern, verbessern und weitergeben, auch kommerziell,
wenn du **jenoe22** nennst. Fremde Bestandteile behalten ihre eigene Lizenz. Sie sind alle
frei nutzbar, verlangen aber teils eine eigene Namensnennung oder dieselbe Lizenz.

## So nennst du uns

> Nach „Kleiningersheim zum Begehen“ von jenoe22,
> https://github.com/jenoe22/kleiningersheim, MIT und CC BY 4.0, verändert.
> Fremde Bestandteile siehe LIZENZEN.md.

Lass außerdem den Quellentext auf der Startseite und diese Datei stehen. Wer Änderungen
macht, vermerkt das kurz.

## Was unter welcher Lizenz steht

| Teil | Urheber oder Quelle | Lizenz |
|---|---|---|
| Programm: `kleiningersheim/js/`, `index.html`, `werkzeuge/` (ohne `lib/`) | jenoe22 | [MIT](LICENSE) |
| Eigene Inhalte: selbst gestaltete Modelle, Schilder, Klänge, Musik, Graffiti, Texte, soweit unten nicht anders genannt | jenoe22 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Gelände, Luftbild und daraus berechnetes Licht: `h_*.webp`, `g_*.webp`, `ao.webp`, `licht.webp`, `ton.webp` | Datenquelle: LGL, www.lgl-bw.de, bearbeitet | [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0) |
| Karten- und Gebäudedaten: `daten.json`, `mask.webp`, `class.webp`, `zwischendaten/daten/` | © OpenStreetMap-Mitwirkende; Gebäude: Datenquelle LGL, www.lgl-bw.de, dl-de/by-2-0, bearbeitet | [ODbL 1.0](LICENSES/ODbL-1.0.txt) |
| Autos: `tex/auto.webp`, die Autoteile in `modelle.webp`, `zwischendaten/auto/` | nach „Tesla Model 3“ aus [Webots](https://github.com/cyberbotics/webots/tree/master/projects/vehicles/protos/tesla), © Cyberbotics Ltd., vereinfacht und umgefärbt | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Menschen: `tex/f_*.webp`, die Figuren in `modelle.webp`, `zwischendaten/figur/` | [MakeHuman](https://github.com/makehumancommunity/makehuman) | [CC0](LICENSES/CC0-1.0.txt) |
| Übrige Oberflächen, Laub, Rinde, Bäume: alle weiteren `tex/*.webp`, `gitter.webp` | [Poly Haven](https://polyhaven.com), [ambientCG](https://ambientcg.com), bearbeitet | [CC0](LICENSES/CC0-1.0.txt) |
| Fassaden und Bodenbeläge nach Ortsfotos | siehe nächste Tabelle | siehe nächste Tabelle |
| Schrift Barlow Semi Condensed, eingebettet in `index.html` | The Barlow Project Authors | [SIL OFL 1.1](LICENSES/OFL-1.1-Barlow.txt) |
| three.js 0.170.0: `werkzeuge/lib/` | three.js authors | [MIT](werkzeuge/lib/LICENSE-three.txt) |

Von Webots stammen nur die Teile Coachwork, Details, FrontLights, Windows und Wheel, die dort
einzeln unter CC BY 4.0 stehen. Das anders lizenzierte Gesamtmodell `TeslaModel3.proto` ist
nicht enthalten.

## Texturen aus Fotos (Wikimedia Commons)

Alle Fotos wurden entzerrt, zugeschnitten, farblich angepasst und ergänzt. Die Texturen aus
Fotos unter CC BY-SA 4.0 stehen ebenfalls unter **CC BY-SA 4.0**: Wer sie verändert und
weitergibt, muss dieselbe Lizenz verwenden und den Fotografen nennen.

| Texturen in `tex/` | Foto | Urheber | Lizenz |
|---|---|---|---|
| `foto_kelter` | [Kelter-Kleiningersheim](https://commons.wikimedia.org/wiki/File:Kelter-Kleiningersheim.jpg) | Sukram7 | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) |
| `foto_tor46` | [Hauptstrasse46 Kleiningersheim](https://commons.wikimedia.org/wiki/File:Hauptstrasse46_Kleiningersheim.jpg) | Sukram7 | CC BY-SA 4.0 |
| `foto_scheune` | [20250221 Georg](https://commons.wikimedia.org/wiki/File:20250221_Georg.jpg) | Sukram7 | CC BY-SA 4.0 |
| `foto_rat`, `foto_ratg`, `foto_rats`, `foto_gelb`, `foto_n39` | [Rathaus Kleiningersheim](https://commons.wikimedia.org/wiki/File:Rathaus_Kleiningersheim.jpg) | Sukram7 | CC BY-SA 4.0 |
| `foto_hals`, `foto_hs`, `foto_gauben`, `b2`, `b2h`, `rinne`, `rinneh` | [Hauptstrasse30 Kleiningersheim](https://commons.wikimedia.org/wiki/File:Hauptstrasse30_Kleiningersheim.jpg) | Sukram7 | CC BY-SA 4.0 |
| `foto_back`, `foto_back2`, `b0`, `b0h`, `deckel` | [Backhaus KIeiningersheim](https://commons.wikimedia.org/wiki/File:Backhaus_KIeiningersheim.jpg) | Sukram7 | CC BY-SA 4.0 |
| `b1`, `b1h` | [Trogbrunnen Kleiningersheim](https://commons.wikimedia.org/wiki/File:Trogbrunnen_Kleiningersheim.jpg) | Sukram7 | CC BY-SA 4.0 |
| `foto_pfarr` | [Pfarrhaus, Ansicht von Westen](https://commons.wikimedia.org/wiki/File:Ingersheim_%28Neckar%29_-_Kleiningersheim_-_Pfarrhaus_-_Ansicht_von_Westen.jpg) | Roman Eisele | CC BY-SA 4.0 |
| `foto_fachm`, `foto_fachn`, `foto_facho` | [Schmuckes Fachwerkhaus](https://commons.wikimedia.org/wiki/File:Landappbw_944073_1821_Schmuckes_Fachwerkhaus_Kleiningersheim.jpg) | Willi Bautz | CC0 |
| `foto_buecher` | [Öffentlicher Bücherschrank](https://commons.wikimedia.org/wiki/File:%C3%96ffentlicher_B%C3%BCcherschrank_Kleiningersheim.jpg) | Dlj31 | CC0 |

`zwischendaten/back/` enthält Laub und Nadeln aus Poly-Haven-Modellen (CC0).
Die Bilder in `bilder/` und die gepackte `Kleiningersheim.html` enthalten alle genannten Teile.
Für die Bilder gilt CC BY-SA 4.0, zu nennen sind jenoe22 und die Quellen oben.

## Namen und Marken

„Tesla“ und „Model 3“ sind Marken von Tesla, Inc. Namen von Gemeinde, Gaststätten, Vereinen
und Orten dienen nur der Orientierung. Es besteht keine Verbindung zu ihnen. Vereinslogos sind
nicht enthalten, die Symbole auf den Schildern sind frei erfunden.

Etwas stimmt nicht, oder dein Haus soll anders dargestellt werden? Bitte ein
[Issue](https://github.com/jenoe22/kleiningersheim/issues) öffnen.
