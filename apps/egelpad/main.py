"""EGELPAD: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self):
        self.x, self.r, self.cam, self.t, self.rij, self.ver = 8.0, 0, 0.0, 0, {}, 0
        for i in range(-3, 16): self.maak(i)
    def maak(self, i):
        s = 0 if i < 3 or rnd() < .3 else kies([1, 1, 2, 2, 3] if i > 12 else [1, 1, 2]); r = min(1.8, 1 + i * .012) * kies([-1, 1])
        d = dict(s=s, v=(1.6 + rnd() * 2) * r if s == 1 else (1 + rnd() * 1.2) * r, ob=[], bloem=[random.randrange(16) for _ in range(3)], boom=[x for x in random.sample(range(16), 3) if x != 8] if i > 2 or i < 0 else [])
        if s == 1: n = random.randint(2, 4); d["ob"] = [[j * 20 / n + rnd() * 2, 1.7 if rnd() < .7 else 2.8, kies(KLEUREN[:7])] for j in range(n)]
        if s == 2: n = 3; d["ob"] = [[j * 7 + rnd() * 2, 3.2 + rnd(), BRUIN] for j in range(n)]
        if s == 3: d["ob"] = [[-40.0, 12, GRIJS]]; d["w"] = 2 + rnd() * 4
        self.rij[i] = d
    def stap(self, dt, nieuw):
        self.t += dt; self.cam = max(self.cam + dt * .22, self.r - 5.0, 0)
        for i in range(int(self.cam) - 3, int(self.cam) + 13):
            if i not in self.rij: self.maak(i)
            q = self.rij[i]
            if q["s"] == 3:
                q["w"] -= dt
                if q["w"] < 0: q["w"] = 5 + rnd() * 4; q["ob"][0][0] = -13.0
                q["ob"][0][0] += 30 * dt
            else:
                for o in q["ob"]:
                    o[0] += q["v"] * dt
                    if o[0] > 19: o[0] -= 23
                    if o[0] < -4: o[0] += 23
        for k in nieuw:
            if k in RICHT:
                nx, nr = klem(self.x + RICHT[k][0], .5, 15.5), max(int(self.cam) - 1, self.r - RICHT[k][1])
                if self.rij[nr]["s"] == 0 and round(nx - .5) in self.rij[nr]["boom"]: continue
                self.x, self.r = nx, nr; self.piep(500, .05, "sinus", 700)
                if nr > self.ver: self.ver = self.score = nr
        q = self.rij[self.r]; op = [o for o in q["ob"] if o[0] - .3 < self.x < o[0] + o[1] + .3]
        if q["s"] in (1, 3) and op: self.boem(self.sx(), self.sy(self.r), ROOD, 20); return self.af("AANGEREDEN")
        if q["s"] == 2:
            if not op: self.boem(self.sx(), self.sy(self.r), CYAAN, 20); return self.af("PLONS!")
            self.x += q["v"] * dt
            if not 0 < self.x < 16: return self.af("WEGGEDREVEN")
        if self.r < self.cam - 1.6: self.af("TE LANGZAAM")
    def sx(self): return self.x * 20
    def sy(self, r): return 200 - (r - self.cam) * 20
    def teken(self, d):
        d.vul(ZWART)
        for i in range(int(self.cam) - 3, int(self.cam) + 12):
            q = self.rij.get(i)
            if not q: continue
            y = self.sy(i); d.blok(0, y - 10, 320, 20, [(104, 176, 80) if i % 2 else (96, 166, 74), (70, 72, 80), (60, 140, 200), (120, 104, 90)][q["s"]])
            if q["s"] == 0:
                for b in q["bloem"]: d.blok(b * 20 + 8, y, 3, 3, GEEL)
                for b in q["boom"]: d.blok(b * 20 + 8, y, 5, 9, BRUIN); d.blok(b * 20 + 2, y - 12, 17, 14, (40, 116, 60))
            if q["s"] == 1:
                for x in range(0, 320, 40): d.blok(x, y + 9, 18, 1, LICHT)
            if q["s"] == 3:
                d.blok(0, y - 5, 320, 2, GRIJS); d.blok(0, y + 4, 320, 2, GRIJS)
                if q["w"] < 1: d.blok(4, y - 9, 8, 8, ROOD if int(self.t * 3) % 2 else DONKER)
            for x, b, k in q["ob"]:
                d.blok(x * 20, y - 8, b * 20, 16, k)
                if q["s"] == 1: v = x * 20 + (b * 20 - 10 if q["v"] > 0 else 4); d.blok(v, y - 6, 6, 12, (190, 230, 250))
                if q["s"] == 2: d.blok(x * 20 + 5, y - 3, b * 20 - 12, 2, (110, 70, 40))
                if q["s"] == 3:
                    for j in range(6): d.blok(x * 20 + 8 + j * 40, y - 5, 24, 6, GEEL)
        x, y = self.sx(), self.sy(self.r); d.rond(x, y, 8, (90, 64, 44))
        for a in range(7): d.lijn(x, y, x + math.cos(a * .52 + 3.1) * 11, y + math.sin(a * .52 + 3.1) * 11, (60, 44, 32), 2)
        d.blok(x - 4, y + 1, 9, 6, (230, 190, 150)); d.blok(x - 2, y + 2, 2, 2, ZWART); d.blok(x + 2, y + 2, 2, 2, ZWART)
        self.teken_vonken(d); self.kop(d, f"{self.score} stappen")


start(App, id='egelpad', naam='EGELPAD', kleur=(130, 90, 50), uitleg='Help de egel veilig naar de overkant: drukke wegen, rivieren met boomstammen en treinen. Hoe ver kom jij?', knop='Pijltjes = stap')
