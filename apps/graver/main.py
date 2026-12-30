"""GRAAFMACHIEN: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    ST = [("Steenkool", (50, 50, 56), 5), ("IJzer", (200, 140, 110), 12), ("Goud", GEEL, 30), ("Smaragd", GROEN, 70), ("Diamant", CYAAN, 160), ("Sterrensteen", ROZE, 500)]
    W = [("Tank", "tank", 40), ("Boor", "boor", 60), ("Laadbak", "bak", 50)]
    def begin(self): g = self.data; [g.setdefault(k, v) for k, v in (("geld", 0), ("tank", 1), ("boor", 1), ("bak", 1), ("diep", 0), ("zaad", random.randrange(10 ** 6)), ("weg", []))]; self.weg = {tuple(p) for p in g["weg"]}; self.x, self.y, self.px, self.py = 8, 0, 8.0, 0.0; self.br, self.last, self.w, self.win, self.c, self.txt, self.tt = self.max(), [], 0, False, 0, "", 0
    def max(self): return 40 + self.data["tank"] * 22
    def ruimte(self): return 5 + self.data["bak"] * 4
    def wat(self, x, y):
        if y <= 0 or (x, y) in self.weg: return None
        r = random.Random(self.data["zaad"] + x * 7919 + y * 104729).random()
        if y > 8 and r > .95 - min(.1, y * .001): return "rots"
        s = next((i for i in range(5, -1, -1) if y >= [1, 6, 15, 28, 45, 70][i] and r < [.13, .10, .075, .05, .032, .012][i]), None)
        return "aarde" if s is None else s
    def stap(self, dt, nieuw):
        g = self.data; self.tt -= dt; self.w -= dt; f = min(1, dt * 14); self.px += (self.x - self.px) * f; self.py += (self.y - self.py) * f
        if self.win:
            for k in nieuw:
                if k in ("op", "neer"): self.c = (self.c + RICHT[k][1]) % 3
                if k == "a":
                    n, s, p = self.W[self.c]; p = int(p * g[s] ** 1.7)
                    if g["geld"] >= p and g[s] < 9: g["geld"] -= p; g[s] += 1; self.br = self.max(); self.piep(500, .2, "sinus", 1000); self.bewaar()
                    else: self.piep(150, .1)
            return
        if "a" in nieuw and self.y == 0: self.win = True; return
        if self.y > 0: self.br -= dt * .5
        k = (0, 1) if self.dy > 0 else (0, -1) if self.dy < 0 else (self.dx, 0)
        if self.w <= 0 and k != (0, 0):
            nx, ny = self.x + k[0], self.y + k[1]; s = self.wat(nx, ny)
            if 0 <= nx < 17 and ny >= 0 and s != "rots":
                if s is None: self.x, self.y = nx, ny; self.w = .1; self.br -= .25 if ny else 0
                elif k[1] < 0: pass
                else:
                    self.x, self.y = nx, ny; self.weg.add((nx, ny)); self.w = max(.12, .5 - g["boor"] * .045 + ny * .003); self.br -= 1; self.piep(100 + rnd() * 40, .1, "ruis"); self.boem(160, 128, (150, 100, 60), 6)
                    if s != "aarde":
                        if len(self.last) < self.ruimte(): self.last.append(s); self.piep(500 + s * 120, .15, "sinus"); self.txt, self.tt = self.ST[s][0] + "!", 1.2
                        else: self.txt, self.tt = "Laadbak vol!", 1.5
                g["diep"] = max(g["diep"], self.y)
        if self.y == 0 and (self.last or self.br < self.max()):
            p = sum(self.ST[s][2] for s in self.last); g["geld"] += p
            if p: self.txt, self.tt = f"Verkocht: {p} munten", 2; self.piep(600, .3, "sinus", 1300)
            self.last = []; self.br = self.max(); g["weg"] = [list(p) for p in self.weg]; self.bewaar()
        if self.br <= 0: self.txt, self.tt = "Tank leeg! Je wordt omhoog gesleept.", 3; self.last = []; self.x, self.y, self.br = 8, 0, self.max(); self.piep(300, .5, naar=80)
    def terug(self):
        if self.win: self.win = False; return True
        return False
    def bij_stop(self): self.data["weg"] = [list(p) for p in self.weg]
    def teken(self, d):
        T = 22; cx, cy = self.px * T - 149, self.py * T - 117; d.vul((26, 18, 16))
        for y in range(int(self.py) - 6, int(self.py) + 7):
            for x in range(int(self.px) - 8, int(self.px) + 10):
                X, Y = x * T - cx, y * T - cy
                if y <= 0: d.blok(X, Y, T, T, (140, 200, 240)); continue
                s = self.wat(x, y) if 0 <= x < 17 else "rots"
                if s is None: d.blok(X, Y, T, T, meng((86, 60, 44), (30, 22, 30), min(1, y / 70))); continue
                k = meng((160, 108, 66), (70, 50, 80), min(1, y / 70)); d.blok(X, Y, T, T, (84, 84, 92) if s == "rots" else k); d.blok(X + (x * 7 + y * 3) % 15, Y + (x * 5 + y * 11) % 15, 4, 3, meng(k, ZWART, .2))
                if y == 1: d.blok(X, Y, T, 4, GROEN)
                if isinstance(s, int): kk = self.ST[s][1]; d.vorm([(X + 11, Y + 4), (X + 17, Y + 10), (X + 11, Y + 18), (X + 5, Y + 10)], kk); d.blok(X + 9, Y + 8, 3, 3, WIT)
        if self.py < 6: X, Y = 11 * T - cx, T - cy; d.blok(X, Y - 34, 60, 34, ROOD); d.vorm([(X - 5, Y - 34), (X + 65, Y - 34), (X + 30, Y - 54)], BRUIN); d.mid("WINKEL", Y - 30, 10, WIT, True, X + 30); d.blok(X + 22, Y - 16, 16, 16, DONKER)
        d.blok(151, 122, 18, 10, DONKER); d.blok(150, 111, 20, 13, GEEL); d.blok(158, 113, 10, 7, CYAAN); q = 2 if int(self.br * 3) % 2 else 0; (d.vorm([(154, 132), (166, 132), (160, 140 + q)], LICHT) if self.dy > 0 else d.vorm([(170, 114), (170, 126), (178 + q, 120)], LICHT) if self.dx > 0 else d.vorm([(150, 114), (150, 126), (142 - q, 120)], LICHT))
        self.teken_vonken(d); g = self.data; self.kop(d, f"{g['geld']} munten", f"Bak {len(self.last)}/{self.ruimte()}", f"{self.y * 2} m"); d.blok(0, 18, 320, 6, ZWART); d.blok(0, 18, 320 * max(0, self.br) / self.max(), 6, GROEN if self.br > 15 else ROOD)
        if self.tt > 0: d.blok(40, 36, 240, 20, ZWART); d.mid(self.txt, 38, 11, GEEL)
        if self.win:
            d.blok(30, 50, 260, 150, ZWART); d.blok(30, 50, 260, 24, ROOD); d.mid("WINKEL", 52, 16, WIT, True)
            for i, (n, s, p) in enumerate(self.W): op = i == self.c; d.blok(36, 82 + i * 30, 248, 27, WIT if op else DONKER); d.tekst(f"{n}  (niveau {g[s]})", 44, 87 + i * 30, 12, ZWART if op else WIT); d.tekst("MAX" if g[s] >= 9 else str(int(p * g[s] ** 1.7)), 276, 87 + i * 30, 12, ZWART if op else GEEL, lijn="rechts")
            d.mid(f"Diepste: {g['diep'] * 2} m     A kopen   B terug", 180, 9, GRIJS)
        elif self.y == 0: d.tekst("A = winkel    neer = graven    B = stoppen", 8, 226, 9)


start(App, id='graver', naam='GRAAFMACHIEN', kleur=(160, 110, 50), uitleg='Graaf steeds dieper naar edelstenen. Rij op tijd terug omhoog, verkoop alles en koop een betere machine. Hij onthoudt je mijn!', knop='Pijltjes = graven en rijden, A = winkel (boven)')
