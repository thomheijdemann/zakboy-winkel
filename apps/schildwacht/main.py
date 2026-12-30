"""SCHILDWACHT: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.h, self.leven, self.m, self.t, self.w = -1.57, 5, [], 0, 1
    def stap(self, dt, nieuw):
        self.t += dt; self.w -= dt; self.h += (self.dx or ("a" in self.vast) - ("b" in self.vast)) * 4.6 * dt
        if self.w <= 0: self.w = max(.42, 1.5 - self.t * .012); self.m.append([rnd() * 6.283, 190, 42 + self.t * .5 + rnd() * 15, 1 if rnd() < .07 else 0])
        for q in list(self.m):
            q[1] -= q[2] * dt; v = abs((q[0] - self.h + math.pi) % (2 * math.pi) - math.pi); x, y = 160 + math.cos(q[0]) * q[1], 128 + math.sin(q[0]) * q[1]
            if 42 < q[1] < 52 and v < .55:
                self.m.remove(q)
                if q[3]: self.leven = min(8, self.leven + 1); self.piep(700, .2, "sinus", 1200)
                else: self.score += 1; self.piep(400, .08, naar=800)
                self.boem(x, y, ROZE if q[3] else CYAAN, 8)
            elif q[1] < 30:
                self.m.remove(q)
                if not q[3]:
                    self.leven -= 1; self.boem(x, y, ORANJE, 20); self.piep(90, .3, "ruis")
                    if self.leven <= 0: return self.af("PLANEET GERAAKT")
    def teken(self, d):
        d.vul((8, 10, 26)); [d.blok(i * 71 % 320, i * 43 % 222 + 18, 1, 1, GRIJS) for i in range(50)]
        d.rond(160, 128, 28, (50, 120, 190)); d.rond(150, 120, 10, GROEN); d.rond(171, 136, 8, GROEN); d.rond(160, 104, 5, WIT)
        for i in range(-5, 5): a, b = self.h + i * .11, self.h + (i + 1) * .11; d.lijn(160 + math.cos(a) * 45, 128 + math.sin(a) * 45, 160 + math.cos(b) * 45, 128 + math.sin(b) * 45, CYAAN, 5)
        for h, r, v, s in self.m:
            x, y = 160 + math.cos(h) * r, 128 + math.sin(h) * r
            if s: d.rond(x - 3, y, 4, ROZE); d.rond(x + 3, y, 4, ROZE); d.vorm([(x - 7, y + 1), (x + 7, y + 1), (x, y + 9)], ROZE)
            else: d.lijn(x, y, x + math.cos(h) * 16, y + math.sin(h) * 16, ORANJE, 3); d.rond(x, y, 6, BRUIN)
        self.teken_vonken(d); self.kop(d, self.score, f"Leven {self.leven}")


start(App, id='schildwacht', naam='SCHILDWACHT', kleur=(40, 90, 160), uitleg='Bescherm de planeet! Draai het schild voor de meteoren. Vang harten op voor extra leven.', knop='Links/rechts of B/A = schild draaien')
