"""DAMMEN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    score = None; standen = ("Tegen de case", "Met z'n tweeen")
    def begin(self): self.b = {(x, y): (2 if y < 3 else 1, 0) for x in range(8) for y in range(8) if (x + y) % 2 and (y < 3 or y > 4)}; self.c, self.h, self.nu, self.w, self.keten, self.stil = [0, 5], None, 1, 0, None, 0; self.score = None
    def zetten(self, b, s, keten=None):
        sl, ge = [], []
        for p in ([keten] if keten else list(b)):
            t, dam = b[p]
            if t != s: continue
            for a in (-1, 1):
                for e in ((-1, 1) if dam else (-1,) if s == 1 else (1,)):
                    q, r = (p[0] + a, p[1] + e), (p[0] + 2 * a, p[1] + 2 * e)
                    if q in b and b[q][0] != s and r not in b and 0 <= r[0] < 8 and 0 <= r[1] < 8: sl.append((p, r, q))
                    elif q not in b and 0 <= q[0] < 8 and 0 <= q[1] < 8: ge.append((p, q, None))
        return sl or ([] if keten else ge)
    def doe(self, b, z):
        n = dict(b); s, dam = n.pop(z[0]); kr = z[1][1] == (0 if s == 1 else 7) and not dam; n[z[1]] = (s, dam or kr)
        if z[2]: del n[z[2]]
        k = z[1] if z[2] and not kr and self.zetten(n, s, z[1]) and self.zetten(n, s, z[1])[0][2] else None; return n, k
    def zoek(self, b, s, k, n, a, e):
        z = self.zetten(b, s, k)
        if not z: return -900 - n, None
        if n <= 0 and not z[0][2]: return sum((10 + 14 * bool(d) + (0 if d else (7 - p[1] if t == 1 else p[1]) * .6) + (1 if 1 < p[0] < 6 else 0)) * (1 if t == s else -1) for p, (t, d) in b.items()) + rnd() * .4, None
        be = None
        for q in z:
            m, kk = self.doe(b, q); v = self.zoek(m, s, kk, n, a, e)[0] if kk else -self.zoek(m, 3 - s, None, n - 1, -e, -a)[0]
            if v > a or be is None: a, be = max(a, v), q
            if a >= e: break
        return a, be
    def speel(self, q):
        self.b, self.keten = self.doe(self.b, q); self.h, self.w = None, 0; self.piep(500 if q[2] else 250, .1, "ruis"); self.stil = 0 if q[2] else self.stil + 1
        if q[2]: self.boem(q[2][0] * 26 + 69, q[2][1] * 26 + 37, WIT, 14)
        if self.keten: self.h = self.keten; return
        self.nu = 3 - self.nu
        if not self.zetten(self.b, self.nu): s = 3 - self.nu; return self.af(("JIJ WINT!" if s == 1 else "DE CASE WINT") if self.stand == 0 else ["", "WIT", "ZWART"][s] + " WINT", s == 1 or self.stand == 1)
        if self.stil > 50: self.af("GELIJKSPEL", True)
    def stap(self, dt, nieuw):
        if self.nu == 2 and self.stand == 0:
            self.w += dt
            if self.w > .5: self.speel(self.zoek(self.b, 2, self.keten, 3, -1e9, 1e9)[1])
            return
        z = self.zetten(self.b, self.nu, self.keten)
        for k in nieuw:
            self.loop(k, self.c, 8, 8); p = tuple(self.c)
            if k == "b" and not self.keten: self.h = None
            if k == "a":
                q = next((q for q in z if q[0] == self.h and q[1] == p), None)
                if q: return self.speel(q)
                if any(q[0] == p for q in z) and not self.keten: self.h = p; self.piep(400, .05, "sinus")
                else: self.piep(130, .1)
    def teken(self, d):
        d.vul((50, 36, 30)); T, ox, oy = 26, 56, 24; z = self.zetten(self.b, self.nu, self.keten) if self.nu == 1 or self.stand else []
        for x in range(8):
            for y in range(8):
                X, Y = ox + x * T, oy + y * T; d.blok(X, Y, T, T, (110, 70, 46) if (x + y) % 2 else (230, 206, 170)); q = self.b.get((x, y))
                if q: k = WIT if q[0] == 1 else (40, 40, 46); d.rond(X + 13, Y + 14, 11, meng(k, GRIJS, .6)); d.rond(X + 13, Y + 12, 11, k); d.rond(X + 13, Y + 12, 7, meng(k, GRIJS, .4), 1); d.vorm([(X + 7, Y + 16), (X + 7, Y + 8), (X + 10, Y + 11), (X + 13, Y + 7), (X + 16, Y + 11), (X + 19, Y + 8), (X + 19, Y + 16)], GEEL) if q[1] else 0
                if any(m[0] == (x, y) for m in z) and self.h is None: d.rand(X, Y, T, T, GROEN, 1)
                if any(m[1] == (x, y) and m[0] == self.h for m in z): d.rond(X + 13, Y + 13, 5, GROEN)
        if self.h: d.rand(ox + self.h[0] * T, oy + self.h[1] * T, T, T, GROEN, 3)
        d.rand(ox + self.c[0] * T, oy + self.c[1] * T, T, T, GEEL, 3); self.teken_vonken(d); n = [sum(1 for q in self.b.values() if q[0] == s) for s in (1, 2)]; self.kop(d, f"Wit {n[0]}", f"Zwart {n[1]}", "Je moet slaan!" if z and z[0][2] else ["", "Wit is", "Zwart is"][self.nu])


start(App, id='dammen', naam='DAMMEN', kleur=(130, 80, 50), uitleg='Dammen op een klein bord. Slaan moet! Met een dam mag je ook achteruit. Tegen de case of samen.', knop='Pijltjes = kiezen, A = pakken en zetten, B = terugzetten')
