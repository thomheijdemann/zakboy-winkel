"""PATIENCE: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self):
        k = [(s, n) for s in range(4) for n in range(1, 14)]; random.shuffle(k); self.kol = [[[*k.pop(), j == i] for j in range(i + 1)] for i in range(7)]; self.stok = [[*q, False] for q in k]; self.open_, self.huis = [], [[], [], [], []]; self.c, self.h, self.st = [0, 1], None, []; self.data["n"] = self.data.get("n", 0) + 0
    def bewaar_(self): self.st = self.st[-40:] + [json.dumps([self.kol, self.stok, self.open_, self.huis, self.score])]
    def stapel(self, x, y): return self.kol[x] if y else self.open_ if x == 1 else self.stok if x == 0 else self.huis[x - 3] if x > 2 else None
    def draai(self):
        self.bewaar_()
        if self.stok: q = self.stok.pop(); q[2] = True; self.open_.append(q)
        else: self.stok = [[a, b, False] for a, b, _ in self.open_[::-1]]; self.open_ = []
        self.piep(300, .05, "ruis")
    def past(self, q, x, y, n=1):
        t = self.stapel(x, y)
        if y: return (not t and q[1] == 13) or (t and t[-1][2] and t[-1][1] == q[1] + 1 and (t[-1][0] < 2) != (q[0] < 2))
        return x > 2 and n == 1 and (q[1] == 1 and not t or bool(t) and t[-1][0] == q[0] and t[-1][1] == q[1] - 1)
    def verplaats(self, a, i, b):
        self.bewaar_(); b += a[i:]; del a[i:]
        if a and not a[-1][2] and any(a is k for k in self.kol): a[-1][2] = True; self.score += 5
        if any(b is h for h in self.huis): self.score += 10
        self.piep(500, .08, "snaar")
        if all(len(h) == 13 for h in self.huis): self.score += 200; self.af("UITGESPEELD!", True)
    def stap(self, dt, nieuw):
        for k in nieuw:
            x, y = self.c
            if k in ("links", "rechts"): x = (x + RICHT[k][0]) % 7; x = 3 if y == 0 and x == 2 and k == "rechts" else 1 if y == 0 and x == 2 else x; self.d = 0
            if k in ("op", "neer"):
                t = self.kol[x]; m = sum(1 for q in t if q[2]) - 1
                if k == "op" and y and getattr(self, "d", 0) < m and self.h is None: self.d = getattr(self, "d", 0) + 1
                elif k == "neer" and y and getattr(self, "d", 0) > 0: self.d -= 1
                else: y = 1 - y; self.d = 0; x = 1 if y == 0 and x == 2 else x
            self.c = [x, y]; t = self.stapel(x, y)
            if k == "x": self.h = None; self.draai()
            if k == "b":
                if self.h: self.h = None
                elif self.st: self.kol, self.stok, self.open_, self.huis, self.score = json.loads(self.st.pop())
            if k == "y" and t and t[-1][2]:
                q = next((i for i in range(4) if self.past(t[-1], i + 3, 0)), None)
                if q is not None and (y or x == 1): self.verplaats(t, len(t) - 1, self.huis[q]); self.d = 0
            if k == "a":
                if y == 0 and x == 0 and not self.h: self.draai()
                elif not self.h:
                    if t and t[-1][2]: self.h = (x, y, len(t) - 1 - (getattr(self, "d", 0) if y else 0)); self.piep(400, .05, "sinus")
                else:
                    a, i = self.stapel(self.h[0], self.h[1]), self.h[2]; self.h, self.d = None, 0
                    if a is not t and self.past(a[i], x, y, len(a) - i): self.verplaats(a, i, t)
                    elif a is not t: self.piep(130, .1)
            if self.modus != "spel": return
    def kaart(self, d, X, Y, q, h=46):
        if not q[2]: d.blok(X, Y, 38, h, (50, 80, 150)); d.rand(X, Y, 38, h, WIT, 1); d.blok(X + 6, Y + 5, 26, max(2, h - 10), (80, 116, 190)); return
        d.blok(X, Y, 38, h, WIT); d.rand(X, Y, 38, h, GRIJS, 1); r = q[0] < 2; k = ROOD if r else ZWART; d.tekst({1: "A", 11: "B", 12: "V", 13: "H"}.get(q[1], str(q[1])), X + 3, Y, 11, k)
        def t(x, y, s):
            if q[0] == 0: d.rond(x - 2 * s, y - s, 2.4 * s, k); d.rond(x + 2 * s, y - s, 2.4 * s, k); d.vorm([(x - 4.3 * s, y), (x + 4.3 * s, y), (x, y + 5 * s)], k)
            if q[0] == 1: d.vorm([(x, y - 5 * s), (x + 4 * s, y), (x, y + 5 * s), (x - 4 * s, y)], k)
            if q[0] == 2: d.rond(x - 2.2 * s, y + s, 2.4 * s, k); d.rond(x + 2.2 * s, y + s, 2.4 * s, k); d.vorm([(x - 4.3 * s, y), (x + 4.3 * s, y), (x, y - 5 * s)], k); d.blok(x - .8 * s, y, 1.6 * s, 5 * s, k)
            if q[0] == 3: d.rond(x - 2.6 * s, y + s, 2.3 * s, k); d.rond(x + 2.6 * s, y + s, 2.3 * s, k); d.rond(x, y - 2.4 * s, 2.3 * s, k); d.blok(x - .8 * s, y, 1.6 * s, 5 * s, k)
        t(X + 30, Y + 8, 1)
        if h > 30: t(X + 19, Y + 29, 2.1)
    def teken(self, d):
        d.vul((26, 92, 60)); f = lambda x: 5 + x * 45
        for x in (0, 1, 3, 4, 5, 6): d.rand(f(x), 22, 38, 46, (50, 130, 90), 1)
        if self.stok: self.kaart(d, f(0), 22, self.stok[-1])
        else: d.rond(f(0) + 19, 45, 9, (50, 130, 90), 2)
        if self.open_: self.kaart(d, f(1), 22, self.open_[-1])
        for i, h in enumerate(self.huis): self.kaart(d, f(i + 3), 22, h[-1]) if h else 0
        cx, cy = self.c; R = None
        for x, t in enumerate(self.kol):
            n = sum(1 for q in t if not q[2]); o = min(15, (150 - 46 - n * 4) / max(1, len(t) - n)); y = 74
            for j, q in enumerate(t):
                laatst = j == len(t) - 1; self.kaart(d, f(x), y, q, 46 if laatst else max(5, o if q[2] else 5) + 6 if not laatst else 46)
                if self.h and self.h[:2] == (x, 1) and j >= self.h[2]: d.rand(f(x), y, 38, 46 if laatst else o + 1, GROEN, 3)
                if cy and x == cx and j == len(t) - 1 - getattr(self, "d", 0): R = (y, 46 if laatst else o + 2)
                y += o if q[2] else 4
        X = f(cx); y, h = (R or (74, 46)) if cy else (22, 46); d.rand(X - 2, y - 2, 42, h + 4, GEEL, 3)
        if self.h and self.h[1] == 0: d.rand(f(self.h[0]), 22, 38, 46, GROEN, 3)
        self.kop(d, self.score, f"Stapel {len(self.stok)}"); d.mid("A pak/leg   X nieuwe kaart   Y snel weg   B terug", 228, 9, LICHT)


start(App, id='patience', naam='PATIENCE', kleur=(30, 110, 70), uitleg='Het kaartspel voor in je eentje. Leg alles op volgorde van aas tot heer, om en om rood en zwart.', knop='Pijltjes = kiezen, A = pakken en leggen, X = kaart omdraaien, Y = snel wegleggen, B = terug')
