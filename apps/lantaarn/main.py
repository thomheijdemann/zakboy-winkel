"""LANTAARN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.lev = 0; self.maak()
    def maak(self):
        self.lev += 1; n = 9 + min(self.lev, 9) * 2; self.n = n; self.v = {(1, 1)}; st = [(1, 1)]
        while st:
            x, y = st[-1]; o = [(a, b) for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)) if 0 < x + a < n and 0 < y + b < n and (x + a, y + b) not in self.v]
            if o: a, b = kies(o); self.v |= {(x + a // 2, y + b // 2), (x + a, y + b)}; st.append((x + a, y + b))
            else: st.pop()
        self.x, self.y, self.px, self.py = 1, 1, 1.0, 1.0; self.uit = (n - 2, n - 2); self.lamp = min(1, getattr(self, "lamp", 1) + .3) if self.lev > 1 else 1.0; s = list(self.v - {(1, 1), self.uit}); self.olie = set(random.sample(s, 2 + n // 5)); self.sp = {(1, 1)}
    def stap(self, dt, nieuw):
        self.lamp -= dt * (.018 + self.lev * .001); self.px += (self.x - self.px) * min(1, dt * 16); self.py += (self.y - self.py) * min(1, dt * 16)
        if abs(self.px - self.x) + abs(self.py - self.y) < .35 and (self.dx or self.dy):
            for p in ((self.x + self.dx, self.y), (self.x, self.y + self.dy)):
                if p != (self.x, self.y) and p in self.v: self.x, self.y = p; self.sp.add(p); self.piep(90, .03, "ruis"); break
        p = (self.x, self.y)
        if p in self.olie: self.olie.remove(p); self.lamp = min(1, self.lamp + .35); self.piep(500, .2, "sinus", 900)
        if p == self.uit: self.score = self.lev; self.piep(400, .4, "sinus", 1000); self.maak()
        if self.lamp <= 0: self.lamp = 0; self.af("HET LICHT IS UIT")
    def teken(self, d):
        d.vul(ZWART); s = 22; cx, cy = self.px * s - 149, self.py * s - 118; r = 1.6 + self.lamp * 3.6
        for y in range(max(0, int(self.py - 6)), min(self.n, int(self.py + 7))):
            for x in range(max(0, int(self.px - 8)), min(self.n, int(self.px + 9))):
                a = math.hypot(x - self.px, y - self.py)
                if a > r: continue
                l = (1 - a / r) ** .8; v = (x, y) in self.v; k = meng((10, 9, 8), (230, 190, 120) if v else (110, 74, 50), l); X, Y = x * s - cx, y * s - cy; d.blok(X, Y, s, s, k)
                if v and (x, y) in self.sp: d.blok(X + 9, Y + 9, 3, 3, meng(ZWART, (190, 140, 80), l))
                if (x, y) in self.olie: d.blok(X + 6, Y + 7, 10, 11, meng(ZWART, ORANJE, l)); d.blok(X + 9, Y + 3, 4, 5, meng(ZWART, WIT, l))
                if (x, y) == self.uit: d.blok(X + 3, Y + 1, 16, 21, meng(ZWART, GROEN, l)); d.rond(X + 15, Y + 12, 2, meng(ZWART, GEEL, l))
        d.blok(154, 118, 12, 15, ROOD); d.rond(160, 114, 6, (240, 200, 160)); d.rond(169, 124, 4, GEEL if self.lamp > .25 else ORANJE); self.kop(d, f"Doolhof {self.lev}", "", ""); d.tekst("Lamp", 190, 2, 11); d.blok(226, 5, 88, 8, ZWART); d.blok(226, 5, self.lamp * 88, 8, GEEL if self.lamp > .25 else ROOD)


start(App, id='lantaarn', naam='LANTAARN', kleur=(60, 50, 40), uitleg='Een donker doolhof en een lamp die langzaam uitgaat. Pak olie, vind de deur. Elk doolhof wordt groter.', knop='Pijltjes = lopen')
