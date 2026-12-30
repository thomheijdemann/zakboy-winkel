"""PENALTYKONING: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    score = None
    def begin(self): self.wij, self.zij, self.nr, self.fase = [], [], 0, "mik"; self.score = 0; self.t = 0; self.x, self.y, self.bal, self.kp, self.txt = 160.0, 90.0, None, 160.0, ""; self.keep_x = 0
    def stap(self, dt, nieuw):
        self.t += dt; schiet = self.nr % 2 == 0
        if self.fase == "mik":
            if schiet:
                self.x = 160 + math.sin(self.t * (1.9 + self.nr * .1)) * 112
                self.y = klem(self.y + self.dy * 80 * dt, 66, 136)
                if "a" in nieuw: g = kies([-1, 0, 1]); hoek = -1 if self.x < 125 else 1 if self.x > 195 else 0; self.kd = hoek if rnd() < .3 + self.nr * .02 else g; self.doel = (self.x, self.y); self.gaan()
            else:
                if self.t > 1.2 + self.w: self.doel = (kies([84, 160, 236]) + random.randint(-14, 14), random.randint(76, 130)); self.kd = self.dx; self.gaan()
        elif self.fase == "vlieg":
            self.v += dt * 2.1
            if self.nr % 2 and self.v < .45 and self.dx: self.kd = self.dx
            self.kp += (160 + self.kd * 72 - self.kp) * min(1, dt * 7)
            if self.v >= 1:
                x, y = self.doel; mis = not (58 < x < 262 and y > 62); stop = abs(self.kp - x) < 32; goal = not mis and not stop; (self.wij if schiet else self.zij).append(goal); self.txt = "NAAST!" if mis else "GEHOUDEN!" if stop else "GOAL!"; self.fase, self.v = "uitslag", 0
                if goal: self.boem(x, y, GEEL if schiet else ROOD, 25); self.piep(500 if schiet else 200, .4, "sinus", 1000 if schiet else 100)
                else: self.piep(150, .2, "ruis")
        else:
            self.v += dt
            if self.v > 1.2:
                self.nr += 1; self.fase, self.t, self.w, self.kp, self.kd = "mik", 0, rnd(), 160.0, 0; a, b = sum(self.wij), sum(self.zij); self.score = a
                if self.nr >= 10 and self.nr % 2 == 0 and a != b: self.af(f"{a} - {b}  " + ("GEWONNEN" if a > b else "VERLOREN"), a > b)
    def gaan(self): self.fase, self.v = "vlieg", 0; self.piep(180, .1, "ruis")
    def teken(self, d):
        d.vul((40, 60, 90)); [d.blok(i * 10, 24 + i * 7 % 5 + r * 9, 7, 7, KLEUREN[(i * 7 + r * 3) % 8]) for i in range(32) for r in range(4)]; d.blok(0, 140, 320, 100, (70, 160, 80)); d.blok(0, 170, 320, 24, (78, 172, 88)); d.blok(0, 216, 320, 24, (78, 172, 88))
        d.blok(56, 60, 208, 80, (30, 44, 60)); [d.lijn(56 + i * 13, 60, 56 + i * 13, 140, (90, 110, 130)) for i in range(17)]; [d.lijn(56, 60 + i * 13, 264, 60 + i * 13, (90, 110, 130)) for i in range(7)]; d.blok(52, 56, 216, 5, WIT); d.blok(52, 56, 5, 86, WIT); d.blok(263, 56, 5, 86, WIT)
        schiet = self.nr % 2 == 0; k = ORANJE if schiet else BLAUW; x = self.kp; h = (x - 160) * .4; d.lijn(x - h * .3, 138, x + h * .4, 104, k, 14); d.lijn(x + h * .4, 108, x + h - 18, 88, k, 5); d.lijn(x + h * .4, 108, x + h + 18, 88, k, 5); d.rond(x + h * .6, 94, 8, (240, 200, 160))
        if self.fase == "mik": bx, by, r = 160, 208, 9
        else: v = 1 if self.fase == "uitslag" else self.v; bx, by, r = 160 + (self.doel[0] - 160) * v, 208 + (self.doel[1] - 208) * v - math.sin(v * 3.14) * 14, 9 - 4 * v
        d.rond(bx, by, r, WIT); d.rond(bx, by, r * .4, ZWART)
        if self.fase == "mik" and schiet: d.rond(self.x, self.y, 9, GEEL, 2); d.rond(self.x, self.y, 2, GEEL)
        if self.fase == "mik": d.mid("Jij schiet: A op het goede moment" if schiet else "Jij keept: houd links of rechts vast!", 148, 10)
        if self.fase == "uitslag": d.mid(self.txt, 160, 26, GEEL, True)
        self.teken_vonken(d); d.blok(0, 0, 320, 18, DONKER)
        for l, x, k in ((self.wij, 60, BLAUW), (self.zij, 252, ORANJE)): d.blok(x - 50, 3, 34, 12, k); [d.rond(x + i * 11, 9, 4, GROEN if (l[-5:] + [None] * 5)[i] else ROOD if (l[-5:] + [None] * 5)[i] is False else GRIJS) for i in range(5)]
        d.mid(f"{sum(self.wij)} - {sum(self.zij)}", 1, 13)


start(App, id='penalty', naam='PENALTYKONING', kleur=(40, 140, 70), uitleg="Schiet penalty's en houd ze daarna zelf tegen. Vijf om vijf, gelijk is doorgaan!", knop='Richten met de pijltjes, A = schieten of duiken')
