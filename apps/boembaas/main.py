"""BOEMBAAS: een eigen app van ZAKBOY OS."""
from zak2 import *


B_, H_, V = 15, 11, 20
KLR = [(240, 244, 250), (226, 62, 56), (58, 118, 220), (64, 180, 90)]
LOOK = [((110, 180, 96), (120, 190, 104), (112, 118, 136), (190, 134, 80)), ((226, 194, 134), (232, 202, 144), (166, 120, 84), (206, 110, 74)), ((186, 212, 236), (198, 222, 244), (96, 130, 178), (130, 176, 220)), ((62, 58, 86), (68, 64, 94), (32, 30, 52), (140, 96, 170)), ((108, 66, 60), (116, 72, 64), (54, 34, 42), (196, 120, 60))]


class App(Zak2):
    fps, standen = 40, ("Verder", "Opnieuw beginnen")

    def begin(self):
        if self.stand == 1: self.data["veld"] = 1; self.stand = self.data["_stand"] = 0
        self.nr = klem(int(self.data.get("veld", 1)), 1, 10); self.score = 0; self.kr = dict(bom=1, vuur=2, snel=0, laars=False); self.leven = 3; self.leg()

    def leg(self):
        r = random.Random(self.nr * 31 + int(rnd() * 1e6)); self.g = g = {}
        for x in range(B_):
            for y in range(H_): g[x, y] = "#" if x in (0, B_ - 1) or y in (0, H_ - 1) or x % 2 == 0 and y % 2 == 0 else "."
        if self.nr in (4, 7, 10): [g.update({q: "."}) for q in ((4, 4), (10, 4), (4, 6), (10, 6), (6, 4), (8, 6))]
        hoek = [(1, 1), (B_ - 2, H_ - 2), (B_ - 2, 1), (1, H_ - 2)]; n = 1 + min(3, (self.nr + 1) // 2 if self.nr < 4 else 3); vrij = {(h[0] + a, h[1] + b) for h in hoek for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))}
        self.schat = {}; kist = [q for q in g if g[q] == "." and q not in vrij and r.random() < .74]; r.shuffle(kist)
        for q in kist: g[q] = "k"
        for i, q in enumerate(kist): i < 24 and self.schat.update({q: "bvsbvsbvl"[i % 9]})
        self.p = [dict(i=i, x=hoek[i][0] * 1.0, y=hoek[i][1] * 1.0, bom=1, vuur=2, snel=0, laars=False, dood=0, doel=None, k=(0, 1), loop=0, denk=0) for i in range(n)]; self.p[0].update(self.kr); [p.update(bom=1 + self.nr // 4, vuur=2 + self.nr // 3, snel=self.nr // 4) for p in self.p[1:]]
        self.bom, self.vuur_, self.ding, self.intro, self.uit, self.schud, self.tijd_ = [], {}, {}, 1.8, 0, 0, 120.0; self.krimp = []; self.spiraal = self.ring()

    def ring(self):
        u = []
        for r in range(1, 5): u += [(x, r) for x in range(r, B_ - r)] + [(B_ - 1 - r, y) for y in range(r + 1, H_ - r)] + [(x, H_ - 1 - r) for x in range(B_ - 2 - r, r - 1, -1)] + [(r, y) for y in range(H_ - 2 - r, r, -1)]
        return list(dict.fromkeys(u + [(x, H_ // 2) for x in range(5, B_ - 5)]))

    def vak(self, p): return round(p["x"]), round(p["y"])

    def vrij(self, q, p=None): return self.g.get(q, "#") == "." and not any(b["q"] == q and not (p and b["q"] == self.vak(p)) for b in self.bom)

    def bereik(self, q, n):
        u = [q]
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for i in range(1, n + 1):
                r = (q[0] + a * i, q[1] + b * i)
                if self.g.get(r, "#") == "#": break
                u.append(r)
                if self.g[r] == "k" or any(o["q"] == r for o in self.bom): break
        return u

    def gevaar(self):
        """vak -> over hoeveel seconden het daar knalt"""
        g = {q: 0 for q in self.vuur_}
        for b in sorted(self.bom, key=lambda b: b["t"]):
            t = min(b["t"], g.get(b["q"], 9))
            for q in self.bereik(b["q"], b["n"]): g[q] = min(g.get(q, 9), t)
        if self.tijd_ < 32: [g.setdefault(q, .8) for q in self.spiraal[:3]]
        return g

    def leg_bom(self, p):
        q = self.vak(p)
        if sum(b["p"] is p for b in self.bom) < p["bom"] and not any(b["q"] == q for b in self.bom): self.bom.append(dict(q=q, x=q[0], y=q[1], t=2.4, n=p["vuur"], p=p, v=None)); self.piep(180, .08, "sinus", 120); return True

    def beweeg(self, p, dx, dy, dt):
        """Lopen over het raster; bij een hoek schuift hij er vanzelf omheen."""
        v = (3.4 + .45 * p["snel"]) * dt; x, y = self.vak(p)
        if dx and dy: dx, dy = (dx, 0) if p["k"][1] and self.vrij((x + dx, y), p) or not self.vrij((x, y + dy), p) else (0, dy)
        if not dx and not dy: return
        p["k"] = (dx, dy); p["loop"] += dt
        for as_, bs, d_ in (("x", "y", dx), ("y", "x", dy)):
            if not d_: continue
            m = x if as_ == "x" else y; z = round(p[bs]); af = p[bs] - z; voor = (x + dx, y + dy)
            if self.vrij(voor, p):
                if abs(af) > .02: s = min(abs(af), v); p[bs] -= math.copysign(s, af); v -= s * .5
                p[as_] += d_ * v
            else:
                r = (p[as_] - m) * d_
                if r < -.01: p[as_] += d_ * min(v, -r)
                elif abs(af) > .12:
                    n = (x + dx, y + int(math.copysign(1, af))) if dx else (x + int(math.copysign(1, af)), y + dy); t = (x, n[1]) if dx else (n[0], y)
                    if self.vrij(n, p) and self.vrij(t, p): p[bs] += math.copysign(v, af)

    def route(self, van, goed, gev, eigen=None, ver=40):
        """Kortste veilige weg naar een vak waar goed(q) geldt."""
        q, uit = [van], {van: None}; d = {van: 0}
        for c in q:
            if goed(c) and c != van:
                while uit[c] != van: c = uit[c]
                return c
            if d[c] > ver: continue
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0] + a, c[1] + b)
                if n in uit or not self.vrij(n): continue
                t = gev.get(n, 9); aan = (d[c] + 1) / 3.6
                if n in self.vuur_ or t < 9 and aan - .45 < t < aan + .75 or t < .5 and aan < 1: continue
                uit[n] = c; d[n] = d[c] + 1; q.append(n)
        return None

    def computer(self, p, dt):
        van = self.vak(p); p["denk"] -= dt
        if p["doel"] and max(abs(p["x"] - p["doel"][0]), abs(p["y"] - p["doel"][1])) < .06: p["x"], p["y"] = p["doel"]; p["doel"] = None
        if p["doel"] is None and p["denk"] <= 0:
            gev = self.gevaar(); p["denk"] = 0
            if van in gev: p["doel"] = self.route(van, lambda q: q not in gev, gev)
            else:
                doel = [self.vak(o) for o in self.p if o is not p and not o["dood"]]; r = self.bereik(van, p["vuur"]); raak = any(o in r for o in doel); kist = any(self.g[q] == "k" for q in r[1:]); wil = raak and rnd() < .35 + .06 * self.nr or kist and rnd() < .5 + .04 * self.nr
                if wil and sum(b["p"] is p for b in self.bom) < p["bom"]:
                    self.bom.append(dict(q=van, x=0, y=0, t=2.4, n=p["vuur"], p=p, v=None)); g2 = self.gevaar(); weg = self.route(van, lambda q: q not in g2, g2, ver=7); self.bom.pop()
                    if weg: self.leg_bom(p); p["doel"] = weg; return
                stap_ = self.route(van, lambda q: q in self.ding, gev, ver=7) or (rnd() < .3 + .07 * self.nr and self.route(van, lambda q: q not in gev and any(abs(q[0] - o[0]) + abs(q[1] - o[1]) < 3 for o in doel), gev)) or self.route(van, lambda q: q not in gev and any(self.g.get((q[0] + a, q[1] + b)) == "k" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))), gev)
                if stap_ and stap_ not in gev: p["doel"] = stap_
                else: p["denk"] = .15 + rnd() * .3
        if p["doel"]:
            dx, dy = p["doel"][0] - p["x"], p["doel"][1] - p["y"]; v = (3.4 + .45 * p["snel"]) * (.8 + .02 * self.nr) * dt
            if not self.vrij(p["doel"], p): p["doel"] = van if van != p["doel"] else None; return
            if abs(dx) > .01: p["x"] += klem(dx, -v, v); p["k"] = (1 if dx > 0 else -1, 0)
            else: p["y"] += klem(dy, -v, v); p["k"] = (0, 1 if dy > 0 else -1)
            p["loop"] += dt

    def knal(self, b):
        self.bom.remove(b); self.schud = .2; self.piep(90, .35, "ruis", 40)
        for q in self.bereik(b["q"], b["n"]):
            self.vuur_[q] = .45
            if self.g[q] == "k":
                self.g[q] = "."; s = self.schat.pop(q, None); self.boem(q[0] * V + 20, q[1] * V + 29, LOOK[(self.nr - 1) // 2][3], 7, 70, 160); self.score += 10 * (b["p"]["i"] == 0)
                if s: self.ding[q] = [s, .5]
            elif q in self.ding and self.ding[q][1] <= 0: del self.ding[q]
            for o in self.bom[:]:
                if o["q"] == q: o["t"] = min(o["t"], .06)

    def stap(self, dt, nieuw):
        self.schud -= dt
        if self.intro > 0: self.intro -= dt; return
        ik = self.p[0]; self.tijd_ -= dt
        if not ik["dood"] and not self.uit:
            self.beweeg(ik, self.dx, self.dy, dt)
            if "a" in nieuw: self.leg_bom(ik)
            if "b" in nieuw and ik["laars"]:
                x, y = self.vak(ik)
                for b in self.bom:
                    if b["q"] in ((x, y), (x + ik["k"][0], y + ik["k"][1])) and self.vrij((b["q"][0] + ik["k"][0], b["q"][1] + ik["k"][1])): b["v"] = ik["k"]; self.piep(400, .1, "sinus", 700)
        for p in self.p[1:]:
            if not p["dood"]: self.computer(p, dt)
        for b in self.bom[:]:
            if b not in self.bom: continue
            b["t"] -= dt
            if b["v"]:
                n = (b["q"][0] + b["v"][0], b["q"][1] + b["v"][1]); b["x"] += b["v"][0] * 9 * dt; b["y"] += b["v"][1] * 9 * dt
                if not self.vrij(n) or any(self.vak(p) == n and not p["dood"] for p in self.p): b["v"] = None; b["x"], b["y"] = b["q"]
                elif abs(b["x"] - b["q"][0]) + abs(b["y"] - b["q"][1]) >= 1: b["q"] = n
            if b["t"] <= 0: self.knal(b)
        for q in list(self.vuur_):
            self.vuur_[q] -= dt
            if self.vuur_[q] <= 0: del self.vuur_[q]
        for q in list(self.ding): self.ding[q][1] -= dt
        if self.tijd_ < 30 and self.spiraal and self.tijd_ < len(self.spiraal) * .24:
            q = self.spiraal.pop(0); self.g[q] = "#"; self.ding.pop(q, None); self.bom = [b for b in self.bom if b["q"] != q]; self.piep(120, .06, "blok"); self.schud = .06
        for p in self.p:
            if p["dood"]: continue
            q = self.vak(p)
            if q in self.vuur_ or self.g[q] == "#":
                p["dood"] = 1; self.boem(p["x"] * V + 20, p["y"] * V + 28, KLR[p["i"]], 24, 100, 120); self.piep(400, .4, "blok", 80); self.score += 250 * (p["i"] > 0)
            elif q in self.ding:
                s = self.ding.pop(q)[0]
                if s == "b": p["bom"] = min(6, p["bom"] + 1)
                if s == "v": p["vuur"] = min(8, p["vuur"] + 1)
                if s == "s": p["snel"] = min(5, p["snel"] + 1)
                if s == "l": p["laars"] = True
                if p is ik: self.piep(700, .15, "sinus", 1300); self.score += 20
        if self.uit:
            self.uit -= dt
            if self.uit <= 0:
                if ik["dood"]:
                    self.leven -= 1
                    if self.leven <= 0: return self.af(f"KLAAR OP VELD {self.nr}")
                else:
                    self.score += int(self.tijd_) * 5; self.kr = {k: ik[k] for k in ("bom", "vuur", "snel", "laars")}; self.kr["bom"] = min(4, self.kr["bom"]); self.kr["vuur"] = min(5, self.kr["vuur"]); self.kr["snel"] = min(3, self.kr["snel"]); self.nr += 1
                    if self.nr > 10: self.data["veld"] = 1; return self.af("JIJ BENT DE BOEMBAAS!", True)
                    self.data["veld"] = self.nr; self.bewaar()
                self.leg()
        elif ik["dood"] or all(p["dood"] for p in self.p[1:]): self.uit = 1.8; ik["dood"] or [self.piep(h, .2 + i * .1, "sinus") for i, h in enumerate((523, 659, 784))]

    # --- tekenen
    def vloer(self, d):
        a, b, m, _ = LOOK[(self.nr - 1) // 2]; d.vul(meng(m, ZWART, .3))
        for x in range(1, B_ - 1):
            for y in range(1, H_ - 1): d.blok(10 + x * V, 19 + y * V, V, V, a if (x + y) % 2 else b)

    def poppetje(self, v, i, k, stap_):
        kl = KLR[i]; do = meng(kl, NACHT, .3); a = math.sin(stap_) * 2.4; x = k[0]
        v.bol(12, 27, 8, 2.4, (0, 0, 0, 60)); v.been(9, 22, 9 + a * .4, 26 - max(0, a), NACHT, 4); v.been(15, 22, 15 - a * .4, 26 - max(0, -a), NACHT, 4); v.vak(6, 15, 12, 9, meng(kl, BLAUW, .4) if i == 0 else do, 3); v.been(6, 17, 3.4, 20 + a, kl, 3.6); v.been(18, 17, 20.6, 20 - a, kl, 3.6)
        v.bol(12, 9.5, 8.6, 8, kl); v.lijn(12, 2, 14, -1, do, 1.6); v.rond(14, 1.4, 1.8, ORANJE)
        if k[1] >= 0: v.vak(6 + x * 2.4, 6.4, 12, 7, (255, 224, 190), 3); [v.vak(8.4 + x * 3 + q, 8, 1.9, 4, NACHT, .8) for q in ((0, 5.2) if not x else (1, 5))]

    def teken(self, d):
        self.achter(d, "vloer%d" % self.nr, self.vloer); m, ki = LOOK[(self.nr - 1) // 2][2:]; tm = pygame.time.get_ticks() / 1000; oy = d.oy; d.oy += round(math.sin(self.schud * 90) * 2 * d.f) if self.schud > 0 else 0; P = lambda q: (20 + q[0] * V, 29 + q[1] * V)
        def muur(v): v.vak(0, 0, 21, 21, meng(m, ZWART, .3), 3); v.vak(0, 0, 21, 16, m, 3); v.vak(2, 2, 17, 5, meng(m, WIT, .16), 2)
        def kist(v): v.vak(.6, .6, 19, 19, meng(ki, ZWART, .35), 3); v.vak(.6, .6, 19, 16, ki, 3); v.lijn(3, 4, 17, 13, meng(ki, ZWART, .2), 2); v.lijn(17, 4, 3, 13, meng(ki, ZWART, .2), 2); v.rand(1.6, 1.6, 17, 14, meng(ki, WIT, .25), 1.4)
        for q, t in self.g.items():
            if t != ".": self.plaat(d, (t, self.nr), P(q)[0] + .5, P(q)[1] + .5, 21, 21, muur if t == "#" else kist)
        def extra(v, s):
            v.vak(1, 1, 16, 16, WIT, 4); v.vak(2.4, 2.4, 13.2, 13.2, dict(b=BLAUW, v=ROOD, s=GROEN, l=PAARS)[s], 3)
            if s == "b": v.rond(8.6, 10, 4, NACHT); v.lijn(11, 7, 13, 4.6, WIT, 1.2)
            if s == "v": v.vorm([(9, 3), (13.4, 10), (11, 14), (7, 14), (4.6, 10)], GEEL); v.vorm([(9, 8), (11, 12), (9, 14), (7, 12)], WIT)
            if s == "s": v.vorm([(9.6, 3), (5, 10), (8.6, 10), (7.6, 15), (13, 8), (9.4, 8)], GEEL)
            if s == "l": v.vak(6, 4, 4, 9, BRUIN, 1); v.vak(6, 10, 8, 4, BRUIN, 1.4)
        for q, (s, _) in self.ding.items(): self.plaat(d, ("extra", s), P(q)[0], P(q)[1] + round(math.sin(tm * 4 + q[0])), 18, 18, lambda v: extra(v, s))
        for b in self.bom: x, y = P((b["x"], b["y"])); r = 7.4 + math.sin(b["t"] * 9) * .9; d.glad(x, y, r, (30, 32, 48)); d.glad(x - 2.4, y - 2.6, r * .28, (150, 160, 190)); d.lijn(x + 3, y - 6, x + 6, y - 10, BRUIN, 1.6); d.glad(x + 6, y - 10, 1.6 + rnd() * 1.4, GEEL)
        for q, t in self.vuur_.items():
            x, y = P(q); s = math.sin(t / .45 * 3.14); h = any((q[0] + a, q[1]) in self.vuur_ for a in (-1, 1)); v_ = any((q[0], q[1] + a) in self.vuur_ for a in (-1, 1))
            for u, k in ((9, (240, 90, 40)), (6, (255, 190, 60)), (3, (255, 250, 210))):
                u *= .4 + .6 * s; h and d.blok(x - 10, y - u, 20, 2 * u, k); v_ and d.blok(x - u, y - 10, 2 * u, 20, k); d.glad(x, y, u * 1.05, k)
        for p in sorted(self.p, key=lambda p: p["y"]):
            if not p["dood"]: st = int(p["loop"] * 12) % 6; self.plaat(d, ("pop", p["i"], p["k"], st), *(lambda a: (a[0], a[1] - 7))(P((p["x"], p["y"]))), 24, 30, lambda v: self.poppetje(v, p["i"], p["k"], st * 1.05))
        self.spetters(d); d.oy = oy; d.blok(0, 0, 320, 19, NACHT); ik = self.p[0]; [d.hart(12 + i * 14, 9, 5, ROOD if i < self.leven else (64, 66, 84)) for i in range(3)]; d.mid(f"Veld {self.nr}   {tijd(max(0, self.tijd_))}", 3, 11, GEEL if self.tijd_ < 30 else WIT)
        d.tekst(f"bom {ik['bom']}  vuur {ik['vuur']}" + ("  laars" if ik["laars"] else ""), 52, 4, 9, LICHT); d.tekst(str(self.score), 312, 3, 11, GEEL, lijn="rechts")
        if self.intro > 0: d.schim(f"Veld {self.nr}", 160, 90, 28, GEEL); d.schim(f"{len(self.p) - 1} tegenstander" + ("s" if len(self.p) > 2 else ""), 160, 126, 13)
        elif self.tijd_ < 31 and self.tijd_ > 28: d.schim("De muren komen!", 160, 100, 22, ROOD)
        elif self.uit: d.schim("Au! Nog een keer" if ik["dood"] and self.leven > 1 else "Au!" if ik["dood"] else "Gewonnen!", 160, 100, 26, ROOD if ik["dood"] else GEEL)


start(App, id='boembaas', naam='BOEMBAAS', kleur=(240, 140, 40), uitleg="Leg bommen, blaas kisten op en vang je tegenstanders. In de kisten zitten extra's: meer bommen, groter vuur, snellere schoenen. Tien velden, elk een beetje gekker.", knop='A = bom leggen, B = bom wegschoppen (als je de laars hebt)')
