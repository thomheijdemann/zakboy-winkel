"""VLUGGE VOS: een eigen app van ZAKBOY OS."""
from zak2 import *


T = 16
WERELD = [("Groene heuvels", (92, 178, 236), (214, 240, 250), (96, 188, 84), (150, 100, 62), (120, 176, 150)),
          ("Gouden grotten", (66, 34, 74), (206, 116, 84), (238, 176, 76), (146, 84, 66), (124, 62, 88)),
          ("IJstoppen", (54, 92, 170), (190, 226, 250), (232, 246, 255), (104, 146, 196), (128, 168, 220)),
          ("Vuurburcht", (24, 14, 34), (150, 40, 44), (120, 60, 90), (62, 42, 68), (70, 26, 46))]


def maak_level(nr):
    """Maakt level nr (0-15). Zelfde nummer = altijd hetzelfde level. Geeft (rijen, sterren)."""
    w, l = divmod(nr, 4)
    r = random.Random(7000 + nr * 13)
    K = []                                        # kolommen van 14 vakjes
    g = [10]

    def kol(n=1, grond=True, bij=None):
        for i in range(n):
            c = ["."] * 14
            if grond:
                for y in range(g[0], 14): c[y] = "#"
            for y, t in (bij(i) if bij else []):
                if 0 <= y < 14: c[y] = t
            K.append(c)

    def vlak():
        n = r.randint(6, 9); wie = r.choice(["e", "e", "E" if nr > 1 else "e", "."]) if len(K) > 14 else "."
        kol(n, True, lambda i: ([(g[0] - 1, wie)] if i == n - 2 else []) + ([(g[0] - 3, "o")] if 1 < i < n - 1 and wie != "E" else []))

    def gat():
        n = r.randint(2, 3 + (nr > 2) + (nr > 9))
        kol(n, False, lambda i: [(g[0] - 3 - (1 if 0 < i < n - 1 else 0), "o"), (13, "L")]); kol(3)

    def trap():
        for _ in range(r.randint(2, 3)): g[0] = klem(g[0] + r.choice([-2, -1, -2, 1, 2]), 6, 11); kol(r.randint(3, 4), True, lambda i: [(g[0] - 1, "o")] if i == 1 else [])

    def zweef():
        h, m = g[0], r.randint(2, 4)
        for q in range(m):
            h = klem(h + r.choice([-2, -1, 1]), 5, 11); kol(2, False, lambda i: [(13, "L")]); kol(3, False, lambda i: [(h, "="), (h - 1, "o"), (13, "L")])
        kol(2, False, lambda i: [(13, "L")]); g[0] = klem(h + 1, 7, 11); kol(4)

    def stekels():
        n = r.randint(1, 2 + (w > 1)); kol(2); kol(n, True, lambda i: [(g[0] - 1, "^"), (g[0] - 4, "o")]); kol(3)
        if r.random() < .6: kol(n, True, lambda i: [(g[0] - 1, "^")]); kol(2)

    def veer():
        kol(2); kol(1, True, lambda i: [(g[0] - 1, "S"), (g[0] - 5, "o"), (g[0] - 6, "o")]); g[0] = max(5, g[0] - 5); kol(6, True, lambda i: [(g[0] - 1, "o")] if i > 1 else []); g[0] = 10; kol(3)

    def kruimel():
        n = r.randint(5, 8); kol(1); kol(n, False, lambda i: [(g[0], "B"), (g[0] - 2, "o"), (13, "L")]); kol(3)

    def lift():
        kol(1); n = r.randint(8, 10); kol(n, False, lambda i: [(13, "L"), (g[0] - 3, "o")] + ([(g[0], "M")] if i == 1 else [])); kol(3)

    def tunnel():
        n = r.randint(8, 11); kol(n, True, lambda i: [(y, "#") for y in range(0, g[0] - 5)] + ([(g[0] - 3, "b")] if i in (3, 7) else []) + ([(g[0] - 1, "o")] if i % 2 else [])); kol(2)

    def hoog():
        """Een omweg omhoog met een ster."""
        kol(2); kol(3, True, lambda i: [(g[0] - 3, "=")]); kol(1); kol(3, True, lambda i: [(g[0] - 6, "="), (g[0] - 7, "*" if i == 1 else "o")]); kol(2)

    kol(7)
    if l == 3:                                    # het gevecht met de baas
        g[0] = 11; K.clear(); kol(20, True, lambda i: [(y, "#") for y in range(14)] if i in (0, 19) else [(7, "=")] if i in (3, 4, 5, 14, 15, 16) else [])
    else:
        soort = [[vlak, gat, trap, zweef], [vlak, veer, stekels, trap, kruimel, gat], [vlak, lift, zweef, gat, trap, tunnel], [tunnel, kruimel, stekels, lift, zweef, veer, vlak]][w]
        if nr == 0: soort = [vlak, gat, trap]
        oud = None
        for deel in range(3):
            for _ in range(3 + l // 2 + w // 2):
                s = r.choice([q for q in soort if q is not oud]); s(); oud = s
            if g[0] < 8: g[0] = 9; kol(2)
            hoog()
            if deel < 2: kol(3, True, lambda i: [(g[0] - 1, "C")] if i == 1 else [])
        kol(8, True, lambda i: [(g[0] - 1, "F")] if i == 4 else [])
        top = [next((y for y in range(14) if c[y] == "#" and y > 4), 14) for c in K]
        plek = [x for x in range(16, len(K) - 9) if len(set(top[x - 2:x + 3])) == 1 and 4 < top[x] < 13 and all(K[q][top[x] - 1] in ".o" and K[q][top[x] - 2] in ".o" for q in range(x - 2, x + 3))]
        r.shuffle(plek); staat = [x for x, c in enumerate(K) if set(c) & set("eEb")]
        for x in plek:                            # overal genoeg vijanden, nooit twee bij elkaar
            if len(staat) >= 4 + nr // 2: break
            if all(abs(x - q) > 9 for q in staat): K[x][top[x] - 1] = "E" if nr > 3 and r.random() < .3 else "e"; staat.append(x)
    return ["".join(c[y] for c in K) for y in range(14)]


class Wereldje:
    """Alleen de natuurkunde, zodat de proef de levels kan naspelen."""

    def __init__(self, nr):
        self.nr, self.w = nr, nr // 4
        self.k = [list(r) for r in maak_level(nr)]
        self.b = len(self.k[0])
        self.liften = []
        for y in range(14):
            for x in range(self.b):
                if self.k[y][x] == "M":
                    e = x
                    while self.k[13][e] == "L": e += 1
                    self.liften.append((x * T - 8, (e - 3.5) * T, y * T)); self.k[y][x] = "."
        self.weg = {}                             # kruimelblok -> tijd tot het valt

    def tegel(self, x, y):
        i, j = int(x // T), int(y // T)
        if i < 0 or i >= self.b: return "#"
        if j < 0 or j > 13: return "."
        t = self.k[j][i]
        return "." if t == "B" and self.weg.get((i, j), 1) <= 0 else t

    def lift_x(self, m, t):
        q = t * .35 % 2; q = q if q < 1 else 2 - q; q = q * q * (3 - 2 * q)
        return m[0] + (m[1] - m[0]) * q

    def loop(self, s, dt, dx, spring, houd, snel=False):
        """s = [x, y, vx, vy, op_grond, sprongen, tijd, coyote]; x, y = midden onderkant. Geeft wat er gebeurde."""
        x, y, vx, vy, grond, spr, t, coy = s; uit = ""
        glad = self.w == 2; top = 128 if snel else 98; a = (900 if grond else 620) * (.45 if glad and grond else 1); wil = dx * top
        vx += klem(wil - vx, -a * dt, a * dt)
        coy = .09 if grond else coy - dt
        if spring:
            if grond or coy > 0: vy, grond, coy, uit = -262, False, 0, "sprong"; spr = 1
            elif spr > 0: vy, spr, uit = -232, 0, "dubbel"
        if not houd and vy < -90 and not uit: vy += 900 * dt
        oy = y; vy = min(vy + 720 * dt, 330); t += dt
        nx = x + vx * dt
        for py in (y - 2, y - 9, y - 15):
            if self.tegel(nx + (5 if vx > 0 else -5), py) == "#":
                nx = (int((x + 5) // T) + 1) * T - 5.01 if vx > 0 else int((x - 5) // T) * T + 5.01; vx = 0; break
        x = nx; y += vy * dt; grond = False
        if vy < 0 and any(self.tegel(x + q, y - 16) == "#" for q in (-4, 4)): y = (int((y - 16) // T) + 1) * T + 16.01; vy = 0
        if vy >= 0:
            j = int(y // T); vloer = None
            for q in (-4.5, 4.5):
                k = self.tegel(x + q, y)
                if k == "#" or k in "=B" and oy <= j * T + 1:
                    vloer = j * T
                    if k == "B": self.weg.setdefault((int((x + q) // T), j), .55)
            for m in self.liften:
                lx = self.lift_x(m, t)
                if lx - 4 < x < lx + 44 and oy <= m[2] + 4 and y >= m[2] - 1: vloer = m[2]; x += lx - self.lift_x(m, t - dt)
            if vloer is not None: y, vy, grond, spr = vloer, 0, True, 1
        for q in (-3, 3):
            k = self.tegel(x + q, y - 3)
            if k == "S" and vy >= 0: vy, grond, spr, uit = -400, False, 1, "veer"
            if k in "^L": uit = "au"
        if y > 232: uit = "val"
        s[:] = [x, y, vx, vy, grond, spr, t, coy]
        return uit


class App(Zak2):
    fps, standen = 40, ("Verder", "Opnieuw beginnen")

    def begin(self):
        if self.stand == 1: self.data["lev"] = 0; self.data["ster"] = {}; self.stand = self.data["_stand"] = 0
        self.lev = klem(int(self.data.get("lev", 0)), 0, 15); self.munt, self.score = 0, 0; self.laad()

    def laad(self):
        self.wer = Wereldje(self.lev); self.k, self.w = self.wer.k, self.lev // 4; self.baas = None; self.b = self.wer.b
        self.vij, self.pak, self.ster = [], set(), set(); self.klaar = self.dood = self.schud = self.onk = 0; self.hp = 3; self.cam = 0; self.loopt = 0; self.kijk = 1; self.toon_t = 2.2; self.stukjes = []
        for y in range(14):
            for x in range(self.b):
                t = self.k[y][x]
                if t in "eEb": self.vij.append(dict(s=t, x=x * T + 8, y=(y + 1) * T, k=-1, x0=x * T + 8, y0=(y + 1) * T, t=rnd() * 6)); self.k[y][x] = "."
        self.thuis = (40, self.vloer(40)); self.zet()
        if self.lev % 4 == 3: self.baas = dict(x=250, y=176, vx=0, vy=0, hp=3 + self.w // 2, t=1.6, st="rust", vol=3 + self.w // 2, au=0, k=-1); self.kogels = []

    def vloer(self, x):
        i = int(x // T); return next((y for y in range(14) if self.k[y][i] == "#"), 10) * T

    def zet(self): self.p = [self.thuis[0], self.thuis[1], 0, 0, True, 1, 0, 0]; self.wer.weg = {}; self.kogels = []

    def raak(self, val=False):
        if self.onk > 0 and not val or self.dood or self.klaar: return
        self.hp -= 1; self.schud = .3; self.piep(240, .25, "blok", 90); self.boem(self.p[0], self.p[1] - 8, ORANJE, 14, 90, 200)
        if self.hp <= 0 or val: self.dood = .7
        else: self.onk = 1.4; self.p[3] = -170; self.p[2] = -self.kijk * 90

    def stap(self, dt, nieuw):
        self.toon_t -= dt; self.onk -= dt; self.schud -= dt
        if self.klaar:
            self.klaar -= dt
            if self.klaar <= 0:
                if self.lev == 15: self.data["lev"] = 0; self.score = self.munt; return self.af("ALLE LEVELS UIT!", True)
                self.lev += 1; self.data["lev"] = self.lev; self.bewaar(); self.laad()
            return
        if self.dood:
            self.dood -= dt
            if self.dood <= 0:
                self.dood = 0
                if self.hp <= 0: self.score = self.munt; return self.af("AU! LEVEL " + str(self.lev + 1))
                self.zet(); self.onk = 1
                if self.baas: self.baas.update(x=250, st="rust", t=1.5, vy=0)
            return
        for q, v in list(self.wer.weg.items()):
            v -= dt; self.wer.weg[q] = v if v > -3 else 1
            if v <= -3: del self.wer.weg[q]
        p = self.p; u = self.wer.loop(p, dt, self.dx, "a" in nieuw, "a" in self.vast, "x" in self.vast)
        if self.dx: self.kijk = self.dx
        self.loopt += abs(p[2]) * dt
        if u == "sprong": self.piep(320, .12, "sinus", 620)
        if u == "dubbel": self.piep(480, .14, "sinus", 900); self.boem(p[0], p[1], WIT, 6, 40)
        if u == "veer": self.piep(200, .25, "sinus", 1000)
        if u == "au": self.raak()
        if u == "val": self.raak(True)
        i = int(p[0] // T)
        for x in (i, int((p[0] - 6) // T), int((p[0] + 6) // T)):
            for y in (int((p[1] - 2) // T), int((p[1] - 14) // T)):
                if not (0 <= x < self.b and 0 <= y < 14): continue
                t = self.k[y][x]
                if t == "o": self.k[y][x] = "."; self.munt += 1; self.piep(1000, .06, "sinus", 1400)
                if t == "*": self.k[y][x] = "."; self.ster.add((x, y)); self.munt += 10; self.piep(700, .3, "sinus", 1500); self.boem(x * T + 8, y * T + 8, GEEL, 20)
                if t == "C" and (x, y) not in self.pak: self.pak.add((x, y)); self.thuis = (x * T + 8, (y + 1) * T); self.hp = min(3, self.hp + 1); self.piep(500, .2, "sinus", 900); self.boem(x * T + 8, y * T, GROEN, 14)
                if t == "F": return self.finish()
        for v in self.vij[:]:
            v["t"] += dt
            if abs(v["x"] - p[0]) > 260: continue
            if v["s"] == "b": v["x"] = v["x0"] + math.sin(v["t"]) * 36; v["y"] = v["y0"] + math.sin(v["t"] * 2.3) * 14
            else:
                nx = v["x"] + v["k"] * (26 + self.w * 5) * dt
                if self.wer.tegel(nx + v["k"] * 7, v["y"] - 4) in "#^S" or self.wer.tegel(nx + v["k"] * 7, v["y"] + 4) != "#": v["k"] *= -1
                else: v["x"] = nx
            if abs(v["x"] - p[0]) < 13 and -15 < p[1] - v["y"] + 0 < 14:
                if p[3] > 40 and p[1] < v["y"] - 3 and v["s"] != "E": self.vij.remove(v); p[3] = -240 if "a" in self.vast else -170; p[5] = 1; self.munt += 2; self.boem(v["x"], v["y"] - 6, PAARS, 14, 80, 200); self.piep(300, .12, "blok", 700)
                else: self.raak()
        if self.baas: self.baas_stap(dt)
        self.cam += (klem(p[0] - 150 + self.kijk * 24, 0, self.b * T - 320) - self.cam) * min(1, dt * 6)

    def finish(self):
        st = self.data.setdefault("ster", {}); st[str(self.lev)] = max(st.get(str(self.lev), 0), len(self.ster)); self.klaar = 2.2; self.munt += self.hp * 5
        for i, h in enumerate((523, 659, 784, 1046)): self.piep(h, .15 + i * .1, "sinus")
        for i in range(4): self.boem(self.p[0], self.p[1] - 20, kies(KLEUREN), 14, 110, 160)

    def baas_stap(self, dt):
        b, p = self.baas, self.p; b["t"] -= dt; b["au"] -= dt; w = self.w; vloer = 176; fel = 1 + .25 * (b["vol"] - b["hp"])
        def knal(n, val=0):
            for i in range(n): h = 3.14 * (i + .5) / n; self.kogels.append([b["x"], b["y"] - 16, math.cos(h) * 90, -math.sin(h) * (150 if val else 80), val])
        if b["st"] == "rust" and b["t"] <= 0:
            b["k"] = 1 if p[0] > b["x"] else -1; doe = [["spring"], ["graaf"], ["vlieg"], ["spring", "graaf", "vlieg"]][w]; b["st"] = kies(doe); b["t"] = 1.3
            if b["st"] == "spring": b["vy"], b["vx"] = -330, klem(p[0] - b["x"], -110, 110)
            if b["st"] == "vlieg": b["t"] = 4 / fel
        elif b["st"] == "spring":
            b["vy"] += 640 * dt; b["y"] += b["vy"] * dt; b["x"] = klem(b["x"] + b["vx"] * dt, 40, 280)
            if b["y"] >= vloer: b.update(y=vloer, st="rust", t=1.5 / fel); self.schud = .3; self.piep(90, .3, "ruis"); [self.kogels.append([b["x"], vloer - 5, q * 110, 0, 0]) for q in (-1, 1)]
        elif b["st"] == "graaf":
            if b["t"] > .7: b["y"] = min(vloer + 50, b["y"] + 130 * dt)
            elif b["t"] > 0: b["x"] += klem(p[0] - b["x"], -170 * dt, 170 * dt); b["x"] = klem(b["x"], 40, 280)
            elif b["t"] > -.45: pass
            else:
                b["y"] -= 260 * dt
                if b["y"] <= vloer: b.update(y=vloer, st="rust", t=1.7 / fel); knal(3 + w, 1); self.piep(140, .25, "ruis")
        elif b["st"] == "vlieg":
            b["y"] += ((92 if b["t"] > .8 else vloer) - b["y"]) * dt * 3; b["x"] += (160 + math.sin(b["t"] * 2) * 105 - b["x"]) * dt * 3
            if b["t"] > .8 and rnd() < dt * 1.7 * fel: self.kogels.append([b["x"], b["y"], 0, 30, 1])
            if b["t"] <= 0: b.update(y=vloer, st="rust", t=1.9 / fel)
        for k in self.kogels[:]:
            k[0] += k[2] * dt; k[1] += k[3] * dt; k[3] += 260 * dt * k[4]
            if raakt(k[0], k[1], p[0], p[1] - 8, 10): self.raak(); self.kogels.remove(k)
            elif k[1] > 182 or not 10 < k[0] < 310: self.kogels.remove(k)
        if abs(b["x"] - p[0]) < 24 and -4 < b["y"] - p[1] + 4 < 40 and b["y"] <= vloer + 6 and b["au"] <= 0:
            if p[3] > 20 and p[1] < b["y"] - 14:
                b["hp"] -= 1; b["au"] = 1; p[3] = -270; p[5] = 1; self.schud = .3; self.boem(b["x"], b["y"] - 26, GEEL, 24, 120, 200); self.piep(500, .25, "blok", 120)
                if b["hp"] <= 0: self.baas = None; self.kogels = []; self.boem(b["x"], b["y"] - 16, ORANJE, 60, 160, 150); self.finish()
            else: self.raak()

    # --- tekenen
    def lucht(self, d):
        n, b, o, g, a, v = WERELD[self.w]; d.verloop(0, 240, b, o); r = random.Random(self.w)
        if self.w == 0: d.glad(252, 58, 20, (255, 244, 190))
        if self.w in (1, 3):
            for _ in range(40): d.glad(r.random() * 320, r.random() * 120, .7, (250, 220, 190))
        if self.w == 2: d.glad(60, 56, 16, (250, 252, 255))
        for laag in (0, 1):
            k = meng(o, v, .45 + laag * .5); f = [r.random() * 6 for _ in range(3)]; pt = []
            for x in range(0, 321, 4):
                h = sum(math.sin(x / 320 * 6.2832 * (q + 1) + f[q]) * (16 / (q + 1)) for q in range(3))
                if self.w > 1: h = abs(h) * 1.7 - 14
                pt.append((x, 140 + laag * 34 - h))
            d.vlak([(0, 240)] + pt + [(320, 240)], k)

    def vos(self, v, been, lucht):
        o, l, z = (236, 116, 44), (255, 236, 214), (60, 34, 40)
        v.vorm([(4, 17), (1, 7), (8, 9), (12, 18)], o); v.vorm([(1, 7), (3, 3), (6, 8.5)], l)
        a = math.sin(been) * 3.4
        for q in (a, -a):
            v.been(14 + q * .3, 20, 14 + q, 25 - abs(lucht) * 2, z, 3)
        v.bol(14, 17, 6.2, 5.2, o); v.bol(16, 19, 4, 3.4, l)
        v.vorm([(11.5, 9), (12.5, 1.5), (17, 6)], o); v.vorm([(18, 5.5), (22, 1.5), (23, 9)], o); v.vorm([(12.9, 7), (13.4, 3.6), (15.4, 6)], z)
        v.bol(17.5, 10, 6.6, 5.4, o); v.vorm([(15, 13), (25.5, 11.6), (19, 15.4)], l); v.rond(25, 11.4, 1.2, z); v.rond(19.4, 9, 1.25, z); v.rond(19.8, 8.6, .45, WIT)
        v.vorm([(9, 13.4), (18, 15), (17, 17), (10, 16)], (52, 150, 210))

    def slijm(self, v, s, k):
        if s == "b":
            a = math.sin(k) * 5; v.vorm([(12, 11), (1, 5 + a), (4, 13)], (70, 52, 110)); v.vorm([(12, 11), (23, 5 + a), (20, 13)], (70, 52, 110)); v.bol(12, 11, 5, 5, (104, 80, 156))
        else:
            q = math.sin(k); kl = (206, 62, 84) if s == "E" else (126, 92, 200)
            if s == "E":
                for i in range(5): v.vorm([(4 + i * 3.4, 10), (5.5 + i * 3.2, 1), (8 + i * 3.4, 10)], (250, 226, 210))
            v.bol(12, 14 + q * .4, 9.4 + q * .6, 8 - q * .6, kl); v.vak(2, 14, 20, 8, kl, 3)
        for x in (8.6, 15.4): v.rond(x, 12, 2.3, WIT); v.rond(x + .5, 12.4, 1.2, NACHT)

    def baasplaat(self, v, w, boos):
        k = [(120, 88, 206), (168, 112, 70), (126, 170, 224), (206, 58, 52)][w]; l = meng(k, WIT, .35)
        if w == 1:
            for x in (6, 58): v.bol(x, 40, 7, 6, l)
        if w == 2: v.vorm([(6, 34), (0, 8), (22, 24)], l); v.vorm([(58, 34), (64, 8), (42, 24)], l)
        if w == 3: v.vorm([(14, 20), (6, 1), (26, 11)], l); v.vorm([(50, 20), (58, 1), (38, 11)], l)
        v.bol(32, 32, 26, 23, k); v.vak(6, 32, 52, 21, k, 9); v.bol(32, 43, 17, 9, l)
        if w == 0: v.vorm([(18, 12), (18, 1), (25, 7), (32, 0), (39, 7), (46, 1), (46, 12)], GEEL)
        for x, q in ((22, 1), (42, -1)): v.rond(x, 27, 6.4, WIT); v.rond(x + q, 28.4, 3.2, NACHT); v.lijn(x - 7 * q, 17.5, x + 6 * q, 23, NACHT, 3)
        v.vak(21, 40, 22, 6 if boos else 3, NACHT, 2)
        if boos:
            for x in (24, 31, 38): v.vorm([(x - 2, 40), (x + 2, 40), (x, 44)], WIT)

    def teken(self, d):
        g, a = WERELD[self.w][3:5]; self.achter(d, "lucht%d" % self.w, self.lucht, self.cam * .25); s = math.sin(self.schud * 70) * 3 if self.schud > 0 else 0; cx, cy = self.cam + s, -16; tm = pygame.time.get_ticks() / 1000
        do, li = meng(a, ZWART, .25), meng(g, WIT, .25)
        def grond(v): v.blok(0, 0, 18, 18, a); v.rond(5, 12, 1.6, do); v.rond(12, 8, 1.2, do); v.blok(0, 0, 18, 6, g); [v.rond(3 + i * 4, 6, 2.4, g) for i in range(4)]; v.blok(0, 0, 18, 1.6, li)
        def aarde(v): v.blok(0, 0, 18, 18, a); v.vak(3, 4, 4, 3, do, 1); v.vak(10, 11, 5, 3, do, 1)
        def plank(v): v.vak(0, 0, 18, 7, meng(a, WIT, .2), 1); v.blok(0, 0, 18, 3, g)
        def kruim(v): v.vak(.5, .5, 17, 12, meng(a, GEEL, .3), 2); v.lijn(5, 1, 8, 7, do, 1); v.lijn(8, 7, 6, 12, do, 1)
        def stekel(v): [v.vorm([(q, 18), (q + 3, 5), (q + 6, 18)], (226, 230, 240)) for q in (0, 6, 12)]
        def veer(v): v.vak(2, 8, 14, 4, ROOD, 1.5); v.lijn(4, 13, 14, 15, LICHT, 1.4); v.lijn(14, 15, 4, 17, LICHT, 1.4)
        def munt(v): v.rond(9, 9, 5, (196, 140, 20)); v.rond(9, 9, 4, GEEL); v.vak(8, 6.5, 2, 5, (255, 240, 160), .8)
        nat = [(70, 140, 226), (240, 170, 60), (90, 170, 230), (255, 110, 40)][self.w]
        for i in range(max(0, int(cx // T)), min(self.b, int((cx + 320) // T) + 2)):
            for j in range(14):
                t = self.k[j][i]
                if t == ".": continue
                x, y = i * T - cx + 8, j * T - cy + 8
                if t == "#": kaal = j and self.k[j - 1][i] == "#"; self.plaat(d, ("aarde" if kaal else "grond", self.w), x + 1, y + 1, 18, 18, aarde if kaal else grond)
                elif t == "=": self.plaat(d, ("plank", self.w), x + 1, y + 1, 18, 18, plank)
                elif t == "B":
                    v = self.wer.weg.get((i, j), 1)
                    if v > 0: self.plaat(d, ("kruim", self.w), x + 1 + (math.sin(tm * 60) if v < 1 else 0), y + 1, 18, 18, kruim)
                elif t == "^": self.plaat(d, "stekel", x + 1, y - 1, 18, 18, stekel)
                elif t == "S": self.plaat(d, "veer", x + 1, y - 1, 18, 18, veer)
                elif t == "o": self.plaat(d, "munt", x, y + round(math.sin(tm * 4 + i)), 18, 18, munt)
                elif t == "*": q = 7 + math.sin(tm * 5); d.ster(x, y, q + 2, NACHT); d.ster(x, y, q, GEEL)
                elif t == "L": d.blok(x - 8, y - 3 + math.sin(tm * 3 + i) * 1.5, T + .5, 20, nat); d.blok(x - 8, y - 3 + math.sin(tm * 3 + i) * 1.5, T + .5, 2, meng(nat, WIT, .5))
                elif t in "CF":
                    v = t == "F"; aan = v or (i, j) in self.pak; h = 40 if v else 24; d.been(x, y + 8, x, y + 8 - h, LICHT, 2.4); z = math.sin(tm * 5) * 2; d.vlak([(x, y + 8 - h), (x + (20 if v else 13), y + 12 - h + z), (x, y + (20 if v else 17) - h)], GEEL if v else GROEN if aan else GRIJS)
        for m in self.wer.liften: x = self.wer.lift_x(m, self.p[6]) - cx; self.plaat(d, ("lift", self.w), x + 20, m[2] - cy + 5, 42, 12, lambda v: (v.vak(0, 1, 42, 9, meng(a, WIT, .4), 3), v.vak(0, 1, 42, 4, g, 2)))
        for v in self.vij:
            if -20 < v["x"] - cx < 340: q = int(v["t"] * 9) % 6; self.plaat(d, ("vij", v["s"], q), v["x"] - cx, v["y"] - cy - 11, 24, 23, lambda e, v=v, q=q: self.slijm(e, v["s"], q * 1.05), spiegel=v["k"] < 0)
        if self.baas:
            b = self.baas; boos = b["st"] != "rust"
            if b["au"] < 0 or int(tm * 16) % 2: self.plaat(d, ("baas", self.w, boos), b["x"] - cx, b["y"] - cy - 26, 64, 54, lambda v: self.baasplaat(v, self.w, boos), spiegel=b["k"] > 0)
            d.blok(0, 192, 320, 48, a); d.blok(0, 192, 320, 5, g); d.meter(90, 24, 140, 8, b["hp"] / b["vol"], ROOD)
            if b["st"] == "graaf" and b["y"] > 180: self.boem(b["x"], 176, a, 1, 40, 200)
        for k in self.kogels: d.glad(k[0] - cx, k[1] - cy, 5, (255, 170, 60)); d.glad(k[0] - cx, k[1] - cy, 2.6, (255, 240, 170))
        p = self.p
        if not self.dood and (self.onk <= 0 or int(tm * 14) % 2): l = 0 if p[4] else 1; q = int(self.loopt / 5) % 6 if abs(p[2]) > 8 and not l else 1 if l else 0; self.plaat(d, ("vos", q, l), p[0] - cx, p[1] - cy - 12, 28, 26, lambda v: self.vos(v, q * 1.05, l), draai=(12 if p[3] > 60 else -12 if p[3] < -60 else 0) * (1 if self.kijk > 0 else -1), spiegel=self.kijk < 0)
        self.spetters(d, cx, cy); d.blok(0, 0, 320, 18, NACHT)
        for i in range(3): d.hart(12 + i * 15, 9, 5.5, ROOD if i < self.hp else (64, 66, 84))
        d.mid(f"Level {self.lev // 4 + 1}-{self.lev % 4 + 1}", 2, 11); d.tekst(str(self.munt), 312, 2, 11, GEEL, lijn="rechts")
        for i in range(3): d.ster(238 + i * 14, 9.5, 5.5, GEEL if i < len(self.ster) else (64, 66, 84))
        if self.klaar: d.schim("Level gehaald!", 160, 84, 24, GEEL); d.schim(f"{len(self.ster)} van de 3 sterren" if self.lev % 4 != 3 else "De baas is verslagen!", 160, 116, 13)
        elif self.toon_t > 0: d.schim(WERELD[self.w][0], 160, 60, 20); d.schim("Spring op zijn hoofd!" if self.baas else f"Level {self.lev % 4 + 1}", 160, 86, 13)


start(App, id='vluggevos', naam='VLUGGE VOS', kleur=(224, 104, 40), uitleg='Ren, spring en stuiter met Vlugge Vos door 16 levels in vier werelden. Zoek in elk level de drie sterren. Aan het eind van elke wereld wacht een baas!', knop='A = springen (nog een keer in de lucht = dubbel), X = sprint')
