"""SCHAKEN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    score = None; standen = ("Makkelijk", "Gewoon", "Lastig", "Met z'n tweeen")
    budget = .05; WA = dict(P=100, N=320, B=330, R=500, Q=900, K=20000)
    def begin(self): self.s = ("rnbqkbnrpppppppp" + "." * 32 + "PPPPPPPPRNBQKBNR", 1, "KQkq", -1); self.c, self.h, self.st, self.w, self.laatst, self.denk = [4, 6], None, [], 0, None, False; self.score = None; self.m = self.legaal(self.s)
    def aangevallen(self, b, i, wit):         # valt wit (of zwart) veld i aan?
        x, y = i % 8, i // 8; E = (lambda q: q.upper() if wit else q.lower())
        for a, e in ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)):
            if 0 <= x + a < 8 and 0 <= y + e < 8 and b[(y + e) * 8 + x + a] == E("n"): return True
        for a in (-1, 1):
            e = 1 if wit else -1
            if 0 <= x + a < 8 and 0 <= y + e < 8 and b[(y + e) * 8 + x + a] == E("p"): return True
        for a in (-1, 0, 1):
            for e in (-1, 0, 1):
                if not (a or e): continue
                X, Y, n = x + a, y + e, 1
                while 0 <= X < 8 and 0 <= Y < 8:
                    q = b[Y * 8 + X]
                    if q != ".":
                        if q in (E("q"), E("r") if not (a and e) else E("b")) or n == 1 and q == E("k"): return True
                        break
                    X += a; Y += e; n += 1
        return False
    def zetten(self, s):
        b, wit, rk, ep = s; uit = []
        for i, q in enumerate(b):
            if q == "." or q.isupper() != bool(wit): continue
            x, y, t = i % 8, i // 8, q.upper()
            if t == "P":
                e = -1 if wit else 1; j = i + 8 * e
                if b[j] == ".":
                    uit.append((i, j))
                    if y == (6 if wit else 1) and b[j + 8 * e] == ".": uit.append((i, j + 8 * e))
                for a in (-1, 1):
                    if 0 <= x + a < 8 and (b[j + a] != "." and b[j + a].isupper() != bool(wit) or j + a == ep): uit.append((i, j + a))
                continue
            for a, e in {"N": ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)), "B": ((1, 1), (1, -1), (-1, 1), (-1, -1)), "R": ((1, 0), (-1, 0), (0, 1), (0, -1))}.get(t, ((1, 1), (1, -1), (-1, 1), (-1, -1), (1, 0), (-1, 0), (0, 1), (0, -1))):
                X, Y = x + a, y + e
                while 0 <= X < 8 and 0 <= Y < 8:
                    j = Y * 8 + X
                    if b[j] == "." : uit.append((i, j))
                    else:
                        if b[j].isupper() != bool(wit): uit.append((i, j))
                        break
                    if t in "NK": break
                    X += a; Y += e
            if t == "K":
                if ("K" if wit else "k") in rk and b[i + 1:i + 3] == ".." and not any(self.aangevallen(b, i + n, not wit) for n in (0, 1)): uit.append((i, i + 2))
                if ("Q" if wit else "q") in rk and b[i - 3:i] == "..." and not any(self.aangevallen(b, i - n, not wit) for n in (0, 1)): uit.append((i, i - 2))
        return uit
    def doe(self, s, z):
        b, wit, rk, ep = s; i, j = z; b = list(b); q = b[i]; b[i] = "."; b[j] = q; n = -1
        if q in "Pp":
            if j == ep: b[j + (8 if wit else -8)] = "."
            if abs(i - j) == 16: n = (i + j) // 2
            if j < 8 or j > 55: b[j] = "Q" if wit else "q"
        if q in "Kk" and abs(i - j) == 2: h, r = (j + 1, j - 1) if j > i else (j - 2, j + 1); b[r], b[h] = b[h], "."
        for v, l in ((60, "KQ"), (63, "K"), (56, "Q"), (4, "kq"), (7, "k"), (0, "q")):
            if v in (i, j): rk = "".join(c for c in rk if c not in l)
        return "".join(b), 1 - wit, rk, n
    def legaal(self, s): return [z for z in self.zetten(s) for n in [self.doe(s, z)] if not self.aangevallen(n[0], n[0].index("K" if s[1] else "k"), not s[1])]
    def waarde(self, s):
        t = 0
        for i, q in enumerate(s[0]):
            if q == ".": continue
            x, y, u = i % 8, i // 8, q.isupper(); r = y if u else 7 - y; m = 3.5 - max(abs(x - 3.5), abs(y - 3.5)); p = self.WA[q.upper()] + {"P": (6 - r) * 7 + m * 5, "N": m * 14, "B": m * 9, "R": 8 if r == 1 else 0, "Q": m * 3, "K": (18 if r == 7 and x in (1, 2, 6) else 0) - (7 - r) * 9}[q.upper()]; t += p if u else -p
        return t if s[1] else -t
    def zoek(self, s, n, a, e):
        z = self.zetten(s); b = s[0]
        if "K" not in b or "k" not in b: return -50000 - n
        if n <= 0:
            w = self.waarde(s)
            if w >= e or n < -2: return w
            a = max(a, w); z = [q for q in z if b[q[1]] != "."]
        z.sort(key=lambda q: -(self.WA.get(b[q[1]].upper(), 0) * 10 - self.WA[b[q[0]].upper()] if b[q[1]] != "." else -9999))
        for q in z:
            a = max(a, -self.zoek(self.doe(s, q), n - 1, -e, -a))
            if a >= e: break
        return a
    def speel(self, z):
        self.st.append((self.s, self.laatst)); sl = self.s[0][z[1]] != "."; self.s = self.doe(self.s, z); self.laatst, self.h, self.w, self.denk = z, None, 0, False; self.piep(450 if sl else 250, .1, "ruis"); self.m = self.legaal(self.s); b, wit = self.s[0], self.s[1]; self.schaak = self.aangevallen(b, b.index("K" if wit else "k"), not wit)
        if not self.m: s = 1 - wit; return self.af("GELIJK: PAT" if not self.schaak else "SCHAAKMAT! " + (("JIJ WINT" if s else "CASE WINT") if self.stand < 3 else "WIT WINT" if s else "ZWART WINT"), bool(self.schaak and (s or self.stand == 3)))
        if len(b.replace(".", "")) == 2: self.af("GELIJKSPEL", True)
        if self.schaak: self.piep(700, .2, "sinus")
    def stap(self, dt, nieuw):
        if not self.s[1] and self.stand < 3:
            self.w += dt
            if self.w < .3: return
            if not self.denk: self.denk = [[], self.m[:]]; random.shuffle(self.denk[1]); return
            t = time.monotonic()
            while self.denk[1] and time.monotonic() - t < self.budget:        # stukje voor stukje, zodat het scherm blijft leven
                z = self.denk[1].pop(); a = max([q[0] for q in self.denk[0]], default=-1e9); self.denk[0].append((-self.zoek(self.doe(self.s, z), self.stand, -1e9, -a + 1), rnd(), z))
            if not self.denk[1]: v = sorted(self.denk[0], reverse=True); self.speel(v[0 if self.stand or rnd() < .6 else min(len(v) - 1, random.randint(1, 4))][2])
            return
        for k in nieuw:
            self.loop(k, self.c, 8, 8); i = self.c[1] * 8 + self.c[0]
            if k == "b": self.h = None
            if k == "x" and self.st:
                for _ in range(2 if self.stand < 3 else 1):
                    if self.st: self.s, self.laatst = self.st.pop()
                self.h = None; self.m = self.legaal(self.s)
            if k == "a":
                if self.h is not None and (self.h, i) in self.m: return self.speel((self.h, i))
                self.h = i if any(z[0] == i for z in self.m) else None; self.piep(400 if self.h is not None else 130, .05, "sinus")
    def stuk(self, d, x, y, q):
        k, r = ((250, 246, 236), (70, 70, 80)) if q.isupper() else ((44, 44, 54), (190, 194, 204)); q = q.upper(); V = lambda p, kk=k: (d.vorm([(x + a, y + b) for a, b in p], kk), d.vorm([(x + a, y + b) for a, b in p], r, 1))
        V([(-8, 10), (8, 10), (6, 6), (-6, 6)])
        if q == "P": V([(-4, 6), (4, 6), (2, -1), (-2, -1)]); d.rond(x, y - 3, 4.5, k); d.rond(x, y - 3, 4.5, r, 1)
        if q == "R": V([(-5, 6), (5, 6), (5, -4), (7, -4), (7, -10), (3, -10), (3, -7), (1.5, -7), (1.5, -10), (-1.5, -10), (-1.5, -7), (-3, -7), (-3, -10), (-7, -10), (-7, -4), (-5, -4)])
        if q == "N": V([(-6, 6), (6, 6), (7, -3), (2, -10), (0, -8), (-7, -3), (-7, 1), (-2, 0)]); d.rond(x - 1, y - 5, 1, r)
        if q == "B": V([(-4, 6), (4, 6), (5, -1), (0, -10), (-5, -1)]); d.lijn(x, y - 6, x + 2, y - 1, r); d.rond(x, y - 10, 1.6, k)
        if q == "Q": V([(-6, 6), (6, 6), (9, -7), (4, -2), (0, -10), (-4, -2), (-9, -7)]); [d.rond(x + a, y + b, 1.6, ROOD) for a, b in ((-9, -7), (0, -10), (9, -7))]
        if q == "K": V([(-6, 6), (6, 6), (8, -2), (3, -5), (-3, -5), (-8, -2)]); d.blok(x - 1, y - 12, 2.5, 8, k if k[0] > 100 else r); d.blok(x - 3.5, y - 10, 7.5, 2.5, k if k[0] > 100 else r)
    def teken(self, d):
        d.vul((40, 44, 56)); T, ox, oy = 26, 56, 24; b = self.s[0]
        for i in range(64):
            x, y = i % 8, i // 8; X, Y = ox + x * T, oy + y * T; d.blok(X, Y, T, T, meng((222, 214, 196) if (x + y) % 2 == 0 else (110, 134, 122), GEEL, .4 if self.laatst and i in self.laatst else 0))
            if b[i] in "Kk" and self.st and getattr(self, "schaak", 0) and b[i].isupper() == bool(self.s[1]): d.blok(X, Y, T, T, ROOD)
            if b[i] != ".": self.stuk(d, X + 13, Y + 13, b[i])
            if self.h is not None and (self.h, i) in self.m: d.rond(X + 13, Y + 13, 5, GROEN)
        if self.h is not None: d.rand(ox + self.h % 8 * T, oy + self.h // 8 * T, T, T, GROEN, 3)
        d.rand(ox + self.c[0] * T, oy + self.c[1] * T, T, T, ORANJE, 3); self.kop(d, "Schaak!" if self.st and getattr(self, "schaak", 0) else "", f"Zet {len(self.st) // 2 + 1}", "Wit is" if self.s[1] else "De case denkt..." if self.stand < 3 else "Zwart is")


start(App, id='schaken', naam='SCHAKEN', kleur=(70, 80, 100), uitleg='Echt schaken, met rokeren, en passant en promoveren. Drie niveaus, of samen op een case.', knop='Pijltjes = kiezen, A = pakken en zetten, B = terug, X = zet terugnemen')
