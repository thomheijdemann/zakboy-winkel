"""TANKVELD: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self):
        self.veld, self.leven = 0, 3; self.nieuw_veld()
    def nieuw_veld(self):
        self.veld += 1; self.m = {}
        for _ in range(46):
            p = (random.randrange(16), random.randrange(11)); q = (p[0] + 1, p[1]) if rnd() < .5 else (p[0], p[1] + 1); s = 2 if rnd() < .2 else 1
            for z in (p, q): self.m[z] = s
        for p in [(x, y) for x in (6, 7, 8, 9) for y in (9, 10)] + [(x, y) for x in range(16) for y in (0,)]: self.m.pop(p, None)
        self.ik = dict(x=160.0, y=228 - 6.0, k=(0, -1), l=0); self.vij = [dict(x=10 + i * 300 / max(1, n - 1) if n > 1 else 160, y=30.0, k=(0, 1), l=1 + rnd(), w=0, hp=2 if rnd() < self.veld * .06 else 1) for n in [min(8, 2 + self.veld)] for i in range(n)]; self.kog = []; self.veilig = 1.5
    def vrij(self, x, y):
        if not (9 <= x <= 311 and 29 <= y <= 231): return False
        return all((int((x + a) // 20), int((y + b - 20) // 20)) not in self.m for a in (-8, 8) for b in (-8, 8))
    def rij(self, t, k, v, dt):
        if k != t["k"]:
            t["k"] = k
            if k[0]: t["y"] = round((t["y"] - 30) / 10) * 10 + 30
            else: t["x"] = round((t["x"] - 10) / 10) * 10 + 10
        x, y = t["x"] + k[0] * v * dt, t["y"] + k[1] * v * dt
        if self.vrij(x, y): t["x"], t["y"] = x, y; return True
    def schiet(self, t, van): self.kog.append([t["x"] + t["k"][0] * 11, t["y"] + t["k"][1] * 11, t["k"], van])
    def stap(self, dt, nieuw):
        i = self.ik; i["l"] -= dt; self.veilig -= dt
        k = (self.dx, 0) if self.dx else (0, self.dy) if self.dy else None
        if k: self.rij(i, k, 62, dt)
        if "a" in self.vast and i["l"] <= 0: i["l"] = .45; self.schiet(i, 0); self.piep(260, .1, "ruis", 90)
        for v in self.vij:
            v["l"] -= dt; v["w"] -= dt
            if v["w"] <= 0 or not self.rij(v, v["k"], 30 + self.veld * 3, dt):
                v["w"] = .6 + rnd() * 1.6; a, b = i["x"] - v["x"], i["y"] - v["y"]
                v["k"] = ((1 if a > 0 else -1, 0) if abs(a) > abs(b) else (0, 1 if b > 0 else -1)) if rnd() < .55 else kies(list(RICHT.values()))
            if v["l"] <= 0: v["l"] = 1.3 + rnd() * 2; self.schiet(v, 1)
        for q in self.kog:
            for _ in range(3):
                q[0] += q[2][0] * 52 * dt; q[1] += q[2][1] * 52 * dt; c = (int(q[0] // 20), int((q[1] - 20) // 20))
                if c in self.m or not (0 < q[0] < 320 and 20 < q[1] < 240):
                    if self.m.get(c) == 1: del self.m[c]; self.boem(q[0], q[1], BRUIN, 8)
                    q[3] = 9; break
                if q[3] == 1 and self.veilig <= 0 and raakt(q[0], q[1], i["x"], i["y"], 10):
                    q[3] = 9; self.leven -= 1; self.boem(i["x"], i["y"], ORANJE, 30); self.piep(90, .4, "ruis"); i["x"], i["y"], self.veilig = 160.0, 222.0, 2
                    if self.leven <= 0: return self.af("TANK KAPOT")
                    break
                for v in self.vij:
                    if q[3] == 0 and raakt(q[0], q[1], v["x"], v["y"], 11):
                        q[3] = 9; v["hp"] -= 1; self.boem(v["x"], v["y"], ROOD, 15); self.piep(110, .25, "ruis")
                        if v["hp"] <= 0: self.score += 20
        self.vij = [v for v in self.vij if v["hp"] > 0]; self.kog = [q for q in self.kog if q[3] != 9]
        if not self.vij: self.score += 50; self.piep(500, .3, "sinus", 1000); self.nieuw_veld()
    def tank(self, d, t, k):
        x, y, (a, b) = t["x"], t["y"], t["k"]
        if a: d.blok(x - 9, y - 9, 18, 5, DONKER); d.blok(x - 9, y + 4, 18, 5, DONKER)
        else: d.blok(x - 9, y - 9, 5, 18, DONKER); d.blok(x + 4, y - 9, 5, 18, DONKER)
        d.blok(x - 7, y - 7, 14, 14, k); d.rond(x, y, 4, WIT); d.lijn(x, y, x + a * 11, y + b * 11, WIT, 3)
    def teken(self, d):
        d.vul((60, 66, 46))
        for (x, y), s in self.m.items():
            X, Y = x * 20, y * 20 + 20
            if s == 1: d.blok(X, Y, 19, 9, (176, 90, 60)); d.blok(X, Y + 10, 9, 9, (160, 80, 54)); d.blok(X + 10, Y + 10, 9, 9, (176, 90, 60))
            else: d.blok(X, Y, 20, 20, GRIJS); d.blok(X + 3, Y + 3, 14, 14, LICHT)
        for v in self.vij: self.tank(d, v, PAARS if v["hp"] > 1 else ROOD)
        if self.veilig <= 0 or int(self.veilig * 8) % 2: self.tank(d, self.ik, GROEN)
        for q in self.kog: d.blok(q[0] - 2, q[1] - 2, 4, 4, GEEL)
        self.teken_vonken(d); self.kop(d, self.score, f"Leven {self.leven}", f"Veld {self.veld}")


start(App, id='tankveld', naam='TANKVELD', kleur=(100, 120, 70), uitleg='Versla alle vijandelijke tanks op het veld. Muren kun je kapotschieten, staal niet. Elk veld is anders.', knop='Pijltjes = rijden, A = schieten')
