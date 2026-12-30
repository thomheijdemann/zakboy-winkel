"""STERRENSTORM: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self):
        self.x, self.y, self.golf, self.leven, self.laad, self.bommen, self.schild, self.sterk = 160, 200, 0, 3, 0, 2, 0, 1
        self.kogels, self.kwaad, self.vij, self.extra, self.t = [], [], [], [], 0
        self.ster = [[rnd() * 320, rnd() * 240, 20 + rnd() * 70] for _ in range(40)]
    def nieuwe_golf(self):
        self.golf += 1
        g = self.golf
        if g % 5 == 0:
            self.vij = [dict(x=160, y=-30, t=0, s=3, hp=20 + g * 5, m=20 + g * 5, r=26)]
        else:
            s = kies([0, 1, 2]) if g > 2 else g % 3
            self.vij = [dict(x=40 + i % 6 * 48, y=-20 - i // 6 * 30 - (i % 6 * 14 if s == 1 else 0), t=i * .4, s=s, hp=1 + g // 6, m=1, r=11) for i in range(min(18, 6 + g))]
    def stap(self, dt, nieuw):
        self.t += dt; self.laad -= dt; self.schild -= dt
        self.x, self.y = klem(self.x + self.dx * 150 * dt, 10, 310), klem(self.y + self.dy * 130 * dt, 90, 226)
        for s in self.ster:
            s[1] = (s[1] + s[2] * dt) % 240
        if "a" in self.vast and self.laad <= 0:
            self.laad = .22; self.piep(900, .06, naar=400)
            for i in range(self.sterk):
                self.kogels.append([self.x + (i - (self.sterk - 1) / 2) * 9, self.y - 10])
        if "b" in nieuw and self.bommen:
            self.bommen -= 1; self.kwaad = []; self.piep(120, .5, "ruis")
            for v in self.vij:
                v["hp"] -= 6; self.boem(v["x"], v["y"], GEEL, 5)
        if not self.vij:
            self.nieuwe_golf()
        for v in self.vij:
            v["t"] += dt
            if v["s"] == 3:
                v["y"] = min(56, v["y"] + 40 * dt); v["x"] = 160 + math.sin(v["t"] * .8) * 110
                if rnd() < dt * 2:
                    for h in range(-2, 3):
                        self.kwaad.append([v["x"], v["y"] + 20, h * 32, 85])
            else:
                v["y"] += (16 + self.golf * 1.5 + (26 if v["s"] == 1 else 0)) * dt
                v["x"] = klem(v["x"] + math.sin(v["t"] * 2) * (50 if v["s"] else 22) * dt, 12, 308)
                if v["y"] > 0 and rnd() < dt * (.08 + self.golf * .012):
                    a = math.atan2(self.y - v["y"], self.x - v["x"]); self.kwaad.append([v["x"], v["y"], math.cos(a) * 90, math.sin(a) * 90])
            if v["y"] > 250:
                v["y"] = -20
            if raakt(v["x"], v["y"], self.x, self.y, v["r"] + 6):
                v["hp"] -= 2; self.au()
        for k in self.kogels:
            k[1] -= 330 * dt
            for v in self.vij:
                if v["hp"] > 0 and raakt(k[0], k[1], v["x"], v["y"], v["r"]):
                    v["hp"] -= 1; k[1] = -99; self.boem(k[0], v["y"], WIT, 2, 40)
                    break
        for v in [v for v in self.vij if v["hp"] <= 0]:
            self.score += 500 if v["s"] == 3 else 10 * (v["s"] + 1); self.boem(v["x"], v["y"], KLEUREN[v["s"]], 40 if v["s"] == 3 else 12); self.piep(200, .18, "ruis", 60)
            if rnd() < .09 or v["s"] == 3:
                self.extra.append([v["x"], v["y"], kies("SBL")])
        self.vij = [v for v in self.vij if v["hp"] > 0]; self.kogels = [k for k in self.kogels if k[1] > -5]
        for k in self.kwaad:
            k[0] += k[2] * dt; k[1] += k[3] * dt
            if raakt(k[0], k[1], self.x, self.y, 8):
                k[1] = 999; self.au()
        self.kwaad = [k for k in self.kwaad if k[1] < 245]
        for e in self.extra:
            e[1] += 50 * dt
            if raakt(e[0], e[1], self.x, self.y, 16):
                e[1] = 999; self.piep(500, .2, "sinus", 1000)
                if e[2] == "S": self.sterk = min(4, self.sterk + 1)
                elif e[2] == "B": self.bommen += 1
                else: self.leven = min(5, self.leven + 1)
        self.extra = [e for e in self.extra if e[1] < 245]
    def au(self):
        if self.schild > 0: return
        self.schild, self.leven, self.sterk = 2, self.leven - 1, max(1, self.sterk - 1)
        self.boem(self.x, self.y, ORANJE, 25); self.piep(150, .3, "ruis")
        if self.leven <= 0: self.af("SCHIP KAPOT")
    def teken(self, d):
        d.vul((8, 8, 22))
        for x, y, v in self.ster: d.blok(x, y, 1 + (v > 60), 1 + (v > 60), GRIJS if v < 60 else LICHT)
        for v in self.vij:
            x, y, k = v["x"], v["y"], KLEUREN[v["s"]]
            if v["s"] == 3:
                d.vorm([(x - 34, y), (x - 14, y - 16), (x + 14, y - 16), (x + 34, y), (x + 12, y + 18), (x - 12, y + 18)], PAARS); d.rond(x, y, 9, ROZE); d.blok(60, 22, 200 * v["hp"] / v["m"], 4, ROOD)
            else:
                d.vorm([(x - 11, y - 5), (x + 11, y - 5), (x, y + 10)], k); d.blok(x - 4, y - 9, 8, 7, k); d.blok(x - 3, y - 3, 2, 3, ZWART); d.blok(x + 1, y - 3, 2, 3, ZWART)
        for k in self.kogels: d.blok(k[0] - 1, k[1] - 5, 2, 8, GEEL)
        for k in self.kwaad: d.rond(k[0], k[1], 3, ROZE)
        for e in self.extra: d.blok(e[0] - 7, e[1] - 7, 14, 14, GROEN); d.tekst(e[2], e[0], e[1] - 7, 10, WIT, lijn="midden")
        if self.schild <= 0 or int(self.t * 8) % 2:
            x, y = self.x, self.y
            d.vorm([(x, y - 11), (x + 10, y + 8), (x, y + 4), (x - 10, y + 8)], LICHT); d.blok(x - 2, y - 2, 4, 5, CYAAN); d.blok(x - 2, y + 7, 4, 3 + int(self.t * 20) % 4, ORANJE)
        self.teken_vonken(d); self.kop(d, self.score, f"Leven {self.leven}  Bom {self.bommen}", f"Golf {self.golf}")


start(App, id='sterrenstorm', naam='STERRENSTORM', kleur=(52, 60, 150), uitleg='Golf na golf komen de vreemde schepen eraan. Elke vijfde golf een groot moederschip!', knop='A = schieten, B = bom')
