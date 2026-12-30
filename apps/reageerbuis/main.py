"""REAGEERBUIS: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.lev = 0; self.maak()
    def maak(self):
        self.lev += 1; n = min(8, 2 + (self.lev + 1) // 2 + (self.lev > 2)); k = [i for i in range(n) for _ in range(4)]
        while True:
            random.shuffle(k); self.b = [k[i * 4:i * 4 + 4] for i in range(n)] + [[], []]
            if all(len(set(q)) > 1 for q in self.b[:n]) and self.los(): break
        self.beg = [q[:] for q in self.b]; self.c, self.h, self.st = 0, None, []
    def los(self):
        z, st, t = set(), [tuple(tuple(q) for q in self.b)], 0
        while st and t < 3000:
            b = st.pop(); t += 1
            if all(not q or len(q) == 4 and len(set(q)) == 1 for q in b): return True
            k = tuple(sorted(b))
            if k in z: continue
            z.add(k); leeg = 0
            for i, q in enumerate(b):
                if not q or len(q) == 4 and len(set(q)) == 1: continue
                for j, r in enumerate(b):
                    if i == j or len(r) == 4 or r and r[-1] != q[-1] or not r and len(set(q)) == 1: continue
                    a, c = list(q), list(r)
                    while a and len(c) < 4 and (not c or c[-1] == a[-1]): c.append(a.pop())
                    m = list(b); m[i], m[j] = tuple(a), tuple(c); st.append(tuple(m))
        return False
    def stap(self, dt, nieuw):
        for k in nieuw:
            n = len(self.b)
            if k in ("links", "rechts"): self.c = (self.c + (1 if k == "rechts" else -1)) % n
            if k in ("op", "neer") and n > 5: self.c = (self.c + 5) % 10 if (self.c + 5) % 10 < n else self.c
            if k == "x": self.b, self.st, self.h = [q[:] for q in self.beg], [], None
            if k == "b" and self.st: self.b = self.st.pop(); self.h = None
            if k == "a":
                if self.h is None: self.h = self.c if self.b[self.c] else None; self.piep(400, .05, "sinus")
                elif self.h == self.c: self.h = None
                else:
                    q, r = self.b[self.h], self.b[self.c]
                    if len(r) < 4 and (not r or r[-1] == q[-1]):
                        self.st.append([z[:] for z in self.b])
                        while q and len(r) < 4 and (not r or r[-1] == q[-1]): r.append(q.pop())
                        self.piep(300, .25, "sinus", 700)
                    else: self.piep(140, .1)
                    self.h = None
                    if all(not z or len(z) == 4 and len(set(z)) == 1 for z in self.b): self.score = self.lev; self.piep(500, .4, "sinus", 1100); self.maak(); self.boem(160, 120, GROEN, 50); return
    def teken(self, d):
        d.vul((30, 44, 46)); n = len(self.b); r1 = 5 if n > 5 else n
        for i, q in enumerate(self.b):
            rij, k = divmod(i, 5) if n > 5 else (0, i); m = r1 if rij == 0 else n - 5; X = 160 - m * 28 + k * 56 + 14; Y = (40 if rij == 0 else 134) if n > 5 else 70; Y -= 8 if self.h == i else 0; d.blok(X, Y, 28, 80, (56, 76, 78)); [d.blok(X + 3, Y + 60 - j * 18, 22, 18, KLEUREN[c]) for j, c in enumerate(q)]; d.blok(X - 2, Y - 2, 32, 4, LICHT); d.blok(X, Y, 3, 80, LICHT); d.blok(X + 25, Y, 3, 80, LICHT); d.blok(X, Y + 78, 28, 3, LICHT); d.vorm([(X + 8, Y + 93), (X + 20, Y + 93), (X + 14, Y + 85)], GEEL) if i == self.c else 0
        self.teken_vonken(d); self.kop(d, f"Proef {self.lev}", f"{len(self.st)} keer gegoten")


start(App, id='reageerbuis', naam='REAGEERBUIS', kleur=(90, 170, 140), uitleg='Giet de drankjes over tot elke buis maar een kleur heeft. Je kan alleen op dezelfde kleur gieten, of in een lege buis.', knop='Links/rechts = buis, A = kiezen en gieten, B = terug, X = opnieuw')
