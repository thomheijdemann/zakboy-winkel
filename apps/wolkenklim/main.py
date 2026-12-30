"""WOLKENKLIM: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self):
        self.x, self.y, self.vx, self.vy, self.cam, self.t = 160, 200.0, 0, -300, 0.0, 0
        self.w = [[160, 220, 0, 0]]; self.top = 220
        self.maak()
    def maak(self):
        while self.top > self.cam - 60:
            self.top -= random.randint(26, 38 + min(26, int(-self.top / 260)))
            r = rnd(); m = min(.5, -self.top / 6000)
            self.w.append([random.randint(28, 292), self.top, 1 if r < m * .6 else 2 if r < m else 3 if r > .95 else 0, rnd() * 6])
    def stap(self, dt, nieuw):
        self.t += dt; self.vx += (self.dx * 190 - self.vx) * min(1, dt * 8); self.x = (self.x + self.vx * dt) % 320; oud = self.y; self.vy += 520 * dt; self.y += self.vy * dt
        for w in list(self.w):
            if w[2] == 1: w[0] = klem(w[0] + math.sin(self.t * 1.5 + w[3]) * 60 * dt, 25, 295)
            if self.vy > 0 and oud <= w[1] <= self.y + 2 and abs(w[0] - self.x) < 28:
                self.vy = -520 if w[2] == 3 else -305; self.piep(300, .12, "sinus", 1200 if w[2] == 3 else 600)
                if w[2] == 2: self.w.remove(w); self.boem(w[0], w[1], GRIJS, 10)
        self.cam = min(self.cam, self.y - 110); self.maak(); self.w = [w for w in self.w if w[1] < self.cam + 260]
        self.score = max(self.score, int(-self.cam / 10))
        if self.y > self.cam + 260: self.af("GEVALLEN")
    def teken(self, d):
        h = min(1, self.score / 900); d.vul(meng((140, 205, 245), (24, 26, 70), h))
        for i in range(24):
            if h > .35: d.blok(i * 83 % 320, (i * 57 - self.cam * .1) % 240, 2, 2, WIT)
        for x, y, s, _ in self.w:
            y -= self.cam; k = {0: WIT, 1: (200, 235, 255), 2: (130, 136, 156), 3: WIT}[s]
            d.blok(x - 24, y, 48, 8, k); d.blok(x - 16, y - 4, 20, 5, k); d.blok(x + 2, y - 2, 14, 4, k)
            if s == 3: d.blok(x - 6, y - 11, 12, 8, ROZE); d.blok(x - 8, y - 13, 16, 3, ROOD)
        y = self.y - self.cam; d.blok(self.x - 9, y - 20, 18, 16, GROEN); d.blok(self.x - 7, y - 4, 5, 4, DONKER); d.blok(self.x + 2, y - 4, 5, 4, DONKER)
        k = 3 if self.vx > 0 else -3; d.blok(self.x - 5 + k, y - 16, 4, 5, WIT); d.blok(self.x + 1 + k, y - 16, 4, 5, WIT); d.blok(self.x - 4 + k, y - 14, 2, 2, ZWART); d.blok(self.x + 2 + k, y - 14, 2, 2, ZWART)
        self.teken_vonken(d, 0, self.cam); self.kop(d, f"{self.score} m")


start(App, id='wolkenklim', naam='WOLKENKLIM', kleur=(90, 170, 230), uitleg='Spring van wolk naar wolk, zo hoog als je kan. Donkere wolken breken en veren geven een superspring!', knop='Links/rechts = sturen')
