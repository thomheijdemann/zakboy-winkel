"""BOOGSCHUTTER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.n, self.x, self.y, self.t, self.adem, self.pijl, self.vlucht, self.laatst = 10, 130.0, 90.0, 0, 1.0, [], None, ""; self.nieuw_()
    def nieuw_(self): self.wind = random.randint(-9, 9); self.r = 46 - (10 - self.n) * 2
    def stap(self, dt, nieuw):
        self.t += dt; rustig = "b" in self.vast and self.adem > 0; self.adem = klem(self.adem + (-.45 if rustig else .2) * dt, 0, 1); a = 3 if rustig else 15
        if self.vlucht:
            self.vlucht[2] += dt * 2.2
            if self.vlucht[2] >= 1:
                x, y, _ = self.vlucht; x += self.wind * 2.6; y += 6; a_ = math.hypot(x - 160, y - 116); p = max(0, 10 - int(a_ / (self.r / 10))); self.pijl.append((x, y)); self.score += p; self.laatst = f"{p} punten" + ("  ROOS!" if p == 10 else ""); self.piep(200 + p * 60, .2, "snaar"); self.vlucht = None; self.n -= 1
                if p == 10: self.boem(x, y, GEEL, 20)
                if self.n == 0: self.af("ALLE PIJLEN OP", self.score >= 50)
                else: self.nieuw_()
            return
        self.x, self.y = klem(self.x + self.dx * 55 * dt, 60, 260), klem(self.y + self.dy * 55 * dt, 50, 190); self.mx, self.my = self.x + math.sin(self.t * 2.1) * a, self.y + math.cos(self.t * 1.7) * a
        if "a" in nieuw: self.vlucht = [self.mx, self.my, 0]; self.piep(700, .15, "snaar", 200)
    def teken(self, d):
        d.vul((160, 210, 235)); d.blok(0, 130, 320, 110, (100, 170, 90)); d.lijn(140, 116, 120, 200, BRUIN, 5); d.lijn(180, 116, 200, 200, BRUIN, 5)
        for i, k in enumerate([WIT, WIT, ZWART, ZWART, BLAUW, BLAUW, ROOD, ROOD, GEEL, GEEL]): d.rond(160, 116, self.r * (10 - i) / 10, k)
        for x, y in self.pijl[-10:]: d.lijn(x, y, x + 5, y + 8, BRUIN, 2); d.rond(x, y, 1.5, ROOD)
        if self.vlucht: x, y, t = self.vlucht; d.lijn(x + (160 - x) * (1 - t) * .3 + self.wind * 2.6 * t, 240 + (y - 240) * t, x + self.wind * 2.6 * t, 250 + (y - 250) * t + 20 * (1 - t), BRUIN, 3 - 1.5 * t)
        elif self.modus == "spel": x, y = getattr(self, "mx", 130), getattr(self, "my", 90); d.rond(x, y, 11, ROOD, 1.5); d.lijn(x - 16, y, x + 16, y, ROOD); d.lijn(x, y - 16, x, y + 16, ROOD)
        self.teken_vonken(d); self.kop(d, self.score, f"{self.n} pijlen", self.laatst); d.tekst("Wind", 8, 24, 10, ZWART); d.blok(60, 30, self.wind * 3 if self.wind > 0 else 1, 5, ZWART); d.blok(60 + min(0, self.wind * 3), 30, abs(min(0, self.wind * 3)), 5, ZWART); d.tekst("Adem", 232, 24, 10, ZWART); d.blok(266, 28, self.adem * 46, 7, BLAUW)


start(App, id='boogschieten', naam='BOOGSCHUTTER', kleur=(150, 60, 60), uitleg='Tien pijlen. Let op de wind en op je trillende hand. Raak de roos!', knop='Pijltjes = mikken, A = schieten, B = adem inhouden')
