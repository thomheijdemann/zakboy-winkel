"""De 3D van de schil: spelldoosjes, tegels en een vloer met echt licht, zonder videochip.

Het licht is vooraf op de pc gerenderd (bouw/licht/render.py in Blender, daarna bouw/licht/pak.py) en staat in licht.npz. Hier hoeft
alleen nog: het juiste punt van het plaatje opzoeken, keer het licht, plus de glans. Zolang iets schuift doet snel() dat; ligt het stil,
dan maakt het plaatjesdraadje van ui.py een gladde versie met mooi(), die bewaard blijft. Zonder numpy of licht.npz blijft alles plat (np is None).

De wereld (zelfde maten in render.py): de camera kijkt langs z, op afstand F is alles even groot als op het scherm.
"""
import math
import os
import threading

import pygame

ZIJ, F = 200, 560                           # maat van een doos, afstand van de camera
CX, CY = 320, 152                           # waar de camera recht naar kijkt
STAPPEN = 8                                 # zoveel standen tussen het midden en opzij
MIDDEN, OPZIJ = 14, 50                      # graden gedraaid
np = _bron = None
_l, _slot, _plat = {}, threading.RLock(), {}


def lees_licht():
    """Het bestand vast in het geheugen, nog zonder scherm (zakboy.py doet dit tijdens de intro)."""
    global _bron
    if _bron is None:
        import numpy
        with numpy.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "licht.npz")) as z:
            _bron = {k: z[k] for k in z.files}
    return _bron


def laad():
    """Het licht klaarzetten: wat je meteen ziet nu, de rest in een draadje."""
    global np
    if np is not None:
        return
    try:
        import numpy
        lees_licht()["leeg"]
    except Exception as fout:
        print("geen 3D:", repr(fout), flush=True)
        return
    np = numpy

    def rest():
        for i in range(-STAPPEN, STAPPEN + 1):
            _doos(i)
            schaduw(i)
        for i in range(10):
            _licht(f"op{i}")
    threading.Thread(target=rest, daemon=True).start()


def stand(t):
    """t = plek in de rij (0 = gekozen, -1 = links ernaast): (x, z, hoek)."""
    s = max(-1.0, min(1.0, t))
    hoek = MIDDEN + (-OPZIJ - MIDDEN) * s if s > 0 else MIDDEN + (OPZIJ - MIDDEN) * -s
    return s * 182 + (t - s) * 104, F + 20 + abs(s) * 130, math.radians(hoek)


def _een(naam, maak):
    with _slot:
        if naam not in _l:
            _l[naam] = maak()
        return _l[naam]


def _vel(grijs, alfa=None):
    """Een grijs beeld als Surface, om mee te vermenigvuldigen of op te tellen."""
    h, b = grijs.shape
    p = np.empty((h, b, 4), np.uint8)
    p[..., :3] = grijs[..., None]
    p[..., 3] = 255 if alfa is None else alfa
    s = pygame.image.frombuffer(p.tobytes(), (b, h), "RGBA")
    return s.convert() if alfa is None else s.convert_alpha()


def _licht(naam):
    """(licht met dekking, glans, x, y)"""
    return _een(naam, lambda: (_vel(_bron[naam + "_D"], _bron[naam + "_a"]), _vel(_bron[naam + "_P"]), *(int(c) for c in _bron[naam + "_plek"])))


def _doos(wat):
    """De kaart van een stand: (u, v, is het plaatje) op dubbele maat."""
    def maak():
        u, v = _bron[f"d{wat}_u"], _bron[f"d{wat}_v"]
        return u, v, u != 65535, {}
    _licht(f"d{wat}")
    return _een(f"kaart{wat}", maak)


def _nummers(wat, m, q):
    """Voor elk punt het nummer in _punten(). q = 2: dubbele maat (niet bewaard)."""
    u, v, dek, bak = _doos(wat)
    if q == 1 and m in bak:
        return bak[m]
    s = slice(None, None, 3 - q)
    uit = np.where(dek[s, s], (v[s, s].astype(np.intp) * m >> 10) * m + (u[s, s].astype(np.intp) * m >> 10), m * m)
    if q == 1:
        bak[m] = uit
    return uit


def _punten(plaat, kleur):
    m = plaat.get_width()
    uit = np.empty(m * m + 1, np.uint32)
    uit[:-1] = np.frombuffer(pygame.image.tostring(plaat, "BGRA"), np.uint32)
    f, naar = (0.35, 0) if max(kleur) > 70 else (0.2, 255)      # de doos zelf: donkerder dan het plaatje, een zwarte juist lichter
    r, g, b = (round(c + (naar - c) * f) for c in kleur)
    uit[-1] = 255 << 24 | r << 16 | g << 8 | b
    return uit


def belicht(s, naam):
    """Zet het licht van `naam` op een Surface met alfa van dezelfde maat."""
    d, p, _, _ = _licht(naam)
    s.blit(d, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    s.blit(p, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    return s


def plek(naam):
    return _licht(naam)[2:]


def maat(naam):
    return _licht(naam)[0].get_size()


def snel(plaat, kleur, wat):
    """Een doos voor tijdens het schuiven."""
    p = _plat.pop(id(plaat), None)
    if p is None or p[0] is not plaat:
        p = plaat, _punten(plaat, kleur)
        while len(_plat) > 9:
            _plat.pop(next(iter(_plat)))
    _plat[id(plaat)] = p
    s = pygame.image.frombuffer(np.take(p[1], _nummers(wat, plaat.get_width(), 1), mode="clip"), maat(f"d{wat}"), "BGRA")
    return belicht(s, f"d{wat}")


def mooi(plaat, kleur, wat):
    """Dezelfde doos, vier punten per punt. Voor als hij stilstaat."""
    b, h = maat(f"d{wat}")
    g = np.take(_punten(plaat, kleur), _nummers(wat, plaat.get_width(), 2), mode="clip")
    s = pygame.transform.smoothscale(pygame.image.frombuffer(g, (b * 2, h * 2), "BGRA"), (b, h)).convert_alpha()
    return belicht(s, f"d{wat}")


def schaduw(wat):
    """(Surface om mee te vermenigvuldigen, x, y)"""
    return _een(f"S{wat}", lambda: (_vel(_bron[f"d{wat}_S"]), *(int(c) for c in _bron[f"d{wat}_Splek"])))


def vloer(wat="vloer"):
    """"vloer" = met de schaduw van de tegels, "leeg" = zonder."""
    return _een(wat, lambda: _vel(_bron[wat]))
