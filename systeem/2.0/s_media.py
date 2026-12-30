"""YouTube en Muziek. De muziek zelf speelt in zakboy.py (os.speel, os.pauzeer, os.buur_nummer): daardoor hoor je hem in het hele menu."""
import os
import random
import threading

import pygame

import nummer
import youtube
from basis import B, HIER, HULP_Y, KANT, KLEUR, Lijst, PYTHON, RAND, Scherm, op, zoek_muziek
from s_instel import Typ, Wifi
from ui import Ui

BROWSER = os.path.join(HIER, "browser.py")
CACHE = os.path.join(os.environ.get("ZAKBOY_CACHE") or os.path.expanduser("~/.cache/zakboy"), "youtube")
_info = {}                                   # pad -> wat nummer.info zei


def tijd(s):
    s = int(s)
    return f"{s // 3600}:{s // 60 % 60:02}:{s % 60:02}" if s >= 3600 else f"{s // 60}:{s % 60:02}"


class Kijker:
    """Zoekt in een draad uit wat er bij een nummer of filmpje hoort: alleen voor waar je op staat, het nieuwste eerst."""
    def __init__(self, werk):
        self.werk, self.wil, self.slot, self.loopt = werk, None, threading.Lock(), False

    def vraag(self, wat):
        with self.slot:
            self.wil = wat
            if self.loopt:
                return
            self.loopt = True
        threading.Thread(target=self._lus, daemon=True).start()

    def _lus(self):
        while True:
            with self.slot:
                wat, self.wil = self.wil, None
                if wat is None:
                    self.loopt = False
                    return
            try:
                self.werk(wat)
            except Exception as fout:        # geen plaatje is geen ramp
                print("kijker:", repr(fout), flush=True)


def weet(pad):
    """Wat we van een nummer weten; voor hij uitgezocht is alleen de naam van het bestand."""
    return _info.get(pad) or dict(titel=os.path.splitext(os.path.basename(pad))[0].replace("_", " "), wie="", duur=0, plaat=None)


def _zoek_uit(pad):
    if pad not in _info:
        if len(_info) > 500:
            _info.clear()
        _info[pad] = nummer.info(pad)


KIJK_MUZIEK = Kijker(_zoek_uit)


# --- muziek ------------------------------------------------------------------
class Muziek(Lijst):
    titel, kleur, leeg_icoon = "Muziek", KLEUR["muziek"], "muziek"
    leeg = "Nog geen muziek\nHaal in de winkel de app Muziek sturen, of zet mp3's op de kaart in de map muziek."

    def __init__(self, os_):
        super().__init__(os_)
        self.weet = 0                        # telt op als er iets bekend wordt: dan tekent hij opnieuw
        self.n = next((i for i, r in enumerate(self.rijen) if r[1] == os_.nummer), 0)

    @property
    def hulp(self):
        if not self.rijen:
            return [("a", "Naar de winkel"), ("b", "Terug")]
        nu = self.os.nummer
        return [("a", "Open" if nu == self.rij[1] else "Speel"), ("x", ("Verder" if self.os.pauze else "Pauze") if nu else ""), ("y", "Door elkaar"), ("b", "Terug")]

    def maak(self):
        return [(os.path.splitext(os.path.basename(p))[0].replace("_", " "), p) for p in zoek_muziek()]

    def icoon(self, rij):
        return ("pauze" if self.os.pauze else "geluid") if self.os.nummer == rij[1] else "muziek"

    def kant(self, rij):
        i = weet(rij[1])
        if rij[1] not in _info:
            KIJK_MUZIEK.vraag(rij[1])
        nu = "" if self.os.nummer != rij[1] else "Pauze" if self.os.pauze else "Speelt nu"
        return dict(plaat=dict(naam=rij[0], pad=i["plaat"]), kop=i["titel"], tekst="\n".join(t for t in (i["wie"], tijd(i["duur"]) if i["duur"] else "", nu) if t))

    def tik(self, dt, knoppen):
        super().tik(dt, knoppen)
        self.weet = len(_info)

    def toets(self, k):
        if not self.rijen and k in ("a", "start"):
            return self.os.haal_app("muziek-sturen")
        if k == "x":
            self.os.pauzeer()
        elif k == "y" and self.rijen:
            r = [p for _, p in self.rijen]
            random.shuffle(r)
            self.os.speel(r[0], r)
            self.os.duw(Speler(self.os))
        else:
            super().toets(k)

    def kies(self, rij):
        if self.os.nummer != rij[1]:
            self.os.speel(rij[1], [r[1] for r in self.rijen])
        if self.os.nummer == rij[1]:         # anders is het bestand stuk en staat er al een bericht
            self.os.duw(Speler(self.os))


class Speler(Scherm):
    """Het nummer dat nu speelt. B = terug; de muziek speelt gewoon door in het menu."""
    titel, kleur = "Speelt nu", KLEUR["muziek"]

    def __init__(self, os_):
        super().__init__(os_)
        self.sec, self.weet = 0, 0

    @property
    def hulp(self):
        return [("a", "Verder" if self.os.pauze else "Pauze"), ("<>", "Ander nummer"), ("^v", "Geluid"), ("y", "Stop"), ("b", "Terug")]

    def tik(self, dt, knoppen):
        super().tik(dt, knoppen)
        if self.os.stapel[-1] is not self:
            return
        if not self.os.nummer:               # de rij is op, of dit bestand speelt niet
            return self.os.terug()
        if self.os.nummer not in _info:
            KIJK_MUZIEK.vraag(self.os.nummer)
        self.sec, self.weet = max(0, pygame.mixer.music.get_pos()) // 1000, len(_info)

    def toets(self, k):
        o = self.os
        if k in ("a", "start"):
            o.pauzeer()
        elif k in ("links", "rechts", "l", "r"):
            p = o.buur_nummer(1 if k in ("rechts", "r") else -1)
            if k in ("links", "l") and (self.sec > 3 or not p):      # eerst naar het begin van dit nummer
                p = o.nummer
            if p:
                o.speel(p, o.rij_muziek)
        elif k in ("op", "neer"):
            o.volume(o.inst["volume"] + (10 if k == "op" else -10), bewaar=False)
        elif k == "y":
            o.speel(None)
            o.terug()
        elif k == "b":
            o.inst.bewaar()
            o.terug()

    def teken(self, u):
        o = self.os
        pad = o.nummer
        k = self.balk(u, "Pauze" if o.pauze else None)
        if not pad:
            return
        i, w = weet(pad), op(k)
        u.zet_kant(dict(naam=os.path.splitext(os.path.basename(pad))[0].replace("_", " "), pad=i["plaat"], kaal=True), RAND, 74)
        x, b = RAND + KANT + 26, B - 2 * RAND - KANT - 26
        y = u.lap(i["titel"], x, 78, b, 30, w, 3, True) + 4
        if i["wie"]:
            y = u.lap(i["wie"], x, y, b, 22, w, 1)
        if pad in o.rij_muziek and len(o.rij_muziek) > 1:
            u.tekst(f"{o.rij_muziek.index(pad) + 1} van {len(o.rij_muziek)}", x, 262, 20, w)
        # hoe ver hij is
        if i["duur"]:
            u.voortgang(RAND, 312, B - 2 * RAND, self.sec / i["duur"], k, 24)
            u.tekst(tijd(i["duur"]), B - RAND, 342, 22, w, lijn="rechts")
        u.tekst(tijd(self.sec), RAND, 342, 22, w, True)
        volgende = o.buur_nummer(1)
        if volgende:
            u.tekst("Hierna:", RAND, 384, 20, w)
            u.tekst(weet(volgende)["titel"], RAND + 84, 384, 20, w, True, breed=B - 2 * RAND - 84 - 150)
        u.icoon("geluid", B - RAND - 100, 384, 24, w)
        u.tekst(f"{o.inst['volume']}%", B - RAND, 384, 20, w, lijn="rechts")


# --- YouTube --------------------------------------------------------------------
def plaatje_film(wie):
    return os.path.join(CACHE, "".join(c for c in wie if c.isalnum() or c in "-_")[:20] + ".jpg")


def _haal_plaatje(wie):
    """Het plaatje van een filmpje, zoals YouTube het zelf in de lijst laat zien. Alleen voor waar je op staat."""
    doel = plaatje_film(wie)
    if os.path.exists(doel):
        return
    ruw = youtube.plaatje(wie)
    os.makedirs(CACHE, exist_ok=True)
    namen = sorted((os.path.join(CACHE, n) for n in os.listdir(CACHE)), key=os.path.getmtime)
    for n in namen[:max(0, len(namen) - 120)]:
        os.remove(n)
    with open(doel + ".nieuw", "wb") as f:
        f.write(ruw)
    os.replace(doel + ".nieuw", doel)


class YouTube(Lijst):
    """Een lichte zoeklijst; alleen het filmpje zelf komt in de speler van YouTube."""
    titel, kleur, leeg_icoon, thuis = "YouTube", KLEUR["youtube"], "youtube", True
    nog = None                               # waarop je kunt drukken na een fout: "opnieuw" of ""

    def __init__(self, os_):
        self.klaar, self.gevraagd = 0, set()
        self.kijker = Kijker(self._plaatje)
        super().__init__(os_)

    def _plaatje(self, wie):
        try:
            _haal_plaatje(wie)
        finally:
            self.klaar += 1                  # opnieuw tekenen

    @property
    def hulp(self):
        if not self.rijen:
            return [("a", "Nog een keer" if self.nog else ""), ("x", "" if self.wakker else "Ander woord"), ("y", "Wifi" if self.nog else ""), ("b", "Terug")]
        return [("a", "Kies" if self.thuis else "Kijk"), ("x", "Zoeken"), ("y", "Haal weg" if self.rij[1] == "eerder" else ""), ("b", "Terug")]

    def maak(self):
        return [("Zoeken", "zoek"), ("Korte filmpjes", "kort")] + [(t, "eerder") for t in self.os.inst["gezocht"]]

    def icoon(self, rij):
        return {"zoek": "zoeken", "kort": "neer", "eerder": "klok"}.get(rij[1]) if len(rij) == 2 else None

    def rechts_van(self, rij):
        return rij[2] if len(rij) == 4 else ""

    def kant(self, rij):
        if len(rij) == 2:
            t = {"zoek": "Typ waar je een filmpje over wilt zien.", "kort": "Korte filmpjes onder elkaar.", "eerder": "Dit zocht je eerder."}[rij[1]]
            return dict(plaat=dict(naam=rij[0], kleur=Ui.accent, figuur=self.icoon(rij)), tekst=t)
        pad = plaatje_film(rij[1])
        if not os.path.exists(pad):
            if rij[1] not in self.gevraagd:
                self.gevraagd.add(rij[1])
                self.kijker.vraag(rij[1])
            pad = None
        return dict(plaat=dict(naam=rij[0], pad=pad), kop=rij[0], tekst=f"{rij[3]}\n{'Nu live' if rij[2] == 'LIVE' else rij[2]}")

    def teken_kant(self, u, kant, k, x=400):
        """Een titel van een filmpje is lang: drie regels, dan nog wie het maakte."""
        u.zet_kant(dict(kant["plaat"], kaal=True), x, 62)
        y = 62 + KANT + 10
        if kant.get("kop"):
            y = u.lap(kant["kop"], x, y, KANT, 20, op(k), 3, True) + 2
        u.lap_past(kant["tekst"], x, y, KANT, HULP_Y - 8 - y, op(k))

    def toets(self, k):
        if k == "x" and not self.wakker:
            self.os.duw(Typ(self.os, "Zoeken op YouTube", self.zoek, self.kleur, eerder=self.os.inst["gezocht"]))
        elif k == "y":
            r = self.rij
            if not r and self.nog:
                self.os.duw(Wifi(self.os))
            elif r and r[1] == "eerder" and len(r) == 2:
                i = self.os.inst
                i["gezocht"] = [g for g in i["gezocht"] if g != r[0]]
                if isinstance(i.get("woorden"), list):
                    i["woorden"] = [w for w in i["woorden"] if w != r[0]]
                i.bewaar()
                self.rijen = self.maak()
        elif k in ("a", "start") and not self.rijen:
            if self.nog:
                self.zoek(self.nog)
        elif k == "b" and not self.thuis:
            self.n, self.van, self.thuis, self.wakker, self.titel, self.nog = 0, 0, True, False, YouTube.titel, None
            self.rijen = self.maak()
        else:
            super().toets(k)

    def kies(self, rij):
        if len(rij) == 4:
            self.os.open_app([PYTHON, BROWSER, "--speel", rij[1]], rij[0])
        elif rij[1] == "zoek":
            self.toets("x")
        elif rij[1] == "kort":
            self.os.duw(Korte(self.os))
        else:
            self.zoek(rij[0])

    def zoek(self, t):
        i = self.os.inst
        i["gezocht"] = ([t] + [g for g in i["gezocht"] if g != t])[:6]
        i.bewaar()
        self.n, self.van, self.rijen, self.thuis, self.leeg, self.wakker, self.titel, self.nog = 0, 0, [], False, f"Zoeken\n{t[:40]}", True, t, None
        self.beurt = beurt = object()

        def werk():
            nog = None
            try:
                r, fout = youtube.zoek(t), "Niets gevonden\nProbeer een ander woord."
            except youtube.Anders:
                r, fout, nog = [], "YouTube geeft geen lijst\nProbeer het straks nog eens.", t
            except Exception as f:                       # geen wifi, trage verbinding, andere pagina
                print("youtube:", f, flush=True)
                r, fout, nog = [], "Zoeken lukt niet\nHeb je wifi? Druk op Y om te kijken.", t
            if self.beurt is beurt and not self.thuis:
                self.leeg, self.nog, self.wakker, self.rijen = fout, nog, False, r
        threading.Thread(target=werk, daemon=True).start()


class Korte(Lijst):
    """Korte filmpjes onder elkaar: omlaag is de volgende."""
    titel, kleur = "Korte filmpjes", KLEUR["youtube"]
    hulp = [("a", "Start"), ("b", "Terug")]
    SOORTEN = ["Grappig", "Dieren", "Minecraft", "Roblox", "Games", "Voetbal", "Auto's", "Lego", "Muziek", "Trucs en proefjes"]

    def maak(self):
        return [("Zelf typen", "zelf")] + [(t, "soort") for t in self.SOORTEN]

    def icoon(self, rij):
        return "toetsen" if rij[1] == "zelf" else None

    def kant(self, rij):
        return dict(plaat=dict(naam=rij[0], kleur=Ui.accent, figuur="toetsen") if rij[1] == "zelf" else dict(naam=rij[0]),
                    kop="Zo werkt het", tekst="Omlaag is de volgende.\nA is pauze.\nB is terug.")

    def kies(self, rij):
        if rij[1] == "zelf":
            self.os.duw(Typ(self.os, "Filmpjes over", self.start, self.kleur))
        else:
            self.start(rij[0])

    def start(self, t):
        self.os.open_app([PYTHON, BROWSER, "--scrol", t], t)
