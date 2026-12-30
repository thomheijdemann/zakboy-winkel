"""VIER OP EEN RIJ: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    score = None; standen = ("Makkelijk", "Lastig", "Met z'n tweeen")
    L = [[(x + i * a, y + i * b) for i in range(4)] for x in range(7) for y in range(6) for a, b in ((1, 0), (0, 1), (1, 1), (1, -1)) if x + 3 * a < 7 and 0 <= y + 3 * b < 6]
    def begin(self): self.v, self.c, self.nu, self.val, self.w, self.lijn_ = {}, 3, 1, None, 0, []; self.score = None; self.data.setdefault("w", [0, 0])
    def vrij(self, v, x): return next((y for y in range(5, -1, -1) if (x, y) not in v), None)
    def win(self, v, s): return next((l for l in self.L if all(v.get(p) == s for p in l)), None)
    def punt(self, v):
        t = 0
        for l in self.L:
            q = [v.get(p, 0) for p in l]; a, b = q.count(2), q.count(1)
            if a and b: continue
            t += (0, 1, 5, 40, 9999)[a] - (0, 1, 6, 50, 9999)[b]
        return t
    def zoek(self, v, n, a, b, s):
        z = [x for x in (3, 2, 4, 1, 5, 0, 6) if (x, 0) not in v]; p = self.punt(v)
        if n == 0 or not z or abs(p) > 5000: return p * (1 + n * .1), None
        beste = None
        for x in z:
            y = self.vrij(v, x); v[(x, y)] = s; q = self.zoek(v, n - 1, a, b, 3 - s)[0]; del v[(x, y)]
            if s == 2 and (beste is None or q > a): a, beste = max(a, q), x
            if s == 1 and (beste is None or q < b): b, beste = min(b, q), x
            if a >= b: break
        return (a if s == 2 else b), beste
    def zet(self, x):
        y = self.vrij(self.v, x)
        if y is None: self.piep(130, .1); return
        self.val = [x, y, -1.0, 0.0]
    def stap(self, dt, nieuw):
        if self.val:
            q = self.val; q[3] += 45 * dt; q[2] += q[3] * dt
            if q[2] >= q[1]:
                self.v[(q[0], q[1])] = self.nu; self.val = None; self.piep(180, .12, "ruis"); self.lijn_ = self.win(self.v, self.nu) or []; s = self.nu; self.nu = 3 - s; self.w = 0
                if self.lijn_:
                    if self.stand == 2: return self.af(["ROOD", "GEEL"][s - 1] + " WINT", True)
                    self.data["w"][s - 1] += 1; return self.af("JIJ WINT!" if s == 1 else "DE CASE WINT", s == 1)
                if len(self.v) == 42: return self.af("GELIJKSPEL", True)
            return
        if self.nu == 2 and self.stand < 2:
            self.w += dt
            if self.w > .5: self.zet(kies([x for x in range(7) if (x, 0) not in self.v]) if self.stand == 0 and rnd() < .3 else self.zoek(dict(self.v), 1 + self.stand * 2, -1e9, 1e9, 2)[1])
            return
        for k in nieuw:
            if k in ("links", "rechts"): self.c = (self.c + (1 if k == "rechts" else -1)) % 7
            if k in ("a", "neer"): return self.zet(self.c)
    def teken(self, d):
        d.vul((36, 40, 60)); T, ox, oy = 30, 55, 52; K = [None, ROOD, GEEL]
        if self.val: d.rond(ox + self.val[0] * T + 15, oy + self.val[2] * T + 15, 12, K[self.nu])
        elif self.modus == "spel": d.rond(ox + self.c * T + 15, 36, 12, K[self.nu])
        for x in range(7):
            for y in range(6):
                X, Y = ox + x * T + 15, oy + y * T + 15; val = self.val and self.val[0] == x and abs(self.val[2] - y) < 1
                d.rond(X, Y, 16, (50, 90, 190), 4); d.blok(X - 15, Y - 15, 5, 5, (50, 90, 190)); d.blok(X + 10, Y - 15, 5, 5, (50, 90, 190)); d.blok(X - 15, Y + 10, 5, 5, (50, 90, 190)); d.blok(X + 10, Y + 10, 5, 5, (50, 90, 190)); s = self.v.get((x, y))
                if s: d.rond(X, Y, 12, K[s]); d.rond(X, Y, 7, meng(K[s], ZWART, .15)); d.rond(X, Y, 5, WIT) if (x, y) in self.lijn_ else 0
                elif not val: d.rond(X, Y, 12, (24, 28, 44))
        w = self.data["w"]; self.kop(d, f"Jij {w[0]}" if self.stand < 2 else "Rood en geel", f"Case {w[1]}" if self.stand < 2 else "", "" if self.stand < 2 else ["ROOD", "GEEL"][self.nu - 1] + " is")


start(App, id='vieropeenrij', naam='VIER OP EEN RIJ', kleur=(50, 90, 190), uitleg="Laat je schijf vallen en maak er vier op een rij: recht of schuin. Tegen de case, of met z'n tweeen.", knop='Links/rechts = kolom, A = laten vallen')
