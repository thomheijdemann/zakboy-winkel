"""De tekenset van ZAKBOY OS 2.0: alles op 640x480, gladde letters en vormen, plat en vierkant.

Alleen voor de schil. Apps uit de winkel gebruiken nog gewoon teken.Doek (320x240).

    u = Ui(pygame.display.get_surface())
    kleur = u.vlak((214, 58, 54))        # themakleur erop, en zo nodig iets donkerder zodat letters goed te lezen zijn
    u.vul(kleur)
    u.balk("Spellen", kleur, klok="14:05", wifi=True)
    u.tekst("Hallo", 24, 80, 26, op(kleur), vet=True)
    u.hulp([("a", "Speel"), ("b", "Terug")], kleur)
    u.toon()

KLEUR (losse functies)
    contrast(a, b)              het contrast tussen twee kleuren (1 tot 21)
    op(kleur)                   WIT of ZWART: de letterkleur op dat vlak (altijd minstens 4,5 als het vlak uit u.vlak() komt)
    meng(a, b, t)               t = 0 is a, t = 1 is b
    donker(kleur, t=0.3)        een donkerder vlak voor tegels en balken; op een lichte kleur wordt het bijna zwart. Letters erop: op(donker(...))
    u.vlak(kleur)               zo maak je ELKE achtergrond: geeft overal dezelfde donkere menukleur
    Ui.accent                   de ene felle kleur: wat je gekozen hebt, voortgang. Letters erop: op(Ui.accent). Verder zit kleur alleen in de plaatjes

LETTERS (maat in pixels; kleinste is 18, gewoon 22-26, titels 34-44; kleinere maten worden 18)
    u.tekst(t, x, y, maat=22, kleur=WIT, vet=False, lijn="links"|"midden"|"rechts", breed=None, hoog=None)
                                breed = te lange tekst krijgt "…"; hoog = hoogte van het vak vanaf y, dan staat de tekst er midden in.
                                Geeft de breedte terug.
    u.breedte(t, maat, vet)     u.knip(t, maat, breed, vet)      u.regels(t, maat, breed, hooguit=99, vet=False) -> lijst regels
    u.lap(t, x, y, breed, maat, kleur, hooguit, vet=False) -> y onder de laatste regel.  \\n in t = nieuwe regel

VLAKKEN
    u.vul(kleur)   u.blok(x, y, b, h, kleur)   u.rand(x, y, b, h, dik, kleur)   (rand = binnenrand)
    u.icoon(naam, x, y, maat, kleur)            gladde iconen, zie ICONEN onderaan (één kleur, elke maat)
    u.schijf(x, y, straal, kleur)               een gladde cirkel

PLAATJES  Een plaatje is een dict: dict(naam=..., pad=None of bestand, kleur=None of (r, g, b), figuur=None of naam, inkt=None, kaal=False)
    pad      foto of schermfoto; wordt vierkant gesneden. Bestaat hij niet of is hij stuk, dan komt de getekende hoes.
    figuur   "slang", "blokken", "stuiter" of een naam uit ICONEN: een egaal vlak met dat icoon. Zonder figuur: een eigen patroon per naam.
    inkt     de kleur van het icoon op zo'n vlak (anders wit of zwart).  kaal=True: geen naam op de hoes (als die er al naast staat)
    kleur    de kleur van de hoes. Zonder kleur kiest de naam er zelf een.
    u.zet_plaat(p, x, y, maat, vlug=False)      tekent hem. Nog niet klaar? Dan een egaal vlak; het laden gebeurt in een draad en
                                                daarna wordt het scherm vanzelf opnieuw getekend (u.vers telt op).
    u.plaat(p, maat)            de Surface zelf, of None zolang hij nog niet klaar is
    u.kleur_van(p)              de kleur die bij het plaatje hoort (uit de foto gehaald; een foto zonder kleur krijgt die van de naam); haal hem nog door u.vlak()
    u.wacht_platen()            alleen voor proeven: wacht tot alles geladen is
    Alles wordt een keer gemaakt en bewaard: in het geheugen (hooguit 16 MB) en in ~/.cache/zakboy.
    Gebruik een paar vaste maten (HOES, KAART, KANT), dan blijft dat zo.

3D (alleen waar het iets toevoegt: het startscherm en het plaatje naast een lijst; letters en rijen blijven plat)
    u.zet_kant(p, x, y)         het plaatje als 3D-doos naast een lijst, in een vak van KANT bij KANT (Lijst doet dit vanzelf)
    u.achtergrond(k)  u.zet_doos(p, t, ster)  u.schaduw(t)  u.tegels3d(...)  u.tegel3d(...)      alleen voor het startscherm en het laadscherm

ONDERDELEN
    u.balk(titel, kleur, klok="", wifi=None, accu=False)     titel links, klok en wifi rechts; tot y = 56
    u.hulp([(knop, woord), ...], kleur)         de regel onderin (y 444 tot 480). knop: a b x y l r select start home, of
                                                pijlen: "<>" links/rechts, "^v" op/neer, "+" alle vier. (knop, "") laat hem weg.
    u.rij(x, y, b, h, tekst, kleur, gekozen, rechts="", icoon=None, vet=False)      een rij van een lijst
    u.schuif(x, y, h, van, zie, totaal, kleur)  het schuifbalkje, alleen als er meer is dan past
    u.voortgang(x, y, b, deel, kleur, h=24)     deel 0..1
    u.bezig(x, y, tel, kleur)                   drie blokjes; tel = een teller die oploopt (os.tel)
    u.melding(t, kleur)                         een witte strook boven de hulpregel
    u.staat(icoon, kop, tekst, kleur, tel=None, x=24, y=96, breed=592)     leeg / fout / bezig, met uitleg
    u.knop(knop, woord, x, y, b, h, kleur)      een grote ja/nee-knop met zijn letter erin
    u.toon()                                    zet het beeld op het scherm

SNEL: teken alleen als er iets verandert (dat regelt basis.Scherm). Maak in teken() geen Surface en schaal niets zelf.
"""
import colorsys
import functools
import hashlib
import math
import os
import random
import threading

import pygame

import doos

HIER = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("ZAKBOY_CACHE") or os.path.expanduser("~/.cache/zakboy")
LETTER = {False: "Lexend-Regular.ttf", True: "Lexend-Bold.ttf"}      # ander lettertype? alleen deze regel
B, H = 640, 480
RAND = 24                                   # links en rechts altijd evenveel lucht
HULP_Y = 444                                # hier begint de hulpregel
WIT, ZWART = (250, 250, 250), (14, 14, 16)
HOES, KAART, KANT = 232, 156, 216           # vaste plaatmaten: gekozen op start, de rest op start, naast een lijst
HOES_VERSIE = 5                             # ophogen als de getekende hoezen veranderen
MAX_GEHEUGEN = 16 * 1024 * 1024
MAX_CACHE = 500                             # bestanden in ~/.cache/zakboy


# --- kleur ---------------------------------------------------------------
@functools.lru_cache(512)
def licht(k):
    r = [c / 255 / 12.92 if c / 255 <= 0.03928 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in k]
    return 0.2126 * r[0] + 0.7152 * r[1] + 0.0722 * r[2]


def contrast(a, b):
    a, b = licht(tuple(a)), licht(tuple(b))
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def meng(a, b, t):
    return tuple(round(p + (q - p) * t) for p, q in zip(a, b))


def op(kleur):
    return WIT if contrast(WIT, kleur) >= contrast(ZWART, kleur) or contrast(WIT, kleur) >= 4.5 else ZWART


def feller(k, f):
    """Dezelfde kleur met meer licht erop (meng met wit maakt hem grijs)."""
    return tuple(min(255, round(c * f)) for c in k)


@functools.lru_cache(512)
def leesbaar(k):
    """Dezelfde kleur, maar zo dat wit of zwart er minstens 4,5 op haalt. Wit mag als het bijna past: dat oogt sterker."""
    doel, letter = ((0, 0, 0), WIT) if contrast(WIT, k) >= 3.3 else ((255, 255, 255), ZWART)
    for i in range(40):
        n = meng(k, doel, i / 40)
        if contrast(letter, n) >= 4.5:
            return n
    return n


@functools.lru_cache(256)
def donker(k, t=0.3):
    if op(k) == ZWART:                       # op een lichte kleur wordt "iets donkerder" modder: dan bijna zwart, met een zweem
        return meng(k, (0, 0, 0), 0.88)
    for i in range(20):
        n = meng(k, (0, 0, 0), min(1, t + i * 0.04))
        if contrast(op(n), n) >= 4.5:
            return n
    return n


# --- iconen: vormen op een veld van 24 bij 24, vier keer zo groot getekend en dan glad verkleind -----------
class Pen:
    def __init__(self, s, f, kleur):
        self.s, self.f, self.aan, self.uit = s, f, tuple(kleur) + (255,), tuple(kleur) + (0,)

    def _k(self, gat):
        return self.uit if gat else self.aan

    def blok(self, x, y, b, h, gat=False):
        f = self.f
        x0, y0 = round(x * f), round(y * f)
        self.s.fill(self._k(gat), (x0, y0, round((x + b) * f) - x0, round((y + h) * f) - y0))

    def vorm(self, punten, gat=False):
        pygame.draw.polygon(self.s, self._k(gat), [(x * self.f, y * self.f) for x, y in punten])

    def rond(self, x, y, r, gat=False):
        pygame.draw.circle(self.s, self._k(gat), (x * self.f, y * self.f), r * self.f)

    def ring(self, x, y, r, dik):
        pygame.draw.circle(self.s, self.aan, (x * self.f, y * self.f), r * self.f, max(1, round(dik * self.f)))

    def lijn(self, x1, y1, x2, y2, dik, gat=False):
        lang = math.hypot(x2 - x1, y2 - y1) or 1
        dx, dy = (y2 - y1) / lang * dik / 2, (x1 - x2) / lang * dik / 2
        self.vorm([(x1 + dx, y1 + dy), (x2 + dx, y2 + dy), (x2 - dx, y2 - dy), (x1 - dx, y1 - dy)], gat)

    def kader(self, x, y, b, h, dik):
        self.blok(x, y, b, h)
        self.blok(x + dik, y + dik, b - 2 * dik, h - 2 * dik, True)


def _spellen(p):
    p.blok(1, 6, 22, 12.5)
    p.blok(3.4, 11, 7.4, 2.6, True)
    p.blok(5.8, 8.6, 2.6, 7.4, True)
    p.rond(15, 14.3, 2, True)
    p.rond(19.3, 10.3, 2, True)


def _groot(p):
    p.kader(1, 3, 22, 14.5, 2.2)
    p.vorm([(9.6, 6.6), (15.6, 10.25), (9.6, 13.9)])
    p.blok(10.8, 17.5, 2.4, 2.4)
    p.blok(6.5, 19.6, 11, 2.2)


def _winkel(p):
    p.kader(7.2, 1.6, 9.6, 9, 2.2)
    p.vorm([(3.4, 7), (20.6, 7), (22, 22.4), (2, 22.4)])
    p.blok(7.2, 10.4, 2.2, 5, True)
    p.blok(14.6, 10.4, 2.2, 5, True)
    p.blok(7.2, 13.4, 9.6, 2.2, True)


def _apps(p):
    for x, y in ((2.5, 2.5), (13, 2.5), (2.5, 13)):
        p.blok(x, y, 8.5, 8.5)
    p.kader(13, 13, 8.5, 8.5, 2.2)


def _youtube(p):
    p.blok(1, 4, 22, 16)
    p.vorm([(9.4, 7.8), (16.6, 12), (9.4, 16.2)], True)


def _muziek(p):
    p.vorm([(7.2, 3.6), (21, 1.4), (21, 6), (7.2, 8.2)])
    p.blok(7.2, 5, 2.4, 13.5)
    p.blok(18.6, 3, 2.4, 13.5)
    p.rond(5.9, 18.6, 3.7)
    p.rond(17.3, 16.6, 3.7)


def _browser(p):
    p.ring(12, 12, 10.6, 2.1)
    f = p.f
    pygame.draw.ellipse(p.s, p.aan, (6.9 * f, 1.6 * f, 10.2 * f, 20.8 * f), round(2 * f))
    p.blok(2, 11, 20, 2)


def _zoeken(p):
    p.lijn(14.5, 14.5, 21.8, 21.8, 3.6)
    p.rond(9.6, 9.6, 8)
    p.rond(9.6, 9.6, 5.3, True)


def _instellingen(p):
    for y, x in ((4.5, 13.5), (12, 5), (19.5, 11)):
        p.blok(1.5, y - 1.1, 21, 2.2)
        p.blok(x - 1.2, y - 3, 7.4, 6, True)
        p.blok(x, y - 3, 5, 6)


def _uit(p):
    p.rond(12, 13, 9.8)
    p.rond(12, 13, 7.1, True)
    p.blok(8.2, 0, 7.6, 11, True)
    p.blok(10.65, 1.4, 2.7, 11)


def _wifi(p, streep=False):
    for r in (17, 11.4):
        p.rond(12, 20, r)
        p.rond(12, 20, r - 2.9, True)
    p.rond(12, 20, 5.6)
    p.vorm([(12, 21.4), (-14, -4.6), (-14, 40), (38, 40), (38, -4.6)], True)
    if streep:
        p.lijn(2, 1, 22, 21, 6, True)
        p.lijn(3, 2.4, 21, 20.4, 2.4)


def _ster(p):
    p.vorm([(12 + math.sin(i * math.pi / 5) * (11.4 if i % 2 == 0 else 4.9), 12.6 - math.cos(i * math.pi / 5) * (11.4 if i % 2 == 0 else 4.9)) for i in range(10)])


def _accu(p):
    p.kader(1, 6.5, 19.5, 11, 2)
    p.blok(20.5, 9.5, 2.5, 5)
    p.blok(4.4, 9.9, 3.4, 4.2)


def _geluid(p):
    p.vorm([(1.5, 8.5), (6, 8.5), (12.5, 2.8), (12.5, 21.2), (6, 15.5), (1.5, 15.5)])
    p.blok(15.6, 8.4, 2.3, 7.2)
    p.blok(20, 4.8, 2.3, 14.4)


def _klok(p):
    p.ring(12, 12, 10.6, 2.4)
    p.blok(10.9, 6, 2.2, 7.1)
    p.blok(10.9, 10.9, 6, 2.2)


def _bijwerk(p):
    p.blok(10.6, 1.5, 2.8, 10)
    p.vorm([(4.8, 8.8), (19.2, 8.8), (12, 16.6)])
    p.blok(3, 19.4, 18, 2.8)


def _halen(p):
    _bijwerk(p)


def _bewaar(p):
    p.blok(2, 2, 20, 20)
    p.blok(6.6, 2, 10.8, 6.6, True)
    p.blok(13.2, 3.4, 2.4, 3.8)
    p.blok(6, 12.6, 12, 9.4, True)
    p.blok(8, 14.6, 8, 1.8)
    p.blok(8, 18, 8, 1.8)


def _info(p):
    p.rond(12, 12, 11)
    p.blok(10.6, 10.2, 2.8, 8, True)
    p.blok(10.6, 5.6, 2.8, 2.8, True)


def _fout(p):
    p.vorm([(12, 1.2), (23.2, 22), (0.8, 22)])
    p.blok(10.7, 8.4, 2.6, 7, True)
    p.blok(10.7, 17, 2.6, 2.6, True)


def _opnieuw(p):
    p.rond(12, 12.6, 9.6)
    p.rond(12, 12.6, 6.9, True)
    p.vorm([(12, 12.6), (30, 12.6), (30, -8), (14, -8)], True)
    p.vorm([(11.4, -0.2), (19.4, 4.4), (11.4, 9)])


def _draai(p):
    p.kader(6, 2, 12, 20, 2.4)
    p.blok(10.4, 17, 3.2, 1.8)


def _kleur(p):
    p.blok(2, 2, 9.4, 20)
    p.blok(12.8, 2, 9.2, 9.3)
    p.kader(12.8, 12.7, 9.2, 9.3, 2.2)


def _weg(p):
    p.blok(2.5, 4.6, 19, 2.6)
    p.blok(8.4, 1.8, 7.2, 3)
    p.blok(4.6, 8.8, 14.8, 13.4)
    for x in (7.6, 11, 14.4):
        p.blok(x, 11.4, 2, 8.2, True)


def _toetsen(p):
    p.kader(1, 5, 22, 14, 2)
    for x in (4.6, 8.2, 11.8, 15.4, 18):
        p.blok(x, 8.4, 1.9, 1.9)
    for x in (4.6, 8.2, 11.8, 15.4, 18):
        p.blok(x, 11.6, 1.9, 1.9)
    p.blok(7.4, 14.8, 9.2, 1.9)


def _sterkte(p, n):
    for i in range(4):
        h = 6 + i * 5 if i < n else 2.2
        p.blok(1.6 + i * 5.6, 22 - h, 4, h)


def _slot(p):
    p.kader(6.4, 1.6, 11.2, 13, 2.6)
    p.blok(3.4, 10, 17.2, 12)
    p.blok(10.8, 13.6, 2.4, 4.8, True)


def _wis(p):
    p.vorm([(1, 12), (8, 4), (23, 4), (23, 20), (8, 20)])
    p.lijn(11.4, 8.4, 18.6, 15.6, 2.2, True)
    p.lijn(18.6, 8.4, 11.4, 15.6, 2.2, True)


def _warm(p):
    p.blok(9, 2, 6, 14)
    p.rond(12, 5, 3)
    p.rond(12, 17.4, 5.4)
    p.blok(11, 5, 2, 11, True)
    p.rond(12, 17.4, 2.8, True)


def _hussel(p):
    for a, b in ((6, 18), (18, 6)):
        p.blok(1.5, a - 1.2, 4.6, 2.4)
        p.lijn(5.4, a, 15, b, 2.6)
        p.blok(14.6, b - 1.2, 3.6, 2.4)
        p.vorm([(17.4, b - 4.2), (23, b), (17.4, b + 4.2)])


def _pijl(p, kant):
    w = {"links": [(4, 12), (18, 3), (18, 21)], "rechts": [(20, 12), (6, 3), (6, 21)], "op": [(12, 4), (3, 18), (21, 18)], "neer": [(12, 20), (3, 6), (21, 6)]}
    p.vorm(w[kant])


ICONEN = {
    "verder": lambda p: p.vorm([(5, 2), (21.5, 12), (5, 22)]),
    "spellen": _spellen, "groot": _groot, "winkel": _winkel, "apps": _apps, "youtube": _youtube, "muziek": _muziek, "browser": _browser,
    "zoeken": _zoeken, "instellingen": _instellingen, "uit": _uit, "wifi": _wifi, "geen_wifi": lambda p: _wifi(p, True), "ster": _ster, "accu": _accu,
    "geluid": _geluid, "klok": _klok, "bijwerk": _bijwerk, "halen": _halen, "bewaar": _bewaar, "info": _info, "fout": _fout, "opnieuw": _opnieuw,
    "sterkte1": lambda p: _sterkte(p, 1), "sterkte2": lambda p: _sterkte(p, 2), "sterkte3": lambda p: _sterkte(p, 3), "sterkte4": lambda p: _sterkte(p, 4),
    "slot": _slot, "wis": _wis, "warm": _warm, "hussel": _hussel,
    "vorige": lambda p: (p.vorm([(21, 3), (21, 21), (7.5, 12)]), p.blok(3.4, 3, 3.2, 18)),
    "volgende": lambda p: (p.vorm([(3, 3), (3, 21), (16.5, 12)]), p.blok(17.4, 3, 3.2, 18)),
    "draai": _draai, "kleur": _kleur, "weg": _weg, "toetsen": _toetsen,
    "vink": lambda p: (p.lijn(2.6, 12.4, 9.6, 19.6, 3.4), p.lijn(8.3, 19.6, 21.6, 5, 3.4)),
    "kruis": lambda p: (p.lijn(3.6, 3.6, 20.4, 20.4, 3.6), p.lijn(20.4, 3.6, 3.6, 20.4, 3.6)),
    "plus": lambda p: (p.blok(10.3, 3, 3.4, 18), p.blok(3, 10.3, 18, 3.4)),
    "stop": lambda p: p.blok(4, 4, 16, 16),
    "pauze": lambda p: (p.blok(4.5, 3, 5.4, 18), p.blok(14.1, 3, 5.4, 18)),
    "links": lambda p: _pijl(p, "links"), "rechts": lambda p: _pijl(p, "rechts"), "op": lambda p: _pijl(p, "op"), "neer": lambda p: _pijl(p, "neer"),
}


def _glad(maat, teken, kleur, veld=24):
    """Vier keer zo groot tekenen en een keer verkleinen. De lege punten hebben dezelfde kleur: zo krijgt de rand geen donkere zoom."""
    g = maat * 4
    s = pygame.Surface((g, g), pygame.SRCALPHA, 32)
    s.fill(tuple(kleur) + (0,))
    teken(Pen(s, g / veld, kleur))
    return pygame.transform.smoothscale(s, (maat, maat))


# --- getekende hoezen ----------------------------------------------------
PALET = [   # vlak, vorm, accent
    ((232, 72, 52), (255, 226, 186), (52, 18, 30)), ((38, 92, 232), (240, 244, 255), (255, 184, 64)), ((18, 150, 112), (250, 232, 150), (8, 50, 52)),
    ((122, 74, 226), (255, 176, 206), (38, 20, 84)), ((250, 176, 44), (44, 26, 60), (226, 66, 56)), ((16, 58, 92), (74, 214, 204), (250, 240, 220)),
    ((232, 86, 150), (70, 24, 96), (255, 214, 120)), ((20, 138, 182), (8, 40, 70), (255, 120, 92)), ((240, 228, 206), (218, 56, 64), (40, 44, 72)),
    ((255, 112, 56), (76, 22, 62), (255, 226, 160)), ((66, 72, 104), (255, 196, 64), (238, 94, 84)), ((132, 200, 92), (18, 74, 66), (252, 246, 226)),
]


def _getal(naam):
    return int(hashlib.sha1(naam.encode("utf-8", "replace")).hexdigest()[:12], 16)


def hoes_kleuren(naam, kleur=None):
    if kleur:
        k = tuple(kleur)
        return k, (WIT if contrast(WIT, k) > 2.2 else ZWART), meng(k, (0, 0, 0), 0.45)
    return PALET[_getal(naam) % len(PALET)]


def _motief(s, m, nr, vlak, vorm, accent, toeval):
    """Grote platte vormen op een veld van m bij m."""
    def blok(k, x, y, b, h):
        s.fill(k, (round(x * m), round(y * m), round((x + b) * m) - round(x * m), round((y + h) * m) - round(y * m)))

    def vorm_(k, *p):
        pygame.draw.polygon(s, k, [(x * m, y * m) for x, y in p])

    def rond(k, x, y, r):
        pygame.draw.circle(s, k, (x * m, y * m), r * m)
    s.fill(vlak)
    if nr == 0:                              # kwarten van cirkels
        for y in range(2):
            for x in range(2):
                hx, hy = x + toeval.randrange(2), y + toeval.randrange(2)
                s.set_clip((round(x * m / 2), round(y * m / 2), round(m / 2), round(m / 2)))
                blok(accent if (x + y) % 2 else vlak, x / 2, y / 2, 0.5, 0.5)
                rond(vorm, hx / 2, hy / 2, 0.5)
                rond(vlak if (x + y) % 2 == 0 else accent, hx / 2, hy / 2, 0.22)
        s.set_clip(None)
    elif nr == 1:                            # vierkanten in elkaar, uit het midden
        dx, dy = toeval.choice([(0, 0), (0.12, 0), (0, 0.12), (0.12, 0.12)])
        for i, k in enumerate((vorm, vlak, accent, vlak, vorm)):
            g = 0.86 - i * 0.18
            blok(k, 0.07 + i * 0.09 + dx * i / 4, 0.07 + i * 0.09 + dy * i / 4, g, g)
    elif nr == 2:                            # schuine banen
        for i, k in enumerate((vorm, accent, vorm)):
            x = -0.55 + i * 0.52
            vorm_(k, (x, 1), (x + 0.26, 1), (x + 1.26, 0), (x + 1, 0))
    elif nr == 3:                            # zon boven water
        rond(vorm, 0.5, 0.52, 0.36)
        for i in range(4):
            blok(accent if i % 2 == 0 else vlak, 0, 0.56 + i * 0.11, 1, 0.075)
    elif nr == 4:                            # trap
        for i in range(5):
            blok(vorm if i % 2 == 0 else accent, i * 0.2, 0.8 - i * 0.18, 0.2, 1)
        rond(accent, 0.24, 0.26, 0.13)
    elif nr == 5:                            # bergen
        rond(accent, 0.73, 0.26, 0.15)
        vorm_(vorm, (-0.1, 1), (0.36, 0.2), (0.82, 1))
        vorm_(meng(vorm, vlak, 0.45), (0.4, 1), (0.8, 0.46), (1.2, 1))
    elif nr == 6:                            # bogen uit een hoek
        hx, hy = toeval.randrange(2), 1
        for i, k in enumerate((vorm, vlak, accent, vlak, vorm)):
            rond(k, hx, hy, 0.96 - i * 0.19)
    elif nr == 7:                            # pijlpunten
        for i, k in enumerate((vorm, accent, vorm)):
            x = 0.02 + i * 0.3
            vorm_(k, (x, 0.12), (x + 0.17, 0.12), (x + 0.44, 0.5), (x + 0.17, 0.88), (x, 0.88), (x + 0.27, 0.5))
    elif nr == 8:                            # driehoeken in vakken
        for y in range(3):
            for x in range(3):
                k = (vorm, accent, vorm)[(x + 2 * y) % 3]
                a, b = x / 3, y / 3
                h = [(a, b), (a + 1 / 3, b), (a + 1 / 3, b + 1 / 3), (a, b + 1 / 3)]
                h.pop(toeval.randrange(4))
                vorm_(k, *h)
    else:                                    # schijf half achter een blok
        rond(accent, 0.62, 0.4, 0.31)
        blok(vorm, 0.12, 0.36, 0.44, 0.7)
        vorm_(vlak, (0.12, 0.36), (0.56, 0.36), (0.12, 0.72))


def _figuur_slang(s, m, vlak, vorm, accent):
    s.fill(vlak)
    d, v = 0.14, 0.135                       # dikte, en de stap tussen de banen
    baan = [(0.08, 0.1), (0.62, 0.1), (0.62, 0.1 + 1.6 * v), (0.22, 0.1 + 1.6 * v), (0.22, 0.1 + 3.2 * v), (0.58, 0.1 + 3.2 * v)]
    for (x1, y1), (x2, y2) in zip(baan, baan[1:]):
        x, y = min(x1, x2), min(y1, y2)
        s.fill(vorm, (round(x * m), round(y * m), round((abs(x2 - x1) + d) * m), round((abs(y2 - y1) + d) * m)))
    pygame.draw.circle(s, vlak, (0.655 * m, 0.575 * m), 0.018 * m)
    pygame.draw.circle(s, accent, (0.87 * m, 0.602 * m), 0.062 * m)


def _figuur_blokken(s, m, vlak, vorm, accent):
    s.fill(vlak)
    derde = meng(vorm, vlak, 0.45)
    for k, x, y, b, h in ((vorm, 0.08, 0.44, 0.3, 0.3), (accent, 0.4, 0.29, 0.26, 0.45), (derde, 0.68, 0.52, 0.24, 0.22), (accent, 0.08, 0.27, 0.15, 0.15), (vorm, 0.68, 0.09, 0.24, 0.24)):
        s.fill(k, (round(x * m), round(y * m), round(b * m), round(h * m)))


def _figuur_stuiter(s, m, vlak, vorm, accent):
    s.fill(vlak)
    for y in range(2):
        for x in range(4):
            if (x, y) not in ((2, 1),):
                s.fill(accent if (x + y) % 2 else vorm, (round((0.06 + x * 0.225) * m), round((0.09 + y * 0.12) * m), round(0.205 * m), round(0.095 * m)))
    pygame.draw.circle(s, vorm, (0.6 * m, 0.47 * m), 0.07 * m)
    s.fill(vorm, (round(0.24 * m), round(0.655 * m), round(0.4 * m), round(0.06 * m)))


FIGUUR_KLEUR = {"slang": ((16, 122, 84), (190, 240, 130), (255, 92, 70)), "blokken": ((44, 52, 168), (255, 204, 64), (255, 98, 108)),
                "stuiter": ((196, 40, 92), (255, 244, 230), (255, 190, 60))}
FIGUREN = {"slang": _figuur_slang, "blokken": _figuur_blokken, "stuiter": _figuur_stuiter}


def schoon(letter, t):
    """Tekens die het lettertype niet heeft (emoji, Japans) weglaten: anders staan er lege hokjes."""
    if t.isascii():
        return t
    hokje = letter.metrics("\ue000")[0]      # zo ziet een ontbrekend teken eruit
    uit = "".join(c for c in t if c < "\u0250" or letter.metrics(c)[0] not in (None, hokje))
    return uit if uit.strip() or not t.strip() else "?"


class Ui:
    menu, accent = (22, 24, 31), (255, 128, 44)      # Instellingen > Kleuren (gezet door basis.zet_thema)

    def __init__(self, scherm):
        self.nieuw_scherm(scherm)
        self._letters, self._tekst, self._maat, self._knip, self._regels, self._iconen = {}, {}, {}, {}, {}, {}
        self._platen, self._kleuren, self._bytes, self._wil, self._mis = {}, {}, 0, [], set()
        self._slot, self._draad, self._bezig = threading.Condition(), None, 0
        self._letter_slot = threading.Lock()      # het hoezen-draadje gebruikt eigen letters, maar dezelfde FreeType
        self._los, self._effen = {}, {}
        self.vers = 0                       # telt op als er een plaatje klaar is
        doos.laad()

    def nieuw_scherm(self, scherm):
        self.echt = scherm
        b, h = scherm.get_size()
        if (b, h) == (B, H):
            self.s, self.past = scherm, None
        else:                                # ander scherm: heel het beeld netjes verkleinen of vergroten
            self.s = pygame.Surface((B, H)).convert()
            f = min(b / B, h / H)
            self.past = pygame.Rect(0, 0, round(B * f), round(H * f))
            self.past.center = (b // 2, h // 2)

    def toon(self):
        if self.past:
            self.echt.fill((0, 0, 0))
            self.echt.blit(pygame.transform.smoothscale(self.s, self.past.size), self.past)
        pygame.display.flip()

    def vlak(self, kleur):
        """De achtergrond van een scherm: overal dezelfde donkere kleur. Welke kleur je geeft maakt niet uit."""
        return Ui.menu

    # --- letters
    def letter(self, maat, vet=False, los=False):
        k, bak = (max(18, round(maat)), bool(vet)), self._los if los else self._letters
        if k not in bak:
            pad = os.path.join(HIER, LETTER[k[1]])
            bak[k] = pygame.font.Font(pad if os.path.exists(pad) else None, k[0])
        return bak[k]

    def breedte(self, t, maat=22, vet=False):
        k = (t, maat, vet)
        b = self._maat.get(k)
        if b is None:
            if len(self._maat) > 2000:
                self._maat.clear()
            with self._letter_slot:
                b = self._maat[k] = self.letter(maat, vet).size(schoon(self.letter(maat, vet), t))[0]
        return b

    def knip(self, t, maat, breed, vet=False):
        if self.breedte(t, maat, vet) <= breed:
            return t
        k = (t, maat, breed, vet)
        if k not in self._knip:
            if len(self._knip) > 500:
                self._knip.clear()
            laag, hoog = 0, len(t)
            while laag < hoog:               # halveren: ook een heel lange naam is zo klaar
                m = (laag + hoog + 1) // 2
                laag, hoog = (m, hoog) if self.breedte(t[:m].rstrip() + "…", maat, vet) <= breed else (laag, m - 1)
            self._knip[k] = t[:laag].rstrip() + "…"
        return self._knip[k]

    def regels(self, t, maat, breed, hooguit=99, vet=False):
        k = (t, maat, breed, hooguit, vet)
        if k in self._regels:
            return self._regels[k]
        uit = []
        for deel in str(t).split("\n"):
            nu = ""
            for w in deel.split():
                while self.breedte(w, maat, vet) > breed:          # een woord dat nooit past, breken we af
                    if nu:
                        uit.append(nu)
                        nu = ""
                    n = len(w) - 1
                    while n > 1 and self.breedte(w[:n] + "-", maat, vet) > breed:
                        n -= 1
                    uit.append(w[:n] + "-")
                    w = w[n:]
                if nu and self.breedte(nu + " " + w, maat, vet) > breed:
                    uit.append(nu)
                    nu = w
                else:
                    nu = (nu + " " + w).strip()
            uit.append(nu)
        if len(uit) > hooguit:
            uit = uit[:hooguit]
            uit[-1] = self.knip(uit[-1] + " …", maat, breed, vet) if self.breedte(uit[-1] + " …", maat, vet) > breed else uit[-1] + " …"
        if len(self._regels) > 300:
            self._regels.clear()
        self._regels[k] = uit
        return uit

    def tekst(self, t, x, y, maat=22, kleur=WIT, vet=False, lijn="links", breed=None, hoog=None):
        t = str(t)
        if not t:
            return 0
        if breed is not None:
            t = self.knip(t, maat, breed, vet)
        k = (t, maat, kleur, vet)
        p = self._tekst.get(k)
        if p is None:                        # letters maken is het zwaarste werk: een keer doen en bewaren
            if len(self._tekst) > 400:
                self._tekst.clear()
            with self._letter_slot:
                p = self._tekst[k] = self.letter(maat, vet).render(schoon(self.letter(maat, vet), t), True, kleur).convert_alpha()
        b = p.get_width()
        if hoog is not None:                 # de hoofdletters precies in het midden van het vak
            y = y + hoog / 2 - (self.letter(maat, vet).get_ascent() - 0.35 * max(18, maat))
        self.s.blit(p, (round(x - {"links": 0, "midden": b / 2, "rechts": b}[lijn]), round(y)))
        return b

    def lap(self, t, x, y, breed, maat=22, kleur=WIT, hooguit=99, vet=False):
        for r in self.regels(t, maat, breed, hooguit, vet):
            self.tekst(r, x, y, maat, kleur, vet)
            y += round(max(18, maat) * 1.32)
        return y

    def lap_past(self, t, x, y, breed, ruimte, kleur=WIT, maten=(20, 18)):
        """Uitleg in de grootste letters die helemaal passen. 20 leest op het kleine schermpje een stuk fijner dan 18."""
        for maat in maten:
            if len(self.regels(t, maat, breed)) * round(maat * 1.32) <= ruimte:
                break
        return self.lap(t, x, y, breed, maat, kleur, max(1, int(ruimte // round(maat * 1.32))))

    # --- vlakken en iconen
    def vul(self, kleur):
        self.s.fill(kleur)

    def blok(self, x, y, b, h, kleur):
        r = pygame.Rect(round(x), round(y), round(b), round(h)).clip((0, 0, B, H))      # fill() knipt links buiten beeld zelf verkeerd
        if r.w and r.h:
            self.s.fill(kleur, r)

    def rand(self, x, y, b, h, dik, kleur):
        self.blok(x, y, b, dik, kleur)
        self.blok(x, y + h - dik, b, dik, kleur)
        self.blok(x, y + dik, dik, h - 2 * dik, kleur)
        self.blok(x + b - dik, y + dik, dik, h - 2 * dik, kleur)

    def icoon(self, naam, x, y, maat, kleur=WIT):
        self.s.blit(self.glad_icoon(naam, maat, kleur), (round(x), round(y)))

    def glad_icoon(self, naam, maat, kleur=WIT):
        k = (naam, maat, tuple(kleur))
        p = self._iconen.get(k)
        if p is None:
            if len(self._iconen) > 300:
                self._iconen.clear()
            p = self._iconen[k] = _glad(maat, ICONEN[naam], kleur).convert_alpha()
        return p

    def schijf(self, x, y, straal, kleur):
        k, m = ("schijf", round(straal * 2), tuple(kleur)), round(straal * 2)
        if k not in self._iconen:
            self._iconen[k] = _glad(m, lambda p: p.rond(12, 12, 12), kleur).convert_alpha()
        self.s.blit(self._iconen[k], (round(x - straal), round(y - straal)))

    # --- plaatjes
    @staticmethod
    def _sleutel(p):
        return (p.get("naam") or "?", p.get("pad"), tuple(p["kleur"]) if p.get("kleur") else None, p.get("figuur"),
                tuple(p["inkt"]) if p.get("inkt") else None, bool(p.get("kaal")))

    def _vlakkleur(self, sl):
        return sl[2] or (FIGUUR_KLEUR[sl[3]][0] if sl[3] in FIGUREN else hoes_kleuren(sl[0])[0])

    def kleur_van(self, p):
        sl = self._sleutel(p)
        return self._kleuren.get(sl[:4]) or self._vlakkleur(sl)

    def plaat(self, p, maat):
        sl = self._sleutel(p) + (maat,)
        s = self._platen.pop(sl, None)
        if s is None:
            with self._slot:
                if sl in self._wil:
                    self._wil.remove(sl)     # opnieuw gevraagd: nu eerst
                if sl not in self._mis:
                    self._wil.append(sl)
                    if self._draad is None:
                        self._draad = threading.Thread(target=self._werk, daemon=True)
                        self._draad.start()
                    self._slot.notify_all()
            return None
        self._platen[sl] = s                 # achteraan = laatst gebruikt
        return s

    def zet_plaat(self, p, x, y, maat, vlug=False):
        """vlug = tijdens het schuiven: elke maat mag, uit het grootste plaatje dat er al is."""
        x, y, maat = round(x), round(y), round(maat)
        if vlug and maat not in (HOES, KAART):
            s = self.plaat(p, HOES)
            if s:
                s = pygame.transform.scale(s, (maat, maat))
        else:
            s = self.plaat(p, maat)
        if s:
            self.s.blit(s, (x, y))
        else:
            self.blok(x, y, maat, maat, self._vlakkleur(self._sleutel(p)))

    # --- 3D (licht en rekenwerk: doos.py)
    def achtergrond(self, k, wat="vloer"):
        """De muur en de vloer van het startscherm in de kleur van het menu."""
        if doos.np is None:
            return self.vul(k)
        n = (wat, k)
        if n not in self._iconen:
            v = doos.vloer(wat)
            s = self._iconen[n] = pygame.Surface(v.get_size()).convert()
            s.fill(feller(k, 1.1))           # de muur is dan even donker als de lijsten
            s.blit(v, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        self.s.blit(self._iconen[n], (0, 0))

    def zet_doos(self, p, t, ster=False):
        """Het plaatje als 3D-doos in de rij van het startscherm. t = plek: 0 is gekozen, -1 links ernaast, 0.5 onderweg."""
        if doos.np is None:
            x, z, _ = doos.stand(t)
            m = HOES if abs(t) < 0.5 else KAART
            return self.zet_plaat(p, doos.CX + x * doos.F / z - m / 2, doos.CY - m / 2, m)
        stap, schuif = self._stap(t)
        klaar = self.plaat(p, ("doos", stap, ster)) if stap % doos.STAPPEN == 0 else None      # in het midden of helemaal opzij: een gladde
        if klaar is None:
            bron = self.plaat(p, ("bron", HOES, ster))
            if bron is None:                 # het plaatje is er nog niet: een effen doos
                k = self._vlakkleur(self._sleutel(p))
                if k not in self._effen:
                    self._effen[k] = pygame.Surface((HOES, HOES)).convert()
                    self._effen[k].fill(k)
                bron = self._effen[k]
            klaar = doos.snel(bron, self.kleur_van(p), stap)
        x, y = doos.plek(f"d{stap}")
        self.s.blit(klaar, (round(x + schuif), y))

    @staticmethod
    def _stap(t):
        """(de dichtstbijzijnde stand, hoeveel punten de doos daar nog naast staat)"""
        stap = round(max(-1.0, min(1.0, t)) * doos.STAPPEN)
        (x, z, _), (x2, z2, _) = doos.stand(t), doos.stand(stap / doos.STAPPEN)
        return stap, (x / z - x2 / z2) * doos.F

    def schaduw(self, t):
        if doos.np:
            stap, schuif = self._stap(t)
            s, x, y = doos.schaduw(stap)
            self.s.blit(s, (round(x + schuif), y), special_flags=pygame.BLEND_RGB_MULT)

    def zet_kant(self, p, x, y):
        """Het plaatje als 3D-doos met schaduw naast een lijst, in een vak van KANT bij KANT."""
        if doos.np is None:
            return self.zet_plaat(p, x, y, KANT)
        s, (b, h), (px, py) = self.plaat(p, ("doos", "kant", False)), doos.maat("dkant"), doos.plek("dkant")
        x, y = round(x + (KANT - b) / 2), round(y + (KANT - h) / 2)
        sch, sx, sy = doos.schaduw("kant")
        self.s.blit(sch, (x + sx - px, y + sy - py), special_flags=pygame.BLEND_RGB_MULT)
        if s:
            self.s.blit(s, (x, y))

    def tegels3d(self, iconen, x, y, stap, maat, kleur):
        """De rij blokken onderaan start: een keer gemaakt en bewaard."""
        n = ("tegels", kleur)
        if n not in self._iconen:
            px, py = doos.plek("rij") if doos.np else (0, y)
            s = pygame.Surface(doos.maat("rij") if doos.np else (B, maat), pygame.SRCALPHA, 32).convert_alpha()
            if doos.np:
                s.fill(kleur)
            for i, naam in enumerate(iconen):
                if not doos.np:
                    s.fill(kleur, (x + i * stap - px, y - py, maat, maat))
                s.blit(self.glad_icoon(naam, 30, op(kleur)), (x + i * stap + 11 - px, y + 11 - py))
            self._iconen[n] = (doos.belicht(s, "rij") if doos.np else s), px, py
        s, px, py = self._iconen[n]
        self.s.blit(s, (px, py))

    def tegel3d(self, i, naam, x, y, maat, kleur):
        """De gekozen tegel: groter en omhoog."""
        if doos.np is None:
            self.blok(x, y, maat, maat, kleur)
            return self.icoon(naam, x + 11, y + 11, maat - 22, op(kleur))
        n = ("tegel", i, kleur)
        if n not in self._iconen:
            px, py = doos.plek(f"op{i}")
            s = pygame.Surface(doos.maat(f"op{i}"), pygame.SRCALPHA, 32).convert_alpha()
            s.fill(kleur)
            s.blit(self.glad_icoon(naam, maat - 22, op(kleur)), (x + 11 - px, y + 11 - py))
            self._iconen[n] = doos.belicht(s, f"op{i}")
        self.s.blit(self._iconen[n], doos.plek(f"op{i}"))

    @property
    def laadt(self):
        """Is er nog een plaatje onderweg?"""
        return bool(self._wil or self._bezig)

    def wacht_platen(self, tijd=20):
        with self._slot:
            return self._slot.wait_for(lambda: not self._wil and not self._bezig, tijd)

    def _werk(self):
        while True:
            with self._slot:
                self._bezig = 0
                self._slot.notify_all()
                while not self._wil:
                    self._slot.wait()
                sl = self._wil.pop()         # het nieuwste eerst: dat heb je nu in beeld
                self._bezig = 1
            try:
                s, k = self._maak(sl)
            except Exception as fout:        # een plaatje mag nooit de schil stoppen
                print("plaatje:", sl[0], repr(fout), flush=True)
                self._mis.add(sl)
                continue
            self._kleuren[sl[:4]] = k
            self._platen[sl] = s
            self._bytes += s.get_width() * s.get_height() * 4
            while self._bytes > MAX_GEHEUGEN and len(self._platen) > 12:
                try:
                    oud = self._platen.pop(next(iter(self._platen)))
                except (StopIteration, KeyError, RuntimeError):
                    break
                self._bytes -= oud.get_width() * oud.get_height() * 4
            self.vers += 1

    def _maak(self, sl):
        naam, pad, kleur, figuur, inkt, kaal, maat = sl
        if isinstance(maat, tuple):          # 3D: ("bron", maat, ster) = het plaatje met de ster erop, ("doos", stand, ster) = de gladde doos
            soort, wat, ster = maat
            m = wat if soort == "bron" else HOES * 2 if wat == 0 else HOES
            s, k = self._maak(sl[:-1] + (m,))
            if ster:
                s = s.copy()
                v = round(m * 0.17)
                s.fill(WIT, (m - v, 0, v, v))
                s.blit(_glad(round(v * 0.72), ICONEN["ster"], (222, 120, 0)), (m - round(v * 0.86), round(v * 0.14)))
            return (s if soort == "bron" else doos.mooi(s, k, wat)), k
        foto = None
        if pad:
            try:
                st = os.stat(pad)
                wie = f"{pad}|{st.st_mtime_ns}|{st.st_size}|{maat}"
                foto = self._uit_cache(wie, lambda: self._foto(pad, maat))
            except Exception as fout:
                print("foto:", pad, repr(fout), flush=True)
        if foto:
            return foto, self._hoofdkleur(foto) or self._vlakkleur(sl)
        wie = f"hoes{HOES_VERSIE}|{naam}|{kleur}|{figuur}|{inkt}|{kaal}|{maat}"
        return self._uit_cache(wie, lambda: self._hoes(naam, kleur, figuur, maat, inkt, kaal)), self._vlakkleur(sl)

    def _uit_cache(self, wie, maak):
        pad = os.path.join(CACHE, hashlib.sha1(wie.encode("utf-8", "replace")).hexdigest()[:24] + ".png")
        try:
            return pygame.image.load(pad).convert()
        except (OSError, pygame.error):
            pass
        s = maak().convert()
        try:
            os.makedirs(CACHE, exist_ok=True)
            pygame.image.save(s, pad + ".nieuw.png")
            os.replace(pad + ".nieuw.png", pad)
            namen = os.listdir(CACHE)
            if len(namen) > MAX_CACHE:       # de oudste honderd weg
                for n in sorted((os.path.join(CACHE, n) for n in namen), key=os.path.getmtime)[:100]:
                    os.remove(n)
        except (OSError, pygame.error) as fout:              # volle kaart: dan maar zonder bewaren
            print("cache:", fout, flush=True)
        return s

    @staticmethod
    def _foto(pad, maat):
        s = pygame.image.load(pad)
        b, h = s.get_size()
        z = min(b, h)
        plat = pygame.Surface((z, z), 0, 32)
        plat.fill((20, 20, 24))
        plat.blit(s, (0, 0), ((b - z) // 2, (h - z) // 6, z, z))       # een staande kaft (600 bij 800): bovenin zit vaak de naam
        if z < maat and z < 256:             # kleine schermfoto van een oud spel: eerst heel aantal keer groter, dan pas glad op maat
            f = -(-maat // z)
            plat = pygame.transform.scale(plat, (z * f, z * f))
        return pygame.transform.smoothscale(plat, (maat, maat))

    @staticmethod
    def _hoofdkleur(s):
        """De sterkste kleur van een foto, voor het vlak eromheen. None als er geen kleur in zit."""
        k = pygame.transform.smoothscale(s, (16, 16))
        bak = {}
        for y in range(16):
            for x in range(16):
                r, g, b, _ = k.get_at((x, y))
                hoog, laag = max(r, g, b), min(r, g, b)
                w = 1 + (hoog - laag) / 12 + (0 if 40 < hoog < 245 else -0.8)
                q = bak.setdefault((r // 52, g // 52, b // 52), [0, 0, 0, 0])
                for i, c in enumerate((r * w, g * w, b * w, w)):
                    q[i] += c
        r, g, b, w = max(bak.values(), key=lambda q: q[3])
        h, l, v = colorsys.rgb_to_hsv(r / w / 255, g / w / 255, b / w / 255)
        if l <= 0.12:                        # zwart-wit: een wit of grijs scherm is niet leuk om naar te kijken
            return None
        l, v = max(l, 0.58), min(0.92, max(v, 0.45))      # flets wordt fris
        return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(h, l, v))

    def _hoes(self, naam, kleur, figuur, maat, inkt=None, kaal=False):
        g = maat * 3
        s = pygame.Surface((g, g), 0, 32)
        if figuur in ICONEN:                 # egaal vlak met een groot icoon
            k = kleur or hoes_kleuren(naam)[0]
            s.fill(k)
            s = pygame.transform.smoothscale(s, (maat, maat))
            i = round(maat * 0.5)
            s.blit(_glad(i, ICONEN[figuur], inkt or op(k)), ((maat - i) // 2, (maat - i) // 2))
            return s
        if figuur in FIGUREN:
            vlak, vorm, accent = FIGUUR_KLEUR[figuur]
            FIGUREN[figuur](s, g, vlak, vorm, accent)
        else:
            vlak, vorm, accent = hoes_kleuren(naam, kleur)
            _motief(s, g, _getal(naam) // 97 % 10, vlak, vorm, accent, random.Random(_getal(naam)))
        s = pygame.transform.smoothscale(s, (maat, maat))
        if maat >= 120 and not kaal:                      # de naam op een effen strook onderaan
            lm, x = max(18, round(maat * 0.105)), round(maat * 0.07)
            with self._letter_slot:
                f = self.letter(lm, True, los=True)
                rs, nu = [], ""
                for w in schoon(f, naam).split():
                    if nu and f.size(nu + " " + w)[0] > maat - 2 * x:
                        rs.append(nu)
                        nu = w
                    else:
                        nu = (nu + " " + w).strip()
                rs.append(nu)
                if len(rs) > 2:
                    rs = [rs[0], rs[1] + "…"]
                for i, r in enumerate(rs):
                    while len(r) > 1 and f.size(r)[0] > maat - 2 * x:
                        r = r.rstrip("…")[:-1].rstrip() + "…"
                    rs[i] = r
                rh = round(lm * 1.22)
                strook = len(rs) * rh + round(lm * 0.7)
                s.fill(ZWART, (0, maat - strook, maat, strook))
                for i, r in enumerate(rs):
                    p = f.render(r, True, WIT)
                    s.blit(p, (x, round(maat - strook + lm * 0.35 + i * rh + rh / 2 - (f.get_ascent() - 0.35 * lm))))
        return s

    # --- onderdelen
    def balk(self, titel, kleur, klok="", wifi=None, accu=False):
        k, x = op(kleur), B - RAND
        if klok:
            x -= self.tekst(klok, x, 0, 20, k, True, "rechts", hoog=56) + 14
        if wifi is not None:
            x -= 26
            self.icoon("wifi" if wifi else "geen_wifi", x, 15, 26, k)
            x -= 14
        if accu:
            x -= 30
            self.icoon("accu", x, 13, 30, k)
            x -= 14
        self.tekst(titel, RAND, 0, 34, k, True, breed=x - RAND - 8, hoog=56)

    def hulp(self, wat, kleur):
        v = donker(kleur, 0.34)
        k, x, y = op(v), RAND, HULP_Y
        self.blok(0, y, B, H - y, v)
        for knop, woord in wat:
            if not woord:
                continue
            if knop in ("<>", "^v", "+"):
                pijlen = {"<>": ("links", "rechts"), "^v": ("op", "neer"), "+": ("links", "op", "neer", "rechts")}[knop]
                b = len(pijlen) * 15
                if x + b + 8 + self.breedte(woord, 18) > B - 10:
                    break
                for i, p in enumerate(pijlen):
                    self.icoon(p, x + i * 15, y + 11, 14, k)
            else:
                t = {"select": "Select", "start": "Start", "home": "Home"}.get(knop, knop.upper())
                b = max(24, self.breedte(t, 18, True) + 12)
                if x + b + 8 + self.breedte(woord, 18) > B - 10:
                    break
                self.blok(x, y + 6, b, 24, k)
                self.tekst(t, x + b / 2, y + 6, 18, v, True, "midden", hoog=24)
            x += b + 8
            x += self.tekst(woord, x, y, 18, k, hoog=36) + 20

    def rij(self, x, y, b, h, tekst, kleur, gekozen, rechts="", icoon=None, vet=False):
        k = op(kleur)
        if gekozen:
            self.blok(x, y, b, h, Ui.accent)
            k = op(Ui.accent)
        rb = 0
        if rechts:
            rb = min(self.breedte(rechts, 20), b * 0.5) + 14
            self.tekst(rechts, x + b - 12, y, 20, k, lijn="rechts", breed=b * 0.5, hoog=h)
        ib = 0
        if icoon:
            self.icoon(icoon, x + 12, y + (h - 20) // 2, 20, k)
            ib = 30
        self.tekst(tekst, x + 12 + ib, y, 24, k, vet or gekozen, breed=b - 24 - rb - ib, hoog=h)

    def schuif(self, x, y, h, van, zie, totaal, kleur):
        if totaal > zie:
            lang = max(20, h * zie / totaal)
            v = donker(kleur, 0.3)
            self.blok(x, y, 4, h, v)
            self.blok(x, y + (h - lang) * van / (totaal - zie), 4, lang, Ui.accent)

    def voortgang(self, x, y, b, deel, kleur, h=24):
        v = donker(kleur, 0.4)
        self.blok(x, y, b, h, v)
        self.blok(x + 4, y + 4, (b - 8) * max(0, min(1, deel)), h - 8, Ui.accent)

    def bezig(self, x, y, tel, kleur):
        for i in range(3):
            aan = i == tel % 3
            self.blok(x + i * 34, y, 26, 26, Ui.accent if aan else meng(kleur, WIT, 0.2))

    def melding(self, t, kleur):
        self.blok(0, HULP_Y - 44, B, 44, Ui.accent)
        self.tekst(t, RAND, HULP_Y - 44, 22, op(Ui.accent), True, breed=B - 2 * RAND, hoog=44)

    def staat(self, icoon, kop, tekst, kleur, tel=None, x=RAND, y=96, breed=B - 2 * RAND):
        k = op(kleur)
        if tel is not None:
            self.bezig(x, y + 30, tel, kleur)
        elif icoon:
            self.icoon(icoon, x, y, 72, k)
        y = self.lap(kop, x, y + 92, breed, 30, k, 2, True) + 6
        return self.lap(tekst, x, y, breed, 22, k, 5) if tekst else y

    def knop(self, knop, woord, x, y, b, h, kleur):
        k = op(kleur)
        self.blok(x, y, b, h, k)
        self.blok(x + 12, y + (h - 34) // 2, 34, 34, kleur)
        self.tekst(knop.upper(), x + 29, y + (h - 34) // 2, 24, k, True, "midden", hoog=34)
        self.tekst(woord, x + 60, y, 24, kleur, True, breed=b - 70, hoog=h)
