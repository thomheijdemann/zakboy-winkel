"""HET MAANZWAARD: een eigen app van ZAKBOY OS."""
from zak2 import *


T = 16
WIJ = {(0, 0): "berg", (1, 0): "bos", (2, 0): "bos", (3, 0): "duister", (0, 1): "bos", (1, 1): "dorp", (2, 1): "wei", (3, 1): "berg", (0, 2): "moeras", (1, 2): "strand", (2, 2): "strand", (3, 2): "zand"}
LAND = dict(dorp=((122, 190, 96), (58, 128, 74)), wei=((128, 196, 100), (62, 136, 78)), bos=((92, 158, 88), (38, 98, 66)), berg=((176, 158, 132), (112, 98, 96)), moeras=((104, 132, 92), (62, 84, 66)), strand=((232, 214, 156), (96, 150, 92)), zand=((230, 192, 122), (170, 124, 84)), duister=((86, 74, 112), (50, 40, 74)),
            k1=((92, 112, 92), (54, 72, 66)), k2=((146, 112, 92), (92, 64, 62)), k3=((84, 72, 118), (46, 38, 74)))
KAMER = {(1, 2): "in", (1, 1): "vecht", (0, 1): "sleutel", (2, 1): "schat", (2, 0): "baas"}
KN = ["De Moeraskerker", "De Steenkerker", "Het Schaduwslot"]
BN = ["Koning Slijm", "Het Steenbeest", "De Schaduwheer"]
STAP = [("Ga naar het moeras, linksonder", (0, 2)), ("Ga naar de berg, linksboven", (0, 0)), ("Ga naar het Schaduwslot, rechtsboven", (3, 0))]
KIJK = {"op": (0, -1), "neer": (0, 1), "links": (-1, 0), "rechts": (1, 0)}


def maak_kamer(plek, vlag):
    """plek = (kerker of 0, x, y). Geeft (grid, soort, dingen). Zelfde plek = altijd dezelfde kamer."""
    k, x, y = plek; r = random.Random(k * 100 + y * 10 + x + 3); g = [["."] * 20 for _ in range(13)]; s = WIJ[x, y] if not k else "k%d" % k; kaart = KAMER if k else WIJ; dingen = []
    for i in range(20):
        for j in range(13):
            if i in (0, 19) or j in (0, 12): g[j][i] = "#"
    poort = dict(op=[(9, 0), (10, 0)], neer=[(9, 12), (10, 12)], links=[(0, 5), (0, 6), (0, 7)], rechts=[(19, 5), (19, 6), (19, 7)])
    naar = {w: (x + a, y + b) in kaart and not (k and ((x, y), (x + a, y + b)) in (((1, 2), (0, 2)),)) for w, (a, b) in KIJK.items()}
    for w, vs in poort.items():
        if naar[w]: [g[j].__setitem__(i, ".") for i, j in vs]
    mid = [(9, 6), (10, 6)]; pad = set(mid)                      # deze vakjes blijven altijd vrij: van elke uitgang naar het midden
    for w, vs in poort.items():
        if naar[w]:
            for i, j in vs:
                while (i, j) not in mid and not (4 < i < 15 and 4 < j < 8 and (i, j) in pad): pad.add((i, j)); i, j = (i, j + (1 if j < 6 else -1)) if w in ("op", "neer") else (i + (1 if i < 9 else -1), j)
    def zet(i, j, t): g[j][i] = t; pad.update({(i, j), (i, j + 1)}); [pad.add((i + (1 if i < 9 else -1) * q, j + 1)) for q in range(abs(i - 9) + 1)]; [pad.add((9, q)) for q in range(min(j, 6), max(j + 1, 6) + 1)]
    if k:
        rol = KAMER[x, y]
        if rol == "in": dingen.append(("trap", 9, 10)); naar["neer"] = False
        if rol == "sleutel": zet(9, 4, "c"); dingen.append(("kist", 9, 4, f"sleutel{k}"))
        if rol == "schat" and k < 3: zet(14, 6, "c"); dingen.append(("kist", 14, 6, ["boog", "hamer"][k - 1]))
        if rol == "schat" and k == 3: zet(14, 6, "c"); dingen.append(("kist", 14, 6, "hartstuk5"))
        if rol == "vecht" and f"open{k}" not in vlag: [g[j].__setitem__(i, "L") for i, j in poort["rechts"]]
        if rol != "baas":
            vorm = r.choice([[(4, 3), (15, 3), (4, 9), (15, 9)], [(6, 3), (6, 9), (13, 3), (13, 9), (3, 6), (16, 6)], [(5, 4), (5, 8), (14, 4), (14, 8)]])
            for i, j in vorm:
                for a, b in ((0, 0), (1, 0)) if r.random() < .5 else ((0, 0),):
                    if (i + a, j + b) not in pad: g[j + b][i + a] = "#" if r.random() < .6 else "~"
        return ["".join(q) for q in g], s, dingen
    if s == "dorp":
        for i, j in ((3, 2), (13, 2), (3, 8)): [g[j + b].__setitem__(i + a, "h") for a in range(4) for b in range(3)]; dingen.append(("huis", i, j)); pad.update((i + a, j + b) for a in range(4) for b in range(4))
        dingen += [("mens", 7, 5, "opa"), ("mens", 13, 9, "winkel"), ("mens", 5, 6, "kind")]
    if (x, y) in ((0, 2), (0, 0), (3, 0)): n = {(0, 2): 1, (0, 0): 2, (3, 0): 3}[x, y]; zet(9, 3, "D"); [g[3].__setitem__(i, "#") for i in (8, 10)]; [g[2].__setitem__(i, "#") for i in (8, 9, 10)]; dingen.append(("kerker", 9, 3, n))
    if (x, y) == (0, 0) and "oog" not in vlag: g[3][9] = "O"
    if (x, y) == (3, 0) and "rots" not in vlag: g[4][9] = "R"; [g[4].__setitem__(i, "#") for i in (8, 10)]
    if (x, y) == (2, 0): dingen.append(("mens", 12, 5, "heks"))
    for q, (i, j, n) in {(0, 1): (4, 3, 1), (3, 2): (15, 3, 2), (2, 2): (4, 9, 3), (3, 1): (15, 9, 4)}.items():
        if q == (x, y): zet(i, j, "c"); dingen.append(("kist", i, j, f"hartstuk{n}")); pad.update({(i, j + 2), (i, j + 1)} | {(q, 11) for q in range(min(i, 9), max(i, 9) + 1) if n in (3, 4)} | {(9, q) for q in range(6, 12) if n in (3, 4)})
        if q == (x, y) and n in (3, 4) and f"steen{n}" not in vlag: b = j + 1; [g[jj].__setitem__(ii, "#") for ii in (i - 1, i + 1) for jj in (j - 1, j, b) if 0 < jj < 12]; g[b][i] = "R" if b < 12 else g[b][i]
    if s != "dorp":
        for _ in range(dict(bos=30, wei=12, berg=22, moeras=20, strand=12, zand=14, duister=18)[s]):
            i, j = r.randint(1, 18), r.randint(1, 11); t = "~" if s in ("moeras", "strand") and r.random() < .55 else "#"
            for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)) if t == "~" else ((0, 0),):
                if 0 < i + a < 19 and 0 < j + b < 12 and (i + a, j + b) not in pad and g[j + b][i + a] == ".": g[j + b][i + a] = t
        for _ in range(9):
            i, j = r.randint(1, 18), r.randint(1, 11)
            if g[j][i] == "." and (i, j) not in pad: g[j][i] = "g"
    q = [(9, 6)]; bij = set(q)                                   # losse hoekjes waar je niet kan komen: dicht
    for i, j in q:
        for e in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= e[0] < 20 and 0 <= e[1] < 13 and e not in bij and g[e[1]][e[0]] in ".gR": bij.add(e); q.append(e)
    for j in range(13):
        for i in range(20):
            if g[j][i] in ".g" and (i, j) not in bij: g[j][i] = "#"
    return ["".join(q) for q in g], s, dingen


class App(Zak2):
    fps, standen = 40, ("Verder", "Nieuw avontuur")

    def begin(self):
        if self.stand == 1: self.data.pop("spel", None); self.stand = self.data["_stand"] = 0
        s = self.data.get("spel") or {}; self.vlag = set(s.get("vlag", [])); self.maxh = s.get("maxh", 3); self.munt = s.get("munt", 0); self.pijl = s.get("pijl", 0); self.item = s.get("item", 0); self.speel_t = s.get("t", 0); self.score = 0
        self.hp = self.maxh * 2; self.x, self.y = 152.0, 118.0; self.k = (0, 1); self.zeg_ = []; self.t = 0; self.kreeg = None; self.zwaard = self.rolt = self.onk = self.wacht = self.schud = self.dood = self.einde = 0; self.loopt = 0; self.duw = [0, 0]; self.kamer(tuple(s.get("plek", (0, 1, 1))), True)
        if "praat" not in self.vlag and self.stand == 0: self.vlag.add("praat"); self.zeg_ = ["De Schaduwheer heeft de maan gestolen. Het wordt donker in Zilverdal...", "Praat met opa Berend in het dorp. Hij heeft een zwaard voor je!"]

    def bewaar_spel(self): self.data["spel"] = dict(vlag=sorted(self.vlag), maxh=self.maxh, munt=self.munt, pijl=self.pijl, item=self.item, plek=list(self.thuis), t=int(self.speel_t)); self.bewaar()

    def kamer(self, plek, eerst=False):
        self.plek = plek; g, self.s, self.ding = maak_kamer(plek, self.vlag); self.g = [list(r) for r in g]; self.vij, self.kog, self.los, self.pijlen = [], [], [], []; self.baas = None; self._grond = None; self.naam_t = 0; k, x, y = plek
        if eerst or not k and self.s == "dorp" or k and KAMER[x, y] == "in": self.thuis = plek; self.thuis_xy = (152.0, 118.0)
        if k == 0: soort, n = dict(wei=("slijm", 3), bos=("slijm", 4), strand=("krab", 3), zand=("krab", 4), berg=("vleer", 4), moeras=("vleer", 3), duister=("ridder", 3), dorp=("", 0))[self.s]
        else:
            rol = KAMER[x, y]; soort, n = [("slijm", 3), ("krab", 4), ("ridder", 3)][k - 1]; n = 0 if rol == "in" else n
            if rol == "baas":
                n = 0
                if f"baas{k}" not in self.vlag: h = [14, 20, 28][k - 1]; self.baas = dict(x=160.0, y=70.0, hp=h, vol=h, t=2, st="rust", au=0, vx=0, vy=0, n=0, oog=0); self.naam_t = 2.5; self.dicht(True)
        self.moet = bool(k and n); vrij = [(i, j) for i in range(2, 18) for j in range(2, 11) if self.g[j][i] in ".g" and math.dist((i * T + 8, j * T + 8), (self.x, self.y)) > 66]
        for i in range(n):
            q = kies(vrij); s = soort if i % 3 < 2 or not k else ["vleer", "vleer", "magier"][k - 1]; self.vij.append(dict(s=s, x=q[0] * T + 8.0, y=q[1] * T + 8.0, hp=dict(slijm=2, krab=2, vleer=1, ridder=4, magier=3)[s], vx=0, vy=0, t=rnd(), au=0, k=1, a=rnd() * 6))
        if self.moet and KAMER[x, y] in ("vecht", "sleutel"): self.dicht(True)
        if not eerst and plek == self.thuis: self.bewaar_spel()

    def dicht(self, aan):
        """In een kerker gaan de deuren dicht tot alles verslagen is."""
        for i, j in [(9, 0), (10, 0), (9, 12), (10, 12)] + [(q, w) for q in (0, 19) for w in (5, 6, 7)]:
            if aan and self.g[j][i] == ".": self.g[j][i] = "K"
            elif not aan and self.g[j][i] == "K": self.g[j][i] = "."
        self._grond = None

    def vol(self, x, y, r=5, vlieg=False):
        for a, b in ((-r, -r), (r, -r), (-r, r), (r, r)):
            i, j = int((x + a) // T), int((y + b) // T)
            if not (0 <= i < 20 and 0 <= j < 13): continue
            t = self.g[j][i]
            if t in "#hcLKROD" or t == "~" and not vlieg: return True
        return False

    def schuif(self, o, dx, dy, r=5, vlieg=False):
        if not self.vol(o["x"] + dx, o["y"], r, vlieg): o["x"] += dx
        if not self.vol(o["x"], o["y"] + dy, r, vlieg): o["y"] += dy
        o["x"], o["y"] = klem(o["x"], 10, 310), klem(o["y"], 10, 198)

    def krijg(self, w):
        self.vlag.add(w); self.kreeg = [w, 1.8]; [self.piep(h, .15 + i * .1, "sinus") for i, h in enumerate((523, 659, 784, 1046))]
        if w.startswith("hartstuk"): self.maxh += 1; self.hp = self.maxh * 2; self.zeg_ = ["Een extra hart! Je kan nu meer hebben."]
        elif w.startswith("sleutel"): self.zeg_ = ["Een sleutel! Daarmee gaat de deur met het slot open."]
        elif w == "boog": self.pijl = 20; self.item = 0; self.zeg_ = ["De zilveren boog! Druk op B om te schieten.", "Schiet met de boog op het stenen oog op de berg."]
        elif w == "hamer": self.item = 1; self.zeg_ = ["De zware hamer! Druk op B om rotsen kapot te slaan.", "Met X wissel je tussen boog en hamer."]
        elif w == "zwaard": self.zeg_ = ["Je krijgt het zwaard van opa! Druk op A om te slaan. Met Y rol je weg.", "De eerste kerker is in het moeras, linksonder op de kaart."]
        self.bewaar_spel()

    def fase(self): return sum(f"baas{i}" in self.vlag for i in (1, 2, 3))

    def praat(self, w):
        f = self.fase(); v = self.vlag
        if w == "opa":
            if "zwaard" not in v: return self.krijg("zwaard")
            self.zeg_ = [["In het moeras woont Koning Slijm. Sla hem als hij net geland is!", "Kijk op het kaartje: daar knippert waar je heen moet."], ["Knap gedaan! Het Steenbeest woont in de berg, linksboven.", "Zijn oog gaat soms open. Schiet er dan op met je boog."], ["Nu nog het Schaduwslot, rechtsboven. Een rots blokkeert de deur.", "Sla de vuurballen van de Schaduwheer terug met je zwaard!"], ["De maan is terug! Dank je wel, held."]][f]
        if w == "kind": self.zeg_ = [kies(["Er liggen vijf extra harten verstopt. Heb jij ze al?", "Gras kan je kapot slaan. Soms zit er iets in!", "Sommige kisten zitten achter een rots. Je hebt een hamer nodig."])]
        if w == "heks": self.zeg_ = ["Hihihi! Ik maak je weer beter."]; self.hp = self.maxh * 2; self.pijl = max(self.pijl, 10 if "boog" in v else 0)
        if w == "winkel":
            if "winkelhart" not in v and self.munt >= 40: self.munt -= 40; self.maxh += 1; self.hp = self.maxh * 2; self.vlag.add("winkelhart"); self.zeg_ = ["Een extra hart voor 40 munten. Veel plezier ermee!"]; self.bewaar_spel()
            elif "boog" in v and self.munt >= 10 and self.pijl < 30: self.munt -= 10; self.pijl += 10; self.zeg_ = ["Tien pijlen voor 10 munten. Mik goed!"]
            else: self.zeg_ = ["Kom terug met 40 munten, dan heb ik een extra hart voor je." if "winkelhart" not in v else "Tien pijlen kosten 10 munten."]

    def pijn(self, n, x, y):
        if self.onk > 0 or self.rolt > 0 or self.dood: return
        self.hp -= n; self.onk = 1.1; self.schud = .2; h = math.atan2(self.y - y, self.x - x); self.duw = [math.cos(h) * 190, math.sin(h) * 190]; self.piep(220, .2, "blok", 90)
        if self.hp <= 0: self.hp = 0; self.dood = 1.4; self.boem(self.x, self.y + 18, (150, 200, 255), 24, 80)

    def weg(self, v):
        self.vij.remove(v); self.boem(v["x"], v["y"] + 18, PAARS, 12, 70); self.piep(300, .15, "blok", 700); r = rnd(); self.score += 10
        if r < .4: self.los.append(["munt", v["x"], v["y"], 9])
        elif r < .62: self.los.append(["hart", v["x"], v["y"], 9])
        elif r < .8 and "boog" in self.vlag: self.los.append(["pijl", v["x"], v["y"], 9])
        if self.moet and not self.vij: self.moet = False; self.dicht(False); self.piep(500, .3, "sinus", 1000)

    def sla(self, v, n, x, y):
        if v["au"] > 0: return
        if v["s"] == "ridder" and v.get("st") != "ren" and n < 2 and (self.x - v["x"]) * v["k"] > 6 and rnd() < .45: v["au"] = .3; self.piep(900, .06, "blok", 600); h = math.atan2(self.y - v["y"], self.x - v["x"]); self.duw = [math.cos(h) * 120, math.sin(h) * 120]; return
        v["hp"] -= n; v["au"] = .3; h = math.atan2(v["y"] - y, v["x"] - x); v["vx"], v["vy"] = math.cos(h) * 170, math.sin(h) * 170; self.piep(180, .1, "ruis"); self.boem(v["x"], v["y"] + 18, WIT, 5, 60)
        if v["hp"] <= 0: self.weg(v)

    def stap(self, dt, nieuw):
        self.t += dt; self.schud -= dt; self.speel_t += dt
        if self.kreeg:
            self.kreeg[1] -= dt
            if self.kreeg[1] <= 0: self.kreeg = None
            return
        if self.zeg_:
            if "a" in nieuw or "b" in nieuw: self.zeg_.pop(0); self.piep(500, .05, "sinus")
            return
        if self.einde:
            self.einde -= dt
            if self.einde <= 0: self.score = 1000 + self.maxh * 100 + self.munt; self.vlag.add("uit"); self.bewaar_spel(); self.af("DE MAAN IS TERUG!", True)
            return
        if self.dood:
            self.dood -= dt
            if self.dood <= 0: self.dood = 0; self.hp = self.maxh * 2; self.x, self.y = self.thuis_xy; self.kamer(self.thuis); self.x, self.y = self.thuis_xy; self.onk = 1; self.zeg_ = ["Je bent weer bij het begin. Je spullen heb je nog. Probeer het nog eens!"]
            return
        self.onk -= dt; self.zwaard -= dt; self.rolt -= dt; self.wacht -= dt; self.naam_t -= dt; v_ = 78; dx, dy = self.dx, self.dy; ik = dict(x=self.x, y=self.y)
        if dx or dy:
            if self.zwaard <= 0: self.k = (dx, 0) if dx and (not dy or self.k[0]) else (0, dy)
            self.loopt += dt; m = .72 if dx and dy else 1; q = (2.3 if self.rolt > 0 else .35 if self.zwaard > .08 else 1) * v_ * m * dt
            if not self.vol(self.x + dx * q, self.y) or not self.vol(self.x, self.y + dy * q): pass
            elif not dy: s = next((s for s in (-1, 1) if not self.vol(self.x + dx * 4, self.y + s * 7)), 0); self.schuif(ik, 0, s * q)          # om een hoekje heen glijden
            elif not dx: s = next((s for s in (-1, 1) if not self.vol(self.x + s * 7, self.y + dy * 4)), 0); self.schuif(ik, s * q, 0)
            self.schuif(ik, dx * q, dy * q)
        self.schuif(ik, self.duw[0] * dt, self.duw[1] * dt); self.duw = [q * max(0, 1 - 9 * dt) for q in self.duw]; self.x, self.y = ik["x"], ik["y"]; kx, ky = self.k
        if "y" in nieuw and self.rolt < -.25: self.rolt = .28; self.piep(260, .12, "sinus", 420)
        if "x" in nieuw and {"boog", "hamer"} <= self.vlag: self.item = 1 - self.item; self.piep(600, .06, "sinus")
        if "a" in nieuw: self.doe_a()
        if "b" in nieuw and self.wacht <= 0:
            it = self.item if {"boog", "hamer"} <= self.vlag else 0 if "boog" in self.vlag else -1
            if it == 0 and self.pijl > 0: self.pijl -= 1; self.wacht = .35; self.pijlen.append([self.x, self.y - 2, kx * 250, ky * 250]); self.piep(700, .08, "sinus", 300)
            elif it == 0: self.piep(150, .1, "blok"); self.zeg_ = ["Je pijlen zijn op. Versla vijanden of ga naar de winkel."]
            if it == 1:
                self.wacht = .6; self.schud = .15; self.piep(80, .25, "ruis"); hx, hy = self.x + kx * 16, self.y + ky * 16; self.boem(hx, hy + 18, GRIJS, 10, 70); i, j = int(hx // T), int(hy // T)
                for a, b in ((0, 0), (kx, ky), (ky, kx), (-ky, -kx)):
                    if 0 <= i + a < 20 and 0 <= j + b < 13 and self.g[j + b][i + a] == "R": self.g[j + b][i + a] = "."; self._grond = None; self.vlag.add({(3, 0): "rots", (2, 2): "steen3", (3, 1): "steen4"}.get(self.plek[1:], "rots")); self.boem((i + a) * T + 8, (j + b) * T + 26, BRUIN, 24, 100, 150); self.bewaar_spel()
                for v in self.vij[:]: raakt(v["x"], v["y"], hx, hy, 24) and self.sla(v, 3, self.x, self.y)
        if self.zwaard > .06:
            hx, hy = self.x + kx * 15, self.y + ky * 15
            for v in self.vij[:]: raakt(v["x"], v["y"], hx, hy, 21) and self.sla(v, 1, self.x, self.y)
            for q in self.kog:
                if not q[4] and raakt(q[0], q[1], hx, hy, 17) and self.baas: h = math.atan2(self.baas["y"] - q[1], self.baas["x"] - q[0]); q[2], q[3], q[4] = math.cos(h) * 230, math.sin(h) * 230, 1; self.piep(1000, .12, "sinus", 1500)
            i, j = int(hx // T), int(hy // T)
            for a, b in ((0, 0), (ky, kx), (-ky, -kx)):
                if 0 <= i + a < 20 and 0 <= j + b < 13 and self.g[j + b][i + a] == "g":
                    self.g[j + b][i + a] = "."; self._grond = None; self.boem((i + a) * T + 8, (j + b) * T + 26, GROEN, 7, 50, 100); self.piep(500, .05, "ruis"); r = rnd()
                    if r < .3: self.los.append(["munt" if r < .18 else "hart", (i + a) * T + 8, (j + b) * T + 8, 9])
        for p in self.pijlen[:]:
            p[0] += p[2] * dt; p[1] += p[3] * dt; i, j = int(p[0] // T), int(p[1] // T); t = self.g[j][i] if 0 <= i < 20 and 0 <= j < 13 else "#"; raak = t in "#hcLKRD"
            if t == "O": raak = True; self.vlag.add("oog"); self.g[j][i] = "D"; self._grond = None; self.piep(500, .5, "sinus", 1300); self.boem(p[0], p[1] + 18, GEEL, 24, 90); self.bewaar_spel()
            for v in self.vij[:]:
                if not raak and raakt(v["x"], v["y"], p[0], p[1], 12): self.sla(v, 2, p[0] - p[2], p[1] - p[3]); raak = True
            b = self.baas
            if b and not raak and raakt(b["x"], b["y"], p[0], p[1], 22): raak = True; self.baas_au(2) if self.plek[0] != 2 or b["oog"] > 0 else self.piep(900, .08, "blok", 700)
            if raak and p in self.pijlen: self.pijlen.remove(p)          # na de laatste klap ben je al buiten
        for q in self.los[:]:
            q[3] -= dt
            if raakt(q[1], q[2], self.x, self.y, 14):
                self.los.remove(q); self.piep(900, .08, "sinus", 1300)
                if q[0] == "munt": self.munt += 3
                if q[0] == "hart": self.hp = min(self.maxh * 2, self.hp + 2)
                if q[0] == "pijl": self.pijl = min(40, self.pijl + 5)
            elif q[3] <= 0: self.los.remove(q)
        for v in self.vij: self.vijand(v, dt)
        if self.baas: self.baas_stap(dt)
        for q in self.kog[:]:
            if q not in self.kog: continue
            q[0] += q[2] * dt; q[1] += q[3] * dt
            if q[4]:
                b = self.baas
                if b and raakt(b["x"], b["y"], q[0], q[1], 24): self.kog.remove(q); self.baas_au(3); continue
            elif raakt(q[0], q[1], self.x, self.y, 11): self.kog.remove(q); self.pijn(1, q[0], q[1]); continue
            if not 12 < q[0] < 308 or not 12 < q[1] < 196: self.kog.remove(q)
        k, x, y = self.plek; w = "links" if self.x < 11 else "rechts" if self.x > 309 else "op" if self.y < 11 else "neer" if self.y > 197 else None
        if w and (x + KIJK[w][0], y + KIJK[w][1]) in (KAMER if k else WIJ):
            a, b = KIJK[w]; self.x, self.y = (296 if a < 0 else 24 if a > 0 else self.x), (184 if b < 0 else 24 if b > 0 else self.y); self.kamer((k, x + a, y + b))

    def doe_a(self):
        kx, ky = self.k; hx, hy = self.x + kx * 15, self.y + ky * 15; i, j = int(hx // T), int(hy // T); t = self.g[j][i] if 0 <= i < 20 and 0 <= j < 13 else "."
        for q in self.ding:
            if q[0] == "mens" and raakt(q[1] * T + 8, q[2] * T + 8, hx, hy, 17): return self.praat(q[3])
            if q[0] == "kist" and abs(q[1] * T + 8 - hx) < 12 and abs(q[2] * T + 8 - hy) < 12 and q[3] not in self.vlag:
                if self.moet: self.zeg_ = ["De kist zit nog dicht. Versla eerst alle vijanden!"]; return
                return self.krijg(q[3])
            if q[0] == "trap" and raakt(q[1] * T + 8, q[2] * T + 8, self.x, self.y, 16): return self.naar_buiten()
        if t == "L":
            k = self.plek[0]
            if f"sleutel{k}" in self.vlag: self.vlag.add(f"open{k}"); [self.g[w].__setitem__(19, ".") for w in (5, 6, 7)]; self._grond = None; self.piep(400, .3, "sinus", 900); self.bewaar_spel()
            else: self.zeg_ = ["Op slot. Er is vast een sleutel in de kamer links."]
            return
        if t == "O": self.zeg_ = ["Een stenen oog houdt de deur dicht. Schiet erop met een boog!"]; return
        if t == "R": self.zeg_ = ["Een dikke rots. Die krijg je alleen kapot met een hamer."]; return
        if t == "D":
            n = next(q[3] for q in self.ding if q[0] == "kerker")
            if "zwaard" not in self.vlag: self.zeg_ = ["Zonder zwaard is het hier te gevaarlijk. Ga eerst naar opa in het dorp."]; return
            self.x, self.y = 152.0, 140.0; self.k = (0, -1); self.kamer((n, 1, 2)); self.thuis_xy = (152.0, 140.0); self.naam_t = 2.5; self.piep(200, .4, "sinus", 100); return
        if "zwaard" in self.vlag and self.zwaard < -.06: self.zwaard = .22; self.piep(500, .08, "ruis", 1500)

    def naar_buiten(self): n = self.plek[0]; p = {1: (0, 2), 2: (0, 0), 3: (3, 0)}[n]; self.x, self.y = 152.0, 88.0; self.k = (0, 1); self.thuis = (0, 1, 1); self.kamer((0, *p)); self.thuis_xy = (152.0, 118.0); self.bewaar_spel()

    def vijand(self, v, dt):
        v["t"] -= dt; v["au"] -= dt; v["a"] += dt; s = v["s"]; dx, dy = self.x - v["x"], self.y - v["y"]; L = math.hypot(dx, dy) or 1
        if v["au"] > .05: self.schuif(v, v["vx"] * dt, v["vy"] * dt, 5, s == "vleer"); return
        if s == "vleer": h = math.atan2(dy, dx) + math.sin(v["a"] * 2) * 1.3; sn = 48 if L < 120 else 20; v["vx"], v["vy"] = math.cos(h) * sn, math.sin(h) * sn
        elif s == "ridder":
            if v.get("st") == "ren": v["t"] <= 0 and v.update(st="", t=.8, vx=0, vy=0)
            elif v["t"] <= 0 and L < 100 and min(abs(dx), abs(dy)) < 14: v["st"], v["t"] = "ren", .55; v["vx"], v["vy"] = (math.copysign(150, dx), 0) if abs(dx) > abs(dy) else (0, math.copysign(150, dy)); self.piep(160, .1, "blok")
            elif v["t"] <= .4: v["vx"], v["vy"] = dx / L * 34, dy / L * 34
        elif s == "magier":
            v["vx"] = v["vy"] = 0
            if v["t"] <= 0:
                v["t"] = 2.2; self.kog.append([v["x"], v["y"], dx / L * 95, dy / L * 95, 0]); self.piep(600, .15, "sinus", 300)
                if rnd() < .5: q = [(i, j) for i in range(2, 18) for j in range(2, 11) if self.g[j][i] == "." and math.dist((i * T + 8, j * T + 8), (self.x, self.y)) > 60]; q = kies(q); self.boem(v["x"], v["y"] + 18, PAARS, 10); v["x"], v["y"] = q[0] * T + 8.0, q[1] * T + 8.0
        elif v["t"] <= 0:
            v["t"] = .5 + rnd(); r = rnd(); sn = 34 if s == "slijm" else 58
            if r < .55: h = math.atan2(dy, dx) if L < 130 else rnd() * 6.28; h = round((h + random.uniform(-.9, .9)) / 1.571) * 1.571 if s == "krab" else h; v["vx"], v["vy"] = math.cos(h) * sn, math.sin(h) * sn
            else: v["vx"] = v["vy"] = 0
        if v["vx"]: v["k"] = 1 if v["vx"] > 0 else -1
        ox, oy = v["x"], v["y"]; self.schuif(v, v["vx"] * dt, v["vy"] * dt, 5, s == "vleer")
        if s != "vleer": v["x"], v["y"] = klem(v["x"], 24, 296), klem(v["y"], 24, 184)
        if v["x"] == ox and v["y"] == oy and v.get("st") == "ren": v.update(st="", t=1)
        if L < 13: self.pijn(2 if s == "ridder" else 1, v["x"], v["y"])

    def baas_au(self, n):
        b = self.baas
        if not b or b["au"] > 0: return
        b["hp"] -= n; b["au"] = .4; self.schud = .15; self.piep(260, .2, "blok", 90); self.boem(b["x"], b["y"] + 18, GEEL, 14, 100)
        if b["hp"] <= 0:
            k = self.plek[0]; self.baas = None; self.kog = []; self.vij = []; self.vlag.add(f"baas{k}"); [self.boem(b["x"] + random.uniform(-20, 20), b["y"] + 18, kies(KLEUREN), 20, 140) for _ in range(5)]; [self.piep(h, .2 + i * .12, "sinus") for i, h in enumerate((523, 659, 784, 1046))]; self.dicht(False); self.munt += 10; self.score += 200
            if k == 3: self.einde = 4.5
            else: self.maxh += 1; self.hp = self.maxh * 2; self.zeg_ = [f"{BN[k - 1]} is verslagen! Je krijgt een extra hart.", STAP[k][0] + "."]; self.naar_buiten()
            self.bewaar_spel()

    def baas_stap(self, dt):
        b, k = self.baas, self.plek[0]; b["t"] -= dt; b["au"] -= dt; b["oog"] -= dt; dx, dy = self.x - b["x"], self.y - b["y"]; L = math.hypot(dx, dy) or 1; boos = b["hp"] < b["vol"] / 2; hoog = 0
        def ring(n, sn): self.kog += [[b["x"], b["y"], math.cos(i * 6.283 / n + b["n"]) * sn, math.sin(i * 6.283 / n + b["n"]) * sn, 0] for i in range(n)]
        if k == 1:                               # springt naar je toe, na het landen kan je hem slaan
            if b["st"] == "rust" and b["t"] <= 0: b["st"], b["t"] = "sprong", .9; b["vx"], b["vy"] = klem(dx, -90, 90) / .9, klem(dy, -70, 70) / .9; self.piep(150, .3, "sinus", 400)
            elif b["st"] == "sprong":
                self.schuif(b, b["vx"] * dt, b["vy"] * dt, 16); hoog = math.sin(max(0, b["t"]) / .9 * 3.14) * 46
                if b["t"] <= 0: b["st"], b["t"], b["n"] = "rust", 1.1 if boos else 1.6, b["n"] + 1; self.schud = .25; self.piep(80, .3, "ruis"); ring(8 if boos else 5, 80); len(self.vij) < 2 and b["n"] % 3 == 0 and self.vij.append(dict(s="slijm", x=b["x"], y=b["y"], hp=1, vx=0, vy=0, t=.5, au=0, k=1, a=0))
            kan = b["st"] == "rust"
        elif k == 2:                             # loopt op je af; alleen kwetsbaar als het oog open is (boog, of het zwaard)
            kan = b["oog"] > 0
            if b["oog"] <= 0: self.schuif(b, dx / L * (46 if boos else 34) * dt, dy / L * (46 if boos else 34) * dt, 16)
            if b["t"] <= 0:
                b["n"] += 1; b["t"] = 3.4 if b["n"] % 2 else 2.2
                if b["n"] % 2: b["oog"] = 2.4; self.piep(400, .2, "sinus", 800)
                else: self.schud = .4; self.piep(70, .4, "ruis"); ring(10 if boos else 7, 95)
            if self.pijl == 0 and rnd() < dt * .3 and len(self.los) < 2: self.los.append(["pijl", random.uniform(40, 280), random.uniform(60, 170), 9])
        else:                                    # zweeft en schiet; sla de bal terug
            kan = b["oog"] > 0; b["x"] += (160 + math.sin(self.t * .9) * 96 - b["x"]) * dt * 2; b["y"] += (66 + math.sin(self.t * 1.7) * 22 - b["y"]) * dt * 2
            if b["t"] <= 0:
                b["n"] += 1; b["t"] = 1.2 if boos else 1.7
                if b["n"] % 4 == 0: ring(12 if boos else 8, 80)
                else: self.kog.append([b["x"], b["y"] + 10, dx / L * 110, dy / L * 110, 0])
                self.piep(500, .2, "sinus", 200)
                if boos and b["n"] % 6 == 0 and len(self.vij) < 2: self.vij.append(dict(s="vleer", x=b["x"], y=b["y"], hp=1, vx=0, vy=0, t=.5, au=0, k=1, a=0))
        b["hoog"] = hoog
        if hoog < 14 and L < 22: self.pijn(2, b["x"], b["y"])
        if self.zwaard > .06 and kan and raakt(b["x"], b["y"], self.x + self.k[0] * 15, self.y + self.k[1] * 15, 28): self.baas_au(1)

    # --- tekenen
    def vloer(self, d):
        a, m = LAND[self.s]; r = random.Random(str(self.plek)); k = self.plek[0]; d.vul(a)
        for _ in range(90): x, y = r.random() * 320, 18 + r.random() * 208; d.glad(x, y, 1 + r.random() * 5, meng(a, WIT if r.random() < .5 else m, .1))
        if k: [d.rand(i * 32, 18 + j * 32, 32, 32, meng(a, m, .3), 1) for i in range(10) for j in range(7)]
        for j in range(13):
            for i in range(20):
                t = self.g[j][i]; x, y = i * T, 18 + j * T
                if t == "~": w = (70, 144, 210) if self.s != "moeras" and k < 2 else (78, 116, 92) if k < 2 else (230, 100, 50); d.blok(x, y, T, T, w); (j == 0 or self.g[j - 1][i] != "~") and d.blok(x, y, T, 3, meng(w, NACHT, .3)); (i + j) % 2 and d.blok(x + 4, y + 9, 7, 1.4, meng(w, WIT, .4))
                if t == "#" and (k or self.s in ("berg", "duister")): d.blok(x, y, T, T, m); d.blok(x + .5, y + .5, T - 1, 11, meng(m, WIT, .16)); d.blok(x, y + 13, T, 3, meng(m, ZWART, .3))
                if t == "K": d.blok(x, y, T, T, (60, 62, 80)); [d.blok(x + 2 + q * 5, y, 3, T, (150, 156, 176)) for q in range(3)]
                if t == "L": d.blok(x, y, T, T, (150, 104, 60)); d.blok(x, y, T, 2, (90, 60, 40)); j == 6 and (d.glad(x + 8, y + 7, 4.4, GEEL), d.glad(x + 8, y + 7, 1.7, NACHT))
        for j in range(13):
            for i in range(20):
                t = self.g[j][i]; x, y = i * T + 8, 26 + j * T
                if t == "#" and not k and self.s not in ("berg", "duister"): d.glad(x, y + 7, 6, meng(a, NACHT, .25)); d.blok(x - 2, y + 2, 4, 7, (110, 76, 52)); d.glad(x, y - 3, 9.4, m); d.glad(x - 2, y - 5, 6, meng(m, WIT, .14))
                if t == "g": [d.vlak([(x + q - 2.4, y + 7), (x + q * 1.4, y - 4), (x + q + 2.4, y + 7)], meng(m, a, .3)) for q in (-4, 0, 4)]
                if t == "R": d.glad(x, y + 1, 8.6, (92, 86, 98)); d.glad(x - 1, y - 1, 7, (142, 136, 148)); d.lijn(x - 3, y - 4, x + 1, y + 2, (92, 86, 98), 1.4)
        for q in self.ding:
            x, y = q[1] * T, 18 + q[2] * T
            if q[0] == "huis": c = [ROOD, BLAUW, ORANJE][(q[1] + q[2]) % 3]; d.blok(x + 2, y + 18, 60, 30, (240, 224, 196)); d.vlak([(x - 3, y + 22), (x + 12, y - 4), (x + 52, y - 4), (x + 67, y + 22)], c); d.vlak([(x - 3, y + 22), (x + 67, y + 22), (x + 65, y + 18), (x - 1, y + 18)], meng(c, ZWART, .25)); d.blok(x + 26, y + 30, 12, 18, (120, 80, 54)); [d.blok(x + w, y + 28, 9, 9, (130, 200, 236)) for w in (9, 46)]
            if q[0] == "kerker": n = q[3]; d.blok(x - 16, y - 18, 48, 34, LAND["k%d" % n][1]); d.vlak([(x - 20, y - 16), (x + 8, y - 34), (x + 36, y - 16)], meng(LAND["k%d" % n][1], WIT, .12)); d.blok(x - 1, y - 2, 18, 18, NACHT); d.glad(x + 8, y - 2, 9, NACHT)
            if q[0] == "trap": [d.blok(x - 2 + w * 2, y + w * 4, 20 - w * 4, 3, meng(a, WIT, .5 - w * .1)) for w in range(4)]; d.tekst("A = naar buiten", x + 8, y - 13, 8, meng(a, WIT, .7), lijn="midden")

    def held(self, v, k, st, rol):
        a = math.sin(st) * 2.6; b, h, rd = (44, 132, 138), (250, 220, 186), (222, 74, 70)
        if rol: v.rond(12, 15, 7.6, b); v.rond(14, 13, 4, (84, 54, 44)); return
        v.been(9, 20, 9 + a * .3, 25 - max(0, a), (70, 50, 44), 4); v.been(15, 20, 15 - a * .3, 25 - max(0, -a), (70, 50, 44), 4); v.vak(5.6, 11, 12.8, 11, b, 3); v.vak(5.6, 17, 12.8, 2, (120, 80, 50), 0); v.been(6, 13, 4, 18 + a, meng(b, NACHT, .2), 3.4); v.been(18, 13, 20, 18 - a, meng(b, NACHT, .2), 3.4)
        v.rond(12, 7, 6.6, h); hr = (84, 54, 44)
        if k[1] < 0: v.rond(12, 6.6, 6.8, hr)
        else: v.bol(12, 3.4, 7, 3.6, hr); v.vak(5, 3, 2.4, 6, hr, 1); v.vak(16.6, 3, 2.4, 6, hr, 1); [v.rond(12 + k[0] * 2 + q, 8, 1.1, NACHT) for q in ((-2.4, 2.4) if not k[0] else (k[0] * .6 - 1.6, k[0] * .6 + 1.6))]
        v.vak(5.2, 3.6, 13.6, 1.8, LICHT, .8); k[1] >= 0 and v.rond(12 + k[0] * 3, 4.4, 1.7, GEEL)          # band met een maansteen
        v.vak(6.4, 11.6, 11.2, 3, rd, 1.4); q = 1 if k[0] <= 0 else -1; v.vorm([(12 + q * 4, 12), (12 + q * 11, 14 + a * .5), (12 + q * 10, 18 + a * .5), (12 + q * 4, 15)], rd)     # rode sjaal

    def beest(self, v, s, f, k3):
        a = math.sin(f)
        if s == "slijm": v.bol(12, 15 + a * .5, 9 + a, 7 - a * .8, (90, 200, 120)); v.bol(9, 11.6, 3, 1.8, (190, 244, 200))
        if s == "krab": v.bol(12, 14, 8, 5.4, (232, 96, 64)); [v.been(12 + q * 7, 15, 12 + q * 10, 20 + a * q, (190, 66, 50), 2) for q in (-1, 1)]; [v.rond(12 + q * 9, 9 + a, 3.4, (232, 96, 64)) for q in (-1, 1)]
        if s == "vleer": [v.vorm([(12, 10), (12 + q * 11, 6 + a * 5), (12 + q * 5, 14)], (84, 60, 130)) for q in (-1, 1)]; v.rond(12, 11, 4.8, (120, 88, 176))
        if s == "ridder": v.vak(6, 11, 12, 11, (92, 98, 124), 2.4); v.rond(12, 8, 6.4, (150, 156, 180)); v.vak(7, 6.6, 10, 3, NACHT, 1); v.vorm([(10, 2), (12, -3), (14, 2)], ROOD); v.vak(17, 9, 5, 9, (196, 60, 70), 1.6); [v.rond(q, 8, 1, (255, 90, 80)) for q in (10, 14.4)]; return
        if s == "magier": v.vorm([(12, 5), (3, 23), (21, 23)], (110, 60, 160)); v.rond(12, 9, 4.6, (236, 200, 170)); v.vorm([(5, 7), (13, -4), (19, 7)], (80, 40, 130)); v.rond(20, 12 + a, 2.4, CYAAN)
        y = 12.6 if s in ("slijm", "krab") else 10; [(v.rond(q, y, 2, WIT), v.rond(q + .4, y + .3, 1, NACHT)) for q in (9.4, 14.6)]

    def baasplaat(self, v, k, open_):
        if k == 1: v.bol(26, 32, 23, 16, (70, 180, 104)); v.bol(18, 23, 7, 4, (190, 244, 200)); v.vorm([(14, 18), (13, 6), (20, 12), (26, 4), (32, 12), (39, 6), (38, 18)], GEEL); [(v.rond(q, 29, 5, WIT), v.rond(q, 30, 2.6, NACHT)) for q in (18, 34)]; v.vak(18, 38, 16, 4, (34, 90, 60), 2)
        if k == 2:
            for x, y, m in ((10, 34, 8), (42, 34, 8), (16, 44, 7), (36, 44, 7)): v.rond(x, y, m, (120, 94, 84))
            v.vak(8, 8, 36, 34, (156, 124, 108), 8); v.vak(12, 11, 28, 6, (184, 154, 136), 3); v.bol(26, 25, 10, 8 if open_ else 1.6, WIT if open_ else NACHT); open_ and (v.rond(26, 25, 5, ROOD), v.rond(26, 25, 2.4, NACHT))
        if k == 3: v.vorm([(26, 4), (6, 46), (15, 40), (21, 48), (27, 41), (33, 48), (39, 40), (46, 46)], (50, 34, 84)); v.vorm([(26, 2), (12, 24), (40, 24)], (74, 52, 120)); v.bol(26, 21, 9, 8, NACHT); [v.bol(q, 21, 2.6, 1.8, (255, 110, 90)) for q in (22, 30)]; v.vorm([(16, 10), (10, -2), (21, 5)], GEEL); v.vorm([(36, 10), (42, -2), (31, 5)], GEEL); [v.rond(q, 32, 3.6, (110, 84, 170)) for q in (9, 43)]

    def teken(self, d):
        if self._grond is None: self._grond = object(); self._vellen.clear()
        self.achter(d, "kamer", self.vloer); tm = self.t; oy = d.oy; d.oy += round(math.sin(self.schud * 90) * 2 * d.f) if self.schud > 0 else 0; Y = 18; dingen = []
        for q in self.ding:
            x, y = q[1] * T + 8, q[2] * T + 8 + Y
            if q[0] == "kist":
                open_ = q[3] in self.vlag
                def kist(v): v.vak(1, 5, 16, 12, (150, 96, 50), 2); v.vak(1, 1 if open_ else 3, 16, 5 if open_ else 7, (110, 70, 40) if open_ else (190, 126, 66), 2); open_ and v.vak(3, 5, 12, 4, NACHT, 1); v.vak(7, 8, 4, 5, GEEL, 1)
                self.plaat(d, ("kist", open_), x, y, 18, 18, kist)
            if q[0] == "mens":
                c, hr = dict(opa=((120, 120, 150), WIT), winkel=((190, 110, 60), (120, 70, 40)), kind=((230, 120, 150), (90, 60, 40)), heks=((90, 60, 140), (150, 220, 120)))[q[3]]
                def mens(v): v.vak(5, 11, 14, 12, c, 4); v.rond(12, 8, 6, (250, 218, 184)); v.bol(12, 4, 6.6, 3.6, hr); [v.rond(e, 8.6, 1, NACHT) for e in (9.8, 14.2)]; q[3] == "opa" and v.bol(12, 13, 4, 3.4, WIT); q[3] == "heks" and v.vorm([(3, 5), (12, -6), (21, 5)], c)
                dingen.append((y, lambda x=x, y=y, w=q[3], mens=mens: (self.plaat(d, ("mens", w), x, y - 4 + round(math.sin(tm * 3)), 24, 26, mens), d.schim("!", x, y - 28, 12, GEEL) if w == "opa" and "zwaard" not in self.vlag else None)))
        if self.plek == (0, 0, 0) and "oog" not in self.vlag: x, y = 152, 3 * T + 8 + Y; d.glad(x, y, 7.6, (120, 100, 96)); d.glad(x, y, 5.4, WIT); d.glad(x + math.sin(tm) * 2, y, 2.8, ROOD)
        for q in self.los:
            x, y = q[1], q[2] + Y + math.sin(tm * 5) * 1.2
            if q[0] == "munt": d.glad(x, y, 4.4, (190, 134, 20)); d.glad(x, y, 3.2, GEEL)
            if q[0] == "hart": d.hart(x, y, 5, ROOD)
            if q[0] == "pijl": d.lijn(x - 5, y + 4, x + 4, y - 4, (200, 170, 120), 1.6); d.vlak([(x + 6, y - 6), (x + 1, y - 4), (x + 4, y - 1)], LICHT)
        for v in self.vij: dingen.append((v["y"] + Y, lambda v=v: (pygame.draw.ellipse(d.s, meng(LAND[self.s][0], NACHT, .4), (*d.p(v["x"] - 7, v["y"] + Y + 5), 14 * d.f, 4 * d.f)), self.plaat(d, ("beest", v["s"], int(v["a"] * 8) % 6), v["x"], v["y"] + Y - 5 + (math.sin(tm * 60) * 1.5 if v["au"] > 0 else 0), 24, 26, lambda e: self.beest(e, v["s"], int(v["a"] * 8) % 6 * 1.05, 0), spiegel=v["k"] < 0 and v["s"] == "ridder"))))
        if self.baas:
            b = self.baas; k = self.plek[0]; op = b["oog"] > 0; h = b.get("hoog", 0)
            if b["au"] < 0 or int(tm * 20) % 2: dingen.append((b["y"] + Y + 6, lambda: (pygame.draw.ellipse(d.s, meng(LAND[self.s][0], NACHT, .45), (*d.p(b["x"] - 20, b["y"] + Y + 10), 40 * d.f, 11 * d.f)), self.plaat(d, ("baas", k, op), b["x"], b["y"] + Y - 8 - h + (math.sin(tm * 4) * 3 if k == 3 else 0), 52, 50, lambda v: self.baasplaat(v, k, op)))))
        def ik():
            x, y = self.x, self.y + Y; kx, ky = self.k; pygame.draw.ellipse(d.s, meng(LAND[self.s][0], NACHT, .4), (*d.p(x - 7, y + 5), 14 * d.f, 4 * d.f)); st = int(self.loopt * 9) % 6 if self.dx or self.dy else 0; z = self.zwaard
            def zwaard():
                h = math.atan2(ky, kx) + (z / .22 - .5) * 2.4; c, s = math.cos(h), math.sin(h)
                for i in range(1, 5): e = h - i * .22 * (1 if z > 0 else 0); d.lijn(x + math.cos(e) * 12, y - 2 + math.sin(e) * 12, x + math.cos(e) * 22, y - 2 + math.sin(e) * 22, meng((210, 226, 255), LAND[self.s][0], i * .2), 3)
                d.been(x + c * 7, y - 2 + s * 7, x + c * 23, y - 2 + s * 23, (232, 240, 255), 3.4); d.been(x + c * 9 - s * 4, y - 2 + s * 9 + c * 4, x + c * 9 + s * 4, y - 2 + s * 9 - c * 4, GEEL, 2)
            if z > 0 and ky < 0: zwaard()
            if self.onk <= 0 or int(tm * 16) % 2: self.plaat(d, ("held", self.k, st, self.rolt > 0), x, y - 5, 24, 28, lambda v: self.held(v, self.k, st * 1.05, self.rolt > 0), draai=(self.rolt * 1200 if self.rolt > 0 else 0))
            if z > 0 and ky >= 0: zwaard()
            if self.wacht > .3 and self.item == 1 and "hamer" in self.vlag: d.been(x, y - 4, x + kx * 15, y - 4 + ky * 15, BRUIN, 3); d.glad(x + kx * 17, y - 4 + ky * 17, 6, (150, 156, 176))
        if not self.dood: dingen.append((self.y + Y, ik))
        for _, f in sorted(dingen, key=lambda q: q[0]): f()
        for p in self.pijlen: L = 250; d.lijn(p[0] - p[2] / L * 8, p[1] + Y - p[3] / L * 8, p[0] + p[2] / L * 6, p[1] + Y + p[3] / L * 6, (240, 226, 190), 2)
        for q in self.kog: k = (120, 220, 255) if q[4] else (255, 110, 70); d.glad(q[0], q[1] + Y, 5.4, k); d.glad(q[0], q[1] + Y, 2.8, (255, 246, 210))
        self.spetters(d); d.oy = oy; d.blok(0, 0, 320, 18, NACHT); d.blok(0, 226, 320, 14, NACHT)
        for i in range(self.maxh): x = 11 + i * 12; d.hart(x, 9, 4.6, (70, 72, 92)); v = self.hp - i * 2; v >= 2 and d.hart(x, 9, 4.6, ROOD); v == 1 and d.hart(x - .4, 9, 3, ROOD)
        d.glad(262, 9, 4, GEEL); d.tekst(str(self.munt), 270, 2, 11); it = ("Hamer" if self.item == 1 and "hamer" in self.vlag else f"Boog {self.pijl}") if "boog" in self.vlag else ""; it and d.tekst("B: " + it, 192, 2, 11, LICHT)
        f = self.fase(); k = self.plek[0]; d.tekst("Praat met opa in het dorp (A)" if "zwaard" not in self.vlag else BN[k - 1] + "!" if self.baas else KN[k - 1] if k else STAP[f][0] if f < 3 else "De maan is terug!", 6, 226, 9.5, LICHT)
        for (x, y) in (KAMER if k else WIJ): c = GEEL if (x, y) == self.plek[1:] else ORANJE if not k and f < 3 and (x, y) == STAP[f][1] and int(tm * 3) % 2 and "zwaard" in self.vlag else (86, 92, 120); d.blok(290 + x * 7, 227.5 + y * 4, 6, 3, c)
        if self.baas: d.meter(100, 208, 120, 8, self.baas["hp"] / self.baas["vol"], ROOD)
        if self.naam_t > 0: d.schim(BN[k - 1] if self.baas else KN[k - 1] if k else "", 160, 90, 22, GEEL)
        if self.einde: d.waas(int(klem((4.5 - self.einde) * 60, 0, 190))); d.glad(160, 150 - (4.5 - self.einde) * 20, 34, (250, 246, 214)); d.schim("Het licht is terug in Zilverdal!", 160, 190, 15, WIT)
        if self.dood: d.waas(int(klem((1.4 - self.dood) * 150, 0, 200)))
        if self.zeg_ and not self.kreeg:
            d.vlak([(10, 164), (310, 164), (310, 222), (10, 222)], NACHT); d.rand(10, 164, 300, 58, (120, 140, 220), 2); d.lap(self.zeg_[0], 20, 170, 12, 280, WIT, 15); d.tekst("A", 302, 208, 9, GEEL, lijn="rechts")
        if self.kreeg:
            x, y = self.x, self.y - 14 + Y; w = self.kreeg[0]; d.ster(x, y, 17 + math.sin(tm * 60) * 2, GEEL)
            if w.startswith("hart"): d.hart(x, y, 8, ROOD)
            elif w.startswith("sleutel"): d.glad(x - 4, y, 4.4, ORANJE); d.glad(x - 4, y, 1.8, NACHT); d.been(x, y, x + 8, y, ORANJE, 2.4); d.been(x + 7, y, x + 7, y + 4, ORANJE, 2)
            elif w == "boog": [gfxdraw.arc(d.s, *d.p(x - 4, y), (9 - i // 2) * d.f, -75, 75, BRUIN) for i in range(3)]; d.lijn(x - 2, y - 9, x - 2, y + 9, NACHT, 1); d.lijn(x - 8, y, x + 8, y, NACHT, 1.6)
            elif w == "hamer": d.been(x, y - 2, x, y + 11, BRUIN, 3); d.blok(x - 8, y - 9, 16, 9, (110, 116, 140))
            else: d.been(x, y - 11, x, y + 5, (110, 130, 200), 3.6); d.been(x - 5, y + 3, x + 5, y + 3, BRUIN, 2.4); d.been(x, y + 4, x, y + 9, BRUIN, 2.4)


start(App, id='maanzwaard', naam='HET MAANZWAARD', kleur=(74, 96, 190), uitleg='Een groot avontuur! De Schaduwheer heeft de maan gestolen. Zoek de boog en de hamer in de kerkers, versla drie bazen en breng het licht terug. Je spel wordt vanzelf bewaard.', knop='A = zwaard, praten en kisten openen, B = boog of hamer, X = wisselen, Y = rollen')
