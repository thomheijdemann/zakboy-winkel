"""PAARDENTOCHT: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    standen = ("5 x 5", "6 x 6", "8 x 8"); eenheid = " vakjes"
    def begin(self): self.n = [5, 6, 8][self.stand]; self.pad, self.c = [(0, 0)], [2, 1]
    def mag(self, p): return [(p[0] + a, p[1] + b) for a, b in ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)) if 0 <= p[0] + a < self.n and 0 <= p[1] + b < self.n and (p[0] + a, p[1] + b) not in self.pad]
    def stap(self, dt, nieuw):
        for k in nieuw:
            self.loop(k, self.c, self.n, self.n); p = tuple(self.c)
            if k == "b" and len(self.pad) > 1: self.pad.pop(); self.piep(200, .06, "sinus")
            if k == "a":
                if p in self.mag(self.pad[-1]):
                    self.pad.append(p); self.piep(250 + len(self.pad) * 12, .1, "snaar"); self.score = len(self.pad)
                    if len(self.pad) == self.n ** 2: return self.af("HET HELE BORD!", True)
                    if not self.mag(p): self.piep(150, .3, naar=80)
                elif not self.mag(self.pad[-1]): self.score = len(self.pad); return self.af("VAST", False)
                else: self.piep(130, .1)
    def teken(self, d):
        d.vul((40, 32, 52)); T = 212 / self.n; ox, oy = 54, 22; m = self.mag(self.pad[-1]); f = lambda p: (ox + (p[0] + .5) * T, oy + (p[1] + .5) * T)
        for x in range(self.n):
            for y in range(self.n):
                X, Y = ox + x * T, oy + y * T; g = (x, y) in self.pad; d.blok(X, Y, T, T, ((120, 90, 160) if g else (226, 216, 236) if (x + y) % 2 == 0 else (190, 176, 208)))
                if (x, y) in m: d.rond(X + T / 2, Y + T / 2, 5, GROEN)
        for a, b in zip(self.pad, self.pad[1:]): d.lijn(*f(a), *f(b), (170, 140, 210), 2)
        x, y = f(self.pad[-1]); s = T / 30; d.vorm([(x - 8 * s, y + 11 * s), (x - 6 * s, y + 2 * s), (x - 11 * s, y - 1 * s), (x - 9 * s, y - 5 * s), (x - 2 * s, y - 11 * s), (x + 3 * s, y - 12 * s), (x + 8 * s, y - 4 * s), (x + 8 * s, y + 11 * s)], WIT); d.rond(x - 2 * s, y - 5 * s, 1.5 * s, ZWART)
        d.rand(ox + self.c[0] * T, oy + self.c[1] * T, T, T, GEEL, 3); self.kop(d, f"{len(self.pad)}/{self.n ** 2}", "" if m else "Vast! B = terug, A = klaar")


start(App, id='paardentocht', naam='PAARDENTOCHT', kleur=(120, 90, 160), uitleg='Spring als het schaakpaard over het bord. Elk vakje maar een keer. Hoeveel haal jij er?', knop='Pijltjes = kiezen, A = springen, B = terug')
