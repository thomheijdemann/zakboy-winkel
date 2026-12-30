"""REKENRACE: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    standen = ("Plus en min tot 20", "Keer en delen", "Alles tot 100")
    def begin(self): self.ik, self.an, self.v, self.t, self.goed, self.fl = 0.0, 0.0, 0.0, 0, 0, 0; self.som()
    def som(self):
        s = self.stand; o = kies("+-" if s == 0 else "x:" if s == 1 else "+-x:")
        if o in "+-":
            m = 20 if s == 0 else 100; a, b = random.randint(1, m - 1), random.randint(1, m - 1)
            if o == "+": a, b = min(a, m - 1), random.randint(1, m - min(a, m - 1)); u = a + b
            else: a, b = max(a, b), min(a, b); u = a - b
        else: a, b = random.randint(2, 10), random.randint(2, 10); u = a * b; a, b, u = (a, b, u) if o == "x" else (u, a, b)
        f = {u}
        while len(f) < 4: f.add(max(0, u + kies([-10, -3, -2, -1, 1, 2, 3, 10, random.randint(-9, 9)])))
        f = list(f); random.shuffle(f); self.vr, self.u, self.k, self.t = f"{a} {o} {b}", u, f, 0
    def stap(self, dt, nieuw):
        self.t += dt; self.fl -= dt; self.v += (18 - self.v) * dt * .7 if self.v > 18 else 6 * dt; self.ik += self.v * dt; self.an += (23 + self.goed * .35 + [0, 0, 2][self.stand]) * dt
        for k in nieuw:
            if k in RICHT:
                if self.k[["op", "links", "rechts", "neer"].index(k)] == self.u: self.goed += 1; self.v += 24 + max(0, 5 - self.t) * 5; self.score += 10 + int(max(0, 5 - self.t) * 4); self.piep(500, .15, "sinus", 1000)
                else: self.v *= .35; self.fl = .5; self.piep(150, .25)
                self.som(); break
        if self.ik >= 1000 or self.an >= 1000: w = self.ik >= self.an; self.score += 200 * w; self.af("EERSTE!" if w else "TWEEDE", w)
    def teken(self, d):
        d.vul((130, 200, 230)); d.blok(0, 60, 320, 70, (100, 170, 90)); d.blok(0, 72, 320, 46, (80, 80, 90)); [d.blok((i * 40 - self.ik * 4) % 360 - 40, 94, 20, 3, WIT) for i in range(9)]; [(d.blok((i * 90 - self.ik * 2) % 360 - 30, 40, 6, 22, BRUIN), d.rond((i * 90 - self.ik * 2) % 360 - 27, 36, 13, (60, 140, 70))) for i in range(4)]
        for x, y, k in ((90, 98, ROOD), (90 + klem((self.an - self.ik) * 2.2, -140, 260), 76, BLAUW)): d.blok(x, y, 38, 9, k); d.blok(x + 8, y - 7, 18, 8, meng(k, WIT, .4)); d.rond(x + 8, y + 10, 4.5, ZWART); d.rond(x + 30, y + 10, 4.5, ZWART); d.blok(x - 10, y + 2, 10, 4, ORANJE) if k == ROOD and self.v > 30 else 0
        d.blok(10, 24, 300, 6, ZWART); d.blok(10, 24, min(300, self.an * .3), 3, BLAUW); d.blok(10, 27, min(300, self.ik * .3), 3, ROOD); d.blok(0, 130, 320, 110, DONKER if self.fl <= 0 else (90, 30, 34)); d.mid(self.vr.replace("x", "x"), 172, 20, GEEL)
        for (x, y), n, k in zip(((160, 136), (50, 172), (270, 172), (160, 206)), self.k, KLEUREN): d.blok(x - 36, y, 72, 28, k); d.mid(str(n), y + 4, 16, WIT, x=x)
        self.kop(d, self.score, f"{self.goed} goed")


start(App, id='rekenrace', naam='REKENRACE', kleur=(220, 90, 50), uitleg='Race tegen de blauwe auto door sommen goed te maken. Hoe sneller je antwoordt, hoe meer turbo!', knop='Pijltje = antwoord kiezen')
