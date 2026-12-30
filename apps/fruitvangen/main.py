"""FRUITVANGER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    S = [("appel", ROOD, 10), ("peer", GROEN, 15), ("pruim", PAARS, 20), ("citroen", GEEL, 10), ("bom", ZWART, 0), ("ster", CYAAN, 5)]
    def begin(self):
        self.x, self.val, self.leven, self.t, self.wacht, self.groot, self.rij = 160, [], 3, 0, 0, 0, 0
    def stap(self, dt, nieuw):
        self.t += dt; self.groot -= dt; self.wacht -= dt; self.x = klem(self.x + self.dx * (270 if "a" in self.vast else 170) * dt, 24, 296)
        if self.wacht <= 0:
            self.wacht = max(.28, .95 - self.t * .009); r = rnd(); self.val.append([random.randint(16, 304), -10, 4 if r < .22 else 5 if r > .97 else random.randint(0, 3), 70 + rnd() * 40 + self.t])
        b = 40 if self.groot > 0 else 24
        for v in list(self.val):
            v[1] += v[3] * dt
            if 196 < v[1] < 214 and abs(v[0] - self.x) < b:
                self.val.remove(v)
                if v[2] == 4: self.leven -= 1; self.rij = 0; self.boem(v[0], 200, ORANJE, 30); self.piep(100, .4, "ruis")
                else:
                    self.rij += 1; self.score += self.S[v[2]][2] + min(20, self.rij); self.boem(v[0], 198, self.S[v[2]][1], 6); self.piep(500 + min(20, self.rij) * 40, .08, "sinus")
                    if v[2] == 5: self.groot = 8
            elif v[1] > 232:
                self.val.remove(v)
                if v[2] < 4: self.leven -= 1; self.rij = 0; self.piep(220, .2, naar=110)
        if self.leven <= 0: self.af("OP IS OP")
    def teken(self, d):
        d.vul((150, 210, 240)); d.blok(0, 214, 320, 26, (90, 170, 80)); d.blok(20, 90, 14, 124, BRUIN); d.rond(27, 84, 34, (70, 150, 70)); d.blok(286, 100, 14, 114, BRUIN); d.rond(293, 92, 34, (70, 150, 70))
        for x, y, s, _ in self.val:
            k = self.S[s][1]
            if s == 5: d.vorm([(x + math.cos(i * .628 - 1.57) * (9 if i % 2 == 0 else 4), y + math.sin(i * .628 - 1.57) * (9 if i % 2 == 0 else 4)) for i in range(10)], GEEL)
            else: d.rond(x, y, 8, k); d.blok(x, y - 12, 2, 5, BRUIN if s < 4 else LICHT); d.blok(x + 2, y - 11, 5, 3, GROEN if s < 4 else ORANJE); d.blok(x - 4, y - 4, 3, 3, WIT)
        b = 40 if self.groot > 0 else 24; x = self.x; d.vorm([(x - b, 200), (x + b, 200), (x + b - 7, 220), (x - b + 7, 220)], (190, 130, 70)); d.blok(x - b - 2, 197, b * 2 + 4, 5, BRUIN)
        for i in range(-2, 3): d.blok(x + i * b / 3, 204, 2, 14, BRUIN)
        self.teken_vonken(d); self.kop(d, self.score, f"Leven {self.leven}", f"{self.rij} op rij" if self.rij > 4 else "")


start(App, id='fruitvangen', naam='FRUITVANGER', kleur=(230, 120, 50), uitleg='Vang al het fruit in je mand, maar laat de bommen vallen! Een ster maakt je mand even groter.', knop='Links/rechts = lopen, A = rennen')
