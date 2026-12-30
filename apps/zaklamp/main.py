"""LAMPJE: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; K = [("Wit", (255, 255, 255)), ("Leeslicht", (255, 214, 150)), ("Nachtlamp", (255, 120, 40)), ("Rood", (255, 0, 0)), ("Zee", (40, 160, 255)), ("Bos", (60, 255, 120)), ("Regenboog", None)]; fps = 15
    def begin(self): self.k, self.h, self.t, self.slaap, self.r = self.data.setdefault("k", 0), 1.0, 0, None, 0
    def stap(self, dt, nieuw):
        self.t += dt; self.r += dt * .06
        if self.slaap is not None:
            self.slaap -= dt
            if self.slaap <= 0: self.slaap = None; self.h = 0
        for k in nieuw:
            self.t = 0
            if k == "a": self.k = (self.k + 1) % 7; self.data["k"] = self.k
            if k in ("op", "neer"): self.h = klem(round(self.h - RICHT[k][1] * .1, 1), 0, 1)
            if k == "x": self.slaap = {None: 300}.get(self.slaap, (600 if self.slaap and self.slaap <= 300 else 1800 if self.slaap and self.slaap <= 600 else None))
    def teken(self, d):
        n, k = self.K[self.k]
        if k is None: k = tuple(int(127 + 127 * math.sin(self.r * 6.283 + i * 2.094)) for i in range(3))
        f = self.h * (min(1, self.slaap / 60) if self.slaap is not None else 1); k = tuple(int(c * f) for c in k); d.vul(k); z = ZWART if sum(k) > 330 else GRIJS
        if self.t < 4: d.mid(n, 60, 24, z, True); d.mid(f"{int(self.h * 100)}% helder", 96, 13, z); d.mid(f"Gaat uit over {tijd(self.slaap)}" if self.slaap is not None else "Blijft aan", 118, 12, z); d.mid("A kleur   op/neer helder   X slaaptimer   B weg", 220, 10, z)


start(App, id='zaklamp', naam='LAMPJE', kleur=(240, 200, 90), uitleg='Je scherm als lampje: fel wit, warm leeslicht of een rustig nachtlampje dat vanzelf uitgaat.', knop='A = kleur, op/neer = helder, X = slaaptimer')
