"""KORFREGEN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.t, self.h, self.k, self.bal, self.rij, self.kx, self.ky, self.klok, self.bx = 60.0, 1.0, 0, None, 0, 250.0, 100.0, 0, 60
    def stap(self, dt, nieuw):
        self.t -= dt; self.klok += dt; self.h = klem(self.h - self.dy * dt, .3, 1.45)
        if self.score > 9: self.ky = 100 + math.sin(self.klok) * 30
        if self.score > 21: self.kx = 240 + math.sin(self.klok * .7) * 40
        if not self.bal:
            if "a" in self.vast: self.k = min(1, self.k + dt * .9)
            elif self.k > .05: v = 170 + self.k * 230; self.bal = [self.bx, 180.0, math.cos(self.h) * v, -math.sin(self.h) * v, 0]; self.k = 0; self.piep(300, .1, "sinus", 500)
            else: self.k = 0
        else:
            b = self.bal
            for _ in range(4):
                q = dt / 4; oy = b[1]; b[3] += 330 * q; b[0] += b[2] * q; b[1] += b[3] * q
                if self.kx + 22 < b[0] + 8 < self.kx + 34 and self.ky - 44 < b[1] < self.ky + 6 and b[2] > 0: b[2] *= -.6; self.piep(200, .05)
                for rx in (self.kx - 18, self.kx + 18):
                    a = math.hypot(b[0] - rx, b[1] - self.ky)
                    if 0 < a < 9: nx, ny = (b[0] - rx) / a, (b[1] - self.ky) / a; s = b[2] * nx + b[3] * ny; b[0], b[1] = rx + nx * 9, self.ky + ny * 9; b[2] -= 1.6 * s * nx if s < 0 else 0; b[3] -= 1.6 * s * ny if s < 0 else 0
                if not b[4] and oy < self.ky + 5 <= b[1] and abs(b[0] - self.kx) < 14: b[4] = 1; self.rij += 1; p = 2 + (self.rij >= 3); self.score += p; self.t = min(60, self.t + 1); self.boem(b[0], b[1], ORANJE, 20); self.piep(500 + self.rij * 60, .2, "sinus", 900)
            if b[1] > 250 or b[0] > 340 or b[0] < -20:
                if not b[4]: self.rij = 0
                self.bal = None; self.bx = random.randint(30, 130)
        if self.t <= 0: self.t = 0; self.af("TIJD OM", self.score > 14)
    def teken(self, d):
        d.vul((60, 50, 70)); d.blok(0, 196, 320, 44, (200, 140, 80)); [d.blok(0, 196 + i * 11, 320, 1, (170, 110, 60)) for i in range(4)]; x, y = self.kx, self.ky
        d.blok(x + 34, y - 20, 6, 240, GRIJS); d.blok(x + 24, y - 44, 9, 50, WIT); d.blok(x + 24, y - 22, 9, 14, ROOD); d.lijn(x - 18, y, x + 24, y, ROOD, 3)
        for i in range(5): d.lijn(x - 16 + i * 8, y, x - 9 + i * 4.5, y + 22, LICHT)
        for i in range(3): d.lijn(x - 15 + i * 2, y + 5 + i * 7, x + 15 - i * 2, y + 5 + i * 7, LICHT)
        bx, by = (self.bal[0], self.bal[1]) if self.bal else (self.bx, 180); d.blok(self.bx - 7, 186, 14, 22, BLAUW); d.rond(self.bx - 14, 178, 7, (200, 150, 110)); d.rond(bx, by, 9, ROOD if self.rij >= 3 else ORANJE); d.lijn(bx - 8, by, bx + 8, by, ZWART); d.lijn(bx, by - 8, bx, by + 8, ZWART)
        if self.rij >= 3 and rnd() < .6: self.boem(bx, by, GEEL, 1, 30)
        if not self.bal: v = 170 + self.k * 230; [d.rond(self.bx + math.cos(self.h) * v * i * .07, 180 - math.sin(self.h) * v * i * .07 + 165 * (i * .07) ** 2, 1.5, WIT) for i in range(2, 8)]; d.blok(8, 220, 100, 9, ZWART); d.blok(8, 220, self.k * 100, 9, meng(GROEN, ROOD, self.k))
        self.teken_vonken(d); self.kop(d, self.score, f"{int(self.t + .99)} s", "IN VUUR!" if self.rij >= 3 else "")


start(App, id='basketbal', naam='KORFREGEN', kleur=(220, 110, 40), uitleg='Een minuut om zoveel mogelijk ballen te gooien. De korf gaat bewegen, en drie op rij zet de bal in vuur!', knop='Op/neer = hoek, A vasthouden = kracht')
