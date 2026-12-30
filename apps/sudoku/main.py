"""SUDOKU: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    laag, eenheid, standen = True, " min", ("Makkelijk", "Gewoon", "Lastig")
    def begin(self):
        o = self.data.get("bezig"); self.c = [4, 4]
        if o and o.get("st") == self.stand: self.v, self.o, self.vast_, self.t = o["v"], o["o"], o["w"], o["t"]; return
        b = [(r * 3 + r // 3 + k) % 9 + 1 for r in range(9) for k in range(9)]; c = random.sample(range(1, 10), 9); rij = [g * 3 + r for g in random.sample(range(3), 3) for r in random.sample(range(3), 3)]; kol = [g * 3 + r for g in random.sample(range(3), 3) for r in random.sample(range(3), 3)]
        self.o = [c[b[r * 9 + k] - 1] for r in rij for k in kol]; self.v = self.o[:]; self.t = 0.0; weg = [38, 46, 52][self.stand]
        for i in random.sample(range(81), 81):
            if weg == 0: break
            q = self.v[i]; self.v[i] = 0
            if self.tel(self.v[:], [0, 1500]) != 1: self.v[i] = q
            else: weg -= 1
        self.vast_ = [bool(q) for q in self.v]
    def mag(self, v, i): r, k = divmod(i, 9); g = r // 3 * 27 + k // 3 * 3; return [n for n in range(1, 10) if n not in ({v[r * 9 + j] for j in range(9)} | {v[j * 9 + k] for j in range(9)} | {v[g + a * 9 + b] for a in range(3) for b in range(3)})]
    def tel(self, v, s):
        s[1] -= 1
        if s[1] < 0: return 9
        leeg = [(self.mag(v, i), i) for i in range(81) if not v[i]]
        if not leeg: s[0] += 1; return s[0]
        m, i = min(leeg, key=lambda q: len(q[0]))
        for n in m:
            v[i] = n
            if self.tel(v, s) > 1: return s[0] if s[0] > 1 else 9
        v[i] = 0; return s[0]
    def stap(self, dt, nieuw):
        self.t += dt
        for k in nieuw:
            self.loop(k, self.c, 9, 9); i = self.c[1] * 9 + self.c[0]
            if self.vast_[i]: continue
            if k == "a": self.v[i] = (self.v[i] + 1) % 10
            if k == "b": self.v[i] = (self.v[i] - 1) % 10
            if k == "x": self.v[i] = 0
            if k == "y": self.v[i] = self.o[i]; self.vast_[i] = True; self.t += 60
            if k in "abxy": self.piep(400 + self.v[i] * 40, .04, "sinus")
        if self.v == self.o: self.data["bezig"] = None; self.score = max(1, round(self.t / 60)); self.af("SUDOKU KLAAR", True)
    def bij_stop(self):
        if self.modus in ("spel", "pauze"): self.data["bezig"] = dict(v=self.v, o=self.o, w=self.vast_, t=self.t, st=self.stand)
    def teken(self, d):
        d.vul((30, 36, 52)); T = 23; ox, oy = 8, 24; cx, cy = self.c; nu = self.v[cy * 9 + cx]
        for i, n in enumerate(self.v):
            y, x = divmod(i, 9); X, Y = ox + x * T + x // 3 * 2, oy + y * T + y // 3 * 2; zelf = x == cx or y == cy or (x // 3, y // 3) == (cx // 3, cy // 3); d.blok(X, Y, T - 1, T - 1, (250, 220, 120) if n and n == nu else (214, 224, 240) if zelf else WIT); dub = n and any(self.v[j] == n for j in range(81) if j != i and (j // 9 == y or j % 9 == x or (j // 27 == y // 3 and j % 9 // 3 == x // 3)))
            if n: d.mid(str(n), Y + 2, 14, ROOD if dub else ZWART if self.vast_[i] else BLAUW, x=X + T / 2)
        d.rand(ox + cx * T + cx // 3 * 2 - 2, oy + cy * T + cy // 3 * 2 - 2, T + 3, T + 3, ORANJE, 3); self.kop(d, "SUDOKU", tijd(self.t)); [d.tekst(t, 230, 40 + i * 20, 10, LICHT) for i, t in enumerate(["A   omhoog", "B   omlaag", "X   leeg", "Y   hint", "", f"Nog {self.v.count(0)}"])]


start(App, id='sudoku', naam='SUDOKU', kleur=(90, 110, 160), uitleg='Elke keer een nieuwe sudoku, altijd met maar een oplossing. Hij bewaart waar je was.', knop='A = volgend cijfer, B = vorig, X = leeg, Y = hint')
