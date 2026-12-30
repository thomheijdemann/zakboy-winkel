"""OMKEERDER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.y, self.vy, self.g, self.t, self.x, self.ob, self.volg = 190.0, 0, 1, 0, 0.0, [], 340
    def stap(self, dt, nieuw):
        self.t += dt; v = 130 + min(130, self.t * 2.2); self.x += v * dt; op_vloer = self.y in (56, 200)
        if ("a" in nieuw or "op" in nieuw or "neer" in nieuw) and op_vloer: self.g *= -1; self.piep(300 if self.g > 0 else 500, .12, "sinus", 500 if self.g > 0 else 300)
        self.vy += self.g * 1500 * dt; self.y = klem(self.y + self.vy * dt, 56, 200)
        if self.y in (56, 200): self.vy = 0
        while self.volg < self.x + 360:
            s = kies([0, 0, 1, 2]); b = random.randint(1, 3); boven = kies([0, 1]); self.ob.append([self.volg, boven, b, s, rnd() * 6]); self.volg += b * 16 + 82 + v * .42 + rnd() * 60
        self.ob = [o for o in self.ob if o[0] > self.x - 60]
        for o in self.ob:
            q = o[0] - self.x
            if o[3] < 2: raak = q - 7 < 60 < q + o[2] * 16 + 7 and (self.y < 74 if o[1] else self.y > 182)
            else: raak = raakt(q, self.zaag(o), 60, self.y, 19)
            if raak: self.boem(60, self.y, CYAAN, 25); return self.af("GERAAKT")
        self.score = int(self.x / 30)
    def zaag(self, o): return 128 + math.sin(self.t * 1.6 + o[4]) * 55
    def teken(self, d):
        d.vul((20, 40, 50))
        for i in range(9): x = (i * 45 - self.x * .4) % 405 - 45; d.blok(x, 60, 20, 136, (28, 54, 64))
        d.blok(0, 18, 320, 28, (60, 90, 100)); d.blok(0, 210, 320, 30, (60, 90, 100)); d.blok(0, 44, 320, 3, CYAAN); d.blok(0, 209, 320, 3, CYAAN)
        for o in self.ob:
            q = o[0] - self.x
            if o[3] == 2: y = self.zaag(o); d.vorm([(q + math.cos(i * .524 + self.t * 9) * (14 if i % 2 else 10), y + math.sin(i * .524 + self.t * 9) * (14 if i % 2 else 10)) for i in range(12)], LICHT); d.rond(q, y, 4, DONKER)
            else:
                for i in range(o[2]): X = q + i * 16; d.vorm([(X, 47), (X + 16, 47), (X + 8, 68)] if o[1] else [(X, 209), (X + 16, 209), (X + 8, 188)], ROOD)
        y, g = self.y, self.g; d.blok(52, y - 9, 16, 16, GEEL); d.blok(61, y - 5 * g - 1, 5, 4, ZWART); b = 3 if int(self.t * 12) % 2 else 0; d.blok(54, y + 7 * g if g > 0 else y - 12, 4, 3 + b * .5, ORANJE); d.blok(62, y + 7 * g if g > 0 else y - 12, 4, 3 + (1.5 - b * .5), ORANJE)
        self.teken_vonken(d); self.kop(d, f"{self.score} m")


start(App, id='omkeerder', naam='OMKEERDER', kleur=(50, 160, 150), uitleg='Je robot rent vanzelf. Draai de zwaartekracht om en loop over het plafond, langs alle pinnen.', knop='A = zwaartekracht omdraaien')
