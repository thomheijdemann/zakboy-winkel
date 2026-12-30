"""LASERDANS: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    eenheid = " s"
    def begin(self): self.x, self.y, self.t, self.l, self.w, self.sch, self.rust, self.leven, self.veilig, self.sp = 160.0, 130.0, 0, [], 1, 0, 0, 3, 0, []
    def stap(self, dt, nieuw):
        self.t += dt; self.w -= dt; self.sch -= dt; self.rust -= dt; self.veilig -= dt; self.score = int(self.t)
        if "a" in nieuw and self.rust <= 0: self.sch, self.rust = .22, .9; self.piep(500, .15, "sinus", 1100)
        v = 330 if self.sch > 0 else 120; self.x, self.y = klem(self.x + self.dx * v * dt, 18, 302), klem(self.y + self.dy * v * dt, 34, 224); self.sp = ([(self.x, self.y)] + self.sp)[:6] if self.sch > 0 else self.sp[:-1]
        if self.w <= 0:
            self.w = max(.45, 1.5 - self.t * .012); s = kies([0, 1, 2]) if self.t > 8 else kies([0, 1]); wm = max(.65, 1.15 - self.t * .005)
            if self.t > 25 and rnd() < .25: g = random.randint(0, 5); self.l += [[0, 40 + i * 48, wm, 9] for i in range(6) if i != g]
            elif s == 0: self.l.append([0, klem(self.x + random.randint(-60, 60), 20, 300), wm, 9 + rnd() * 9])
            elif s == 1: self.l.append([1, klem(self.y + random.randint(-50, 50), 36, 222), wm, 9 + rnd() * 9])
            else: self.l.append([2, rnd() * 3.14, wm, 9, self.x, self.y])
        for q in self.l:
            voor = q[2] > 0; q[2] -= dt
            if voor and q[2] <= 0: self.piep(180, .2, naar=90)
            if -.32 < q[2] <= 0 and self.sch <= 0 and self.veilig <= 0:
                a = abs(self.x - q[1]) if q[0] == 0 else abs(self.y - q[1]) if q[0] == 1 else abs((self.x - q[4]) * math.sin(q[1]) - (self.y - q[5]) * math.cos(q[1]))
                if a < q[3] + 4:
                    self.leven -= 1; self.veilig = 1.6; self.boem(self.x, self.y, ROZE, 30); self.piep(120, .4, "ruis")
                    if self.leven <= 0: return self.af(f"{int(self.t)} SECONDEN")
        self.l = [q for q in self.l if q[2] > -.32]
    def teken(self, d):
        d.vul((24, 18, 34)); [d.blok(8 + i * 38, 24, 1, 210, (40, 30, 54)) for i in range(9)]; [d.blok(8, 24 + i * 35, 304, 1, (40, 30, 54)) for i in range(7)]
        for q in self.l:
            aan = q[2] <= 0; b = q[3] * 2 * (1 - max(0, -q[2] - .2) * 6) if aan else 1.5; k = ROZE if aan else (130, 60, 90)
            if q[0] == 0: d.blok(q[1] - b / 2, 24, b, 210, k); d.blok(q[1] - b / 6, 24, b / 3, 210, WIT) if aan else 0
            elif q[0] == 1: d.blok(8, q[1] - b / 2, 304, b, k); d.blok(8, q[1] - b / 6, 304, b / 3, WIT) if aan else 0
            else: c, s = math.cos(q[1]) * 400, math.sin(q[1]) * 400; d.lijn(q[4] - c, q[5] - s, q[4] + c, q[5] + s, k, b); d.lijn(q[4] - c, q[5] - s, q[4] + c, q[5] + s, WIT, b / 3) if aan else 0
        d.blok(0, 234, 320, 6, (24, 18, 34)); [d.rond(x, y, 6 - i, (60, 130, 140)) for i, (x, y) in enumerate(self.sp)]
        if self.veilig <= 0 or int(self.t * 8) % 2: d.rond(self.x, self.y, 6, CYAAN); d.rond(self.x, self.y, 3, WIT)
        d.rand(6, 22, 308, 214, GRIJS if self.rust > 0 else CYAAN, 2); self.teken_vonken(d); self.kop(d, f"{self.t:.1f} s", f"Leven {self.leven}")


start(App, id='laserdans', naam='LASERDANS', kleur=(200, 50, 110), uitleg='Dans tussen de lasers. Eerst zie je een dunne lijn, dan komt de straal. Hoe lang houd jij het vol?', knop='Pijltjes = bewegen, A = schuiven (even onraakbaar)')
