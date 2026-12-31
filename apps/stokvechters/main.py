"""STOKVECHTERS: een eigen app van ZAKBOY OS."""
from zak2 import *


VECHTERS = [("Jij", (40, 44, 60), (226, 62, 56), "bal", 1), ("Kobe Knok", (60, 90, 60), (248, 206, 50), "stoot", .25), ("Nina Nacht", (54, 44, 96), (140, 84, 208), "flits", .36), ("Dikke Dirk", (110, 74, 48), (240, 140, 40), "stamp", .45), ("Zoef", (30, 100, 120), (60, 190, 200), "flits", .54),
            ("Vlam", (120, 40, 36), (248, 130, 40), "bal", .62), ("IJzeren Ida", (84, 92, 108), (190, 194, 204), "stoot", .7), ("Schim", (24, 24, 34), (240, 120, 170), "flits", .8), ("Meester Kroon", (70, 30, 80), (255, 214, 70), "alles", .92)]
# houdingen: romp, hoofd, arm voor (boven, onder), arm achter, been voor, been achter; hoeken in graden, 0 = omlaag, + = naar voren
H = dict(sta=(8, 5, 50, 120, 25, 110, 22, 4, -22, -34), loop1=(10, 5, 40, 110, 10, 90, 34, 6, -28, -50), loop2=(10, 5, 20, 100, 40, 110, -20, -44, 26, 16), spring=(14, 0, 110, 130, -30, 20, 70, -20, 20, -60), blok=(-4, 14, 96, 160, 84, 156, 20, -6, -24, -36), au=(-24, -30, -20, 20, -50, -10, 30, 0, 6, -20),
         laad=(-12, 0, -40, 30, 20, 100, 20, -4, -26, -36), slag1=(18, 5, 92, 92, -10, 80, 34, 6, -32, -40), slag2=(24, 5, -20, 70, 94, 94, 34, 6, -32, -40), slag3=(4, -10, 150, 172, -30, 60, 30, 10, -24, -30), trap=(-26, 5, 10, 90, -40, 40, 98, 94, -8, -14), schop=(6, 0, 40, 100, -40, 20, 84, 78, -30, -70),
         truc=(16, 5, 90, 90, 78, 92, 36, 4, -36, -42), neer=(-88, -88, -120, -100, -70, -90, -80, -84, -96, -92), blij=(0, -8, 168, 176, -168, -176, 14, 2, -14, -8), rol=(60, 40, 90, 160, 80, 150, 110, 0, 90, -20))
SLAG = dict(slag1=(.24, .09, 30, 6, 60), slag2=(.24, .09, 31, 7, 70), slag3=(.42, .15, 28, 12, 190), trap=(.44, .17, 36, 11, 150), schop=(.5, .08, 32, 9, 120))      # duur, raakmoment, bereik, schade, duw
VLOER = 192


class App(Zak2):
    fps, standen = 40, ("Verder", "Opnieuw beginnen")

    def begin(self):
        if self.stand == 1: self.data["ver"] = 1; self.stand = self.data["_stand"] = 0
        self.nr = klem(int(self.data.get("ver", 1)), 1, 8); self.score = 0; self.wins = [0, 0]; self.ronde()

    def man(self, i, x, k): return dict(i=i, x=x, y=VLOER, vx=0, vy=0, k=k, hp=100, wit=100, mp=20, st="sta", t=0, raak=0, pose=list(H["sta"]), kun=VECHTERS[i][4], doe=0, wil=0, st2=0, loop=0, combo=0, blok=False, last=0)

    def ronde(self): self.m = [self.man(0, 100, 1), self.man(self.nr, 220, -1)]; self.ballen = []; self.intro = 1.7; self.uit = 0; self.tijd_ = 60; self.traag = 0; self.schud = 0; self.tel = 0; self.tel_t = 0; self.tekst_ = ""

    def begin_slag(self, a, s): a["st"], a["t"], a["raak"] = s, 0, 0; self.piep(210 if s != "trap" else 160, .07, "ruis", 500)

    def doe(self, a, b, k):
        """Een knop voor vechter a. Mens en computer gebruiken dezelfde regels."""
        lucht = a["y"] < VLOER; vrij = a["st"] in ("sta", "loop", "blok")
        if k == "a":
            if lucht and a["st"] == "spring": self.begin_slag(a, "schop")
            elif vrij: self.begin_slag(a, "slag1"); a["combo"] = 1
            elif a["st"] in ("slag1", "slag2") and a["t"] > .1 and a["raak"]: self.begin_slag(a, "slag2" if a["st"] == "slag1" else "slag3")
        if k == "b":
            if lucht and a["st"] == "spring": self.begin_slag(a, "schop")
            elif vrij or a["st"] == "slag2" and a["raak"]: self.begin_slag(a, "trap")
        if k == "op" and vrij and not lucht: a["st"], a["vy"], a["t"] = "spring", -330, 0; self.piep(260, .1, "sinus", 480)
        if k == "x" and vrij and not lucht and a["mp"] >= 60: s = VECHTERS[a["i"]][3]; a["mp"] -= 60; a["st"], a["t"], a["raak"] = "truc", 0, 0; a["truc"] = kies(["bal", "stoot", "flits", "stamp"]) if s == "alles" else s; self.piep(200, .3, "sinus", 900)

    def tik_op(self, a, b, n, duw, hoog=0):
        """a raakt b."""
        blok = b["st"] == "blok" and b["y"] >= VLOER and b["k"] == (1 if a["x"] > b["x"] else -1); r = 1 if b["x"] > a["x"] else -1; px, py = b["x"] - r * 6, b["y"] - 44
        if b["st"] == "neer": return
        if blok: b["hp"] -= n * .12; b["vx"] = r * duw * .6; b["mp"] = min(100, b["mp"] + 6); self.piep(500, .06, "blok", 300); self.boem(px, py, (150, 200, 255), 5, 60)
        else:
            b["hp"] -= n * (1 if a["i"] == 0 else .85); b["vx"] = r * duw; b["st"], b["t"] = "au", 0; b["vy"] = -hoog if hoog else -60 if b["y"] < VLOER else 0; self.traag = .05 if n < 10 else .1; self.schud = .12 if n < 10 else .25; self.piep(150, .12, "ruis", 60); self.boem(px, py, VECHTERS[a["i"]][2], 8 + int(n), 110, 160); a["mp"] = min(100, a["mp"] + n * 1.3); b["mp"] = min(100, b["mp"] + n * .7)
            if a["i"] == 0: self.tel += 1; self.tel_t = 1; self.score += int(n * 10)
        if b["hp"] <= 0 and not self.uit: b["hp"] = 0; b["st"], b["t"], b["vy"], b["vx"] = "neer", 0, -170, r * 120; self.klaar(0 if a["i"] == 0 else 1)

    def klaar(self, w): self.uit = 2.6; self.traag = .5; self.wins[w] += 1; self.win = w; self.tekst_ = "Knock-out!" if self.tijd_ > 0 else "Tijd is om!"; self.piep(90, .6, "ruis")

    def denk(self, a, b, dt):
        """De computer: hoe hoger de toren, hoe sneller hij reageert."""
        a["doe"] -= dt; ver = abs(a["x"] - b["x"]); kun = a["kun"]; a["wil_b"] = a.get("wil_b", 0) - dt
        if b["st"] in SLAG and b["t"] < .08 and ver < 46 and rnd() < kun * dt * 22: a["wil_b"] = .35
        if any(abs(q[0] - a["x"]) < 60 and q[3] != a["i"] for q in self.ballen) and rnd() < kun * dt * 9:
            if rnd() < .5: a["wil_b"] = .4
            else: self.doe(a, b, "op")
        if a["doe"] <= 0:
            a["doe"] = random.uniform(.1, .5) * (1.7 - kun); r = rnd(); a["wil"] = 0
            if ver > 44: a["wil"] = a["k"] if r < .55 + kun * .3 else -a["k"] if r < .8 else 0; ver < 100 and rnd() < .1 + kun * .12 and self.doe(a, b, "op")
            elif r < .3 + kun * .4: self.doe(a, b, "a" if rnd() < .65 else "b")
            elif r < .8: a["wil_b"] = .3
            else: a["wil"] = -a["k"]
            if a["mp"] >= 60 and rnd() < .25 + kun * .4: self.doe(a, b, "x")
        if a["st"] in ("slag1", "slag2") and a["raak"] and rnd() < kun * dt * 12: self.doe(a, b, "a" if rnd() < .8 else "b")
        if a["st"] == "spring" and ver < 44 and a["vy"] > -60 and rnd() < dt * 8 * kun: self.doe(a, b, "a")
        return a["wil"], a["wil_b"] > 0

    def stap(self, dt, nieuw):
        self.schud -= dt; self.tel_t -= dt
        if self.tel_t <= 0: self.tel = 0
        if self.traag > 0: self.traag -= dt; dt *= .15
        a, b = self.m
        if self.intro > 0: self.intro -= dt; [self.beweeg(q, dt, 0, False) for q in self.m]; return
        if not self.uit:
            self.tijd_ -= dt
            if self.tijd_ <= 0: self.klaar(0 if a["hp"] >= b["hp"] else 1)
            for k in nieuw: self.doe(a, b, k)
            wa, wb = (self.dx, "y" in self.vast), self.denk(b, a, dt)
        else:
            wa = wb = (0, False); self.uit -= dt; w = self.m[self.win]
            if w["st"] in ("sta", "loop", "blok") and self.uit < 1.9: w["st"] = "blij"
            if self.uit <= 0:
                if max(self.wins) < 2: return self.ronde()
                if self.wins[1] == 2: return self.af("VERSLAGEN DOOR " + VECHTERS[self.nr][0].upper())
                self.score += int(a["hp"]) * 20; self.nr += 1; self.wins = [0, 0]
                if self.nr > 8: self.data["ver"] = 1; return self.af("JIJ BENT DE BAAS!", True)
                self.data["ver"] = self.nr; self.bewaar(); return self.ronde()
        self.beweeg(a, dt, *wa); self.beweeg(b, dt, *wb)
        for p, q in ((a, b), (b, a)):
            if p["st"] in SLAG:
                duur, mo, ber, n, duw = SLAG[p["st"]]
                if p["t"] >= mo and not p["raak"] and p["t"] < mo + .12 and 0 < (q["x"] - p["x"]) * p["k"] + 8 < ber + 12 and abs(p["y"] - q["y"]) < 40: p["raak"] = 1; self.tik_op(p, q, n, duw, 150 if p["st"] == "slag3" else 0)
                if p["t"] > duur: p["st"] = "sta" if p["y"] >= VLOER else "spring"
            if p["st"] == "truc":
                s, t = p["truc"], p["t"]
                if s == "bal" and t > .28 and not p["raak"]: p["raak"] = 1; self.ballen.append([p["x"] + p["k"] * 22, p["y"] - 46, p["k"] * 210, p["i"]]); self.piep(700, .25, "sinus", 200)
                if s == "stoot" and .15 < t < .5: p["vx"] = p["k"] * 330; self.hit(p, q, 30, 19, 260, 120)
                if s == "flits" and t > .18 and not p["raak"]: p["raak"] = .5; self.boem(p["x"], p["y"] - 40, VECHTERS[p["i"]][2], 16); p["x"] = klem(q["x"] + q["k"] * -26, 20, 300); p["k"] = 1 if q["x"] > p["x"] else -1; self.piep(1200, .1, "sinus", 400)
                if s == "flits" and .32 < t < .5: self.hit(p, q, 36, 17, 200, 160)
                if s == "stamp" and t > .35 and p["raak"] == 0: p["raak"] = 1; self.schud = .4; self.piep(70, .4, "ruis"); [self.boem(p["x"] + i * 16, VLOER, GRIJS, 3, 90, 200) for i in range(-5, 6)]; q["y"] >= VLOER - 4 and abs(p["x"] - q["x"]) < 100 and self.tik_op(p, q, 18, 170, 210)
                if t > .62: p["st"] = "sta"
        for q in self.ballen[:]:
            q[0] += q[2] * dt; d_ = b if q[3] == 0 else a; m = a if q[3] == 0 else b
            if raakt(q[0], q[1], d_["x"], d_["y"] - 40, 24): self.tik_op(m, d_, 18, 200, 90); self.ballen.remove(q)
            elif not -20 < q[0] < 340: self.ballen.remove(q)
        if abs(a["x"] - b["x"]) < 18 and abs(a["y"] - b["y"]) < 40 and "neer" not in (a["st"], b["st"]): s = (18 - abs(a["x"] - b["x"])) / 2 * (1 if a["x"] > b["x"] else -1); a["x"] += s; b["x"] -= s
        for p, q in ((a, b), (b, a)): p["x"] = klem(p["x"], 26, 294); p["wit"] += klem(p["hp"] - p["wit"], -40 * dt, 100); p["k"] = (1 if q["x"] > p["x"] else -1) if p["st"] in ("sta", "loop", "blok") else p["k"]

    def hit(self, p, q, ber, n, duw, hoog):
        if p["raak"] != 1 and 0 < (q["x"] - p["x"]) * p["k"] + 10 < ber + 10 and abs(p["y"] - q["y"]) < 46: p["raak"] = 1; self.tik_op(p, q, n, duw, hoog)

    def beweeg(self, a, dt, dx, blok):
        a["t"] += dt; a["mp"] = min(100, a["mp"] + dt * 3); s = a["st"]
        if s in ("sta", "loop", "blok"):
            a["st"] = "blok" if blok else "loop" if dx else "sta"; a["vx"] = 0 if blok else dx * (92 if dx == a["k"] else 74); a["loop"] += dt
        elif s == "spring": a["vx"] += klem(dx * 110 - a["vx"], -500 * dt, 500 * dt)
        else: a["vx"] *= max(0, 1 - 6 * dt)
        a["x"] += a["vx"] * dt; a["vy"] += 900 * dt; a["y"] += a["vy"] * dt
        if a["y"] >= VLOER:
            a["y"], a["vy"] = VLOER, 0
            if s in ("spring", "schop"): a["st"] = "sta"
        if s == "au" and a["t"] > .28 and a["y"] >= VLOER: a["st"] = "sta"
        s = a["st"]; p = H[{"loop": "loop1" if int(a["loop"] * 7) % 2 else "loop2"}.get(s, s)] if s != "truc" else H["laad" if a["t"] < .22 else "truc"]
        if s == "schop" and a["t"] < .06: p = H["spring"]
        if s in ("slag3", "trap") and a["t"] < .08: p = H["laad"]
        r = min(1, dt * (34 if s in SLAG or s == "truc" else 16)); a["pose"] = [u + (v - u) * r for u, v in zip(a["pose"], p)]

    # --- tekenen
    def zaal(self, d):
        r = random.Random(self.nr); a, b = [((250, 190, 130), (240, 110, 90)), ((30, 30, 70), (110, 70, 140)), ((120, 180, 200), (210, 230, 220)), ((20, 60, 80), (70, 150, 150)), ((60, 16, 30), (220, 90, 50)), ((70, 80, 100), (170, 180, 190)), ((14, 14, 26), (60, 50, 90)), ((60, 20, 70), (240, 150, 90))][self.nr - 1]
        d.verloop(0, 240, a, b); d.glad(r.randint(70, 250), 80, 34, meng(b, WIT, .5)); k = meng(b, ZWART, .35)
        for i in range(4): x = i * 90 + r.randint(-20, 10); h = r.randint(50, 100); d.blok(x, 178 - h, 46, h + 20, meng(k, b, .4)); d.vlak([(x - 14, 178 - h), (x + 23, 150 - h), (x + 60, 178 - h)], meng(k, ZWART, .15)); d.blok(x + 16, 192 - h, 14, 18, meng(b, GEEL, .5))
        d.blok(0, 176, 320, 64, k); d.blok(0, 176, 320, 3, meng(k, WIT, .3)); [d.lijn(160 + (i - 5) * 34, 179, 160 + (i - 5) * 70, 240, meng(k, ZWART, .2), 1) for i in range(11)]

    def poppetje(self, d, a):
        n, k, band, _, _ = VECHTERS[a["i"]]; p, s = a["pose"], a["k"]; dik = 1.35 if a["i"] == 3 else 1; z = VLOER + 3; r = 17 - (VLOER - a["y"]) * .06; pygame.draw.ellipse(d.s, meng(k, ZWART, .7), (*d.p(a["x"] - r, z - 3), round(2 * r * d.f), round(6 * d.f)))
        def uit(x, y, h, L): q = math.radians(h); return x + math.sin(q) * L * s, y + math.cos(q) * L
        if a["st"] == "au" and int(a["t"] * 30) % 2: k = WIT
        voet = [uit(*uit(0, 0, p[i], 15), p[i + 1], 15)[1] for i in (6, 8)]; hx, hy = a["x"], a["y"] - (max(voet) if a["st"] != "neer" else 5) - 3; nx, ny = uit(hx, hy, 180 - p[0], 24); kx, ky = uit(nx, ny, 180 - p[1], 11)
        achter = meng(k, ZWART, .3) if k != WIT else WIT
        def lid(x, y, h1, h2, l1, l2, kl, w, hand): e = uit(x, y, h1, l1); f = uit(*e, h2, l2); d.been(x, y, *e, kl, w); d.been(*e, *f, kl, w * .85); d.glad(*f, w * .62, hand)
        lid(nx, ny + 3, p[4], p[5], 12, 12, achter, 5, band); lid(hx, hy, p[8], p[9], 15, 15, achter, 6.4, achter); d.been(hx, hy, nx, ny + 2, k, 9 * dik); d.been(hx - 3, hy - 2, hx + 3, hy - 2, band, 3.4)
        lid(hx, hy, p[6], p[7], 15, 15, k, 6.8, k); d.glad(kx, ky, 8, k); t = pygame.time.get_ticks() / 90
        if a["i"] != 8: d.been(kx - 7 * s, ky - 2, kx + 7 * s, ky - 3, band, 3); d.lijn(kx - 7 * s, ky - 2, kx - 16 * s, ky + 1 + math.sin(t) * 3, band, 2)
        else: d.vlak([(kx - 8, ky - 5), (kx - 8, ky - 15), (kx - 4, ky - 10), (kx, ky - 17), (kx + 4, ky - 10), (kx + 8, ky - 15), (kx + 8, ky - 5)], band)
        d.glad(kx + 4 * s, ky + .8, 1.5, WIT); lid(nx, ny + 3, p[2], p[3], 12, 12, meng(k, WIT, .14), 5.4, band)
        if a["st"] == "blok": gfxdraw.aacircle(d.s, *d.p(a["x"] + 10 * s, a["y"] - 40), round(20 * d.f), (170, 210, 255))
        if a["st"] == "truc": d.glad(nx + 18 * s, ny + 6, 3 + a["t"] * 9, band)

    def teken(self, d):
        self.achter(d, "zaal%d" % self.nr, self.zaal); oy = d.oy; d.oy += round(math.sin(self.schud * 90) * 4 * d.f) if self.schud > 0 else 0
        for a in sorted(self.m, key=lambda q: q["st"] in SLAG or q["st"] == "truc"): self.poppetje(d, a)
        for q in self.ballen: k = VECHTERS[q[3]][2]; d.glad(q[0], q[1], 9 + rnd() * 2, k); d.glad(q[0], q[1], 5, WIT); [d.glad(q[0] - q[2] / 210 * i * 7, q[1] + math.sin(i + q[0]) * 3, 5 - i, k) for i in range(1, 4)]
        self.spetters(d); d.oy = oy
        for i, a in enumerate(self.m):
            x = 8 if i == 0 else 180; d.blok(x, 20, 132, 12, NACHT)
            for v, k in ((a["wit"], WIT), (a["hp"], GROEN if a["hp"] > 30 else ROOD)): b = 130 * klem(v, 0, 100) / 100; d.blok(x + 1 + (130 - b if i == 0 else 0), 21, b, 10, k)
            b = 90 * a["mp"] / 100; d.blok(x + (42 if i == 0 else 0), 34, 90, 5, NACHT); d.blok(x + (42 + 90 - b if i == 0 else 0), 34, b, 5, GEEL if a["mp"] >= 60 else BLAUW); d.schim(VECHTERS[a["i"]][0], 8 if i == 0 else 312, 2, 12, lijn="links" if i == 0 else "rechts")
            for j in range(2): d.glad((130 - j * 11) if i == 0 else (190 + j * 11), 46, 3.6, GEEL if j < self.wins[i] else NACHT)
        d.schim(str(max(0, math.ceil(self.tijd_))), 160, 15, 18)
        if self.tel > 1: d.schim(f"{self.tel} keer raak!", 10, 60, 14, GEEL, lijn="links")
        if self.m[0]["mp"] >= 60 and not self.uit: d.schim("X = truc!", 10, 218, 11, GEEL, lijn="links")
        if self.intro > 0: d.schim(f"Verdieping {self.nr}", 160, 74, 13); d.schim(VECHTERS[self.nr][0] if self.intro > .6 else "Vecht!", 160, 92, 26, GEEL)
        elif self.uit: d.schim(self.tekst_, 160, 80, 28, ROOD); self.uit < 1.8 and d.schim(VECHTERS[self.nr][0] + " wint!" if self.win else "Jij hebt gewonnen!", 160, 116, 14)


start(App, id='stokvechters', naam='STOKVECHTERS', kleur=(140, 84, 208), uitleg='Vecht je omhoog in de toren. Acht vechters staan klaar, elk met een eigen truc, en bovenin wacht Meester Kroon. Wie twee rondes wint, mag door.', knop='A = slaan (3x = combo), B = trappen, Y = blokken, X = eigen truc als je balk vol is, omhoog = springen')
