#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "pillow", "potracer", "scipy"]
# ///
"""Erzeugt alle Wappen in svg/ aus den Vorlagen in quellen/.

Aufruf: uv run --script wappen.py [name ...]
"""
import shutil
import sys
from pathlib import Path

import numpy as np
import potrace
from PIL import Image, ImageDraw
from scipy import ndimage as nd

ROOT = Path(__file__).parent
K = 8  # Vergrößerung vor dem Nachziehen
BLACK = "#231f20"

# Liegen schon als handgezeichnetes SVG vor: unverändert übernehmen.
KOPIEN = ["frankenthal", "eppstein"]

# Alle Maße in Pixeln der Vorlage.
# schild: Mitte x, halbe Breite (= Radius des Bogens), Oberkante, Beginn des Bogens, Strichstärke
# farben: die erste ist die Feldfarbe
# umfaerben: (Polygon, von, nach) für Flächen, deren Farbe die Vorlage nicht eindeutig hergibt
#   (bei der Feldfarbe nur kleine eingeschlossene Flecken)
# kern: ab welchem Farbanteil und welcher halben Breite (in 1/K Pixel) eine Fläche als sicher gilt
# heiligenschein: ungefähr Mitte x, Mitte y, Radius; wird als Kreis eingepasst
WAPPEN = {
    "studernheim": dict(
        titel="Wappen Studernheim bis 1919",
        schild=(110.1, 99.8, 10.4, 155.6, 3.6),
        farben=dict(gelb=(253, 218, 20), blau=(25, 150, 200), rot=(235, 45, 60), haut=(245, 190, 190), grau=(205, 205, 205)),
        umfaerben=[
            ([(118.5, 178.6), (136.4, 168.2), (148, 176), (144.1, 200.6), (132.5, 202.4), (126, 193.6), (118.5, 184.8)], "grau", "haut"),
            ([(123.4, 54.9), (128.4, 58.2), (131, 67.8), (128.1, 77.6), (130.4, 84.4), (124.7, 84.4), (91.1, 80.2), (91.1, 67.8)], "grau", "haut"),
            ([(84.6, 243.3), (95, 243.3), (95, 251), (84.6, 251)], "grau", "blau"),
        ],
        heiligenschein=(112, 66, 39),
    ),
    "flomersheim": dict(
        titel="Wappen Flomersheim",
        schild=(126.4, 117.1, 12, 182.9, 3.8),
        farben=dict(gelb=(255, 209, 5), gruen=(56, 145, 52)),
        kern=(0.55, 2),
    ),
    "moersch": dict(
        titel="Wappen Mörsch",
        schild=(128.9, 116.8, 12, 183.2, 4),
        farben=dict(weiss=(255, 255, 255), gelb=(250, 220, 15), blau=(10, 150, 205), rot=(232, 25, 50), haut=(245, 190, 195), gruen=(35, 135, 60), blond=(230, 165, 60)),
        umfaerben=[
            ([(127, 0), (258, 0), (258, 308), (127, 308)], "blond", "gelb"),
            ([(40, 30), (52.5, 30), (52.5, 60), (40, 60)], "blond", "gelb"),
            ([(107, 20), (124, 20), (124, 84), (107, 84)], "weiss", "gruen"),
            ([(20, 210), (127, 210), (127, 270), (20, 270)], "weiss", "rot"),
            ([(20, 60), (127, 60), (127, 210), (20, 210)], "weiss", "blau"),
        ],
    ),
    "frankenthal-1841-1954": dict(
        titel="Wappen Frankenthal 1841–1954",
        schild=(126.4, 117.1, 9, 179.9, 3.8),
        farben=dict(rot=(252, 30, 48), gelb=(250, 218, 15)),
    ),
}


def pfad(maske, min_flaeche):
    f = lambda p: f"{p.x / K:.2f} {p.y / K:.2f}"
    teile = []
    # potracer zieht dunkle Pixel nach
    bild = Image.fromarray(np.where(maske, 0, 255).astype(np.uint8))
    for kurve in potrace.Bitmap(bild).trace(turdsize=min_flaeche, alphamax=1.1, opttolerance=0.6):
        teile.append("M" + f(kurve.start_point))
        for s in kurve.segments:
            teile.append(f"L{f(s.c)}L{f(s.end_point)}" if s.is_corner else f"C{f(s.c1)} {f(s.c2)} {f(s.end_point)}")
        teile.append("Z")
    return "".join(teile)


def farbflaechen(bild, farben, min_anteil, min_breite):
    """Index der Farbe je Pixel, -1 für Schwarz."""
    a = np.asarray(bild.resize((bild.width * K, bild.height * K), Image.Resampling.BICUBIC)).astype(float)
    a = nd.gaussian_filter(a, (K * 0.42, K * 0.42, 0))
    schwarz = np.array([35, 31, 32.0])
    v = np.array(farben, float) - schwarz
    d = a - schwarz
    # Kantenpixel sind Mischungen aus Schwarz und einer Farbe: nächste Mischgerade suchen
    t = np.clip((d @ v.T) / (v**2).sum(1), 0, 1.15)
    farbe = ((d[:, :, None, :] - t[..., None] * v) ** 2).sum(-1).argmin(-1)
    anteil = np.take_along_axis(t, farbe[..., None], -1)[..., 0]
    # An Kanten ist der Farbton unzuverlässig: von der nächsten sicheren Fläche übernehmen
    kern = np.full(farbe.shape, -1)
    for i in range(len(farben)):
        l, _ = nd.label(nd.binary_opening((farbe == i) & (anteil > min_anteil), iterations=min_breite))
        groesse = np.bincount(l.ravel())
        groesse[0] = 0
        kern[(groesse > K * K * 4)[l]] = i
    naechste = kern[tuple(nd.distance_transform_edt(kern < 0, return_distances=False, return_indices=True))]
    return np.where(anteil < 0.5, -1, naechste)


def zeichne(name, titel, schild, farben, umfaerben=(), heiligenschein=None, kern=(0.75, 4)):
    rgba = Image.open(ROOT / "quellen" / f"{name}.png").convert("RGBA")
    bild = Image.new("RGBA", rgba.size, "white")
    bild.alpha_composite(rgba)
    namen = list(farben)
    lab = farbflaechen(bild.convert("RGB"), list(farben.values()), *kern)
    y, x = np.mgrid[: lab.shape[0], : lab.shape[1]] / K

    for polygon, von, nach in umfaerben:
        m = Image.new("1", lab.shape[::-1])
        ImageDraw.Draw(m).polygon([(px * K, py * K) for px, py in polygon], fill=1)
        treffer = lab == namen.index(von)
        if von == namen[0]:
            l, _ = nd.label(treffer)
            treffer &= (np.bincount(l.ravel()) < 60 * K * K)[l]
        lab[np.asarray(m) & treffer] = namen.index(nach)

    cx, r, oben, cy, strich = schild
    innen = lambda rand: np.where(y <= cy, (abs(x - cx) < r - rand) & (y > oben + rand), np.hypot(x - cx, y - cy) < r - rand)
    figur = (lab != 0) & innen(0)

    kreis = ""
    if heiligenschein:
        hx, hy, hr = heiligenschein
        q = (lab == -1) & (abs(np.hypot(x - hx, y - hy) - hr) < 4) & (y < hy + 14)
        (hx, hy, c), *_ = np.linalg.lstsq(np.c_[2 * x[q], 2 * y[q], np.ones(q.sum())], x[q] ** 2 + y[q] ** 2, rcond=None)
        hr = (c + hx * hx + hy * hy) ** 0.5
        figur &= ~((abs(np.hypot(x - hx, y - hy) - hr) < 3.3) & (y < hy + 30.79))
        kreis = f'<circle id="heiligenschein" cx="{hx:.2f}" cy="{hy:.2f}" r="{hr:.2f}" fill="none" stroke="{BLACK}" stroke-width="1.3"/>\n'

    # Reste des ausgefransten Schildrands verwerfen, der Rand wird unten neu gezeichnet
    l, _ = nd.label(figur & innen(2.2))
    groesse = np.bincount(l.ravel())
    groesse[0] = 0
    behalten = groesse > 0.005 * innen(0).sum()
    behalten[np.unique(l[innen(8)])] = True  # freistehende Teile, etwa im Schlüsselgriff
    behalten &= groesse > 10 * K * K
    figur &= nd.binary_dilation(behalten[l], iterations=int(K * 2.5))

    umriss = f"M{cx - r:.2f} {oben}H{cx + r:.2f}V{cy}A{r} {r} 0 0 1 {cx - r:.2f} {cy}Z"
    a = r + strich / 2 + 2
    hexa = lambda c: "#%02x%02x%02x" % c
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{cx - a:.2f} {oben + r - a:.2f} {2 * a:.2f} {cy - oben - r + 2 * a:.2f}" role="img" aria-label="{titel}">\n'
        f"<title>{titel}</title>\n"
        f'<path id="schild" fill="{hexa(farben[namen[0]])}" d="{umriss}"/>\n{kreis}'
        f'<path id="konturen" fill="{BLACK}" fill-rule="evenodd" d="{pfad(figur, K * K * 2)}"/>\n'
    )
    gefuellt = nd.binary_fill_holes(figur)
    for i, n in enumerate(namen):
        d = pfad((lab == i) & (figur if i else gefuellt), K * K)
        svg += f'<path id="{n}" fill="{hexa(farben[n])}" fill-rule="evenodd" d="{d}"/>\n'
    svg += f'<path id="rand" fill="none" stroke="{BLACK}" stroke-width="{strich}" d="{umriss}"/>\n</svg>\n'
    (ROOT / "svg" / f"{name}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    auswahl = sys.argv[1:] or [*KOPIEN, *WAPPEN]
    if unbekannt := set(auswahl) - {*KOPIEN, *WAPPEN}:
        sys.exit(f"Unbekannt: {', '.join(sorted(unbekannt))}. Möglich: {', '.join([*KOPIEN, *WAPPEN])}")
    (ROOT / "svg").mkdir(exist_ok=True)
    for name in auswahl:
        if name in KOPIEN:
            shutil.copyfile(ROOT / "quellen" / f"{name}.svg", ROOT / "svg" / f"{name}.svg")
        else:
            zeichne(name, **WAPPEN[name])
        print(f"svg/{name}.svg")
