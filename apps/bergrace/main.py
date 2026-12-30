"""BERGRACE: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self):
        self.pos, self.x, self.v, self.t, self.bocht, self.deel = 0.0, 0.0, 0.0, 40.0, [], 0
        for i in range(60): b = kies([0, 0, 1, -1, 2, -2, 3, -3]); self.bocht += [b * min(1, j / 10, (39 - j) / 10) for j in range(40)]
        self.n = len(self.bocht); self.auto = [[i * 47 + 40.0, kies([-.6, 0, .6]), 60 + rnd() * 50, KLEUREN[i % 8]] for i in range(24)]; self.lucht = 0; self.haal = 0; self.stuur = 0
    def stap(self, dt, nieuw):
        self.t -= dt; top = 230
        self.v = klem(self.v + (90 if "a" in self.vast else -170 if "b" in self.vast else -40) * dt, 0, top)
        if abs(self.x) > 1.05 and self.v > 70: self.v -= 190 * dt
        b = self.bocht[int(self.pos) % self.n]; self.stuur = self.dx
        self.x = klem(self.x + (self.dx * 1.9 * min(1, self.v / 90) - b * .45 * (self.v / top) ** 2) * dt, -1.7, 1.7); self.lucht += b * self.v * dt * .05; oud = self.pos; self.pos += self.v * dt * .13
        for a in self.auto:
            voor = a[0] - self.pos; a[0] += a[2] * dt * .13; na = a[0] - self.pos
            if voor > 0 >= na: self.haal += 1
            if 0 < na < .9 and abs(a[1] - self.x) < .42 and self.v > a[2]: self.v = a[2] * .5; self.piep(120, .25, "ruis"); self.boem(160, 190, ORANJE, 12)
            if na < -6: a[0] = self.pos + 90 + rnd() * 60; a[1] = kies([-.6, 0, .6])
        if int(self.pos // 150) > int(oud // 150): self.t += 17 - min(6, self.pos // 600); self.deel += 1; self.piep(600, .3, "sinus", 1200)
        self.score = int(self.pos * 2) + self.haal * 10
        if self.t <= 0: self.t = 0; self.af("TIJD OM")
    def teken(self, d):
        d.vul((130, 196, 240))
        for i in range(8): x = (i * 90 - self.lucht * 6) % 720 - 120; d.vorm([(x, 104), (x + 50, 60 + i * 13 % 26), (x + 110, 104)], (120, 140, 170)); d.vorm([(x + 38, 72 + i * 13 % 26 * .75), (x + 50, 60 + i * 13 % 26), (x + 64, 73 + i * 13 % 26 * .75)], WIT)
        d.blok(0, 104, 320, 136, (80, 160, 80)); f = self.pos % 1; i0 = int(self.pos); cx, dx = 0.0, 0.0; p = []
        for i in range(34):
            z = i + 1 - f
            if z < .35: z = .35
            s = 1 / z; dx += self.bocht[(i0 + i) % self.n] * .02; cx += dx; p.append((160 + (cx * 6 - self.x * 120) * s + cx * 9, 104 + 118 * s if z > .9 else 240, 135 * s, i0 + i))
        for i in range(len(p) - 1, 0, -1):
            (x1, y1, w1, n), (x2, y2, w2, _) = p[i - 1], p[i]
            if y1 <= y2: continue
            l = n // 2 % 2; d.blok(0, y2, 320, y1 - y2 + 1, (70, 148, 72) if l else (84, 164, 84))
            for w, k in ((1.14, WIT if l else ROOD), (1, (92, 92, 100) if l else (84, 84, 92))): d.vorm([(x1 - w1 * w, y1), (x1 + w1 * w, y1), (x2 + w2 * w, y2), (x2 - w2 * w, y2)], k)
            if l: d.vorm([(x1 - w1 * .03, y1), (x1 + w1 * .03, y1), (x2 + w2 * .03, y2), (x2 - w2 * .03, y2)], WIT)
            if n % 150 == 0 and n: d.blok(x2 - w2 * 1.2, y2 - w2 * 1.3, w2 * .1, w2 * 1.3, GEEL); d.blok(x2 + w2 * 1.1, y2 - w2 * 1.3, w2 * .1, w2 * 1.3, GEEL); d.blok(x2 - w2 * 1.2, y2 - w2 * 1.45, w2 * 2.4, w2 * .22, GEEL)
            elif n % 5 == 0: s = 1 if n % 2 else -1; bx = x2 + s * w2 * 1.6; d.blok(bx - w2 * .04, y2 - w2 * .4, w2 * .08, w2 * .4, BRUIN); d.vorm([(bx - w2 * .25, y2 - w2 * .25), (bx + w2 * .25, y2 - w2 * .25), (bx, y2 - w2 * .9)], (40, 110, 60))
            for a in self.auto:
                if int(a[0]) == n + 1: self.auto_(d, x2 + a[1] * w2 * .8, y2, w2 * .3, a[3])
        self.auto_(d, 160 + self.stuur * 5, 232, 34, ROOD); self.teken_vonken(d); self.kop(d, self.score, f"{int(self.v)} km/u", f"{int(self.t + .99)} s")
    def auto_(self, d, x, y, b, k): d.blok(x - b, y - b * .28, b * .4, b * .3, ZWART); d.blok(x + b * .6, y - b * .28, b * .4, b * .3, ZWART); d.blok(x - b, y - b * .7, b * 2, b * .5, k); d.blok(x - b * .7, y - b * 1.1, b * 1.4, b * .45, meng(k, ZWART, .4)); d.blok(x - b * .9, y - b * .55, b * .3, b * .16, GEEL); d.blok(x + b * .6, y - b * .55, b * .3, b * .16, GEEL)


start(App, id='bergrace', naam='BERGRACE', kleur=(200, 50, 50), uitleg='Scheur over de bergweg en haal iedereen in. Haal de volgende boog voordat je tijd op is!', knop='Links/rechts = sturen, A = gas, B = remmen')
