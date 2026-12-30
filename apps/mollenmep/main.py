"""MOLLENMEP: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self):
        self.c, self.g, self.t, self.w, self.mep, self.mis = [1, 1], {}, 60.0, .5, 0, 0
    def stap(self, dt, nieuw):
        self.t -= dt; self.w -= dt; self.mep -= dt
        if self.w <= 0:
            self.w = .35 + self.t * .008; p = (random.randrange(4), random.randrange(3))
            if p not in self.g: r = rnd(); self.g[p] = [0, .8 + self.t * .015, 2 if r > .82 else 1, r < .15, 0]
        for p, m in list(self.g.items()):
            m[0] += dt
            if m[0] > m[1]: del self.g[p]
        for k in nieuw:
            self.loop(k, self.c, 4, 3)
            if k == "a":
                self.mep = .15; m = self.g.get(tuple(self.c)); x, y = 50 + self.c[0] * 73, 70 + self.c[1] * 62
                if not m or m[4]: self.piep(120, .08, "ruis"); continue
                if m[3]: self.score = max(0, self.score - 30); m[4] = 1; m[0] = m[1] - .2; self.piep(300, .3, naar=100); continue
                m[2] -= 1; self.piep(700, .1, naar=250); self.boem(x, y, GEEL, 8)
                if m[2] <= 0: self.score += 10; m[4] = 1; m[0] = m[1] - .2
        if self.t <= 0: self.t = 0; self.af("TIJD OM", True)
    def teken(self, d):
        d.vul((96, 160, 70))
        for y in range(3):
            for x in range(4):
                X, Y = 50 + x * 73, 74 + y * 62; d.blok(X - 24, Y + 6, 48, 12, (70, 46, 30)); m = self.g.get((x, y))
                if m:
                    h = min(1, m[0] * 7, (m[1] - m[0]) * 7) * 30; Z = Y + 14 - h
                    if m[3]: d.blok(X - 9, Z, 18, h, BLAUW); d.vorm([(X - 10, Z + 3), (X + 10, Z + 3), (X, Z - 14)], ROOD); d.blok(X - 6, Z + 4, 12, min(h, 7), (240, 200, 160)); d.blok(X - 6, Z + 10, 12, max(0, min(8, h - 10)), WIT)
                    else:
                        d.blok(X - 13, Z, 26, h, (120, 84, 64)); d.blok(X - 7, Z + 6, 4, 4, ZWART); d.blok(X + 3, Z + 6, 4, 4, ZWART); d.blok(X - 3, Z + 11, 6, 4, ROZE)
                        if m[2] == 2: d.blok(X - 15, Z - 4, 30, 8, GRIJS); d.blok(X - 10, Z - 8, 20, 5, LICHT)
                    d.blok(X - 24, Y + 14, 48, 8, (110, 76, 46))
                if [x, y] == self.c: d.rand(X - 30, Y - 28, 60, 54, WIT, 2); a = 0 if self.mep > 0 else -16; d.lijn(X + 32, Y + 4 + a, X + 8, Y - 14 + a * 1.2, BRUIN, 4); d.blok(X - 6, Y - 26 + a * 1.2, 18, 16, ROOD)
        self.teken_vonken(d); self.kop(d, self.score, f"{int(self.t + 1)} s")


start(App, id='mollenmep', naam='MOLLENMEP', kleur=(110, 140, 60), uitleg='Mollen in de tuin! Loop naar het goede gat en mep. De mol met de helm heeft twee meppen nodig, en de tuinkabouter mag je niet raken.', knop='Pijltjes = kiezen, A = meppen')
