"""MAANLANDER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.lev, self.leven = 0, 3; self.nieuw_maan()
    def nieuw_maan(self):
        self.lev += 1; self.x, self.y, self.vx, self.vy, self.h, self.br = 40.0, 40.0, 25 + self.lev * 2, 0, 0, 100.0; y = 190; self.g = []
        for i in range(17): y = klem(y + random.randint(-30, 30), 130, 225); self.g.append(y)
        b = 3 if self.lev < 3 else 2; self.p = random.randint(5, 13); self.br_ = b
        for i in range(b): self.g[self.p + i] = self.g[self.p]
        self.wind = 0 if self.lev < 4 else random.randint(-9, 9); self.vuur = False
    def hoogte(self, x): i = klem(int(x // 20), 0, 15); return self.g[i] + (self.g[i + 1] - self.g[i]) * klem(x / 20 - i, 0, 1)
    def stap(self, dt, nieuw):
        self.h = klem(self.h + self.dx * 2.2 * dt, -1.5, 1.5); self.vuur = bool({"op", "a"} & self.vast) and self.br > 0
        if self.vuur:
            self.vx += math.sin(self.h) * 52 * dt; self.vy -= math.cos(self.h) * 52 * dt; self.br -= 11 * dt
            if rnd() < .3: self.piep(90, .1, "ruis")
        self.vy += 17 * dt; self.vx += self.wind * dt; self.x = klem(self.x + self.vx * dt, 6, 314); self.y += self.vy * dt
        if self.x in (6, 314): self.vx = 0
        if self.y < 24: self.y, self.vy = 24, max(0, self.vy)
        if self.y + 9 >= min(self.hoogte(self.x - 7), self.hoogte(self.x + 7)):
            goed = self.p * 20 <= self.x - 6 and self.x + 6 <= (self.p + self.br_ - 1) * 20 and self.vy < 24 and abs(self.vx) < 14 and abs(self.h) < .28
            if goed: self.score += 100 + int(self.br) + self.lev * 10; self.piep(500, .4, "sinus", 1000); self.nieuw_maan()
            else:
                self.boem(self.x, self.y, ORANJE, 40); self.piep(80, .5, "ruis"); self.leven -= 1; self.lev -= 1
                self.nieuw_maan() if self.leven else self.af("NEERGESTORT")
    def teken(self, d):
        d.vul((10, 10, 20))
        for i in range(40): d.blok(i * 97 % 320, i * 53 % 200 + 18, 1, 1, LICHT)
        d.rond(270, 50, 18, (70, 130, 200)); d.rond(264, 46, 7, (90, 170, 110))
        d.vorm([(0, 240)] + [(i * 20, y) for i, y in enumerate(self.g)] + [(320, 240)], (130, 130, 140)); d.blok(self.p * 20, self.g[self.p], (self.br_ - 1) * 20, 4, GROEN)
        c, s = math.cos(self.h), math.sin(self.h); p = lambda a, b: (self.x + a * c - b * s, self.y + a * s + b * c)
        if self.vuur: d.vorm([p(-3, 6), p(3, 6), p(0, 14 + rnd() * 7)], ORANJE)
        d.lijn(*p(-4, 4), *p(-8, 9), LICHT, 1); d.lijn(*p(4, 4), *p(8, 9), LICHT, 1); d.vorm([p(-6, 5), p(-6, -3), p(-3, -8), p(3, -8), p(6, -3), p(6, 5)], WIT); d.vorm([p(-2, -5), p(2, -5), p(2, -1), p(-2, -1)], CYAAN)
        self.teken_vonken(d); self.kop(d, self.score, f"Leven {self.leven}", f"Maan {self.lev}"); d.tekst("Val", 6, 22, 9, GRIJS); d.blok(30, 25, klem(self.vy, 0, 60), 5, GROEN if self.vy < 24 else ROOD); d.tekst("Tank", 6, 34, 9, GRIJS); d.blok(30, 37, max(0, self.br) * .6, 5, GEEL)
        if self.wind: d.tekst(f"Wind {'>' if self.wind > 0 else '<'} {abs(self.wind)}", 6, 46, 9, CYAAN)


start(App, id='maanlander', naam='MAANLANDER', kleur=(90, 90, 110), uitleg='Land zacht en recht op het groene platform. Hoe minder brandstof je gebruikt, hoe meer punten.', knop='Op of A = motor, links/rechts = draaien')
