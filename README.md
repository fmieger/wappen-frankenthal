# Wappen von Frankenthal (Pfalz) und seinen Vororten als SVG

| Frankenthal | Frankenthal 1841–1954 | Eppstein |
| :---: | :---: | :---: |
| <img src="svg/frankenthal.svg" width="200" alt="Wappen Frankenthal"> | <img src="svg/frankenthal-1841-1954.svg" width="200" alt="Wappen Frankenthal 1841–1954"> | <img src="svg/eppstein.svg" width="200" alt="Wappen Eppstein"> |

| Flomersheim | Mörsch | Studernheim |
| :---: | :---: | :---: |
| <img src="svg/flomersheim.svg" width="200" alt="Wappen Flomersheim"> | <img src="svg/moersch.svg" width="200" alt="Wappen Mörsch"> | <img src="svg/studernheim.svg" width="200" alt="Wappen Studernheim"> |

## Neu erzeugen

Benötigt nur [uv](https://docs.astral.sh/uv/). Die Paketversionen sind in `wappen.py.lock` festgeschrieben, die Vorlagen liegen in `quellen/`.

```bash
uv run --script wappen.py               # alle
uv run --script wappen.py studernheim   # nur eines
git diff --exit-code svg/               # keine Ausgabe = identisch reproduziert
```

Geprüft auf macOS (Apple Silicon). Auf anderen Plattformen können Rundungen einzelne Nachkommastellen ändern.

## Verfahren

`wappen.py` trennt die Vorlage in wenige flache Farben, zieht jede Fläche mit Potrace nach und zeichnet den Schildrand als saubere Geometrie neu. Farben, Schildmaße und Korrekturen stehen je Wappen oben im Skript.

Die Vorlagen sind nur rund 250 × 300 Pixel groß. In sehr großer Darstellung wirken die Linien deshalb etwas unruhig.

Frankenthal (aktuell) und Eppstein gibt es auf Wikimedia Commons bereits als SVG. Sie sind unverändert übernommen.

## Quellen

Alle Vorlagen stammen von Wikimedia Commons und sind dort als [PD-Coa-Germany](https://commons.wikimedia.org/wiki/Template:PD-Coa-Germany) (gemeinfrei als amtliches Wappen) gekennzeichnet.

| Datei | Vorlage |
| --- | --- |
| `frankenthal.svg` | [DEU Frankenthal COA.svg](https://commons.wikimedia.org/wiki/File:DEU_Frankenthal_COA.svg) |
| `frankenthal-1841-1954.svg` | [Wappen Frankenthal 1841-1954.png](https://commons.wikimedia.org/wiki/File:Wappen_Frankenthal_1841-1954.png) |
| `eppstein.svg` | [Wappen Eppstein (Frankenthal).svg](https://commons.wikimedia.org/wiki/File:Wappen_Eppstein_(Frankenthal).svg) |
| `flomersheim.svg` | [Wappen Flomersheim.png](https://commons.wikimedia.org/wiki/File:Wappen_Flomersheim.png) |
| `moersch.svg` | [DEU Mörsch COA.png](https://commons.wikimedia.org/wiki/File:DEU_M%C3%B6rsch_COA.png) |
| `studernheim.svg` | [Wappen Studernheim bis 1919.png](https://commons.wikimedia.org/wiki/File:Wappen_Studernheim_bis_1919.png) |

Unabhängig vom Urheberrecht kann die Verwendung von Wappen rechtlich eingeschränkt sein.
