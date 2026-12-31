"""BELLENBLAZER: een eigen app van ZAKBOY OS."""
from zak2 import *


R = 9.5
RH = R * 1.732
KB = [(236, 74, 74), (76, 148, 244), (92, 204, 100), (250, 208, 66), (172, 104, 236), (250, 146, 56)]
X0, BR = 65, 10                                    # tien bellen naast elkaar, om en om een halve bel verschoven


class App(Zak2):
    fps, standen = 40, ("Verder", "Opnieuw beginnen")

    def begin(self):
        if self.stand == 1: self.data["lev"] = 1; self.stand = self.data["_stand"] = 0
        self.lev = klem(int(self.data.get("lev", 1)), 1, 30); self.score = 0; self.leg()

    def leg(self):
        r = random.Random(self.lev * 77); self.nk = min(6, 3 + self.lev // 6 + (self.lev > 2)); n = min(9, 4 + self.lev // 5); f = self.lev % 6; self.g = {}; a, b = r.randint(1, 5), r.randint(1, 3)
        for y in range(n):
            for x in range(BR - y % 2):
                k = [(x // 2 + y) % self.nk, (y // 2 + (x * a // 4)) % self.nk, (abs(x * 2 - 9 + y % 2) // 2 + y) % self.nk, ((x + y) // 2 + y * a) % self.nk, ((x + y * b) // 2) % self.nk, (x // 3 * a + y // 2) % self.nk][f]
                gat = f == 2 and y > 1 and abs(x - 4.5 + y % 2 / 2) < 1.2 or f == 4 and y % 3 == 2 and 2 < x < 7 or f == 5 and x in (3, 6) and y > 1
                if not gat: self.g[x, y] = k if r.random() < .82 else r.randrange(self.nk)
        self.g = {q: k for q, k in self.g.items() if q in self.vast_(self.g)}; self.zak_ = 0; self.zakt = 0.0; self.mis = 0; self.max_mis = max(4, 8 - self.lev // 8); self.h = 0.0; self.vlieg = None; self.val = []; self.nu, self.dan = self.trek(), self.trek(); self.klaar = 0; self.t = 0; self.keten = 0; self.tekst_ = ["", 0]

    def trek(self): k = sorted(set(self.g.values())); return kies(k) if k else 0

    def pos(self, q): return X0 + q[0] * 2 * R + R + (q[1] % 2) * R, 28 + self.zakt + q[1] * RH

    def buur(self, q):
        x, y = q; o = y % 2; return [(x - 1, y), (x + 1, y), (x - 1 + o, y - 1), (x + o, y - 1), (x - 1 + o, y + 1), (x + o, y + 1)]

    def vast_(self, g):
        """Alles wat nog aan het plafond hangt."""
        s = [q for q in g if q[1] == 0]; z = set(s)
        while s:
            for n in self.buur(s.pop()):
                if n in g and n not in z: z.add(n); s.append(n)
        return z

    def groep(self, q):
        s, z = [q], {q}
        while s:
            for n in self.buur(s.pop()):
                if n not in z and self.g.get(n) == self.g[q]: z.add(n); s.append(n)
        return z

    def baan(self, h, stap_=3.0, hooguit=400):
        """Waar vliegt een bel heen? Geeft (punten, vak)."""
        x, y, vx, vy = 160.0, 212.0, math.sin(h) * stap_, -math.cos(h) * stap_; u = []
        for _ in range(hooguit):
            x += vx; y += vy
            if x < X0 + R: x = 2 * (X0 + R) - x; vx = -vx
            if x > 320 - X0 - R: x = 2 * (320 - X0 - R) - x; vx = -vx
            u.append((x, y))
            if y < 28 + self.zakt + 1 or any(raakt(x, y, *self.pos(q), 2 * R * .86) for q in self.g): return u, self.plek(x, y)
        return u, None

    def plek(self, x, y):
        b = None
        j = round((y - 28 - self.zakt) / RH)
        for yy in (j - 1, j, j + 1):
            for xx in range(BR - yy % 2):
                q = (xx, yy)
                if yy < 0 or q in self.g or yy and not any(n in self.g for n in self.buur(q)): continue
                v = math.dist(self.pos(q), (x, y))
                if b is None or v < b[0]: b = (v, q)
        return b and b[1]

    def stap(self, dt, nieuw):
        self.t += dt; self.zakt += klem(self.zak_ * RH - self.zakt, -60 * dt, 60 * dt); self.tekst_[1] -= dt
        for v in self.val[:]:
            v[3] += 500 * dt; v[0] += v[2] * dt; v[1] += v[3] * dt
            if v[1] > 250: self.val.remove(v)
        if self.klaar:
            self.klaar -= dt
            if self.klaar <= 0:
                self.lev += 1; self.data["lev"] = min(30, self.lev)
                if self.lev > 30: self.data["lev"] = 1; return self.af("ALLE LEVELS GEHAALD!", True)
                self.bewaar(); self.leg()
            return
        fijn = "l" in self.vast or "r" in self.vast; dx = self.dx or ("r" in self.vast) - ("l" in self.vast); self.h = klem(self.h + dx * (.35 if fijn else 1.5) * dt, -1.36, 1.36)
        if "b" in nieuw and not self.vlieg: self.nu, self.dan = self.dan, self.nu; self.piep(400, .06, "sinus")
        if "a" in nieuw and not self.vlieg and abs(self.zakt - self.zak_ * RH) < .5: u, q = self.baan(self.h); self.vlieg = [u, q, 0.0, self.nu]; self.nu, self.dan = self.dan, self.trek(); self.piep(300, .12, "sinus", 700)
        if self.vlieg:
            v = self.vlieg; v[2] += 170 * dt
            if v[2] >= len(v[0]): self.vlieg = None; v[1] is not None and self.land(v[1], v[3])

    def land(self, q, k):
        self.g[q] = k; z = self.groep(q); self.piep(250, .05, "sinus")
        if len(z) >= 3:
            self.keten += 1; p = len(z) * 10
            for n in z: x, y = self.pos(n); del self.g[n]; self.boem(x, y, KB[k], 6, 70)
            los = set(self.g) - self.vast_(self.g)
            for n in los: x, y = self.pos(n); self.val.append([x, y, random.uniform(-40, 40), -60, self.g.pop(n)])
            p += len(los) * 25; p *= min(5, self.keten); self.score += p; self.tekst_ = [f"+{p}" + (f"  x{self.keten}" if self.keten > 1 else ""), 1.1]; [self.piep(500 + i * 120, .08 + i * .05, "sinus") for i in range(min(5, len(z)))]
        else:
            self.keten = 0; self.mis += 1
            if self.mis >= self.max_mis: self.mis = 0; self.zak_ += 1; self.piep(120, .3, "blok", 80)
        if not self.g:
            self.klaar = 2; self.score += 500; [self.piep(h, .2 + i * .1, "sinus") for i, h in enumerate((523, 659, 784, 1046))]; return
        if self.nu not in self.g.values(): self.nu = self.trek()
        if self.dan not in self.g.values(): self.dan = self.trek()
        if max(28 + self.zak_ * RH + q[1] * RH for q in self.g) > 188: self.af(f"VOL! LEVEL {self.lev}")

    def lucht(self, d):
        a, b = [((24, 46, 104), (70, 150, 200)), ((60, 26, 90), (220, 110, 140)), ((14, 60, 70), (90, 190, 150)), ((70, 30, 40), (240, 150, 80)), ((20, 20, 56), (100, 80, 190))][(self.lev - 1) // 6]; d.verloop(0, 240, a, b); r = random.Random(self.lev // 6)
        for _ in range(26): x, y, m = r.random() * 320, r.random() * 240, 3 + r.random() * 12; k = meng(b, a, y / 260); d.glad(x, y, m, meng(meng(a, b, y / 240), WIT, .1)); d.glad(x - m * .3, y - m * .3, m * .25, meng(b, WIT, .4))
        d.blok(X0, 18, 320 - 2 * X0, 222, meng(a, ZWART, .45)); d.blok(X0 - 4, 18, 4, 222, meng(b, WIT, .4)); d.blok(320 - X0, 18, 4, 222, meng(b, WIT, .4))
        for i in range(24): d.blok(X0 + i * 8, 199, 4, 1.4, meng(b, WIT, .3))

    def bel(self, v, k):
        c = KB[k]; v.rond(10, 10, 9.4, meng(c, NACHT, .4)); v.rond(10, 9.7, 8.7, c); v.bol(10, 13.6, 5.6, 3.4, meng(c, WIT, .22)); v.bol(7, 5.6, 3, 2, meng(c, WIT, .75))
        w = meng(c, NACHT, .35)                    # ook een teken, voor wie kleuren lastig uit elkaar houdt
        if k == 0: v.rond(10, 11, 2, w)
        if k == 1: v.vak(8.2, 9.2, 3.6, 3.6, w, .3)
        if k == 2: v.vorm([(10, 8.6), (12.4, 13), (7.6, 13)], w)
        if k == 3: v.ster(10, 11, 3, w)
        if k == 4: v.vorm([(10, 8), (12.4, 11), (10, 14), (7.6, 11)], w)
        if k == 5: v.vak(7, 10, 6, 2, w, .6)

    def teken(self, d):
        self.achter(d, "lucht%d" % ((self.lev - 1) // 6), self.lucht); bel = lambda k, x, y, s=1: self.plaat(d, ("bel", k), x, y, 20, 20, lambda v: self.bel(v, k), schaal=s)
        if self.zakt > 1: d.blok(X0, 18, 320 - 2 * X0, self.zakt, (70, 76, 100)); d.blok(X0, 15 + self.zakt, 320 - 2 * X0, 3, (150, 158, 184))
        tril = math.sin(self.t * 50) * .8 if self.mis == self.max_mis - 1 else 0
        for q, k in self.g.items(): x, y = self.pos(q); bel(k, x + tril, y)
        if not self.vlieg and not self.klaar and self.modus != "titel":
            u, q = self.baan(self.h)
            for i in range(6, len(u), 5): d.glad(*u[i], 1.3, meng(KB[self.nu], WIT, .5))
            if q: x, y = self.pos(q); gfxdraw.aacircle(d.s, *d.p(x, y), round(R * d.f) - 1, meng(KB[self.nu], WIT, .4))
        c, s = math.cos(self.h), math.sin(self.h); d.glad(160, 218, 20, (50, 56, 80)); d.vlak([(160 + a * c - b * s * -1, 212 + a * s - b * c) for a, b in ((-7, 0), (7, 0), (5, 26), (-5, 26))], (150, 158, 184)); d.glad(160, 212, 13, (90, 98, 126))
        if self.vlieg: u = self.vlieg[0]; bel(self.vlieg[3], *u[min(len(u) - 1, int(self.vlieg[2]))])
        bel(self.nu, 160, 212); bel(self.dan, 204, 226, .8); d.tekst("B", 218, 220, 9, LICHT)
        for v in self.val: bel(v[4], v[0], v[1])
        self.spetters(d); d.blok(0, 0, 320, 18, NACHT); d.tekst(f"Level {self.lev}", 8, 2, 11); d.tekst(str(self.score), 312, 2, 11, GEEL, lijn="rechts"); [d.glad(145 + i * 9 - self.max_mis * 2.4, 9, 2.8, ROOD if i < self.mis else (70, 76, 100)) for i in range(self.max_mis)]
        if self.tekst_[1] > 0: d.schim(self.tekst_[0], 160, 150, 20, GEEL)
        if self.klaar: d.schim("Schoon!", 160, 90, 34, GEEL)


start(App, id='bellenblazer', naam='BELLENBLAZER', kleur=(60, 150, 220), uitleg='Schiet gekleurde bellen omhoog en maak groepen van drie. Alles wat los hangt valt naar beneden. Dertig levels, en het plafond zakt steeds verder!', knop='Links/rechts = richten, A = schieten, B = bel wisselen, L/R = fijn richten')
