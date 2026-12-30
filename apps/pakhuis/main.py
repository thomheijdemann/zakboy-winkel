"""PAKHUIS: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    score = None
    ZAAD = [0, 1, 4, 0, 0, 7, 5, 4, 3, 20, 0, 4, 5, 3, 0, 13, 4, 1, 0, 34, 64, 20, 1, 259, 484, 161, 129, 42, 415, 113]
    def begin(self): self.data.setdefault("nr", 1); self.data.setdefault("klaar", []); self.leg()
    def leg(self):
        nr = self.data["nr"]; n = 2 + (nr > 5) + (nr > 14) + (nr > 23)
        for poging in range(self.ZAAD[nr - 1], 4000):
            r = random.Random(nr * 977 + poging * 31); B, H = 8 + (nr > 12) * 2, 7; v = {(x, y) for x in range(1, B - 1) for y in range(1, H - 1)} - {(r.randint(1, B - 2), r.randint(1, H - 2)) for _ in range(5 + nr // 5)}; s = r.choice(sorted(v)); q, z = [s], {s}
            while q:
                x, y = q.pop()
                for a, b in RICHT.values():
                    p = (x + a, y + b)
                    if p in v and p not in z: z.add(p); q.append(p)
            if len(z) < 18: continue
            doel = r.sample(sorted(z), n); k = set(doel); m = r.choice(sorted(z - k)); trek = 0
            for _ in range(500 + nr * 60):          # achteruit trekken vanaf de oplossing: dus altijd oplosbaar
                a, b = r.choice(list(RICHT.values())); p, ach = (m[0] + a, m[1] + b), (m[0] - a, m[1] - b)
                if p in z and p not in k:
                    if ach in k and r.random() < .8: k.remove(ach); k.add(m); trek += 1
                    m = p
            if len(k - set(doel)) == n and trek > 6 + nr // 2: self.poging = poging; break
        self.B, self.H, self.v, self.doel, self.k, self.m, self.st, self.kant = B, H, z, set(doel), k, m, [], "neer"
    def stap(self, dt, nieuw):
        for k in nieuw:
            if k in RICHT:
                self.kant = k; a, b = RICHT[k]; p, q = (self.m[0] + a, self.m[1] + b), (self.m[0] + 2 * a, self.m[1] + 2 * b)
                if p in self.v and (p not in self.k or q in self.v and q not in self.k):
                    self.st.append((self.m, set(self.k)))
                    if p in self.k: self.k = self.k - {p} | {q}; self.piep(140 if q not in self.doel else 600, .08, "ruis" if q not in self.doel else "sinus")
                    self.m = p
            if k == "b" and self.st: self.m, self.k = self.st.pop()
            if k == "x": self.leg()
            if k in "lr": self.data["nr"] = (self.data["nr"] + (1 if k == "r" else -1) - 1) % 30 + 1; self.leg()
        if self.k == self.doel:
            nr = self.data["nr"]; self.data["klaar"] = sorted(set(self.data["klaar"]) | {nr}); self.data["nr"] = nr % 30 + 1; self.score = None; self.af(f"PUZZEL {nr} KLAAR", True)
    def teken(self, d):
        d.vul((52, 44, 48)); T = 30 if self.B < 10 else 27; ox, oy = 160 - self.B * T / 2, 128 - self.H * T / 2
        for x in range(self.B):
            for y in range(self.H):
                X, Y, p = ox + x * T, oy + y * T, (x, y)
                if p in self.v:
                    d.blok(X, Y, T, T, (196, 180, 156) if (x + y) % 2 else (188, 172, 148))
                    if p in self.doel: d.rand(X + 4, Y + 4, T - 8, T - 8, GEEL, 3)
                    if p in self.k: k = GROEN if p in self.doel else (190, 120, 60); d.blok(X + 2, Y + 2, T - 4, T - 4, k); d.rand(X + 2, Y + 2, T - 4, T - 4, meng(k, ZWART, .3), 3); d.lijn(X + 5, Y + 5, X + T - 6, Y + T - 6, meng(k, ZWART, .3), 2)
                elif any((x + a, y + b) in self.v for a in (-1, 0, 1) for b in (-1, 0, 1)): d.blok(X, Y, T, T, (110, 86, 90)); d.blok(X, Y, T, 6, (140, 112, 114))
        X, Y = ox + self.m[0] * T + T / 2, oy + self.m[1] * T + T / 2; a, b = RICHT[self.kant]; d.blok(X - 8, Y - 2, 16, 13, BLAUW); d.rond(X, Y - 5, 8, (240, 200, 160)); d.blok(X - 8, Y - 13, 16, 5, GEEL); d.blok(X - 4 + a * 3, Y - 6 + b * 2, 2, 3, ZWART); d.blok(X + 2 + a * 3, Y - 6 + b * 2, 2, 3, ZWART)
        self.kop(d, f"Puzzel {self.data['nr']}", f"{len(self.data['klaar'])}/30 klaar", f"{len(self.st)} stappen")


start(App, id='pakhuis', naam='PAKHUIS', kleur=(170, 120, 70), uitleg='Duw alle kisten op de gele plekken. Trekken kan niet, dus denk vooruit! Dertig eigen puzzels, en ze zijn allemaal op te lossen.', knop='Pijltjes = lopen, B = stap terug, X = opnieuw, L/R = puzzel')
