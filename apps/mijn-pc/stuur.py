"""De knoppen van de case worden toetsen, muis of controller van je pc. Zonder scherm en zonder evdev te testen (test/stroom.py).

Stuur krijgt (soort, code, waarde) van de pad en geeft regels voor moonlight aan zeg(): zie bouw/moonlight/zakboy.c voor de taal.
Vaste combinaties: Select + R = volgende knoppenkaart, Select + L = muis aan of uit, Select + Start = stoppen (dat doet ZAKBOY zelf, zoals overal).
"""
import time

from stroom import ESC, KAARTEN, PLUS, WIN

KNOP = {304: "a", 305: "b", 307: "x", 308: "y", 310: "l", 311: "r", 314: "select", 315: "start"}
EV_KEY, EV_ABS = 1, 3
RICHTING = ("op", "neer", "links", "rechts")
# knoppen van de Xbox-controller in de taal van moonlight
PAD = {"A": 0x1000, "B": 0x2000, "X": 0x4000, "Y": 0x8000, "START": 0x0010, "BACK": 0x0020}
TIK = 0.3                    # korter vast dan dit = een tik


class Stuur:
    def __init__(self, zeg, kaart, gewisseld=lambda naam: None, klok=time.monotonic):
        self.zeg, self.kaart, self.gewisseld, self.klok = zeg, kaart, gewisseld, klok
        self.voor_muis = kaart if kaart != "Muis" else "Roblox"
        self.vast, self.pijl = {}, set()             # knop -> tijd van indrukken; richtingen die nu vast zitten
        self.as_ = {}                                # as -> richting
        self.aan = {}                                # wat er op de pc ingedrukt is -> hoeveel knoppen dat willen
        self.combi = self.gekeken = self.loep = False
        self.kijk_muis = False
        self.sinds, self.rest, self.vorig = None, [0.0, 0.0], None
        self.rol_na = 0.0
        self.pad = None

    @property
    def k(self):
        return KAARTEN[self.kaart]

    def heeft(self, actie):
        """Zit er nu een knop vast die dit doet (kijk of rol)?"""
        return any(actie in self.k["knoppen"].get(b, ("", []))[1] for b in self.vast)

    # --- naar de pc
    def houd(self, wat, aan):
        n = self.aan.get(wat, 0) + (1 if aan else -1)
        if n < 0:
            return
        if (aan and n == 1) or (not aan and n == 0):
            self.zeg(f"{wat[0]} {wat[1:]} {int(aan)}")
        self.aan[wat] = n

    def alles_los(self):
        for wat, n in self.aan.items():
            if n:
                self.zeg(f"{wat[0]} {wat[1:]} 0")
        self.aan, self.kijk_muis = {}, False
        if self.pad not in (None, (0,) * 7):
            self.pad = (0,) * 7
            self.zeg("c 0 0 0 0 0 0 0")

    def samen(self, toetsen):
        for t in toetsen:
            self.zeg(f"k {t} 1")
        for t in reversed(toetsen):
            self.zeg(f"k {t} 0")

    def controller(self):
        """De hele stand van de controller in een keer."""
        if self.kaart != "Controller":
            return
        x, y = self.as_xy()
        b = lt = rt = lx = ly = rx = ry = 0
        if self.heeft("kijk"):
            rx, ry = x * 20000, -y * 14000           # rondkijken wat rustiger dan lopen, anders tolt de camera
        else:
            lx, ly = x * 32767, -y * 32767
        for knop in self.vast:
            for a in self.k["knoppen"].get(knop, ("", []))[1]:
                if a == "cRT":
                    rt = 255
                elif a[0] == "c" and knop != "select":
                    b |= PAD[a[1:]]
        nu = (b, lt, rt, lx, ly, rx, ry)
        if nu != self.pad:
            self.pad = nu
            self.zeg("c " + " ".join(map(str, nu)))

    # --- van de case
    def as_xy(self):
        return ("rechts" in self.pijl) - ("links" in self.pijl), ("neer" in self.pijl) - ("op" in self.pijl)

    def gebeurt(self, soort, code, waarde, bereik=32767):
        if soort == EV_KEY and code in KNOP and waarde in (0, 1):
            (self.in_ if waarde else self.uit)(KNOP[code])
        elif soort == EV_ABS and code in (0, 1, 16, 17):
            w = waarde if code > 1 else (waarde > bereik / 2) - (waarde < -bereik / 2)
            paar = ("links", "rechts") if code in (0, 16) else ("op", "neer")
            nieuw = paar[1] if w > 0 else paar[0] if w < 0 else None
            oud = self.as_.get(code)
            if oud == nieuw:
                return
            self.as_[code] = nieuw
            if oud:
                self.richting(oud, False)
            if nieuw:
                self.richting(nieuw, True)

    def richting(self, r, aan):
        if self.muist():
            self.gekeken = self.gekeken or aan
        (self.pijl.add if aan else self.pijl.discard)(r)
        self.pijlen()

    def muist(self):
        """Bewegen de pijltjes nu de muis?"""
        return self.k["pijl"] == "muis" and not self.heeft("rol") or self.kaart != "Controller" and self.heeft("kijk")

    def pijlen(self):
        """Zorgt dat precies de goede looptoetsen vast zitten bij wat er nu ingedrukt is."""
        wil = set()
        if isinstance(self.k["pijl"], dict) and not self.muist():
            wil = {f"k{t}" for r in self.pijl for t in self.k["pijl"][r]}
        nu = getattr(self, "_loop", set())
        for t in nu - wil:
            self.houd(t, False)
        for t in wil - nu:
            self.houd(t, True)
        self._loop = wil
        kijk = bool(self.k.get("kijk_muisknop") and self.heeft("kijk") and self.pijl)      # Roblox: rechtermuisknop vast = camera draaien
        if kijk != self.kijk_muis and (kijk or not self.heeft("kijk")):
            self.kijk_muis = kijk
            self.houd(f"b{self.k['kijk_muisknop']}", kijk)
        if not (self.muist() and self.pijl):
            self.sinds, self.rest = None, [0.0, 0.0]
        self.gekeken = self.gekeken or bool(self.pijl and self.heeft("kijk"))
        self.controller()

    def in_(self, knop):
        if knop in self.vast:
            return
        if "select" in self.vast and knop in ("l", "r", "start"):
            self.combi = True
            if knop == "r":
                n = list(KAARTEN)
                self.wissel(n[(n.index(self.kaart) + 1) % len(n)])
            elif knop == "l":
                self.wissel(self.voor_muis if self.kaart == "Muis" else "Muis")
            return
        self.vast[knop] = self.klok()
        if knop == "select":
            self.combi = self.gekeken = False
        for a in self.k["knoppen"].get(knop, ("", []))[1]:
            if a[0] in "kb" and a[1:].isdigit():
                self.houd(a, True)
            elif a[0] == "w":
                self.zeg("w " + a[1:])
            elif a == "loep":
                self.samen([WIN, ESC] if self.loep else [WIN, PLUS])
                self.loep = not self.loep
        self.pijlen()

    def uit(self, knop):
        sinds = self.vast.pop(knop, None)
        if sinds is None:
            return
        acties = self.k["knoppen"].get(knop, ("", []))[1]
        for a in acties:
            if a[0] in "kb" and a[1:].isdigit():
                self.houd(a, False)
        self.pijlen()
        tik = knop != "select" or not (self.combi or self.gekeken) and ("kijk" not in acties or self.klok() - sinds < TIK)
        for a in acties if tik else ():
            if a[0] == "t":
                self.samen([int(x) for x in a[1:].split("+")])
            elif a == "cBACK":
                self.zeg(f"c {PAD['BACK']} 0 0 0 0 0 0")
                self.pad = None
                self.controller()

    def wissel(self, naam):
        self.alles_los()
        self._loop = set()
        self.kaart = naam
        if naam != "Muis":
            self.voor_muis = naam
        self.vast = {b: t for b, t in self.vast.items() if b == "select"}        # wat je nog vast hebt telt pas weer na loslaten
        self.pijlen()
        self.gewisseld(naam)

    # --- de tijd: muis en scrollen gaan door zolang je vasthoudt
    def bezig(self):
        return bool(self.pijl) and (self.muist() or self.heeft("rol"))

    def tik(self):
        """Vaak aanroepen (elke 16 ms) zolang bezig() waar is. Kort drukken = precies, lang = snel."""
        nu = self.klok()
        if self.heeft("rol") and self.pijl and self.k["pijl"] == "muis":
            if nu >= self.rol_na:
                self.zeg(f"w {-120 * self.as_xy()[1]}")
                self.rol_na = nu + 0.09
            return
        if not (self.pijl and self.muist()):
            return
        if self.sinds is None:
            self.sinds, self.vorig = nu, nu - 0.016
        dt, self.vorig = min(0.05, nu - self.vorig), nu
        duur = min(1.0, (nu - self.sinds) / 0.7)
        snel = 90 + 1000 * duur * duur if self.k["pijl"] == "muis" else 260 + 700 * duur
        x, y = self.as_xy()
        if x and y:
            snel *= 0.71
        stap = []
        for i, r in enumerate((x, y * (1 if self.k["pijl"] == "muis" else 0.7))):
            self.rest[i] += r * snel * dt
            heel = int(self.rest[i])
            self.rest[i] -= heel
            stap.append(heel)
        if any(stap):
            self.zeg(f"m {stap[0]} {stap[1]}")
