"""OMREKENEN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    S = {"Lengte": dict(mm=.001, cm=.01, m=1, km=1000, inch=.0254, voet=.3048, mijl=1609.344), "Gewicht": dict(g=.001, kg=1, ton=1000, ons=.1, pond=.5, lb=.45359237), "Inhoud": dict(ml=.001, cl=.01, dl=.1, liter=1, m3=1000, kopje=.24), "Warmte": dict(C=1, F=1, K=1), "Snelheid": {"km/u": 1 / 3.6, "m/s": 1, "mijl/u": .44704, "knoop": .514444}, "Tijd": dict(s=1, min=60, uur=3600, dag=86400, week=604800, jaar=31557600), "Opslag": dict(KB=1e3, MB=1e6, GB=1e9, TB=1e12)}
    def begin(self): self.i, self.e, self.g, self.c, self.st = 0, 0, 1.0, 0, 0
    def om(self, van, naar):
        t = list(self.S)[self.i]; s = self.S[t]
        if t == "Warmte": c = self.g if van == "C" else (self.g - 32) / 1.8 if van == "F" else self.g - 273.15; return c if naar == "C" else c * 1.8 + 32 if naar == "F" else c + 273.15
        return self.g * s[van] / s[naar]
    def stap(self, dt, nieuw):
        n = len(self.S[list(self.S)[self.i]])
        for k in nieuw:
            if k in ("op", "neer"): self.i = (self.i + RICHT[k][1]) % 7; self.e = 0
            if k in "lr": self.e = (self.e + (1 if k == "r" else -1)) % n
            if k in ("links", "rechts"): self.g = round(self.g + RICHT[k][0] * [1, 10, 100, .1][self.st], 3)
            if k == "x": self.st = (self.st + 1) % 4
            if k == "a": self.typ("Welk getal?", self.zet); return
            if k == "y": self.g = 1.0
        if list(self.S)[self.i] != "Warmte": self.g = max(0, self.g)
    def zet(self, t):
        try: v = float(t.replace(",", ".")); self.g = v if abs(v) < 1e12 else self.g
        except ValueError: self.piep(150, .2)
    def f(self, v): return f"{v:.6g}".replace(".", ",") if abs(v) < 1e6 and (abs(v) >= 1e-4 or v == 0) else f"{v:,.0f}".replace(",", ".") if abs(v) >= 1 else f"{v:.12f}".rstrip("0").rstrip(".").replace(".", ",")[:13]
    def teken(self, d):
        self.balk(d, None, "< > getal   X stap   A typen   L/R eenheid   op/neer soort")
        for i, t in enumerate(self.S): op = i == self.i; d.blok(0, 30 + i * 27, 92, 25, WIT if op else DONKER); d.tekst(t, 8, 35 + i * 27, 12, ZWART if op else WIT)
        e = list(self.S[list(self.S)[self.i]]); d.blok(98, 30, 216, 40, GEEL); d.tekst(f"{self.f(self.g)} {e[self.e]}", 306, 37, 20, ZWART, lijn="rechts"); d.tekst(f"stap {[1, 10, 100, '0,1'][self.st]}", 104, 34, 9, BRUIN)
        for j, q in enumerate([q for q in e if q != e[self.e]]): d.tekst(q, 306, 76 + j * 23, 12, GRIJS, lijn="rechts"); d.tekst(self.f(self.om(e[self.e], q)), 246, 74 + j * 23, 15, lijn="rechts")


start(App, id='eenheden', naam='OMREKENEN', kleur=(60, 140, 160), uitleg='Reken maten om: lengte, gewicht, inhoud, warmte, snelheid, tijd en opslag.', knop='Op/neer = soort, L/R = eenheid, pijltjes = getal')
