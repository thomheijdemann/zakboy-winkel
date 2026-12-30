"""BEATBOX: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; N = ["Kick", "Snare", "Hihat", "Klap", "Bas laag", "Bas hoog", "Toon", "Bel"]; K = [(70, .22, "sinus", 38), (240, .16, "ruis", 120), (6000, .04, "ruis", 5000), (1500, .1, "ruis", 700), (55, .25, "blok", 55), (82, .25, "blok", 82), (330, .2, "snaar", 330), (880, .4, "snaar", 880)]
    def begin(self):
        q = self.data.setdefault("p", []); vb = [["x...x...x...x...", "....x.......x...", "x.x.x.x.x.x.x.x.", "............x.x.", "x..x............", "........x..x....", "......x.......x.", "................"], ["x.....x.x.......", "....x.......x..x", "xxx.xxx.xxx.xxx.", "................", "x.......x.......", "......x.........", "................", "x...............", ], ["x..x..x...x.x...", "....x.......x...", "..x...x...x...x.", "....x...........", "................", "x..x..x.........", "x.....x.....x...", "..........x....."]]
        while len(q) < 4: q.append([[c == "x" for c in r] for r in (vb[len(q)] if len(q) < 3 else ["." * 16] * 8)])
        self.i, self.c, self.st, self.t, self.aan = 0, [0, 0], 0, 0.0, True; self.bpm = self.data.setdefault("bpm", 110)
    fps = 40
    def stap(self, dt, nieuw):
        p = self.data["p"][self.i]
        if self.aan:
            self.t += dt; s = 15 / self.bpm
            if self.t >= s:
                self.t = min(self.t - s, s); self.st = (self.st + 1) % 16
                for r in range(8):
                    if p[r][self.st]: self.piep(*self.K[r])
        for k in nieuw:
            self.loop(k, self.c, 16, 8)
            if k == "a":
                r = p[self.c[1]]; r[self.c[0]] = not r[self.c[0]]
                if r[self.c[0]] and not self.aan: self.piep(*self.K[self.c[1]])
            if k == "x": self.aan = not self.aan; self.st = 15; self.t = 9 if self.aan else 0
            if k in "lr": self.bpm = self.data["bpm"] = klem(self.bpm + (5 if k == "r" else -5), 60, 200)
            if k == "y": self.i = (self.i + 1) % 4
            if k == "select": self.data["p"][self.i] = [[False] * 16 for _ in range(8)]
    def teken(self, d):
        self.balk(d, f"BEAT {self.i + 1}", "A aan/uit  X speel  L/R tempo  Y patroon  Select leeg"); d.tekst(f"{self.bpm} BPM", 312, 6, 12, lijn="rechts"); p = self.data["p"][self.i]
        for r in range(8):
            y = 32 + r * 24; d.tekst(self.N[r], 4, y + 4, 9, KLEUREN[r])
            for s in range(16): x = 54 + s * 16.4; a = p[r][s]; sp = self.aan and s == self.st; d.blok(x, y, 15, 21, (WIT if sp else KLEUREN[r]) if a else (90, 92, 104) if sp else (54, 56, 66) if s // 4 % 2 else (40, 42, 50))
        d.rand(54 + self.c[0] * 16.4 - 1, 31 + self.c[1] * 24, 17, 23, WIT, 2)


start(App, id='beatmaker', naam='BEATBOX', kleur=(220, 60, 110), uitleg='Maak je eigen beat met acht klanken en zestien stappen. Je beats blijven bewaard.', knop='A = klank aan of uit, X = spelen, L/R = tempo, Y = ander patroon')
