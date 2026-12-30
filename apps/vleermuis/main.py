"""VLEERMUISGROT: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self):
        self.y, self.vy, self.t, self.af_, self.m, self.vl, self.pal, self.punt = 120, 0, 0, 0, [120] * 42, [], [], 0
        self.doel = 120
    def stap(self, dt, nieuw):
        self.t += dt; v = 95 + self.t * 1.6; self.af_ += v * dt
        self.vy = klem(self.vy + (-330 if "a" in self.vast or "op" in self.vast else 300) * dt, -130, 150); self.y += self.vy * dt
        for q in self.vl + self.pal: q[0] -= v * dt
        while self.af_ >= 8:
            self.af_ -= 8; self.punt += 1
            if self.punt % 9 == 0: self.doel = random.randint(75, 175)
            self.m = self.m[1:] + [self.m[-1] + klem(self.doel - self.m[-1], -5, 5)]
            if rnd() < .05: self.vl.append([325, self.m[-1] + random.randint(-25, 25)])
            if self.punt > 60 and self.punt % 30 == 0: self.pal.append([325, self.m[-1] + kies([-1, 1]) * self.half() * .55])
        for q in self.vl:
            if raakt(q[0], q[1], 60, self.y, 14): q[0] = -50; self.score += 10; self.piep(900, .1, "sinus", 1300); self.boem(60, self.y, GEEL, 6)
        self.vl, self.pal = [q for q in self.vl if q[0] > -9], [q for q in self.pal if q[0] > -9]
        n = self.punt // 5; self.score += n - getattr(self, "_n", 0) if n > getattr(self, "_n", 0) else 0; self._n = n
        if abs(self.y - self.m[8]) > self.half() - 5 or any(abs(q[0] - 60) < 11 and abs(q[1] - self.y) < 19 for q in self.pal): self.boem(60, self.y, PAARS, 25); self.af("GEBOTST")
    def half(self):
        return max(42, 78 - self.t * .7)
    def teken(self, d):
        d.vul((26, 20, 38)); h = self.half()
        b = [(i * 8 - self.af_, m - h + math.sin((i + self.punt) * 1.3) * 4) for i, m in enumerate(self.m)]
        o = [(i * 8 - self.af_, m + h + math.sin((i + self.punt) * 1.7) * 4) for i, m in enumerate(self.m)]
        d.vorm([(-9, 0)] + b + [(330, 0)], (70, 50, 84)); d.vorm([(-9, 240)] + o + [(330, 240)], (70, 50, 84))
        for q in self.pal: d.blok(q[0] - 6, q[1] - 14, 12, 28, (120, 90, 130))
        for q in self.vl: d.blok(q[0] - 2, q[1] - 2, 5, 5, GEEL); d.blok(q[0] - 4, q[1] - 4, 9, 2, WIT)
        y, w = self.y, 7 if ("a" in self.vast and int(self.t * 14) % 2) else -4
        d.vorm([(60, y), (44, y - w), (50, y + 5)], (180, 130, 220)); d.vorm([(60, y), (76, y - w), (70, y + 5)], (180, 130, 220)); d.rond(60, y, 6, PAARS); d.blok(61, y - 3, 2, 2, WIT); d.blok(56, y - 9, 3, 5, PAARS); d.blok(62, y - 9, 3, 5, PAARS)
        self.teken_vonken(d); self.kop(d, self.score, f"{int(self.t)} s")


start(App, id='vleermuis', naam='VLEERMUISGROT', kleur=(84, 58, 120), uitleg='Vlieg met de vleermuis door de grot. Hij wordt steeds smaller. Pak de vliegjes voor extra punten!', knop='A vasthouden = omhoog, loslaten = omlaag')
