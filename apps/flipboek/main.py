"""FLIPBOEK: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; P = [WIT, ZWART, ROOD, BLAUW, GROEN, GEEL, ORANJE, PAARS]
    def begin(self): self.f = self.data.setdefault("f", ["0" * 768]); self.i, self.c, self.k, self.sp, self.t = 0, [16, 12], 1, False, 0; self.b = list(self.f[0]); self.her = 0
    def leg(self): self.f[self.i] = "".join(self.b)
    def naar(self, i): self.leg(); self.i = i; self.b = list(self.f[i])
    def terug(self): return True
    def tik(self, dt, nieuw, vast=()):
        if self.modus == "spel" and "b" in nieuw: self.houd = set(vast); return self.stap(dt, nieuw)
        super().tik(dt, nieuw, vast)
    def bij_stop(self): self.leg()
    def stap(self, dt, nieuw):
        self.t += dt
        if self.sp:
            if self.t > .14: self.t = 0; self.naar((self.i + 1) % len(self.f))
            if nieuw: self.sp = False
            return
        v = [k for k in RICHT if k in self.vast]; self.her = self.her + dt if v else 0; r = [k for k in nieuw if k in RICHT] or (v if self.her > .28 else [])
        for k in r: self.loop(k, self.c, 32, 24)
        if self.her > .28: self.her -= .05
        q = self.c[1] * 32 + self.c[0]
        if "a" in self.vast: self.b[q] = str(self.k)
        if "b" in self.vast: self.b[q] = "0"
        for k in nieuw:
            if k == "x": self.k = self.k % 7 + 1
            if k == "l" and self.i: self.naar(self.i - 1)
            if k == "r":
                if self.i == len(self.f) - 1 and len(self.f) < 40: self.leg(); self.f.append(self.f[self.i])
                if self.i < len(self.f) - 1: self.naar(self.i + 1)
            if k == "y": self.leg(); self.sp = True
            if k == "select":
                if len(self.f) > 1: self.f.pop(self.i); self.i = min(self.i, len(self.f) - 1); self.b = list(self.f[self.i])
                else: self.b = ["0"] * 768
            if k == "start": return self.stop()
    def teken(self, d):
        d.vul((60, 50, 40)); T = 8.5; ox, oy = 24, 10; d.blok(ox, oy, 32 * T, 24 * T, WIT); o = self.f[self.i - 1] if self.i and not self.sp else None
        for i, c in enumerate(self.b):
            if c != "0": d.blok(ox + i % 32 * T, oy + i // 32 * T, T + .5, T + .5, self.P[int(c)])
            elif o and o[i] != "0": d.blok(ox + i % 32 * T, oy + i // 32 * T, T + .5, T + .5, (226, 226, 232))
        if not self.sp: d.rand(ox + self.c[0] * T - 1, oy + self.c[1] * T - 1, T + 2, T + 2, ORANJE, 2); d.blok(300, 12, 16, 16, self.P[self.k]); d.rand(299, 11, 18, 18, LICHT, 1)
        d.tekst(f"{self.i + 1}/{len(self.f)}", 2, 217, 10, GEEL); d.tekst("A teken  B gum  X kleur  L/R plaatje  Y speel  Start weg", 30, 219, 8, LICHT)


start(App, id='flipboek', naam='FLIPBOEK', kleur=(250, 170, 60), uitleg='Maak je eigen tekenfilm: teken plaatje voor plaatje in 32 bij 24 blokjes en speel hem af.', knop='A = tekenen, B = gummen, X = kleur, L/R = plaatje, Y = afspelen')
