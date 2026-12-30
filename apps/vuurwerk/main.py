"""VUURWERK: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; S = ["Bol", "Ring", "Palm", "Knetter", "Hart"]
    def begin(self): self.x, self.s, self.p, self.v, self.auto, self.w, self.h = 160.0, 0, [], [], False, 0, [40 + rnd() * 50 for _ in range(16)]
    def pijl(self, x, s): self.p.append([x, 214, rnd() * 24 - 12, -150 - rnd() * 45, .85 + rnd() * .3, s, kies(KLEUREN[:8])]); self.piep(500, .4, "sinus", 1300)
    def knal(self, x, y, s, k):
        n = 46 if s != 3 else 60; self.piep(90, .5, "ruis")
        for i in range(n if len(self.v) < 420 else 0):
            a = i / n * 6.283; v = 70 * (rnd() ** .5) if s in (0, 3) else 66 if s == 1 else 85 * (.6 + rnd() * .4)
            if s == 4: q = a; vx, vy = 16 * math.sin(q) ** 3 * 4.4, -(13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)) * 4.4
            elif s == 2: a = -1.57 + (rnd() - .5) * 2.6; vx, vy = math.cos(a) * v, math.sin(a) * v
            else: vx, vy = math.cos(a) * v, math.sin(a) * v
            self.v.append([x, y, vx, vy, .9 + rnd() * .7, k if s != 3 else kies([WIT, GEEL, k]), s])
    def stap(self, dt, nieuw):
        self.x = klem(self.x + self.dx * 140 * dt, 16, 304)
        for k in nieuw:
            if k == "a": self.pijl(self.x, self.s)
            if k == "x": self.s = (self.s + 1) % 5
            if k == "y": self.auto = not self.auto
        if self.auto:
            self.w -= dt
            if self.w <= 0: self.w = .25 + rnd() * .9; self.pijl(30 + rnd() * 260, random.randrange(5))
        for q in self.p:
            q[0] += q[2] * dt; q[1] += q[3] * dt; q[4] -= dt
            if q[4] <= 0: self.knal(q[0], q[1], q[5], q[6])
        self.p = [q for q in self.p if q[4] > 0]; r = 1 - dt * 1.3
        for q in self.v: q[0] += q[2] * dt; q[1] += q[3] * dt; q[2] *= r; q[3] = q[3] * r + (55 if q[6] == 2 else 26) * dt; q[4] -= dt
        self.v = [q for q in self.v if q[4] > 0]
    def teken(self, d):
        d.vul((8, 10, 28)); [d.blok(i * 53 % 320, i * 37 % 150, 1, 1, GRIJS) for i in range(40)]
        for i, h in enumerate(self.h): d.blok(i * 20, 240 - h, 20, h, (18, 20, 40)); [d.blok(i * 20 + 4 + j % 2 * 7, 240 - h + 6 + j // 2 * 11, 3, 5, (200, 170, 80)) for j in range(6) if (i * 7 + j * 5) % 3 == 0]
        for q in self.p: d.blok(q[0] - 1, q[1], 2, 6, GEEL); d.blok(q[0], q[1] + 6, 1, 7, ORANJE)
        for q in self.v: d.blok(q[0] - 1, q[1] - 1, 2.5, 2.5, meng((8, 10, 28), q[5], min(1, q[4] * 1.6)))
        d.vorm([(self.x - 5, 222), (self.x + 5, 222), (self.x, 212)], WIT); d.mid(f"A pijl   X soort: {self.S[self.s]}   Y show {'uit' if self.auto else 'aan'}   B weg", 226, 10, LICHT)


start(App, id='vuurwerk', naam='VUURWERK', kleur=(40, 40, 90), uitleg='Je eigen vuurwerkshow. Kies de soort, richt en steek aan. Of laat de case een show geven.', knop='A = pijl, links/rechts = richten, X = soort, Y = show')
