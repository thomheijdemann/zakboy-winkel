"""KOOKWEKKER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; N = ["Pizza", "Thee", "Eitje"]
    def begin(self): self.w = self.data.setdefault("min", [12, 4, 6]); self.e = [None] * 3; self.rust = [None] * 3; self.c, self.bel = 0, 0
    def over(self, i): return self.rust[i] if self.rust[i] is not None else self.w[i] * 60 if self.e[i] is None else self.e[i] - time.time()
    def stap(self, dt, nieuw):
        c = self.c; af = [i for i in range(3) if self.e[i] and self.over(i) <= 0]; self.bel -= dt
        if af:
            if self.bel <= 0: self.piep(880, .5, "snaar"); self.bel = .7
            if "a" in nieuw:
                for i in af: self.e[i] = None
                return
        for k in nieuw:
            if k in ("op", "neer"): self.c = (c + RICHT[k][1]) % 3
            if k in ("links", "rechts", "l", "r") and self.e[c] is None and self.rust[c] is None: self.w[c] = klem(self.w[c] + dict(links=-1, rechts=1, l=-10, r=10)[k], 1, 600)
            if k == "a":
                if self.e[c]: self.rust[c] = self.over(c); self.e[c] = None
                else: self.e[c] = time.time() + self.over(c); self.rust[c] = None
            if k == "x": self.e[c] = self.rust[c] = None
    def teken(self, d):
        self.balk(d, None, "< > minuten   L/R tien   A start/pauze   X terugzetten   B weg")
        for i in range(3):
            y = 34 + i * 62; o = max(0, self.over(i)); af = self.e[i] and self.over(i) <= 0; d.blok(8, y, 304, 56, ORANJE if af and int(time.time() * 2) % 2 else WIT if i == self.c else DONKER); k = ZWART if i == self.c or af else WIT; d.rond(40, y + 28, 22, ROOD if self.e[i] else GRIJS); a = o / max(1, self.w[i] * 60) * 6.283; d.vorm([(40, y + 28)] + [(40 + math.sin(a * j / 20) * 18, y + 28 - math.cos(a * j / 20) * 18) for j in range(21)], WIT) if o > 1 else 0; d.tekst(self.N[i], 74, y + 6, 13, k); d.tekst("Klaar! Druk op A" if af else "loopt" if self.e[i] else "pauze" if self.rust[i] is not None else "staat klaar", 74, y + 28, 11, k if af else GRIJS); d.tekst(tijd(o + .99 if self.e[i] else o), 302, y + 13, 24, k, True, "rechts")


start(App, id='kookwekker', naam='KOOKWEKKER', kleur=(210, 80, 50), uitleg='Drie wekkers tegelijk, voor pizza, thee en eitjes. Laat de app open staan, dan hoor je het belletje.', knop='Op/neer = wekker, links/rechts = minuten, A = start')
