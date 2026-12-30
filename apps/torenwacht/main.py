"""TORENWACHT: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    PAD = [(-1, 2), (3, 2), (3, 7), (7, 7), (7, 1), (11, 1), (11, 5), (14, 5), (14, 9)]
    T = [("Boog", 50, 62, .55, 1.0, GROEN), ("Kanon", 90, 54, 1.5, 3.2, GRIJS), ("Vries", 70, 50, .9, .4, CYAAN), ("Straal", 140, 90, 2.0, 7, PAARS)]
    def begin(self):
        self.c, self.s, self.geld, self.leven, self.golf, self.tor, self.v, self.rij, self.w, self.str, self.t = [5, 4], 0, 130, 12, 0, {}, [], [], 0, [], 0; self.pad = set()
        for (a, b), (e, f) in zip(self.PAD, self.PAD[1:]): self.pad |= {(x, y) for x in range(min(a, e), max(a, e) + 1) for y in range(min(b, f), max(b, f) + 1)}
    def plek(self, s):
        for (a, b), (e, f) in zip(self.PAD, self.PAD[1:]):
            l = abs(a - e) + abs(b - f)
            if s <= l: return (a + (e - a) * s / l) * 20 + 10, (b + (f - b) * s / l) * 20 + 30
            s -= l
    def stap(self, dt, nieuw):
        self.t += dt; c = tuple(self.c)
        for k in nieuw:
            self.loop(k, self.c, 16, 10)
            if k == "x": self.s = (self.s + 1) % 4
            if k == "b" and not self.v and not self.rij: self.golf += 1; g = self.golf; self.rij = [kies([0, 0, 1] if g < 4 else [0, 1, 2]) for _ in range(5 + g * 2)] + ([3] if g % 5 == 0 else []); self.piep(300, .3, "sinus", 600)
            if k == "y" and c in self.tor: self.geld += int(self.T[self.tor[c][0]][1] * .6 * self.tor.pop(c)[1]); self.piep(500, .1, naar=250)
            if k == "a" and c not in self.pad:
                if c in self.tor: p = self.T[self.tor[c][0]][1] * self.tor[c][1]; ok = self.geld >= p and self.tor[c][1] < 3
                else: p = self.T[self.s][1]; ok = self.geld >= p
                if ok:
                    self.geld -= p; self.piep(400, .1, "sinus", 700); self.boem(c[0] * 20 + 10, c[1] * 20 + 30, GEEL, 8)
                    if c in self.tor: self.tor[c][1] += 1
                    else: self.tor[c] = [self.s, 1, 0]
                else: self.piep(150, .1)
        self.w -= dt
        if self.rij and self.w <= 0: s = self.rij.pop(0); g = 1 + self.golf * .28 + self.golf ** 2 * .02; self.v.append(dict(s=0.0, k=s, hp=[3, 2, 8, 45][s] * g, m=[3, 2, 8, 45][s] * g, v=[1.5, 2.6, 1.0, .8][s], ijs=0)); self.w = .7
        for v in list(self.v):
            v["ijs"] -= dt; v["s"] += v["v"] * (.45 if v["ijs"] > 0 else 1) * dt; p = self.plek(v["s"])
            if not p: self.v.remove(v); self.leven -= 5 if v["k"] == 3 else 1; self.piep(120, .3, "ruis"); continue
            v["x"], v["y"] = p
        if self.leven <= 0: self.leven = 0; self.score = self.golf - 1; return self.af("DOORGEBROKEN")
        for (x, y), t in self.tor.items():
            t[2] -= dt; n, _, r, tempo, sch, k = self.T[t[0]]; X, Y = x * 20 + 10, y * 20 + 30
            if t[2] > 0: continue
            d = [v for v in self.v if "x" in v and raakt(v["x"], v["y"], X, Y, r + t[1] * 8)]
            if not d: continue
            q = max(d, key=lambda v: v["s"]); t[2] = tempo; f = sch * (1 + (t[1] - 1) * .9); self.str.append([X, Y, q["x"], q["y"], .12, k]); self.piep([700, 120, 1000, 300][t[0]], .05, "ruis" if t[0] == 1 else "blok"); q["hp"] -= f
            if t[0] == 2: q["ijs"] = 1.5
            if t[0] == 1: [v.__setitem__("hp", v["hp"] - f * .6) for v in self.v if v is not q and "x" in v and raakt(v["x"], v["y"], q["x"], q["y"], 26)]; self.boem(q["x"], q["y"], ORANJE, 6)
        for v in [v for v in self.v if v["hp"] <= 0]: self.v.remove(v); self.geld += [7, 7, 13, 60][v["k"]]; self.boem(v["x"], v["y"], KLEUREN[v["k"] + 1], 8)
        for s in self.str: s[4] -= dt
        self.str = [s for s in self.str if s[4] > 0]
        if self.golf >= 20 and not self.v and not self.rij: self.score = 20; self.af("ALLES TEGENGEHOUDEN", True)
    def teken(self, d):
        d.vul((94, 150, 76))
        for x, y in self.pad: d.blok(x * 20, y * 20 + 20, 20, 20, (204, 174, 120))
        for (x, y), t in self.tor.items(): X, Y = x * 20, y * 20 + 20; k = self.T[t[0]][5]; d.blok(X + 2, Y + 4, 16, 15, (110, 104, 100)); d.blok(X + 4, Y + 1, 12, 11, k); d.rond(X + 10, Y + 6, 3, ZWART); [d.blok(X + 3 + i * 5, Y + 15, 4, 3, GEEL) for i in range(t[1])]
        for v in self.v:
            if "x" not in v: continue
            x, y, r = v["x"], v["y"], [6, 5, 8, 12][v["k"]]; q = math.sin(self.t * 9 + v["s"] * 3); d.blok(x - r, y - r + q, r * 2, r * 2 - q, CYAAN if v["ijs"] > 0 else [ROZE, GEEL, PAARS, ROOD][v["k"]]); d.blok(x - 3, y - 3, 2, 3, ZWART); d.blok(x + 2, y - 3, 2, 3, ZWART); d.blok(x - r, y - r - 5, r * 2, 2, ZWART); d.blok(x - r, y - r - 5, r * 2 * max(0, v["hp"]) / v["m"], 2, GROEN)
        for a, b, x, y, _, k in self.str: d.lijn(a, b - 6, x, y, k, 2)
        c = tuple(self.c); X, Y = c[0] * 20, c[1] * 20 + 20; d.rand(X, Y, 20, 20, ROOD if c in self.pad else WIT, 2); q = self.tor.get(c); r = self.T[q[0]][2] + q[1] * 8 if q else self.T[self.s][2] + 8
        if c not in self.pad: d.rond(X + 10, Y + 10, r, WIT, 1)
        self.teken_vonken(d); self.kop(d, f"{self.geld} munten", f"Leven {self.leven}", f"Golf {self.golf}/20"); d.blok(0, 220, 320, 20, DONKER); n = self.T[self.s]
        d.tekst(f"{self.T[q[0]][0]} {q[1]}/3" + (f"   A beter: {self.T[q[0]][1] * q[1]}" if q[1] < 3 else "") + "   Y weg" if q else f"X soort: {n[0]}   A bouwen: {n[1]}", 6, 223, 10); d.tekst("" if self.v or self.rij else "B = START GOLF", 314, 223, 10, GEEL, lijn="rechts")


start(App, id='torenwacht', naam='TORENWACHT', kleur=(90, 130, 60), uitleg='Zet torens langs het pad en houd de slijmpjes tegen. Vier soorten torens en twintig golven.', knop='Pijltjes = plek, A = bouwen of beter maken, X = soort, Y = verkopen, B = golf starten')
