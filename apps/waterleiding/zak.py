"""Gedeeld door de 100 kleine ZAKBOY-apps: titelscherm, pauze, score, geluid, vonken, lijstjes en typen.

Een app is een klasse App(Zak) met begin(), stap(dt, nieuw) en teken(d). nieuw = net ingedrukte knoppen, self.vast = ingehouden.
Spel (spel=True): Start = pauze, in de pauze stopt B. Hulpje (spel=False): B stopt, tenzij terug() True geeft.
"""
import array
import json
import math
import os
import random
import signal
import sys
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame
from app import App as _Basis
from teken import Doek, ZWART, WIT, GRIJS
from toetsen import Bord

ROOD, GROEN, BLAUW, GEEL, ORANJE = (226, 62, 56), (64, 180, 90), (58, 118, 220), (248, 206, 50), (240, 140, 40)
PAARS, ROZE, CYAAN, BRUIN, DONKER, LICHT = (140, 84, 208), (240, 120, 170), (60, 190, 200), (140, 92, 54), (40, 42, 52), (190, 194, 204)
KLEUREN = [ROOD, BLAUW, GROEN, GEEL, PAARS, ORANJE, CYAAN, ROZE, BRUIN, LICHT]
RICHT = {"op": (0, -1), "neer": (0, 1), "links": (-1, 0), "rechts": (1, 0)}
THUIS = os.path.expanduser("~/.config/zakboy/apps")
DATA = os.environ.get("ZAKBOY_DATA", "/zakboy")
rnd, kies = random.random, random.choice


def klem(v, a, b):
    return a if v < a else b if v > b else v


def raakt(ax, ay, bx, by, r):
    return (ax - bx) ** 2 + (ay - by) ** 2 < r * r


def meng(a, b, t):
    return tuple(int(p + (q - p) * t) for p, q in zip(a, b))


def tijd(s):
    s = int(s)
    return f"{s // 3600}:{s // 60 % 60:02}:{s % 60:02}" if s >= 3600 else f"{s // 60}:{s % 60:02}"


class D(Doek):
    """Doek met ronde en schuine vormen, in dezelfde 320x240-maten."""

    def p(self, x, y):
        return round(self.ox + x * self.f), round(self.oy + y * self.f)

    def rond(self, x, y, r, k, w=0):
        pygame.draw.circle(self.s, k, self.p(x, y), max(1, round(r * self.f)), round(w * self.f))

    def lijn(self, x1, y1, x2, y2, k, w=1):
        pygame.draw.line(self.s, k, self.p(x1, y1), self.p(x2, y2), max(1, round(w * self.f)))

    def vorm(self, punten, k, w=0):
        pygame.draw.polygon(self.s, k, [self.p(*q) for q in punten], round(w * self.f))

    def rand(self, x, y, b, h, k, w=2):
        self.blok(x, y, b, w, k); self.blok(x, y + h - w, b, w, k); self.blok(x, y, w, h, k); self.blok(x + b - w, y, w, h, k)

    def mid(self, t, y, maat=12, k=WIT, kop=False, x=160):
        self.tekst(t, x, y, maat, k, kop, "midden")

    def lap(self, t, x, y, maat, breed, k=WIT, stap=None, lijn="links"):
        for r in self.regels(t, maat, breed):
            self.tekst(r, x, y, maat, k, lijn=lijn)
            y += stap or maat * 1.45
        return y

    def waas(self, sterk=150):
        w = pygame.Surface(self.s.get_size())
        w.set_alpha(sterk)
        self.s.blit(w, (0, 0))


class Geluid:
    """Piepjes uit code. Lukt het geluid niet, dan speelt de app gewoon stil verder."""
    HZ = 22050

    def __init__(self):
        self.kast = {}
        try:
            pygame.mixer.init(self.HZ, -16, 1, 512)
            pygame.mixer.set_num_channels(8)
            self.goed = True
        except pygame.error:
            self.goed = False

    def maak(self, hz, duur, soort, naar):
        n, fase, a = int(self.HZ * duur), 0.0, array.array("h")
        ruis = 0.0
        for i in range(n):
            t = i / n
            fase += (hz + (naar - hz) * t) / self.HZ
            if soort == "blok":
                v = 0.5 if fase % 1 < 0.5 else -0.5
            elif soort == "ruis":
                if i % max(1, int(self.HZ / max(200, hz + (naar - hz) * t) / 2)) == 0:
                    ruis = random.uniform(-0.8, 0.8)
                v = ruis
            elif soort == "snaar":
                v = (math.sin(fase * 6.2832) + 0.4 * math.sin(fase * 12.566) + 0.2 * math.sin(fase * 18.85)) * 0.6 * (1 - t)
            else:
                v = math.sin(fase * 6.2832)
            a.append(int(v * min(1, i / 60) * (1 - t) * 11000))
        s = pygame.mixer.Sound(buffer=a.tobytes())
        return s

    def __call__(self, hz=440, duur=0.08, soort="blok", naar=None):
        if not self.goed:
            return
        k = (int(hz), duur, soort, int(naar or hz))
        if k not in self.kast:
            if len(self.kast) > 80:
                self.kast.clear()
            self.kast[k] = self.maak(k[0], duur, soort, k[3])
        self.kast[k].play()


class Zak(_Basis):
    id, naam, kleur, uitleg, knop = "app", "APP", BLAUW, "", ""
    spel, laag, standen, eenheid = True, False, (), ""

    def __init__(self, beelden=30):
        super().__init__(beelden)
        self.doek = D(self.beeld)
        self.piep = Geluid()
        self.pad_data = os.path.join(THUIS, self.id + ".json")
        self.data = {}
        try:
            with open(self.pad_data, encoding="utf-8") as f:
                r = json.load(f)
            self.data = r if isinstance(r, dict) else {}
        except (OSError, ValueError):
            pass
        self.stand = klem(self.data.get("_stand", 0), 0, max(0, len(self.standen) - 1))
        self.typt, self.score, self.vonken, self.klok_af, self.record, self.gewonnen, self.eind = None, 0, [], 0, False, False, ""
        self.houd = set()
        self.begin()
        self.modus = "titel" if self.spel else "spel"

    # --- wat een app zelf invult
    def begin(self):
        pass

    def stap(self, dt, nieuw):
        pass

    def teken(self, d):
        d.vul(ZWART)

    def terug(self):
        return False

    def bij_stop(self):
        pass

    # --- hulp voor apps
    @property
    def vast(self):
        return self.houd

    @property
    def dx(self):
        return ("rechts" in self.houd) - ("links" in self.houd)

    @property
    def dy(self):
        return ("neer" in self.houd) - ("op" in self.houd)

    @property
    def beste(self):
        return self.data.get(f"_beste{self.stand}" if self.standen else "_beste")

    def af(self, tekst="AF", win=False):
        if self.modus != "spel":
            return
        self.modus, self.eind, self.gewonnen, self.klok_af, self.record = "af", tekst, win, 0, False
        if self.score is not None and (self.score > 0 or self.laag) and (win or not self.laag):
            b = self.beste
            if b is None or (self.score < b if self.laag else self.score > b):
                self.data[f"_beste{self.stand}" if self.standen else "_beste"] = self.score
                self.record = b is not None
        self.bewaar()
        if win:
            for i, h in enumerate((523, 659, 784)):
                self.piep(h, 0.16 + i * 0.1, "sinus")
        else:
            self.piep(300, 0.4, "blok", 80)

    def bewaar(self):
        try:
            os.makedirs(THUIS, exist_ok=True)
            with open(self.pad_data + ".nieuw", "w", encoding="utf-8") as f:
                json.dump(self.data, f)
                f.flush()
                os.fsync(f.fileno())
            os.replace(self.pad_data + ".nieuw", self.pad_data)
        except (OSError, TypeError, ValueError) as fout:
            print("bewaren lukt niet:", fout, flush=True)

    def boem(self, x, y, k, n=12, kracht=70, val=0):
        for _ in range(min(n, 160 - len(self.vonken))):
            h, v = rnd() * 6.283, (0.3 + rnd()) * kracht
            self.vonken.append([x, y, math.cos(h) * v, math.sin(h) * v, 0.3 + rnd() * 0.4, k, val])

    def teken_vonken(self, d, cx=0, cy=0):
        for v in self.vonken:
            d.blok(v[0] - cx - 1, v[1] - cy - 1, 3, 3, v[5])

    def kop(self, d, links="", rechts="", midden=""):
        d.blok(0, 0, 320, 18, DONKER)
        d.tekst(str(links), 6, 2, 11)
        d.tekst(str(rechts), 314, 2, 11, lijn="rechts")
        if midden:
            d.mid(str(midden), 2, 11)

    def balk(self, d, titel=None, hulp=""):
        d.vul(ZWART)
        d.blok(0, 0, 320, 26, self.kleur)
        d.tekst(titel or self.naam, 8, 2, 16, WIT, True)
        d.tekst(hulp, 8, 226, 9, GRIJS)

    def loop(self, k, cur, b, h):
        if k in RICHT:
            cur[0], cur[1] = (cur[0] + RICHT[k][0]) % b, (cur[1] + RICHT[k][1]) % h
            return True

    def rijen(self, d, rijen, n, y=32, hoog=22, aantal=8):
        """Een lijstje; rijen zijn teksten of (tekst, rechts). Geeft niets terug, tekent alleen."""
        van = klem(n - aantal // 2, 0, max(0, len(rijen) - aantal))
        for i, r in enumerate(rijen[van:van + aantal]):
            t, re = r if isinstance(r, tuple) else (r, "")
            op, yy = i + van == n, y + i * hoog
            if op:
                d.blok(0, yy, 320, hoog - 1, WIT)
            b = d.breedte(str(re), 11) + 10 if re != "" else 0
            d.tekst(d.knip(str(t), 12, 300 - b), 10, yy + hoog / 2 - 8, 12, ZWART if op else WIT)
            d.tekst(str(re), 310, yy + hoog / 2 - 7, 11, ZWART if op else LICHT, lijn="rechts")

    def typ(self, vraag, klaar, begin=""):
        self.typt = [vraag, klaar, begin, Bord()]

    # --- de lus
    def _typ_stap(self, nieuw):
        for k in nieuw:
            if not self.typt:
                return
            _, klaar, t, bord = self.typt
            if k in RICHT:
                bord.beweeg(k)
            elif k == "a" and len(t) < 120:
                self.typt[2] = t + bord.teken
            elif k == "y":
                self.typt[2] = t + " "
            elif k == "b":
                self.typt[2] = t[:-1]
            elif k == "x":
                bord.wissel()
            elif k == "select":
                self.typt = None
            elif k == "start":
                self.typt = None
                if t.strip():
                    klaar(t.strip())

    def tik(self, dt, nieuw, vast=()):
        self.houd = set(vast)
        self.vonken = [v for v in self.vonken if v[4] > 0]
        for v in self.vonken:
            v[0] += v[2] * dt; v[1] += v[3] * dt; v[3] += v[6] * dt; v[4] -= dt
        if self.typt:
            return self._typ_stap(nieuw)
        if self.modus == "titel":
            for k in nieuw:
                if k in ("a", "start"):
                    self.data["_stand"] = self.stand
                    self.score, self.vonken, self.modus = 0, [], "spel"
                    self.begin()
                    self.piep(660, 0.1, "sinus", 880)
                    return
                if k == "b":
                    return self.stop()
                if self.standen and k in ("links", "rechts"):
                    self.stand = (self.stand + (1 if k == "rechts" else -1)) % len(self.standen)
        elif self.modus == "pauze":
            if "b" in nieuw:
                self.stop()
            elif "a" in nieuw or "start" in nieuw:
                self.modus = "spel"
        elif self.modus == "af":
            self.klok_af += dt
            if self.klok_af > 0.6:
                if "a" in nieuw or "start" in nieuw:
                    self.score, self.vonken, self.modus = 0, [], "spel"
                    self.begin()
                elif "b" in nieuw:
                    self.modus = "titel"
        elif self.spel and "start" in nieuw:
            self.modus = "pauze"
        elif not self.spel and "b" in nieuw:
            if not self.terug():
                self.stop()
        else:
            self.stap(dt, nieuw)

    def beeld_nu(self):
        d = self.doek
        if self.typt:
            return self._typ_beeld(d)
        self.teken(d)
        if self.modus == "titel":
            d.waas(120)
            d.blok(0, 212, 320, 28, ZWART)
            y = 28
            d.blok(20, y, 280, 38, self.kleur)
            maat = 24
            while maat > 12 and d.breedte(self.naam, maat, True) > 268:
                maat -= 2
            d.mid(self.naam, y + 18 - maat * 0.62, maat, WIT, True)
            d.blok(20, y + 38, 280, 146, ZWART)
            y = d.lap(self.uitleg, 160, y + 46, 11, 264, WIT, 15, "midden")
            y = d.lap(self.knop, 160, max(y + 5, 134), 10, 264, LICHT, 13, "midden")
            if self.standen:
                d.mid(f"<  {self.standen[self.stand]}  >", 172, 13, GEEL)
            if self.beste is not None:
                d.mid(f"Beste: {self.beste}{self.eenheid}", 194, 10, GRIJS)
            d.mid("A = spelen     B = terug", 217, 11)
        elif self.modus == "pauze":
            d.waas(120)
            d.blok(60, 80, 200, 80, self.kleur)
            d.mid("PAUZE", 86, 24, WIT, True)
            d.mid("A = verder    B = stoppen", 128, 11)
        elif self.modus == "af" and self.klok_af > 0.35:
            d.blok(40, 72, 240, 96, WIT)
            d.blok(40, 72, 240, 34, GROEN if self.gewonnen else self.kleur)
            maat = 20
            while maat > 10 and d.breedte(self.eind, maat, True) > 228:
                maat -= 2
            d.mid(self.eind, 89 - maat * 0.62, maat, WIT, True)
            if self.score is not None:
                b = f"   Beste {self.beste}{self.eenheid}" if self.beste is not None else ""
                d.mid(f"Score {self.score}{self.eenheid}{b}" if self.score or not self.laag else b.strip(), 114, 12, ZWART)
            if self.record:
                d.mid("Nieuw record!", 130, 11, ROOD)
            d.mid("A = opnieuw    B = titel", 147, 11, GRIJS)

    def _typ_beeld(self, d):
        vraag, _, t, bord = self.typt
        self.balk(d, d.knip(vraag, 16, 300, True), "A typ  B wis  Y spatie  X tekens  Start klaar  Select stop")
        d.blok(8, 34, 304, 28, WIT)
        while d.breedte(t, 14) > 290:
            t = t[1:]
        d.tekst(t + "_", 14, 39, 14, ZWART)
        for r, rij in enumerate(bord.rijen):
            for k, c in enumerate(rij):
                op = (r, k) == (bord.r, bord.k)
                d.blok(10 + k * 30, 74 + r * 36, 29, 35, WIT if op else (44, 44, 50))
                d.tekst(c, 24.5 + k * 30, 80 + r * 36, 15, ZWART if op else WIT, lijn="midden")

    def lus(self):
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))      # home-knop: eerst bewaren, dan weg
        try:
            while self.open:
                nieuw = self.knoppen()
                if not isinstance(self.doek, D):
                    self.doek = D(self.beeld)
                self.tik(self.dt, nieuw, super().vast)
                if self.open:
                    self.beeld_nu()
                    self.toon()
        finally:
            self.bij_stop()
            self.bewaar()


def start(klasse, **gegevens):
    for k, v in gegevens.items():
        setattr(klasse, k, v)
    if "--los" in sys.argv:         # de proef maakt hem zelf
        return
    klasse(getattr(klasse, "fps", 30)).lus()
