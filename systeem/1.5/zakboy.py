#!/usr/bin/env python3
"""ZAKBOY OS: de schil. Alles wat je op het scherm ziet buiten de emulators en de browser.

Op de pc:  python zakboy.py --proef   (pijltjes, Z=A, X=B, A=X, S=Y, Enter=Start, Shift=Select, H=home)
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame
from knoppen import Knoppen
from spelletjes import ALLE
from teken import Doek, ZWART, WIT, GRIJS
from toetsen import Bord
import reserve
import winkel
import youtube

HIER = os.path.dirname(os.path.abspath(__file__))
PROEF = "--proef" in sys.argv
DATA = os.environ.get("ZAKBOY_DATA", "/zakboy")
THUIS = os.path.expanduser("~/.config/zakboy")
BEWAAR = os.path.join(THUIS, "instellingen.json")
VERSIE = "1.5"

CORES = "/usr/lib/aarch64-linux-gnu/libretro"
SYSTEMEN = {
    "gb": ("GB", "gambatte", (".gb",), (130, 160, 60)),
    "gbc": ("GBC", "gambatte", (".gbc",), (150, 80, 200)),
    "gba": ("GBA", "mgba", (".gba",), (80, 90, 210)),
    "nes": ("NES", "nestopia", (".nes",), (210, 60, 60)),
    "snes": ("SNES", "snes9x", (".sfc", ".smc"), (120, 120, 140)),
}
APPS = [
    ("spellen", "Spellen", (214, 58, 54)),
    ("browser", "Browser", (32, 104, 196)),
    ("youtube", "YouTube", (112, 62, 178)),
    ("apps", "Apps", (18, 128, 138)),
    ("muziek", "Muziek", (226, 138, 24)),
    ("zoeken", "Zoeken", (196, 66, 120)),
    ("instellingen", "Instellingen", (40, 136, 84)),
    ("uit", "Uitzetten", (66, 66, 74)),
]


VERDER_KLEUR = (24, 150, 120)          # het scherm "Verder spelen", helemaal vooraan
KLEUR = {a[0]: a[2] for a in APPS}
UIT_KLEUR = (66, 66, 74)


def _meng(k, doel, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(k, doel))


# Instellingen > Kleuren: elke app-kleur krijgt een andere (Origineel = zoals hij was)
THEMAS = {
    "Origineel": lambda i, k: k,
    "Nacht": lambda i, k: _meng(k, (8, 10, 22), 0.62),
    "Snoep": lambda i, k: _meng(k, (255, 255, 255), 0.38),
    "Neon": lambda i, k: [(255, 40, 140), (0, 170, 255), (160, 60, 255), (0, 200, 170), (255, 120, 0), (90, 220, 60), (80, 80, 110)][i % 7],
    "Bos": lambda i, k: [(46, 110, 60), (70, 130, 90), (96, 120, 54), (34, 96, 84), (150, 110, 50), (80, 140, 70), (60, 70, 60)][i % 7],
    "Grijs": lambda i, k: (lambda g: (g, g, g + 6))(round(sum(k) / 3 * 0.75)),
}
PATRONEN = ["effen", "strepen", "stippen", "ruitjes", "verloop"]


def zet_thema(naam):
    f = THEMAS.get(naam, THEMAS["Origineel"])
    kaart = {}
    for i, (_, _, k) in enumerate(APPS):
        kaart[k] = tuple(f(i, k))
    kaart[VERDER_KLEUR] = tuple(f(3, VERDER_KLEUR))
    Doek.kleurmap = {} if naam == "Origineel" else kaart


def patroon(d, x, kleur, soort):
    """Een rustig patroon over een app-scherm (Instellingen > Patroon)."""
    k = Doek.kleurmap.get(tuple(kleur), kleur)
    donker = tuple(max(0, round(c * 0.86)) for c in k)
    if soort == "strepen":
        for y in range(0, 240, 24):
            d.blok(x, y + 12, 320, 8, donker)
    elif soort == "stippen":
        for y in range(10, 240, 22):
            for xx in range(10 + (y // 22 % 2) * 11, 320, 22):
                d.blok(x + xx, y, 4, 4, donker)
    elif soort == "ruitjes":
        for y in range(0, 240, 20):
            for xx in range((y // 20 % 2) * 20, 320, 40):
                d.blok(x + xx, y, 20, 20, donker)
    elif soort == "verloop":
        for i in range(12):
            d.blok(x, 120 + i * 10, 320, 10, tuple(max(0, round(c * (1 - i * 0.025))) for c in k))
THEMA = os.path.join(HIER, "thema.ogg")


def lees(pad, anders="?"):
    try:
        with open(pad) as f:
            return f.read().strip("\0\n ")
    except OSError:
        return anders


def draai(opdracht, wacht=20):
    """Voert een opdracht uit en geeft (gelukt, tekst)."""
    try:
        p = subprocess.run(opdracht, capture_output=True, text=True, timeout=wacht)
        return p.returncode == 0, (p.stdout + p.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as fout:
        return False, str(fout)


def schrijf_veilig(pad, tekst):
    """Eerst ernaast schrijven, dan omwisselen: stroom eraf halverwege maakt niets stuk."""
    os.makedirs(os.path.dirname(pad), exist_ok=True)
    with open(pad + ".nieuw", "w", encoding="utf-8") as f:
        f.write(tekst)
        f.flush()
        os.fsync(f.fileno())
    os.replace(pad + ".nieuw", pad)


class Instellingen(dict):
    def __init__(self):
        super().__init__(volume=70, draai=None, scores={}, menumuziek=True, gezocht=[], thema="Origineel", patroon="effen", klok=True, laatst=None, fav=[])
        try:
            with open(BEWAAR, encoding="utf-8") as f:
                self.update(json.load(f))
        except (OSError, ValueError):
            pass

    def bewaar(self):
        try:
            schrijf_veilig(BEWAAR, json.dumps(self))
        except OSError as fout:          # volle of kapotte kaart: gewoon doorspelen
            print("bewaren lukt niet:", fout, flush=True)


def zoek_spellen():
    uit = []
    wortel = os.path.join(DATA, "spellen")
    for map_, _, namen in os.walk(wortel):
        deel = os.path.relpath(map_, wortel).split(os.sep)[0].lower()
        for n in namen:
            stam, ext = os.path.splitext(n)
            ext = ext.lower()
            if n.startswith("."):
                continue
            s = next((k for k, v in SYSTEMEN.items() if ext in v[2]), None)
            if ext == ".zip" and deel in SYSTEMEN:
                s = deel
            if s:
                uit.append((re.sub(r"\s*[\(\[].*?[\)\]]", "", stam).replace("_", " ").strip() or stam, s, os.path.join(map_, n)))
    return sorted(uit, key=lambda x: x[0].lower())


def zoek_muziek():
    uit = []
    for map_, _, namen in os.walk(os.path.join(DATA, "muziek")):
        uit += [os.path.join(map_, n) for n in namen if n.lower().endswith((".mp3", ".ogg", ".wav", ".flac")) and n[0] != "."]
    return sorted(uit, key=str.lower)


class Scherm:
    """Een laag in het menu. toets() krijgt de knoppen, teken() tekent."""
    kleur, titel, hulp = (40, 40, 46), "", "A kies   B terug"

    def __init__(self, os_):
        self.os = os_

    def toets(self, k):
        if k == "b":
            self.os.terug()

    def tik(self, dt, knoppen):
        for k in knoppen:
            if self.os.stapel[-1] is not self:
                break
            self.toets(k)

    def balk(self, d):
        d.vul(ZWART)
        d.blok(0, 0, 320, 26, self.kleur)
        d.tekst(self.titel, 8, 2, 16, WIT, True)
        d.tekst(time.strftime("%H:%M") if self.os.toon_klok else "", 312, 5, 11, WIT, lijn="rechts")
        d.tekst(self.hulp, 8, 224, 9, GRIJS)


class Start(Scherm):
    """Elke app is een heel scherm in zijn eigen kleur; links en rechts schuift ze voorbij. Helemaal vooraan: verder spelen."""

    def __init__(self, os_):
        super().__init__(os_)
        self.n, self.plek = 0, 0.0
        self.had = os_.verder

    @property
    def tegels(self):
        v = self.os.verder
        return ([("verder", "Verder spelen", VERDER_KLEUR)] if v else []) + APPS

    def bij(self):
        """Komt "Verder" erbij of gaat hij weg, dan blijf je op dezelfde tegel staan."""
        v = self.os.verder
        if bool(v) != bool(self.had):
            self.n = max(0, self.n + (1 if v else -1))
            self.plek = self.n
        self.had = v

    def toets(self, k):
        t = self.tegels
        if k in ("links", "l"):
            self.n = max(0, self.n - 1)
        elif k in ("rechts", "r"):
            self.n = min(len(t) - 1, self.n + 1)
        elif k in ("a", "start"):
            naam = t[self.n][0]
            if naam == "verder":
                self.os.speel_verder()
            elif naam == "browser":
                self.os.open_app(["/usr/bin/python3", os.path.join(HIER, "browser.py")], "Browser")
            else:
                self.os.duw({"spellen": Spellen, "youtube": YouTube, "apps": Apps, "muziek": Muziek, "zoeken": Zoek, "instellingen": Instel, "uit": Uit}[naam](self.os))

    def tik(self, dt, knoppen):
        self.bij()
        super().tik(dt, knoppen)
        weg = self.n - self.plek
        self.plek = self.n if abs(weg) < 0.003 else self.plek + weg * min(1, dt * 24)

    @property
    def beweegt(self):
        return self.plek != self.n

    def teken(self, d):
        t = self.tegels
        for i, (icoon, naam, kleur) in enumerate(t):
            x = (i - self.plek) * 320
            if abs(x) >= 320:
                continue
            d.blok(x, 0, 320, 240, kleur)
            patroon(d, x, kleur, self.os.inst.get("patroon", "effen"))
            d.icoon(icoon, x + 100, 38, 10, WIT)
            d.tekst(naam, x + 160, 168, 24, WIT, True, "midden")
            if icoon == "verder":
                d.tekst(d.knip(self.os.verder["naam"], 13, 290), x + 160, 198, 12, WIT, lijn="midden")
        for i in range(len(t)):
            d.blok(160 - len(t) * 7 + i * 14, 219, 8, 8, WIT if i == self.n else ZWART)
        if self.os.toon_klok:
            d.tekst(time.strftime("%H:%M"), 312, 6, 12, WIT, lijn="rechts")


class Lijst(Scherm):
    leeg = ""

    def __init__(self, os_):
        super().__init__(os_)
        self.n, self.van = 0, 0
        self.rijen = self.maak()

    def maak(self):
        return []

    def kies(self, rij):
        pass

    def toets(self, k):
        if k in ("op", "neer", "l", "r") and self.rijen:
            stap = {"op": -1, "neer": 1, "l": -7, "r": 7}[k]
            doel = self.n + stap
            self.n = doel % len(self.rijen) if abs(stap) == 1 else max(0, min(len(self.rijen) - 1, doel))
        elif k in ("a", "start") and self.rijen:
            self.kies(self.rijen[self.n])
        else:
            super().toets(k)

    def rechts_van(self, rij):
        return "", None

    def sleutel(self, rij):
        """Waaraan een favoriet te herkennen is; None = kan geen favoriet zijn."""

    def ster(self):
        """Y: ster erop of eraf. Favorieten staan bovenaan."""
        wie = self.sleutel(self.rijen[self.n]) if self.rijen else None
        if not wie:
            return
        fav = self.os.inst["fav"]
        fav.remove(wie) if wie in fav else fav.append(wie)
        self.os.inst.bewaar()
        self.rijen = self.maak()
        self.n = next((i for i, r in enumerate(self.rijen) if self.sleutel(r) == wie), 0)

    def fav_eerst(self, rijen):
        return sorted(rijen, key=lambda r: self.sleutel(r) not in self.os.inst["fav"])

    def teken(self, d):
        self.balk(d)
        if not self.rijen:
            for i, r in enumerate(self.leeg.split("\n")):
                d.tekst(r, 160, 84 + i * 18, 11, WIT, lijn="midden")
            return
        self.n = min(self.n, len(self.rijen) - 1)
        self.van = max(min(self.van, self.n), self.n - 6, 0)
        for i, rij in enumerate(self.rijen[self.van:self.van + 7]):
            y, op = 31 + i * 27, i + self.van == self.n
            if op:
                d.blok(0, y, 320, 26, WIT)
            label, kleur = self.rechts_van(rij)
            b = d.breedte(label, 10) + 12 if label else 0
            if label:
                if kleur:
                    d.blok(312 - b, y + 5, b, 16, kleur)
                d.tekst(label, 306, y + 7, 10, WIT if kleur or not op else ZWART, lijn="rechts")
            x = 10
            if self.os.inst["fav"] and self.sleutel(rij) in self.os.inst["fav"]:
                d.ster(17, y + 13, 7, (230, 150, 20) if op else (250, 205, 60))
                x = 28
            d.tekst(d.knip(rij[0], 13, 300 - x - b), x, y + 5, 13, ZWART if op else WIT)
        if len(self.rijen) > 7:
            d.blok(317, 31 + 189 * self.van / len(self.rijen), 3, 189 * 7 / len(self.rijen), self.kleur)


class Spellen(Lijst):
    titel, kleur = "Spellen", APPS[0][2]
    hulp = "A speel   Y ster (staat dan vooraan)   B terug"

    def maak(self):
        return self.fav_eerst([(s.naam, "eigen", s) for s in ALLE] + zoek_spellen())

    def sleutel(self, rij):
        return "eigen:" + rij[0] if rij[1] == "eigen" else "spel:" + os.path.relpath(rij[2], DATA).replace(os.sep, "/")

    def rechts_van(self, rij):
        return ("ZAKBOY", self.kleur) if rij[1] == "eigen" else (SYSTEMEN[rij[1]][0], SYSTEMEN[rij[1]][3])

    def toets(self, k):
        if k == "y":
            self.ster()
        else:
            super().toets(k)

    def kies(self, rij):
        naam, s, wat = rij
        if s == "eigen":
            self.os.zet_laatst({"soort": "eigen", "naam": naam})
            return self.os.duw(SpelScherm(self.os, wat))
        spel = {"soort": "spel", "naam": naam, "systeem": s, "pad": os.path.relpath(wat, DATA).replace(os.sep, "/")}
        if self.os.stand_van(spel, "auto") or self.os.stand_van(spel):
            self.os.duw(SnelMenu(self.os, spel, bezig=False))      # je was al bezig: verder of opnieuw?
        else:
            self.os.start_spel(spel)


class SnelMenu(Lijst):
    """Home tijdens een spel. RetroArch bewaart bij het stoppen precies waar je was (.state.auto); opslaan is daar een kopie van
    maken op de plek van Select + X (.state). Zo hoeft er niets over het spel heen getekend te worden."""
    kleur, hulp = APPS[0][2], "A kies   links/rechts geluid   B naar het menu"

    def __init__(self, os_, spel, bezig=True):
        self.spel, self.bezig = spel, bezig
        self.titel = spel["naam"][:22]
        super().__init__(os_)

    def maak(self):
        r = []
        if self.os.stand_van(self.spel, "auto"):
            r.append(("Verder spelen", "verder"))
            if self.bezig:
                r.append(("Opslaan", "op"))
        if self.os.stand_van(self.spel):
            r.append(("Laden wat je opsloeg", "laad"))
        return r + [("Geluid", "volume"), ("Opnieuw beginnen", "nieuw"), ("Stoppen" if self.bezig else "Terug", "stop")]

    def rechts_van(self, rij):
        return {"volume": f"{self.os.inst['volume']}%", "op": getattr(self, "melding", "")}.get(rij[1], ""), None

    def toets(self, k):
        if k in ("links", "rechts"):
            self.os.volume(self.os.inst["volume"] + (10 if k == "rechts" else -10))
        else:
            super().toets(k)

    def kies(self, rij):
        wat = rij[1]
        if wat == "volume":
            return
        if wat == "op":
            self.melding = "bewaard!" if self.os.kopieer_stand(self.spel, "auto", "") else "lukt niet"
            self.rijen = self.maak()
            return
        if wat == "laad" and not self.os.kopieer_stand(self.spel, "", "auto"):
            return self.os.duw(Bericht(self.os, "Laden", "Dat lukte niet.\nIs de kaart vol?"))
        self.os.terug()
        if wat != "stop":
            self.os.start_spel(self.spel, verder=wat != "nieuw")


class SpelScherm(Scherm):
    beweegt = True

    def __init__(self, os_, soort):
        super().__init__(os_)
        self.spel = soort(os_.inst["scores"])

    def tik(self, dt, knoppen):
        if "b" in knoppen:
            self.os.inst.bewaar()
            return self.os.terug()
        if not self.spel.klaar:
            self.spel.stap(dt, knoppen, self.os.vast)
            if self.spel.klaar:
                self.os.inst.bewaar()
        elif "a" in knoppen:
            self.spel.begin()

    def teken(self, d):
        self.spel.beeld(d, self.os.vast)


class Muziek(Lijst):
    titel, kleur = "Muziek", KLEUR["muziek"]
    hulp = "A speel / stop   B terug"
    leeg = "Nog geen muziek.\nZet mp3's op de kaart in\nZAKBOY > muziek"

    def maak(self):
        return [(os.path.splitext(os.path.basename(p))[0], p) for p in zoek_muziek()]

    def kies(self, rij):
        self.os.speel(None if self.os.nummer == rij[1] else rij[1], [r[1] for r in self.rijen])

    def rechts_van(self, rij):
        return ("SPEELT", self.kleur) if self.os.nummer == rij[1] else ("", None)


class YouTube(Lijst):
    """Een lichte zoeklijst; alleen het filmpje zelf komt in de speler van YouTube."""
    titel, kleur = "YouTube", KLEUR["youtube"]
    hulp = "A kies   X zoeken   B terug"

    def maak(self):
        self.thuis = True
        return [("Zoeken...", "zoek"), ("Korte filmpjes scrollen", "kort")] + [(t, "eerder") for t in self.os.inst["gezocht"]]

    def rechts_van(self, rij):
        return (rij[2], None) if len(rij) == 4 else ("", None)

    def toets(self, k):
        if k == "x":
            self.os.duw(Typ(self.os, "Zoeken op YouTube", self.zoek))
        elif k == "b" and not self.thuis:
            self.n, self.van, self.rijen = 0, 0, self.maak()
        else:
            super().toets(k)

    def kies(self, rij):
        if len(rij) == 4:
            self.os.open_app(["/usr/bin/python3", os.path.join(HIER, "browser.py"), "--speel", rij[1]], rij[0])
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
        self.n, self.van, self.rijen, self.thuis, self.leeg = 0, 0, [], False, f"Zoeken naar\n{t[:30]}..."
        self.beurt = beurt = object()

        def werk():
            try:
                r, fout = youtube.zoek(t), "Niets gevonden."
            except youtube.Anders:
                r, fout = [], "YouTube geeft nu geen zoeklijst.\nProbeer het zo nog eens."
            except Exception as f:                       # geen wifi, trage verbinding, andere pagina
                print("youtube:", f, flush=True)
                r, fout = [], "Zoeken lukt niet.\nHeb je wifi? (Instellingen)"
            if self.beurt is beurt and not self.thuis:
                self.leeg, self.rijen = fout, r
        threading.Thread(target=werk, daemon=True).start()


class Korte(Lijst):
    """Korte filmpjes onder elkaar: omlaag is de volgende."""
    titel, kleur = "Scrollen", KLEUR["youtube"]
    hulp = "A start. Daarna: neer = volgende, A pauze, B terug"
    SOORTEN = ["Grappig", "Dieren", "Minecraft", "Roblox", "Games", "Voetbal", "Auto's", "Lego", "Muziek", "Trucs en proefjes"]

    def maak(self):
        return [("Zelf kiezen...", "zelf")] + [(t, "soort") for t in self.SOORTEN]

    def kies(self, rij):
        if rij[1] == "zelf":
            self.os.duw(Typ(self.os, "Filmpjes over...", self.start))
        else:
            self.start(rij[0])

    def start(self, t):
        self.os.open_app(["/usr/bin/python3", os.path.join(HIER, "browser.py"), "--scrol", t], t)


def groep_van(a):
    """De soort van een app in de winkel: Puzzel, Actie, Handig..."""
    g = a.get("groep")
    return g[:16] if isinstance(g, str) and g else "Retro" if a["soort"] == "spel" else "Online" if a["soort"] == "site" else "Overig"


def blader(lijst, k):
    """Links en rechts: de volgende soort."""
    s = lijst.soorten
    lijst.soort = s[(s.index(lijst.soort) + (1 if k == "rechts" else -1)) % len(s)]
    lijst.n, lijst.van, lijst.rijen = 0, 0, lijst.maak()


class Apps(Lijst):
    """Wat je uit de winkel hebt, met de winkel zelf bovenaan."""
    titel, kleur, aantal = "Apps", KLEUR["apps"], -1
    hulp = "A open   Y ster   X weg   < > soort   B terug"

    def maak(self):
        a = self.os.winkel.apps()
        self.soorten = ["Alles"] + sorted({groep_van(q) for q in a})
        self.soort = getattr(self, "soort", "Alles") if getattr(self, "soort", "Alles") in self.soorten else "Alles"
        self.titel = "Apps" if self.soort == "Alles" else "Apps: " + self.soort
        return [("App store", None)] + self.fav_eerst([(q["naam"], q) for q in a if self.soort in ("Alles", groep_van(q))])

    def sleutel(self, rij):
        return "app:" + rij[1]["id"] if rij[1] else None

    def rechts_van(self, rij):
        return ("ONLINE", self.kleur) if not rij[1] else ("PROEF", (190, 110, 20)) if rij[1].get("proef") else ("", None)

    def tik(self, dt, knoppen):
        if self.aantal != len(self.os.winkel.apps()):      # iets gehaald of weggegooid in de winkel
            self.rijen = self.maak()
            self.aantal = len(self.os.winkel.apps())
        super().tik(dt, knoppen)

    def toets(self, k):
        rij = self.rijen[min(self.n, len(self.rijen) - 1)]
        if k == "x" and rij[1]:
            self.os.duw(AppScherm(self.os, rij[1], weg=True))       # meteen de vraag: weggooien?
        elif k == "y":
            self.ster()
        elif k in ("links", "rechts"):
            blader(self, k)
        else:
            super().toets(k)

    def kies(self, rij):
        if rij[1]:
            self.os.start_winkel_app(rij[1])
        else:
            self.os.duw(Store(self.os))


class Store(Lijst):
    titel, kleur = "App store", KLEUR["apps"]
    hulp = "A bekijk   < > soort   Y alles van deze soort   X opnieuw"
    SOORT = {"python": ("APP", (18, 128, 138)), "site": ("SITE", (32, 104, 196))}

    def __init__(self, os_):
        super().__init__(os_)
        self.laad()

    def maak(self):
        w = self.os.winkel
        self.soorten = ["Alles"] + sorted({groep_van(a) for a in w.lijst})
        self.soort = getattr(self, "soort", "Alles") if getattr(self, "soort", "Alles") in self.soorten else "Alles"
        self.titel = f"< {'Store' if self.soort == 'Alles' else self.soort} >"
        return sorted(((a["naam"], a) for a in w.lijst if self.soort in ("Alles", groep_van(a))),
                      key=lambda r: (w.stand(r[1]) != "update", r[1]["soort"] == "spel", r[0].lower()))

    def laad(self):
        self.leeg, self.hulp = "Winkel openen...", Store.hulp

        def werk():
            try:
                self.os.winkel.ververs()
                self.leeg = "De winkel is nog leeg."
            except Exception as fout:
                print("winkel:", fout, flush=True)
                self.leeg = "De winkel is niet te bereiken.\nHeb je wifi? (Instellingen)"
                self.hulp = "Geen verbinding: dit is de vorige lijst.   X opnieuw"
            self.rijen = self.maak()
        threading.Thread(target=werk, daemon=True).start()

    def rechts_van(self, rij):
        a, stand = rij[1], self.os.winkel.stand(rij[1])
        if stand != "nieuw":
            return ("BIJWERKEN", (190, 110, 20)) if stand == "update" else ("HEB JE", (40, 136, 84))
        if a.get("proef"):
            return "PROEF", (190, 110, 20)
        return (SYSTEMEN[a["systeem"]][0], SYSTEMEN[a["systeem"]][3]) if a["soort"] == "spel" else self.SOORT[a["soort"]]

    def toets(self, k):
        if k == "x":
            self.laad()
        elif k in ("links", "rechts"):
            blader(self, k)
        elif k == "y" and self.rijen:
            nodig = [r[1] for r in self.rijen if self.os.winkel.stand(r[1]) != "heb" and not r[1].get("proef")]
            self.os.duw(HaalAlles(self.os, self.soort, nodig) if nodig else Bericht(self.os, self.soort, "Je hebt ze allemaal al!"))
        else:
            super().toets(k)

    def kies(self, rij):
        self.os.duw(AppScherm(self.os, rij[1]))


class HaalAlles(Scherm):
    """Een hele soort in een keer halen, een voor een. Stoppen kan altijd: wat er al is blijft."""
    kleur, beweegt = KLEUR["apps"], True

    def __init__(self, os_, soort, apps):
        super().__init__(os_)
        self.titel, self.apps, self.i, self.deel, self.stand, self.fouten = soort[:20], apps, 0, 0.0, "vraag", 0

    @property
    def hulp(self):
        return {"vraag": "A alles halen   B terug", "bezig": "B stoppen", "klaar": "A goed"}[self.stand]

    def toets(self, k):
        if k == "a" and self.stand == "vraag":
            self.stand = "bezig"
            threading.Thread(target=self.werk, daemon=True).start()
        elif k == "b" and self.stand == "bezig":
            self.stand = "klaar"
        elif k in "ab" and self.stand != "bezig":
            self.os.terug()

    def werk(self):
        for i, a in enumerate(self.apps):
            if self.stand != "bezig":
                return
            self.i, self.deel = i, 0.0
            try:
                self.os.winkel.haal(a, lambda d: setattr(self, "deel", d))
            except Exception as fout:
                print("winkel:", a["id"], fout, flush=True)
                self.fouten += 1
                if self.fouten >= 3:
                    break
        else:
            self.i = len(self.apps)
        self.stand = "klaar"

    def teken(self, d):
        self.balk(d)
        n, w = len(self.apps), self.os.winkel
        if self.stand == "vraag":
            mb = sum(w.maat(a) for a in self.apps) / 1e6
            r = [f"{n} apps in een keer halen?", f"Samen {mb:.1f} MB.".replace(".", ",", 1), "Je kan ze los weer weggooien."]
        elif self.stand == "bezig":
            r = [f"{self.i + 1} van {n}", self.apps[self.i]["naam"], "Niet uitzetten!"]
            d.blok(10, 150, 300, 14, (44, 44, 50))
            d.blok(10, 150, 300 * min(1, (self.i + self.deel) / n), 14, WIT)
        else:
            r = [f"Klaar: {sum(w.stand(a) == 'heb' for a in self.apps)} van {n} apps staan erop.", "Niet alles lukte. Heb je wifi?" if self.fouten else "Je vindt ze bij Apps en Spellen."]
        for i, t in enumerate(r):
            d.tekst(d.knip(t, 13, 300), 10, 50 + i * 26, 13)


class Zoek(Lijst):
    """Een woord typen: spellen, apps, muziek en de winkel in een lijst."""
    titel, kleur = "Zoeken", KLEUR["zoeken"]
    hulp, leeg = "A open   X ander woord   B terug", "Druk op X en typ een paar letters"

    def __init__(self, os_):
        self.woord = ""
        super().__init__(os_)

    def tik(self, dt, knoppen):
        if not self.woord and not getattr(self, "gevraagd", False):
            self.gevraagd = True
            return self.os.duw(Typ(self.os, "Wat zoek je?", self.vind))
        super().tik(dt, knoppen)

    def vind(self, t):
        self.woord, self.n, self.van = t.strip().lower(), 0, 0
        self.rijen, self.leeg = self.maak(), f"Niets gevonden met\n{t[:28]}"
        self.titel = "Zoek: " + t[:14]

    def maak(self):
        if not self.woord:
            return []
        w, s = self.os.winkel, Spellen(self.os)
        r = [(q[0], "spel", q) for q in s.rijen] + [(a["naam"], "app", a) for a in w.apps()]
        r += [(os.path.splitext(os.path.basename(p))[0], "muziek", p) for p in zoek_muziek()]
        r += [(a["naam"], "store", a) for a in w.lijst if w.stand(a) == "nieuw"]
        r = [q for q in r if self.woord in q[0].lower() or q[1] in ("app", "store") and self.woord in (groep_van(q[2]) + " " + q[2].get("uitleg", "")).lower()]
        return sorted(r, key=lambda q: (not q[0].lower().startswith(self.woord), self.woord not in q[0].lower()))

    def rechts_van(self, rij):
        if rij[1] == "spel":
            return Spellen.rechts_van(self, rij[2])
        return {"app": ("APP", KLEUR["apps"]), "muziek": ("MUZIEK", KLEUR["muziek"]), "store": ("HALEN", (190, 110, 20))}[rij[1]]

    def toets(self, k):
        if k == "x":
            self.os.duw(Typ(self.os, "Wat zoek je?", self.vind))
        else:
            super().toets(k)

    def kies(self, rij):
        wat, q = rij[1:]
        if wat == "spel":
            Spellen(self.os).kies(q)
        elif wat == "app":
            self.os.start_winkel_app(q)
        elif wat == "muziek":
            self.os.speel(None if self.os.nummer == q else q, [q])
        else:
            self.os.duw(AppScherm(self.os, q))


class Reserve(Lijst):
    """Een reservekopie van scores, opgeslagen spellen en instellingen in ZAKBOY > reservekopie (een gewone zip)."""
    titel, kleur = "Reservekopie", KLEUR["instellingen"]
    hulp, zeker, melding = "A kies   B terug", None, ""

    def maak(self):
        return [("Nu een kopie maken", None)] + [(f"Terugzetten: {t}", p) for t, p in reserve.lijst(DATA)]

    def toets(self, k):
        if self.zeker:
            if k == "a":
                try:
                    n = reserve.zet_terug(DATA, THUIS, self.zeker)
                    self.os.inst.update(Instellingen())
                    zet_thema(self.os.inst["thema"])
                    self.melding = f"{n} bestanden teruggezet."
                except Exception as fout:
                    print("reserve:", fout, flush=True)
                    self.melding = "Deze kopie is stuk. Niets veranderd."
            if k in "ab":
                self.zeker, self.rijen = None, self.maak()
            return
        self.melding = "" if k in ("op", "neer") else self.melding
        super().toets(k)

    def kies(self, rij):
        if rij[1]:
            self.zeker = rij[1]
            return
        self.os.inst.bewaar()
        try:
            n, naam = reserve.maak(DATA, THUIS)
            self.melding = f"Bewaard: {n} bestanden in {naam}"
        except Exception as fout:
            print("reserve:", fout, flush=True)
            self.melding = "Dat lukte niet. Is de kaart vol?"
        self.rijen = self.maak()

    def teken(self, d):
        super().teken(d)
        if self.zeker:
            d.blok(20, 80, 280, 84, self.kleur)
            for i, t in enumerate(("Deze kopie terugzetten?", "Nieuwere scores worden dan oud.", "Eerst maak ik een kopie van nu.", "A = ja    B = nee")):
                d.tekst(t, 160, 86 + i * 18, 11, lijn="midden")
        elif self.melding:
            d.blok(0, 198, 320, 22, self.kleur)
            d.tekst(d.knip(self.melding, 11, 304), 8, 202, 11)


class AppScherm(Scherm):
    """Een app uit de winkel: uitleg, halen, bijwerken, openen, weggooien."""
    kleur = KLEUR["apps"]

    def __init__(self, os_, a, weg=False):
        super().__init__(os_)
        self.a, self.titel, self.deel, self.melding, self.zeker = a, a["naam"][:20], None, "", weg
        self.uit_lijst = weg

    @property
    def hulp(self):
        if self.deel is not None:
            return "Even wachten..."
        if self.zeker:
            return "X = ja, weggooien   B = nee"
        return {"nieuw": "A halen   B terug", "update": "A bijwerken   X weggooien   B terug", "heb": "A openen   X weggooien   B terug"}[self.os.winkel.stand(self.a)]

    def toets(self, k):
        if self.deel is not None:
            return
        stand = self.os.winkel.stand(self.a)
        if self.zeker:
            if k == "x":
                self.os.winkel.weg(self.a)
                self.melding = "Weggegooid."
            if k in "xb":
                self.zeker = False
                if self.uit_lijst:          # vanuit Apps: na ja of nee meteen terug naar de lijst
                    self.os.terug()
        elif k == "x" and stand != "nieuw":
            self.zeker = True
        elif k == "a" and stand == "heb":
            self.os.start_winkel_app(self.os.winkel.heb[self.a["id"]])
        elif k == "a":
            self.haal()
        else:
            super().toets(k)

    def haal(self):
        self.deel, self.melding = 0.0, ""

        def werk():
            try:
                self.os.winkel.haal(self.a, lambda d: setattr(self, "deel", d))
                self.melding = "Klaar! " + ("Staat nu bij Spellen." if self.a["soort"] == "spel" else "Staat nu bij Apps.")
            except winkel.Fout as fout:
                self.melding = str(fout)
            except Exception as fout:
                print("winkel:", self.a["id"], fout, flush=True)
                self.melding = "Halen lukt niet. Heb je wifi?"
            self.deel = None
        threading.Thread(target=werk, daemon=True).start()

    def teken(self, d):
        self.balk(d)
        a, y = self.a, 34
        for r in d.regels(a.get("uitleg", ""), 11, 300)[:7]:
            d.tekst(r, 10, y, 11)
            y += 16
        maat = self.os.winkel.maat(a)
        d.tekst(d.knip(f"Van: {a.get('maker', '?')}   Licentie: {a.get('licentie', '?')}", 9, 300), 10, 158, 9, GRIJS)
        d.tekst(f"Grootte: {max(1, maat // 1024)} kB" if maat else "Dit is een website", 10, 171, 9, GRIJS)
        if self.deel is not None:
            d.blok(10, 192, 300, 14, (44, 44, 50))
            d.blok(10, 192, 300 * min(1, self.deel), 14, WIT)
        else:
            for i, r in enumerate(("Echt weggooien?" if self.zeker else self.melding).split("\n")[:2]):
                d.tekst(d.knip(r, 12, 300), 10, 186 + i * 16, 12)


class Instel(Lijst):
    titel, kleur = "Instellingen", KLEUR["instellingen"]
    hulp = "Links/rechts verander   A kies   B terug"

    def maak(self):
        return [("Geluid", "volume"), ("Menumuziek", "menumuziek"), ("Wifi", "wifi"), ("Kleuren", "thema"), ("Patroon", "patroon"), ("Klok", "klok"),
                ("Scherm draaien", "draai"), ("Reservekopie", "reserve"), ("Bijwerken", "bijwerk"), ("Over ZAKBOY OS", "over")]

    def rechts_van(self, rij):
        i = self.os.inst
        return {"volume": f"{i['volume']}%", "menumuziek": "aan" if i["menumuziek"] else "uit", "wifi": self.os.net or "niet verbonden",
                "thema": i.get("thema", "Origineel"), "patroon": i.get("patroon", "effen"), "klok": "aan" if i.get("klok", True) else "uit",
                "bijwerk": VERSIE,
                "draai": {None: "gewoon", "normal": "gewoon"}.get(i["draai"], i["draai"])}.get(rij[1], ""), None

    def toets(self, k):
        wat = self.rijen[self.n][1]
        if k in ("links", "rechts"):
            if wat == "volume":
                self.os.volume(self.os.inst["volume"] + (10 if k == "rechts" else -10))
            elif wat in ("menumuziek", "klok"):
                self.kies(self.rijen[self.n])
            elif wat in ("thema", "patroon"):
                self.draai_door(wat, 1 if k == "rechts" else -1)
            return
        super().toets(k)

    def draai_door(self, wat, stap):
        lijst = list(THEMAS) if wat == "thema" else PATRONEN
        nu = self.os.inst.get(wat, lijst[0])
        self.os.inst[wat] = lijst[(lijst.index(nu) + stap) % len(lijst) if nu in lijst else 0]
        self.os.inst.bewaar()
        if wat == "thema":
            zet_thema(self.os.inst["thema"])

    def kies(self, rij):
        if rij[1] in ("thema", "patroon"):
            return self.draai_door(rij[1], 1)
        if rij[1] == "klok":
            self.os.inst["klok"] = not self.os.inst.get("klok", True)
            return self.os.inst.bewaar()
        if rij[1] == "bijwerk":
            return self.os.duw(Bijwerk(self.os))
        if rij[1] == "reserve":
            return self.os.duw(Reserve(self.os))
        if rij[1] == "wifi":
            self.os.duw(Wifi(self.os))
        elif rij[1] == "over":
            self.os.duw(Over(self.os))
        elif rij[1] == "menumuziek":
            self.os.inst["menumuziek"] = not self.os.inst["menumuziek"]
            self.os.inst.bewaar()
            self.os.thema()
        elif rij[1] == "draai":
            self.os.draai_scherm()


class Wifi(Lijst):
    titel, kleur = "Wifi", KLEUR["instellingen"]
    hulp = "A verbind   X opnieuw zoeken   B terug"
    leeg = "Zoeken..."

    def __init__(self, os_):
        super().__init__(os_)
        self.zoek()

    def zoek(self):
        self.rijen, self.leeg = [], "Zoeken..."
        threading.Thread(target=self._zoek, daemon=True).start()

    def _zoek(self):
        ok, t = draai(["nmcli", "-t", "-f", "IN-USE,SIGNAL,SECURITY,SSID", "dev", "wifi", "list", "--rescan", "yes"], 30)
        netten = {}
        for r in t.splitlines() if ok else []:
            d = re.split(r"(?<!\\):", r, maxsplit=3)
            if len(d) == 4 and d[3]:
                naam = re.sub(r"\\(.)", r"\1", d[3])
                if naam not in netten or d[0] == "*":
                    netten[naam] = (naam, d[0] == "*", int(d[1] or 0), d[2])
        self.rijen = sorted(netten.values(), key=lambda n: (not n[1], -n[2]))
        self.leeg = "Geen netwerken gevonden.\nDe Zero 2 W kan alleen 2,4 GHz." if ok else "Wifi doet het niet:\n" + t[:40]

    def rechts_van(self, rij):
        return ("verbonden", self.kleur) if rij[1] else (f"{rij[2]}%", None)

    def toets(self, k):
        if k == "x":
            self.zoek()
        else:
            super().toets(k)

    def kies(self, rij):
        if rij[1]:
            return
        _, bekend = draai(["nmcli", "-g", "NAME", "connection", "show"])
        if not rij[3] or rij[0] in bekend.splitlines():
            self.verbind(rij[0], None)
        else:
            self.os.duw(Typ(self.os, f"Wachtwoord van {rij[0]}", lambda w: self.verbind(rij[0], w)))

    def verbind(self, naam, wachtwoord):
        self.rijen, self.leeg = [], f"Verbinden met\n{naam[:30]}..."

        def werk():
            if wachtwoord is None:
                ok, t = draai(["nmcli", "dev", "wifi", "connect", naam], 45)
            else:
                draai(["nmcli", "connection", "delete", "id", naam])
                ok, t = draai(["nmcli", "dev", "wifi", "connect", naam, "password", wachtwoord], 45)
            if ok:
                self.os.kijk_net()
                self._zoek()
            else:
                fout = "Wachtwoord klopt niet." if "ecret" in t or "802-11" in t else "Het lukte niet."
                draai(["nmcli", "connection", "delete", "id", naam])
                self.leeg = fout + "\nX = opnieuw proberen"
        threading.Thread(target=werk, daemon=True).start()


class Typ(Scherm):
    kleur = KLEUR["instellingen"]
    hulp = "A typ   B wis   X hoofdletters   Start klaar   Select stop"

    def __init__(self, os_, titel, klaar):
        super().__init__(os_)
        self.vraag, self.klaar, self.t, self.bord = titel, klaar, "", Bord()

    def toets(self, k):
        if k in ("op", "neer", "links", "rechts"):
            self.bord.beweeg(k)
        elif k == "a":
            self.t += self.bord.teken
        elif k == "y":
            self.t += " "
        elif k == "b":
            self.t = self.t[:-1]
        elif k == "x":
            self.bord.wissel()
        elif k == "start" and self.t and "select" not in self.os.vast:
            self.os.terug()
            self.klaar(self.t)
        elif k == "select":
            self.os.terug()

    def teken(self, d):
        self.balk(d)
        d.blok(0, 0, 320, 26, self.kleur)
        d.tekst(d.knip(self.vraag, 12, 300), 8, 5, 12)
        d.blok(8, 36, 304, 28, WIT)
        t = self.t
        while d.breedte(t, 14) > 290:
            t = t[1:]
        d.tekst(t + "_", 14, 41, 14, ZWART)
        for r, rij in enumerate(self.bord.rijen):
            for k, c in enumerate(rij):
                op = (r, k) == (self.bord.r, self.bord.k)
                d.blok(10 + k * 30, 76 + r * 35, 29, 34, WIT if op else (44, 44, 50))
                d.tekst(c, 24.5 + k * 30, 82 + r * 35, 15, ZWART if op else WIT, lijn="midden")


def snelheid():
    return int(lees("/sys/devices/system/cpu/cpufreq/policy0/scaling_cur_freq", "0") or 0) // 1000


class Over(Scherm):
    titel, kleur, hulp = "Over", KLEUR["instellingen"], "B terug"

    def __init__(self, os_):
        super().__init__(os_)
        mem = dict(re.findall(r"(\w+):\s+(\d+)", lees("/proc/meminfo", "")))
        graden = lees("/sys/class/thermal/thermal_zone0/temp", "0")
        _, ip = draai(["hostname", "-I"]) if not PROEF else (1, "")
        self.r = [("Versie", f"ZAKBOY OS {VERSIE}"), ("Bord", lees("/proc/device-tree/model").replace("Raspberry ", "")),
                  ("Geheugen vrij", f"{int(mem.get('MemAvailable', 0)) // 1024} van {int(mem.get('MemTotal', 0)) // 1024} MB"),
                  ("Warmte", f"{int(graden or 0) // 1000} graden, {snelheid()} MHz"), ("Adres", (ip.split() or ["geen wifi"])[0])]

    def teken(self, d):
        self.balk(d)
        for i, (a, b) in enumerate(self.r):
            d.tekst(a, 10, 38 + i * 34, 9, GRIJS)
            d.tekst(d.knip(b, 13, 300), 10, 49 + i * 34, 13)


BIJWERK_VRAAG = os.environ.get("ZAKBOY_BIJWERK_VRAAG", "/var/lib/zakboy-bijwerk/vraag")
BIJWERK_STAND = os.environ.get("ZAKBOY_BIJWERK_STAND", "/run/zakboy-bijwerk/stand.json")


class Bijwerk(Scherm):
    """ZAKBOY OS bijwerken via internet. Het echte werk doet de dienst zakboy-bijwerk (als root): die haalt de lijst van de
    winkel, controleert elk bestand en schakelt pas om als alles klopt. Dit scherm vraagt alleen en laat zien."""
    titel, kleur = "Bijwerken", KLEUR["instellingen"]

    def __init__(self, os_):
        super().__init__(os_)
        self.id, self.stand, self.klok = int(time.time() * 1000) % 10 ** 9, {}, 0.0
        self.vraag("kijk")

    def vraag(self, wat):
        self.id += 1
        self.stand, self.klok = {"stand": "wacht"}, 0.0
        try:
            schrijf_veilig(BIJWERK_VRAAG, json.dumps({"wat": wat, "id": self.id}))
        except OSError as fout:
            self.stand = {"stand": "fout", "tekst": f"Kan het niet vragen:\n{fout}"}

    def tik(self, dt, knoppen):
        self.klok += dt
        if self.stand.get("stand") in ("wacht", "bezig") and int(self.klok * 4) != int((self.klok - dt) * 4):
            try:
                with open(BIJWERK_STAND, encoding="utf-8") as f:
                    st = json.load(f)
                if st.get("id") == self.id:
                    self.stand = st
            except (OSError, ValueError):
                pass
            if self.stand.get("stand") == "wacht" and self.klok > 40:
                self.stand = {"stand": "fout", "tekst": "Geen antwoord van de bijwerk-dienst."}
        super().tik(dt, knoppen)

    @property
    def hulp(self):
        st = self.stand.get("stand")
        return {"nieuw": "A bijwerken   B terug", "klaar": "A opnieuw starten", "fout": "A nog een keer   B terug"}.get(st, "B terug")

    def toets(self, k):
        st = self.stand.get("stand")
        if k == "a" and st == "nieuw":
            self.vraag("doe")
        elif k == "a" and st == "fout":
            self.vraag("kijk")
        elif k == "a" and st == "klaar":
            self.os.inst.bewaar()
            raise SystemExit(0)          # start.sh start meteen de nieuwe versie
        elif k == "b" and st not in ("bezig", "klaar"):
            self.os.terug()

    def teken(self, d):
        self.balk(d)
        st = self.stand
        d.tekst("Je hebt nu", 10, 36, 9, GRIJS)
        d.tekst(f"ZAKBOY OS {VERSIE}", 10, 48, 14, WIT, True)
        regels, kleur = [], WIT
        s = st.get("stand")
        if s == "wacht":
            regels = ["Even kijken op internet" + "." * (int(self.klok * 2) % 4)]
        elif s == "bij":
            regels, kleur = ["Je hebt de nieuwste versie.", "Niets te doen!"], (120, 220, 120)
        elif s == "nieuw":
            regels = [f"Nieuw: ZAKBOY OS {st.get('versie', '?')}", ""] + d.regels(st.get("uitleg", ""), 11, 300)[:5]
        elif s == "bezig":
            van, klaar = max(1, st.get("van", 1)), st.get("klaar", 0)
            regels = [f"Bijwerken naar {st.get('versie', '?')}...", f"{klaar} van {van} bestanden", "", "Niet uitzetten!"]
            d.blok(10, 190, 300, 10, (50, 50, 56))
            d.blok(10, 190, 300 * klaar / van, 10, (120, 220, 120))
        elif s == "klaar":
            regels, kleur = [f"Klaar! ZAKBOY OS {st.get('versie', '?')} staat erop.", "Druk op A om opnieuw te starten."], (120, 220, 120)
        elif s == "fout":
            regels, kleur = st.get("tekst", "Er ging iets mis.").split("\n"), (240, 110, 90)
        for i, r in enumerate(regels[:8]):
            d.tekst(d.knip(r, 11, 300), 10, 80 + i * 17, 11, kleur if i == 0 else WIT)


class Uit(Lijst):
    titel, kleur = "Uitzetten", UIT_KLEUR

    def maak(self):
        return [("Uitzetten", "poweroff"), ("Opnieuw opstarten", "reboot")]

    def kies(self, rij):
        self.os.inst.bewaar()
        self.rijen, self.leeg = [], "Tot zo!\nWacht tot het scherm uit is."
        if not PROEF:
            threading.Thread(target=draai, args=(["systemctl", rij[1]],), daemon=True).start()


class Bericht(Scherm):
    hulp, kleur = "A goed", (214, 58, 54)

    def __init__(self, os_, titel, tekst):
        super().__init__(os_)
        self.titel, self.tekst = titel, tekst

    def toets(self, k):
        if k in "ab":
            self.os.terug()

    def teken(self, d):
        self.balk(d)
        for i, r in enumerate(self.tekst.split("\n")):
            d.tekst(d.knip(r, 12, 300), 10, 44 + i * 20, 12)


class Zakboy:
    TOETSEN = {pygame.K_UP: "op", pygame.K_DOWN: "neer", pygame.K_LEFT: "links", pygame.K_RIGHT: "rechts",
               pygame.K_z: "a", pygame.K_x: "b", pygame.K_a: "x", pygame.K_s: "y", pygame.K_RETURN: "start",
               pygame.K_RSHIFT: "select", pygame.K_h: "home", pygame.K_q: "l", pygame.K_w: "r"}

    def __init__(self):
        self.inst = Instellingen()
        zet_thema(self.inst.get("thema", "Origineel"))
        if not PROEF:
            self.zet_stand()
        pygame.display.init()
        pygame.font.init()
        maat = tuple(int(x) for x in os.environ.get("ZAKBOY_MAAT", "640x480").split("x")) if PROEF else (0, 0)
        self.beeld = pygame.display.set_mode(maat, 0 if PROEF else pygame.FULLSCREEN)
        pygame.display.set_caption("ZAKBOY OS")
        pygame.mouse.set_visible(False)
        self.doek = Doek(self.beeld)
        print("scherm", self.beeld.get_size(), flush=True)
        self.knoppen = Knoppen()
        self.app, self.app_naam, self.app_start = None, "", 0
        self.nummer, self.rij_muziek = None, []
        self.net, self.toets_vast, self.hz = "", set(), getattr(self, "hz", 60.0)
        self.meet_op, self.meet_cpu, self.traagst = 0, None, 0.0
        self.meting("start", nieuw=True)
        self.winkel = winkel.Winkel(DATA, THUIS)
        self.spel, self.verder = None, None
        self.kijk_verder()
        self.stapel = [Start(self)]
        self.maak_retroarch()
        if not PROEF:
            self.volume(self.inst["volume"], bewaar=False)
            threading.Thread(target=self._net_lus, daemon=True).start()
        self.thema()

    # --- systeem -----------------------------------------------------------
    @property
    def klok_goed(self):
        # een Pi heeft geen klokbatterij: pas tonen als internet hem gezet heeft
        return PROEF or os.path.exists("/run/systemd/timesync/synchronized")

    @property
    def toon_klok(self):
        return self.klok_goed and self.inst.get("klok", True)

    @property
    def vast(self):
        return set(self.knoppen.vast) | self.toets_vast

    def _net_lus(self):
        while True:
            if not self.app:             # tijdens een spel niet storen
                self.kijk_net()
            time.sleep(30)

    def kijk_net(self):
        ok, t = draai(["nmcli", "-t", "-f", "TYPE,STATE,CONNECTION", "dev"])
        self.net = next((r.split(":", 2)[2] for r in t.splitlines() if r.startswith("wifi:connected:")), "") if ok else ""

    def volume(self, v, bewaar=True):
        self.inst["volume"] = max(0, min(100, v))
        if not PROEF:
            draai(["amixer", "-q", "-M", "sset", "PCM", f"{self.inst['volume']}%"], 5)
        if bewaar:
            self.inst.bewaar()

    def uitgang(self):
        """De naam van het schermpje. Andere uitgangen (de oude case heeft ook een tv-uitgang) gaan uit, anders ligt het menu over twee schermen."""
        ok, t = draai(["wlr-randr"], 5)
        namen = [r.split()[0] for r in t.splitlines() if r and not r[0].isspace()] if ok else []
        if not namen:
            return None
        goed = [n for n in namen if n.startswith(("DSI", "DPI"))] or [n for n in namen if not n.startswith(("Composite", "HDMI"))] or namen
        uit = max(goed)
        hz = re.search(r"([\d.]+) Hz[^\n]*current", t[t.find(uit):])
        if hz and 40 < float(hz[1]) < 90:
            self.hz = float(hz[1])
        for n in namen:
            if n != uit:
                print("uitgang uit", n, draai(["wlr-randr", "--output", n, "--off"], 5), flush=True)
        return uit

    def zet_stand(self):
        stand = self.inst["draai"] or os.environ.get("ZAKBOY_DRAAI", "normal")
        uit = self.uitgang()
        if uit:
            print("draaien", uit, stand, draai(["wlr-randr", "--output", uit, "--transform", stand], 5), flush=True)

    def draai_scherm(self):
        """Voor de oude case: die heeft een staand paneel. Er is maar één andere stand die zin heeft: ondersteboven."""
        nu = self.inst["draai"] or os.environ.get("ZAKBOY_DRAAI", "normal")
        self.inst["draai"] = {"normal": "180", "180": "normal", "90": "270", "270": "90"}[nu]
        self.inst.bewaar()
        if not PROEF:
            self.zet_stand()

    def maak_retroarch(self):
        try:
            with open(os.path.join(HIER, "retroarch.cfg"), encoding="utf-8") as f:
                schrijf_veilig(os.path.join(THUIS, "retroarch.cfg"), f.read().replace("@DATA@", DATA).replace("@HZ@", f"{self.hz:.4f}"))
            for s in SYSTEMEN:           # de lichte consoles zonder extra beeld-thread: minder vertraging
                schrijf_veilig(os.path.join(THUIS, s + ".cfg"), f'video_threaded = "{"true" if s in ("gba", "snes") else "false"}"\n')
            for m in ("spellen", "muziek", "opgeslagen"):
                os.makedirs(os.path.join(DATA, m), exist_ok=True)
        except OSError as fout:
            print("retroarch.cfg:", fout, flush=True)

    # --- menu --------------------------------------------------------------
    def duw(self, s):
        self.stapel.append(s)

    def terug(self):
        if len(self.stapel) > 1:
            self.stapel.pop()
            if len(self.stapel) == 1:
                self.kijk_verder()

    # --- verder spelen en het snelmenu
    def zet_laatst(self, wat):
        if self.inst["laatst"] != wat:
            self.inst["laatst"] = wat
            self.inst.bewaar()
        self.kijk_verder()

    def kijk_verder(self):
        """Wat er op de tegel Verder spelen staat; None als het spel weg is."""
        v = self.inst["laatst"]
        try:
            if v["soort"] == "spel":
                goed = v["systeem"] in SYSTEMEN and ".." not in v["pad"] and os.path.isfile(os.path.join(DATA, v["pad"]))
            elif v["soort"] == "app":
                goed = v["id"] in self.winkel.heb
            else:
                goed = any(s.naam == v["naam"] for s in ALLE)
            self.verder = v if goed and isinstance(v["naam"], str) else None
        except (KeyError, TypeError):
            self.verder = None

    def speel_verder(self):
        v = self.verder
        if v["soort"] == "spel":
            self.start_spel(v, verder=True)
        elif v["soort"] == "app":
            self.start_winkel_app(self.winkel.heb[v["id"]])
        else:
            self.duw(SpelScherm(self, next(s for s in ALLE if s.naam == v["naam"])))

    def stand_van(self, spel, soort=""):
        """Het bestand van een opgeslagen stand: "" = Select + X, "auto" = waar je was toen je stopte. None als het er niet is."""
        stam = os.path.splitext(os.path.basename(spel["pad"]))[0]
        r = glob.glob(os.path.join(DATA, "opgeslagen", "**", glob.escape(stam) + ".state" + ("." + soort if soort else "")), recursive=True)
        return r[0] if r else None

    def kopieer_stand(self, spel, van, naar):
        bron = self.stand_van(spel, van)
        if not bron:
            return False
        doel = bron[:bron.rindex(".state")] + ".state" + ("." + naar if naar else "")
        try:
            shutil.copyfile(bron, doel + ".nieuw")
            os.replace(doel + ".nieuw", doel)
            return True
        except OSError as fout:
            print("stand:", fout, flush=True)
            return False

    def start_spel(self, spel, verder=False):
        s = spel["systeem"]
        self.zet_laatst(spel)
        eigen = os.path.join(THUIS, "spel.cfg")
        try:
            with open(os.path.join(THUIS, s + ".cfg"), encoding="utf-8") as f:
                basis = f.read()
            schrijf_veilig(eigen, basis + f'savestate_auto_save = "true"\nsavestate_auto_load = "{"true" if verder else "false"}"\n')
        except OSError as fout:
            print("spel.cfg:", fout, flush=True)
            eigen = os.path.join(THUIS, s + ".cfg")
        self.open_app(["retroarch", "--config", os.path.join(THUIS, "retroarch.cfg"), "--appendconfig", eigen,
                       "-L", f"{CORES}/{SYSTEMEN[s][1]}_libretro.so", os.path.join(DATA, spel["pad"])], spel["naam"], spel)

    def speel(self, pad, lijst=()):
        self.rij_muziek = list(lijst)
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, buffer=2048)
            pygame.mixer.music.stop()
            if pad:
                pygame.mixer.music.load(pad)
                pygame.mixer.music.set_volume(1)
                pygame.mixer.music.play()
            self.nummer = pad
            if not pad:
                self.thema()
        except pygame.error as fout:
            self.nummer = None
            self.duw(Bericht(self, "Muziek", f"Dit nummer speelt niet:\n{fout}"))

    def thema(self):
        """Het eigen muziekje, alleen als er verder niets speelt."""
        if self.nummer or self.app:
            return
        try:
            if not self.inst["menumuziek"]:
                if pygame.mixer.get_init():
                    pygame.mixer.music.stop()
                return
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, buffer=2048)
            pygame.mixer.music.load(THEMA)
            pygame.mixer.music.set_volume(0.45)
            pygame.mixer.music.play(-1, fade_ms=800)
        except pygame.error as fout:
            print("thema:", fout, flush=True)

    def meting(self, wat, nieuw=False):
        """Een regel per minuut in ZAKBOY > meting.txt: zo is achteraf te zien of hij het zwaar had."""
        if PROEF:
            return
        try:
            c = [int(x) for x in lees("/proc/stat", "").split("\n")[0].split()[1:9]]
            oud, self.meet_cpu = self.meet_cpu, c
            v = [a - b for a, b in zip(c, oud)] if oud else c
            bezig = 100 - 100 * (v[3] + v[4]) // max(1, sum(v))
            vrij = int(re.search(r"MemAvailable:\s+(\d+)", lees("/proc/meminfo", "MemAvailable: 0"))[1]) // 1024
            graden = int(lees("/sys/class/thermal/thermal_zone0/temp", "0") or 0) // 1000
            rem = lees("/sys/devices/platform/soc/soc:firmware/get_throttled", "?")
            with open(os.path.join(DATA, "meting.txt"), "w" if nieuw else "a", encoding="utf-8") as f:
                f.write(f"{time.monotonic():6.0f}s {wat[:30]}: cpu {bezig}% {snelheid()} MHz {graden} gr rem {rem} vrij {vrij} MB "
                        f"menu traagst {self.traagst * 1000:.0f} ms\n")
            self.traagst = 0.0
        except (OSError, ValueError, TypeError, IndexError) as fout:
            print("meting:", fout, flush=True)

    # --- andere programma's ------------------------------------------------
    def open_app(self, opdracht, naam, spel=None):
        self.nummer, self.spel = None, spel
        if pygame.mixer.get_init():
            pygame.mixer.quit()          # geluid vrijgeven voor de emulator
        # meteen laten zien dat hij bezig is: starten duurt op een Zero 2 W een paar tellen
        self.doek.vul(ZWART)
        self.doek.tekst(self.doek.knip(naam, 14, 300), 160, 96, 14, WIT, lijn="midden")
        self.doek.tekst("Laden...", 160, 122, 11, GRIJS, lijn="midden")
        pygame.display.flip()
        self.meting("menu")
        try:
            self.log = open(os.path.join(THUIS, "app.log"), "w")
            self.app = subprocess.Popen(opdracht, stdout=self.log, stderr=subprocess.STDOUT, start_new_session=True)
            self.app_naam, self.app_start, self.app_stop = naam, time.monotonic(), None
        except OSError as fout:
            self.duw(Bericht(self, naam, f"Start niet:\n{fout}"))
            self.thema()

    def start_winkel_app(self, a):
        if a["soort"] != "spel":
            self.zet_laatst({"soort": "app", "naam": a["naam"], "id": a["id"]})
        if a["soort"] == "site":
            self.open_app(["/usr/bin/python3", os.path.join(HIER, "browser.py"), "--app",
                           json.dumps({k: a[k] for k in ("naam", "url", "pc", "zoom") if k in a})], a["naam"])
        elif a["soort"] == "python":
            self.open_app(["/usr/bin/env", "PYTHONPATH=" + HIER, "/usr/bin/python3", "-u", os.path.join(self.winkel.app_map(a), "main.py")], a["naam"])
        else:
            pad = os.path.join(DATA, "spellen", a["systeem"], a["bestanden"][0]["naam"])
            Spellen(self).kies((a["naam"], a["systeem"], pad))

    def app_tik(self, knoppen):
        code = self.app.poll()
        if code is not None:
            self.app = None
            self.log.close()
            self.meting(self.app_naam)
            self.thema()
            if code not in (0, -15) and not self.app_stop:
                with open(os.path.join(THUIS, "app.log"), errors="replace") as f:
                    laatste = [r[-44:] for r in f.read().strip().splitlines()[-6:]]
                self.spel = None
                self.duw(Bericht(self, "Oeps", f"{self.app_naam[:30]} stopte (code {code}).\n" + "\n".join(laatste)))
            elif self.spel and self.app_stop:        # home: het snelmenu van dit spel
                self.duw(SnelMenu(self, self.spel))
            self.spel = None
            return
        if "home" in knoppen and not self.app_stop:
            self.app.terminate()         # netjes: RetroArch bewaart dan eerst je spel
            self.app_stop = time.monotonic()
        if self.app_stop and time.monotonic() - self.app_stop > 6:
            os.killpg(self.app.pid, 9)

    # --- hoofdlus ----------------------------------------------------------
    def invoer(self):
        uit = []
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                raise SystemExit
            if ev.type == pygame.VIDEORESIZE or ev.type == pygame.WINDOWSIZECHANGED:
                self.beeld = pygame.display.get_surface()
                self.doek = Doek(self.beeld)
            if PROEF and ev.type == pygame.KEYDOWN and ev.key in self.TOETSEN:
                uit.append(self.TOETSEN[ev.key])
                self.toets_vast.add(self.TOETSEN[ev.key])
            if PROEF and ev.type == pygame.KEYUP and ev.key in self.TOETSEN:
                self.toets_vast.discard(self.TOETSEN[ev.key])
        return uit + self.knoppen.lees()

    def stap(self, dt, knoppen):
        if self.nummer and not pygame.mixer.music.get_busy() and self.rij_muziek:
            i = self.rij_muziek.index(self.nummer) + 1
            self.speel(self.rij_muziek[i] if i < len(self.rij_muziek) else None, self.rij_muziek)
        if "home" in knoppen:
            self.inst.bewaar()
            del self.stapel[1:]
            return
        self.stapel[-1].tik(dt, knoppen)

    def lus(self):
        klok, rust = pygame.time.Clock(), 0.0
        while True:
            # stil = weinig beelden per seconde: dat scheelt accu
            bezig = getattr(self.stapel[-1], "beweegt", False)
            if self.app:                 # slapen tot er een knop komt: alle kracht naar het spel
                self.knoppen.wacht(0.1)
            elif not bezig and rust >= 2:
                self.knoppen.wacht(0.4)
            dt = min(0.1, klok.tick(60) / 1000)
            knoppen = self.invoer()
            if self.app:
                self.app_tik(knoppen)
                if self.app and time.monotonic() > self.meet_op:
                    self.meet_op = time.monotonic() + 60
                    self.meting(self.app_naam)
                rust = 0
                continue
            rust = 0 if knoppen or self.vast else rust + dt
            self.stap(dt, knoppen)
            if self.app:                 # net gestart: het laadscherm laten staan
                continue
            if bezig and dt < 0.1:
                self.traagst = max(self.traagst, dt)
            self.stapel[-1].teken(self.doek)
            pygame.display.flip()


if __name__ == "__main__":
    Zakboy().lus()
