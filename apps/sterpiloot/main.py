"""STERPILOOT 3D: een eigen app van ZAKBOY OS."""
from zak2 import *


MIS = [("De rotsgordel", (10, 12, 34), (44, 36, 92), None), ("De vulkaanplaneet", (70, 26, 60), (244, 132, 80), (120, 60, 70)), ("De tunnel", (8, 22, 34), (24, 74, 90), (30, 70, 84)), ("Het moederschip", (24, 8, 30), (120, 30, 70), None)]
S = dict(grijs=(150, 156, 176), rood=(222, 66, 70), blauw=(70, 130, 236), geel=(250, 206, 70), paars=(150, 90, 216), steen=(150, 124, 112))


def bol3(r, k, zaad=0):
    """Een rots: een twintigvlak met deuken."""
    g = 1.618; q = random.Random(zaad); p = [(a, b, c) for a, b, c in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    u = []
    for v in p: s = r / 1.9 * (.78 + q.random() * .4); u.append(tuple(c * s for c in v))
    return u, [(meng(k, ZWART, q.random() * .2), a, b, c) for a, c, b in f]


def pijl3(b, h, l, k, k2):
    """Een spits schip: punt vooruit (+z)."""
    p = [(0, 0, l * .6), (-b / 2, 0, -l * .4), (b / 2, 0, -l * .4), (0, h, -l * .3), (0, -h * .5, -l * .3)]
    return p, [(k, 0, 1, 3), (k, 0, 3, 2), (k2, 0, 4, 1), (k2, 0, 2, 4), ((60, 62, 80), 1, 4, 3), ((60, 62, 80), 2, 3, 4)]


def omdraai(m): return [(-x, y, -z) for x, y, z in m[0]], m[1]


class App(Zak2):
    fps, standen = 30, ("Cadet", "Piloot", "Held")

    def begin(self):
        w = pijl3(10, 3, 13, (232, 236, 246), S["blauw"]); vl = pijl3(26, 1.4, 9, S["blauw"], (46, 80, 170)); self.schip = samen3(vl, w, doos3(2.4, 1.6, 3, (120, 220, 250), 1.6, 0), doos3(1, 5, 3, S["rood"], 0, -4, 9), doos3(1, 5, 3, S["rood"], 0, -4, -9))
        self.vm = {"jager": omdraai(samen3(pijl3(20, 2, 9, (255, 96, 96), (240, 80, 84)), pijl3(7, 5, 13, (230, 232, 244), (190, 194, 214)))), "ufo": samen3(doos3(16, 3, 16, S["paars"], -1), doos3(8, 4, 8, (150, 240, 210), 2)), "mijn": samen3(doos3(9, 9, 9, (90, 90, 110), -4.5), doos3(3, 15, 3, S["rood"], -7.5), doos3(15, 3, 3, S["rood"], -1.5), doos3(3, 3, 15, S["rood"], -1.5))}
        self.rots = [bol3(1, S["steen"], i) for i in range(4)]; self.zuil = doos3(18, 90, 18, (128, 74, 74), 0); self.poort = samen3(doos3(12, 100, 10, (52, 112, 124), 0, 0, -46), doos3(12, 100, 10, (52, 112, 124), 0, 0, 46)); self.balk3 = doos3(120, 14, 10, (60, 124, 134), 0)
        self.bmod = [bol3(34, (176, 120, 90), 9), samen3(doos3(44, 26, 34, (190, 80, 50), -13), doos3(14, 12, 40, S["geel"], -6), doos3(12, 40, 14, (110, 50, 60), -30, 0, 26), doos3(12, 40, 14, (110, 50, 60), -30, 0, -26)), samen3(doos3(30, 30, 30, (40, 130, 140), -15), doos3(64, 8, 8, S["geel"], -4), doos3(8, 64, 8, S["geel"], -32)), samen3(doos3(90, 14, 40, (110, 60, 130), -7), doos3(30, 26, 50, (150, 80, 160), -10), doos3(10, 10, 60, S["geel"], -5, 0, 30), doos3(10, 10, 60, S["geel"], -5, 0, -30))]
        self.oog = Oog(240, 160, 122); self.mis, self.hp, self.bom, self.punt = 0, 100, 2, 0; self.start()

    def start(self):
        self.x, self.y, self.rol, self.kant, self.neus = 0, 34, 0, 0, 0; self.t, self.vuur, self.onk, self.flits, self.schud = 0, 0, 0, 0, 0; self.ding, self.schot, self.kogel, self.knal = [], [], [], []; self.maak, self.baas, self.klaar, self.dood = 1, None, 0, 0; self.keten = 0; self.ster = [[random.uniform(-260, 260), random.uniform(-150, 230), random.uniform(20, 700)] for _ in range(46)]; self.hp = min(100, self.hp + 40); self.weg = 0

    def nieuw_ding(self):
        m = self.mis; x, y = random.uniform(-62, 62), random.uniform(12, 84); r = rnd(); z = 640; D_ = self.ding
        def zet(s, x, y, hp, r_, **e): D_.append(dict(s=s, x=x, y=y, z=z, hp=hp, r=r_, t=rnd() * 6, x0=x, y0=y, fl=0, **e))
        if r < .14: zet("ring", x * .8, y, 1, 13); return
        if r < .19 and self.hp < 80: zet("hart", x * .8, y, 1, 9); return
        if m == 0:
            if r < .68: g = random.uniform(8, 20); zet("rots", x, y, 1 + g // 8, g, m=random.randrange(4))
            else: [zet("jager", x * .5 + i * 26 - 26, y, 1, 10) for i in range(3)]
        elif m == 1:
            if r < .5: zet("zuil", x, 0, 99, 13)
            elif r < .8: [zet("jager", x * .4 + i * 22 - 11, 24 + y * .6, 1, 10) for i in range(2)]
            else: zet("ufo", x, y, 3, 11)
        elif m == 2:
            if r < .55: zet(kies(["balk", "poort"]), random.uniform(-26, 26), random.uniform(14, 80), 99, 0)
            else: zet("mijn", x * .8, y, 2, 10)
        else:
            if r < .5: [zet("jager", x * .4 + i * 24 - 24, y, 1 + self.stand // 2, 10) for i in range(3)]
            elif r < .8: zet("ufo", x, y, 3, 11)
            else: zet("mijn", x * .8, y, 2, 10)

    def pijn(self, n):
        if self.onk > 0 or self.dood or self.klaar: return
        self.hp -= n * [.7, 1.1, 1.7][self.stand]; self.onk = .8; self.flits = .2; self.schud = .35; self.keten = 0; self.piep(160, .3, "ruis")
        if self.hp <= 0: self.hp = 0; self.dood = 1.3; self.ontplof(self.x, self.y, 40, 26)

    def ontplof(self, x, y, z, r): self.knal.append([x, y, z, r, 0]); self.piep(110, .35, "ruis", 40)

    def stuk(self, o, n=1):
        """Raak: geeft True als het stuk is."""
        o["hp"] -= n; o["fl"] = .1
        if o["hp"] > 0: self.piep(700, .04, "blok"); return False
        self.keten += 1; self.punt += {"rots": 20, "jager": 50, "ufo": 90, "mijn": 40}.get(o["s"], 0) * (1 + self.keten // 5); self.ontplof(o["x"], o["y"], o["z"], o["r"] * 1.5); return True

    def stap(self, dt, nieuw):
        self.onk -= dt; self.flits -= dt; self.schud -= dt; v = 190 + self.mis * 18 + self.stand * 14; self.weg += v * dt
        for k in self.knal[:]:
            k[4] += dt; k[2] -= v * dt * .6
            if k[4] > .6: self.knal.remove(k)
        for q in self.ster:
            q[2] -= v * dt
            if q[2] < 5: q[:] = [random.uniform(-260, 260), random.uniform(-150, 230), 700]
        if self.dood:
            self.dood -= dt
            if self.dood <= 0: self.score = self.punt; self.af("NEERGESTORT")
            return
        if self.klaar:
            self.klaar -= dt; self.y += 30 * dt
            if self.klaar <= 0:
                self.punt += int(self.hp) * 5
                if self.mis == 3: self.score = self.punt; return self.af("JE BENT EEN HELD!", True)
                self.mis += 1; self.bom = min(3, self.bom + 1); self.start()
            return
        self.t += dt; dx, dy = self.dx, -self.dy
        self.x = klem(self.x + dx * 92 * dt, -66, 66); self.y = klem(self.y + dy * 76 * dt, 8, 92); self.kant += (dx * -.6 - self.kant) * min(1, dt * 7); self.neus += (dy * .28 - self.neus) * min(1, dt * 7); self.rol = max(0, self.rol - dt)
        if "b" in nieuw and self.rol <= 0: self.rol = .65; self.piep(300, .25, "sinus", 700)
        if "x" in nieuw and self.bom > 0:
            self.bom -= 1; self.flits = .25; self.kogel = []; self.schud = .4
            for o in self.ding[:]:
                if o["hp"] < 90 and o["s"] not in ("ring", "hart") and o["z"] < 460 and self.stuk(o, 9): self.ding.remove(o)
            if self.baas: self.baas["hp"] -= 14
        self.vuur -= dt
        if "a" in self.vast and self.vuur <= 0: self.vuur = .15; self.schot += [[self.x - 8, self.y, 46], [self.x + 8, self.y, 46]]; self.piep(900, .05, "blok", 400)
        for s in self.schot[:]:
            s[2] += 760 * dt; raak = s[2] > 620
            for o in self.ding[:]:
                if o["s"] in ("ring", "hart"): continue
                if abs(o["z"] - s[2]) < 26 + o["r"] and (self.tegen(o, s[0], s[1], 5) if o["hp"] > 90 else raakt(o["x"], o["y"], s[0], s[1], o["r"] + 6)):
                    raak = True
                    if o["hp"] < 90 and self.stuk(o): self.ding.remove(o)
                    break
            b = self.baas
            if b and not raak and abs(b["z"] - s[2]) < 40 and abs(b["x"] - s[0]) < 40 and abs(b["y"] - s[1]) < 26: raak = True; b["hp"] -= 1; b["fl"] = .08; self.punt += 5
            if raak: self.schot.remove(s)
        for o in self.ding[:]:
            o["z"] -= v * dt * (1.25 if o["s"] == "jager" else 1); o["t"] += dt; o["fl"] -= dt
            if o["s"] == "jager": o["x"] = o["x0"] + math.sin(o["t"] * 1.8) * 20
            if o["s"] == "ufo": o["x"] = o["x0"] * math.cos(o["t"]); o["y"] = o["y0"] + math.sin(o["t"] * 1.4) * 14
            if o["s"] in ("jager", "ufo") and 160 < o["z"] < 460 and rnd() < dt * (.35 + .2 * self.stand): self.schiet(o["x"], o["y"], o["z"])
            if o["z"] < 54 and not o.get("langs"):
                if o["z"] < 30: o["langs"] = True
                if o["s"] in ("ring", "hart"):
                    if raakt(o["x"], o["y"], self.x, self.y, 19):
                        self.ding.remove(o); self.piep(700, .2, "sinus", 1400)
                        if o["s"] == "hart": self.hp = min(100, self.hp + 30)
                        else: self.punt += 100; self.hp = min(100, self.hp + 4)
                        continue
                elif self.tegen(o, self.x, self.y, 6): self.pijn(24); o["langs"] = True
            if o["z"] < 14: self.ding.remove(o)
        for k in self.kogel[:]:
            k[0] += k[3] * dt; k[1] += k[4] * dt; k[2] -= 250 * dt
            if k[2] < 44:
                if raakt(k[0], k[1], self.x, self.y, 9):
                    if self.rol > 0: self.punt += 15; self.piep(1200, .08, "sinus")
                    else: self.pijn(12)
                self.kogel.remove(k)
        if self.baas: return self.baas_stap(dt)
        self.maak -= dt
        if self.t < 42:
            if self.maak <= 0: self.maak = [.95, .8, .66][self.stand] * (1.35 if self.mis == 2 else 1); self.nieuw_ding()
        elif not self.ding: h = 60 + self.mis * 22 + self.stand * 18; self.baas = dict(x=0, y=52, z=640, hp=h, vol=h, t=0, fl=0, v=2)

    def tegen(self, o, x, y, r):
        s = o["s"]
        if s == "zuil": return abs(x - o["x"]) < 9 + r
        if s == "balk": return abs(y - o["y"] - 7) < 7 + r
        if s == "poort": return abs(x - o["x"]) > 40 - r
        return raakt(o["x"], o["y"], x, y, o["r"] + r)

    def schiet(self, x, y, z, a=0, b=0): t = (z - 40) / 250; self.kogel.append([x, y, z, (self.x - x) / t * .9 + a, (self.y - y) / t * .9 + b])

    def baas_stap(self, dt):
        b = self.baas; b["t"] += dt; b["fl"] -= dt; b["z"] += (230 - b["z"]) * dt * 1.2; b["x"] = math.sin(b["t"] * (.6 + .1 * self.mis)) * 54; b["y"] = 50 + math.sin(b["t"] * 1.1) * 26; b["v"] -= dt
        if b["v"] <= 0 and b["z"] < 300:
            laag = b["hp"] < b["vol"] / 2; b["v"] = (1.25 if laag else 1.8) - .15 * self.stand; b["n"] = b.get("n", 0) + 1
            if b["n"] % 3 == 0: [self.schiet(b["x"], b["y"], b["z"], math.cos(i * 6.283 / (6 + self.mis)) * 34, math.sin(i * 6.283 / (6 + self.mis)) * 34) for i in range(6 + self.mis)]
            elif self.mis in (0, 2) and b["n"] % 3 == 1: g = 9; self.ding.append(dict(s="rots" if self.mis == 0 else "mijn", x=b["x"], y=b["y"], z=b["z"], hp=1, r=g, t=0, x0=0, y0=0, fl=0, m=1))
            else: [self.schiet(b["x"] + i * 14, b["y"], b["z"], i * 14, 0) for i in (-1, 0, 1)]
        if b["hp"] <= 0:
            for i in range(9): self.knal.append([b["x"] + random.uniform(-34, 34), b["y"] + random.uniform(-20, 20), b["z"], 30, -i * .13])
            self.baas = None; self.kogel = []; self.klaar = 3; self.punt += 1000; self.flits = .3
            for i, h in enumerate((523, 659, 784, 1046)): self.piep(h, .2 + i * .12, "sinus")

    # --- tekenen
    def hemel(self, d):
        n, a, b, g = MIS[self.mis]; d.verloop(0, 240, a, b); r = random.Random(self.mis + 3)
        if self.mis == 0: self_p = (250, 92, 40); d.glad(*self_p, (120, 96, 190)); d.glad(262, 82, 28, (140, 116, 208)); [d.been(196, 104, 304, 78, (180, 160, 220), 1.6)]
        if self.mis == 1:
            d.glad(80, 90, 30, (255, 220, 150)); pt = [(0, 122)]; x = 0
            while x < 320: w = r.randint(24, 60); pt += [(x + w * .4, 122 - r.randint(12, 46)), (x + w * .6, 122 - r.randint(12, 46)), (x + w, 118)]; x += w
            d.vlak(pt + [(320, 122)], (120, 44, 66))
        if self.mis == 3: d.glad(60, 60, 26, (230, 90, 110)); d.glad(52, 52, 18, (244, 120, 126))

    def teken(self, d):
        o = self.oog; s = math.sin(self.schud * 80) * 3 if self.schud > 0 else 0; o.zet(self.x * .72 + s, self.y * .72 + 20, -8, 0, self.kant * .12); self.achter(d, "hemel%d" % self.mis, self.hemel, 0); n, a, b, g = MIS[self.mis]; mist = (meng(a, b, .5), 200, 660)
        if self.mis in (1, 2):
            if self.mis == 1: d.blok(0, 122, 320, 118, g)
            for i in range(14):                 # vloer: strepen die op je af komen
                z = 660 - (self.weg + i * 48) % 672 + 6; k = meng(meng(g, WIT, .22), mist[0], klem((z - 150) / 500, 0, 1))
                if self.mis == 1: p, q = o.punt(-300, -4, z), o.punt(300, -4, z); p and q and d.lijn(p[0], p[1], q[0], q[1], k, klem(150 / z, 1, 3))
                else:
                    p = [o.punt(x, y, z) for x, y in ((-86, -10), (-86, 108), (86, 108), (86, -10))]
                    if None not in p: [d.lijn(*p[j][:2], *p[(j + 1) % 4][:2], k, klem(200 / z, 1, 4)) for j in range(4)]
            for x in (-240, -160, -80, 0, 80, 160, 240) if self.mis == 1 else (): p, q = o.punt(x, -4, 12), o.punt(x, -4, 700); d.lijn(p[0], p[1], q[0], q[1], meng(g, WIT, .12), 1)
        else:
            for x, y, z in self.ster:
                p, q = o.punt(x, y, z), o.punt(x, y, z + 14)
                if p and q and 0 < p[0] < 320: d.lijn(p[0], p[1], q[0], q[1], meng(WIT, a, klem(z / 700, 0, 1)), klem(120 / z, 1, 2))
        r = [(v["z"], "d", v) for v in self.ding] + [(k[2], "k", k) for k in self.kogel] + [(q[2], "s", q) for q in self.schot] + [(k[2], "x", k) for k in self.knal] + ([(self.baas["z"], "b", self.baas)] if self.baas else []) + ([] if self.dood else [(40, "ik", None)])
        for z, w, v in sorted(r, key=lambda q: -q[0]):
            if w == "d":
                s, f, t = v["s"], v["fl"] > 0, v["t"]
                if s == "rots": o.model(d, self.rots[v["m"]], v["x"], v["y"], z, t * .7, t * .5, v["r"], mist, flits=f)
                elif s in self.vm: o.model(d, self.vm[s], v["x"], v["y"], z, t if s != "jager" else 0, math.cos(t * 1.8) * .4 if s == "jager" else 0, 1, mist, flits=f)
                elif s == "zuil": o.model(d, self.zuil, v["x"], -4, z, .5, mist=mist)
                elif s == "poort": o.model(d, self.poort, v["x"], 0, z, mist=mist)
                elif s == "balk": o.model(d, self.balk3, 0, v["y"], z, mist=mist)
                else:
                    p = o.punt(v["x"], v["y"], z)
                    if p and s == "ring":
                        rr = 13 * 240 / p[2]; [gfxdraw.aacircle(d.s, *d.p(p[0], p[1]), max(1, round(rr * d.f) - i), GEEL if i % 5 else WIT) for i in range(max(2, round(rr * .16 * d.f)))]
                    elif p: d.hart(p[0], p[1], 7 * 240 / p[2], (255, 90, 110))
            elif w == "k":
                p = o.punt(*v[:3]); p and (d.glad(p[0], p[1], 3.4 * 240 / p[2], (255, 90, 60)), d.glad(p[0], p[1], 1.9 * 240 / p[2], (255, 230, 150)))
            elif w == "s":
                p, q = o.punt(v[0], v[1], v[2]), o.punt(v[0], v[1], v[2] + 26); p and q and d.lijn(p[0], p[1], q[0], q[1], (130, 250, 190), klem(340 / z, 1, 5))
            elif w == "x":
                p = o.punt(v[0], v[1], max(20, z)); t = v[4] / .6
                if p and t > 0: rr = v[3] * 240 / p[2]; d.glad(p[0], p[1], rr * (.4 + t * .8) * (1 - t * .4), meng((255, 180, 60), (120, 40, 50), t)); d.glad(p[0], p[1], rr * .55 * (1 - t), (255, 250, 200))
            elif w == "b": o.model(d, self.bmod[self.mis], v["x"], v["y"], z, v["t"] * (.8 if self.mis in (0, 2) else 0) + (math.sin(v["t"]) * .3 if self.mis in (1, 3) else 0), 0, 1, flits=v["fl"] > 0)
            elif self.onk <= 0 or int(self.onk * 16) % 2: o.model(d, self.schip, self.x, self.y, 40, 0, self.kant - (self.rol / .65 * 6.283 if self.rol > 0 else 0), .8, stamp=self.neus); p = o.punt(self.x, self.y + .6, 33); d.glad(p[0], p[1], 4 + rnd() * 1.6, (90, 170, 255)); d.glad(p[0], p[1], 2.2, (220, 244, 255))
        if self.mis != 2 and not self.dood:
            for z in (150, 260): p = o.punt(self.x, self.y, z); r = 760 / z; d.rand(p[0] - r, p[1] - r, 2 * r, 2 * r, (130, 250, 190), 1)
        if self.flits > 0: d.waas(0); w = pygame.Surface(d.s.get_size()); w.fill(WIT); w.set_alpha(int(klem(self.flits * 400, 0, 90))); d.s.blit(w, (0, 0))
        d.meter(8, 7, 96, 9, self.hp / 100, GROEN if self.hp > 35 else ROOD); d.schim(str(self.punt), 312, 3, 13, GEEL, lijn="rechts"); [d.glad(14 + i * 14, 25, 4.6, ORANJE) for i in range(self.bom)]
        if self.keten >= 5: d.schim(f"x{1 + self.keten // 5}", 312, 20, 12, ORANJE, lijn="rechts")
        if self.baas: d.meter(100, 224, 120, 9, self.baas["hp"] / self.baas["vol"], ROOD)
        if self.t < 2.4: d.schim(f"Missie {self.mis + 1}", 160, 50, 14); d.schim(n, 160, 68, 22, GEEL)
        if self.baas and self.baas["t"] < 2: d.schim("Pas op! De baas!", 160, 60, 20, ROOD)
        if self.klaar: d.schim("Missie gehaald!", 160, 70, 24, GEEL)


start(App, id='sterpiloot', naam='STERPILOOT 3D', kleur=(58, 118, 220), uitleg='Vlieg in 3D door vier missies: de rotsgordel, de vulkaanplaneet, de tunnel en het moederschip. Schiet vijanden neer, vlieg door ringen en versla de baas aan het eind.', knop='Pijltjes = vliegen, A = schieten, B = rollen (kogels ketsen af), X = bom')
