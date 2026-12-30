"""MINIGOLF: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    laag, eenheid = True, " slagen"
    B = [((50, 130), (270, 130), [], [], []), ((50, 60), (270, 200), [(150, 24, 12, 130)], [], []), ((50, 200), (270, 60), [(100, 100, 12, 134), (200, 24, 12, 130)], [], []), ((40, 130), (280, 130), [(150, 100, 14, 60)], [(200, 60, 40, 140)], []), ((50, 60), (50, 200), [(10, 124, 200, 12)], [], [(240, 100, 50, 60)]),
         ((160, 210), (160, 50), [(60, 120, 80, 12), (180, 120, 80, 12)], [(140, 80, 40, 20)], [(20, 60, 40, 50), (260, 60, 40, 50)]), ((40, 210), (285, 45), [(90, 24, 10, 70), (90, 150, 10, 84), (180, 80, 10, 90), (235, 24, 10, 60)], [(110, 100, 50, 30)], []), ((40, 50), (280, 210), [(70, 80, 180, 10), (70, 170, 180, 10)], [], [(130, 100, 60, 60)]), ((160, 130), (290, 40), [(120, 90, 80, 8), (120, 90, 8, 80), (192, 90, 8, 50), (240, 24, 8, 80), (240, 150, 70, 8)], [(210, 110, 26, 30)], [(20, 180, 90, 40)])]
    def begin(self): self.baan, self.tot, self.uitslag = 0, 0, 0; self.leg()
    def leg(self): (self.x, self.y), self.gat, self.muur, self.zand, self.water = self.B[self.baan]; self.vx = self.vy = self.k = 0.0; self.h, self.sl, self.start = 0.0, 0, (self.x, self.y); self.klaar_ = 0
    def in_(self, l): return any(a <= self.x <= a + b and c <= self.y <= c + e for a, c, b, e in l)
    def stap(self, dt, nieuw):
        if self.klaar_ > 0:
            self.klaar_ -= dt
            if self.klaar_ <= 0:
                self.baan += 1
                if self.baan == 9: self.baan = 8; self.score = self.tot; self.klaar_ = 9; return self.af(f"ALLE BANEN: {self.tot}", True)
                self.leg()
            return
        v = math.hypot(self.vx, self.vy)
        if v < 4:
            self.vx = self.vy = 0; self.h += self.dx * 1.6 * dt * (.35 if "b" in self.vast else 1)
            if "a" in self.vast: self.k = min(1, self.k + dt * .7)
            elif self.k > .02: self.vx, self.vy = math.cos(self.h) * self.k * 330, math.sin(self.h) * self.k * 330; self.start = (self.x, self.y); self.k = 0; self.sl += 1; self.tot += 1; self.piep(400, .06, "ruis")
            else: self.k = 0
            return
        for _ in range(4):
            q = dt / 4; r = 1 - (4 if self.in_(self.zand) else .75) * q; self.vx *= r; self.vy *= r
            for i in (0, 1):
                ox, oy = self.x, self.y
                if i: self.y += self.vy * q
                else: self.x += self.vx * q
                if not (14 < self.x < 306 and 28 < self.y < 232) or any(a - 4 <= self.x <= a + b + 4 and c - 4 <= self.y <= c + e + 4 for a, c, b, e in self.muur):
                    self.x, self.y = ox, oy; self.piep(250, .04)
                    if i: self.vy *= -.8
                    else: self.vx *= -.8
        if self.in_(self.water): self.boem(self.x, self.y, CYAAN, 15); self.x, self.y = self.start; self.vx = self.vy = 0; self.tot += 1; self.sl += 1; self.piep(500, .3, naar=100)
        if raakt(self.x, self.y, *self.gat, 8) and v < 190: self.x, self.y = self.gat; self.vx = self.vy = 0; self.klaar_ = 1.4; self.piep(600, .3, "sinus", 1200); self.boem(*self.gat, GEEL, 25)
    def teken(self, d):
        d.vul(BRUIN); d.blok(10, 24, 300, 212, (70, 164, 90)); [d.blok(10 + i * 40, 24, 20, 212, (76, 172, 96)) for i in range(8) if i < 7 or 1]; d.blok(310, 0, 10, 240, BRUIN)
        for l, k in ((self.zand, (226, 206, 140)), (self.water, (70, 140, 210)), (self.muur, (150, 100, 60))):
            for a, c, b, e in l: d.blok(a, c, b, e, k)
        gx, gy = self.gat; d.rond(gx, gy, 7, ZWART); d.blok(gx, gy - 26, 2, 26, WIT); d.vorm([(gx + 2, gy - 26), (gx + 14, gy - 21), (gx + 2, gy - 16)], ROOD)
        if not self.vx and not self.vy and self.klaar_ <= 0:
            for i in range(1, 9): d.rond(self.x + math.cos(self.h) * i * 9, self.y + math.sin(self.h) * i * 9, 1.5, meng(WIT, ROOD, 1 if i <= self.k * 8 else 0))
        d.rond(self.x, self.y, 4, WIT); self.teken_vonken(d); self.kop(d, f"Baan {self.baan + 1}/9", f"Totaal {self.tot}", f"Slag {self.sl}" if self.klaar_ <= 0 or self.modus != "spel" else ("IN EEN KEER!" if self.sl == 1 else f"Raak in {self.sl}!"))
        if self.k: d.blok(110, 226, 100, 8, ZWART); d.blok(110, 226, self.k * 100, 8, meng(GROEN, ROOD, self.k))


start(App, id='minigolf', naam='MINIGOLF', kleur=(60, 150, 80), uitleg='Negen eigen banen met muren, zand en water. Zo min mogelijk slagen!', knop='Links/rechts = richten, A vasthouden = kracht')
