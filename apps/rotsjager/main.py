"""ROTSJAGER: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self):
        self.x, self.y, self.vx, self.vy, self.h, self.leven, self.veilig, self.golf, self.laad = 160, 125, 0, 0, -1.57, 3, 2, 0, 0
        self.rots, self.kog = [], []
    def rotsen(self, x, y, r):
        h, v = rnd() * 6.28, 22 + (34 - r) * 1.6 + self.golf * 2
        return dict(x=x, y=y, vx=math.cos(h) * v, vy=math.sin(h) * v, r=r, d=rnd() * 6, vorm=[.75 + rnd() * .4 for _ in range(9)], k=kies([BRUIN, GRIJS, (110, 100, 90)]))
    def stap(self, dt, nieuw):
        self.veilig -= dt; self.laad -= dt
        if not self.rots:
            self.golf += 1; self.veilig = max(1.5, self.veilig); self.rots = [self.rotsen(kies([10, 310]), rnd() * 240, 28) for _ in range(2 + self.golf)]
        self.h += self.dx * 4.2 * dt
        if "op" in self.vast:
            self.vx += math.cos(self.h) * 130 * dt; self.vy += math.sin(self.h) * 130 * dt
        self.vx *= 1 - .5 * dt; self.vy *= 1 - .5 * dt
        self.x, self.y = (self.x + self.vx * dt) % 320, (self.y + self.vy * dt) % 240
        if "a" in self.vast and self.laad <= 0:
            self.laad = .24; self.kog.append([self.x, self.y, math.cos(self.h) * 260, math.sin(self.h) * 260, .9]); self.piep(700, .06, naar=300)
        for k in self.kog:
            k[0], k[1], k[4] = (k[0] + k[2] * dt) % 320, (k[1] + k[3] * dt) % 240, k[4] - dt
        for r in list(self.rots):
            r["x"], r["y"], r["d"] = (r["x"] + r["vx"] * dt) % 320, (r["y"] + r["vy"] * dt) % 240, r["d"] + dt
            for k in self.kog:
                if k[4] > 0 and raakt(k[0], k[1], r["x"], r["y"], r["r"]):
                    k[4] = 0; self.rots.remove(r); self.score += {28: 20, 17: 50, 10: 100}[r["r"]]; self.boem(r["x"], r["y"], r["k"]); self.piep(110, .2, "ruis", 60)
                    if r["r"] > 10: self.rots += [self.rotsen(r["x"], r["y"], 17 if r["r"] == 28 else 10) for _ in range(2)]
                    break
            else:
                if self.veilig <= 0 and raakt(self.x, self.y, r["x"], r["y"], r["r"] + 5):
                    self.leven -= 1; self.boem(self.x, self.y, ORANJE, 30); self.piep(150, .4, "ruis"); self.x, self.y, self.vx, self.vy, self.veilig = 160, 125, 0, 0, 2.5
                    if self.leven <= 0: self.af("GECRASHT")
        self.kog = [k for k in self.kog if k[4] > 0]
    def teken(self, d):
        d.vul((12, 12, 18))
        for r in self.rots: d.vorm([(r["x"] + math.cos(r["d"] + i * .698) * r["r"] * v, r["y"] + math.sin(r["d"] + i * .698) * r["r"] * v) for i, v in enumerate(r["vorm"])], r["k"])
        for k in self.kog: d.rond(k[0], k[1], 2, GEEL)
        if self.veilig <= 0 or int(self.veilig * 8) % 2:
            p = lambda a, r: (self.x + math.cos(self.h + a) * r, self.y + math.sin(self.h + a) * r)
            if "op" in self.vast: d.vorm([p(2.8, 7), p(3.14, 15 + rnd() * 5), p(-2.8, 7)], ORANJE)
            d.vorm([p(0, 11), p(2.5, 9), p(3.14, 4), p(-2.5, 9)], CYAAN)
        self.teken_vonken(d); self.kop(d, self.score, f"Leven {self.leven}", f"Golf {self.golf}")


start(App, id='rotsjager', naam='ROTSJAGER', kleur=(70, 76, 100), uitleg='Draai je schip en schiet de rotsen in stukken. Pas op: kleine stukken zijn sneller!', knop='Links/rechts = draaien, op = gas, A = schieten')
