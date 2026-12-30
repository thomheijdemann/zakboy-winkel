"""HOKJESPLAAT: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    score = None
    P = [("HART", ".##.##.. ######## ######## ######## .######. ..####.. ...##... ........", ROOD), ("HUIS", "...##... ..####.. .######. ######## .#....#. .#.##.#. .#.##.#. .######.", ORANJE), ("VIS", "........ ..###..# .#####.# ##.##### ######## .#####.# ..###..# ........", BLAUW), ("BOOM", "..####.. .######. ######## ######## .######. ...##... ...##... ..####..", GROEN), ("KAT", "#......# ##....## ######## #.####.# ######## ###..### .######. ..####..", GRIJS), ("BOOT", "...#.... ...##... ...###.. ...####. ...#.... ######## .######. ..####..", BRUIN), ("STER", "...##... ...##... ######## .######. ..####.. .######. .##..##. ##....##", GEEL), ("SLEUTEL", ".###.... ##.##... #...#### ##.##### .###..#. .....#.# ........ ........", GEEL), ("KOPJE", "#.#.#... .#.#.#.. ........ ######.. ######## ######.# ######## .####...", CYAAN), ("ROBOT", "...#.... .######. .#.##.#. .######. ..####.. ######## #.####.# ..#..#..", LICHT), ("KROON", "#..##..# #..##..# ##.##.## ######## ######## #.#..#.# ######## ........", GEEL), ("PADDEN", "..####.. .##..##. ##.##.## ######## #..##..# ...##... ..####.. ..####..", ROZE)]
    def begin(self): self.data.setdefault("nr", 0); self.data.setdefault("klaar", []); self.leg()
    def leg(self): n, p, k = self.P[self.data["nr"]]; self.o = [[c == "#" for c in r] for r in p.split()]; self.v = [[0] * 8 for _ in range(8)]; self.c = [0, 0]
    def cij(self, r): return [len(q) for q in "".join("#" if x else "." for x in r).split(".") if q] or [0]
    def goed(self): return all(self.cij([x == 1 for x in self.v[i]]) == self.cij(self.o[i]) and self.cij([r[i] == 1 for r in self.v]) == self.cij([r[i] for r in self.o]) for i in range(8))
    def stap(self, dt, nieuw):
        for k in nieuw:
            self.loop(k, self.c, 8, 8); x, y = self.c
            if k == "a": self.v[y][x] = 0 if self.v[y][x] == 1 else 1; self.piep(400, .05, "sinus")
            if k == "b": self.v[y][x] = 0 if self.v[y][x] == 2 else 2; self.piep(250, .05, "sinus")
            if k in "lr": self.data["nr"] = (self.data["nr"] + (1 if k == "r" else -1)) % 12; self.leg(); return
            if k == "a" and self.goed(): n = self.data["nr"]; self.data["klaar"] = sorted(set(self.data["klaar"]) | {n}); self.data["nr"] = (n + 1) % 12; self.score = None; self.laatst = n; self.boem(200, 140, self.P[n][2], 60); return self.af(self.P[n][0] + "!", True)
    def teken(self, d):
        d.vul((36, 44, 54)); T = 20; ox, oy = 110, 70; k = self.P[self.data["nr"]][2] if self.modus != "af" else self.P[self.laatst][2]
        for i in range(8):
            r, s = self.cij(self.o[i]), self.cij([q[i] for q in self.o]); kr, ks = self.cij([x == 1 for x in self.v[i]]) == r, self.cij([q[i] == 1 for q in self.v]) == s
            d.tekst("  ".join(map(str, r)), ox - 6, oy + i * T + 2, 12, GRIJS if kr else WIT, lijn="rechts"); [d.mid(str(n), oy - 16 - (len(s) - 1 - j) * 14, 12, GRIJS if ks else WIT, x=ox + i * T + 10) for j, n in enumerate(s)]
            for j in range(8): X, Y = ox + j * T, oy + i * T; q = self.v[i][j]; d.blok(X, Y, T - 1, T - 1, k if q == 1 else (70, 82, 98)); (d.lijn(X + 5, Y + 5, X + 13, Y + 13, GRIJS, 2), d.lijn(X + 13, Y + 5, X + 5, Y + 13, GRIJS, 2)) if q == 2 else 0
        d.blok(ox + 4 * T - 1, oy, 1, 160, WIT); d.blok(ox, oy + 4 * T - 1, 160, 1, WIT); d.rand(ox + self.c[0] * T - 2, oy + self.c[1] * T - 2, T + 3, T + 3, GEEL, 3); self.teken_vonken(d); self.kop(d, f"Plaatje {self.data['nr'] + 1}/12", f"{len(self.data['klaar'])} klaar")


start(App, id='hokjesplaat', naam='HOKJESPLAAT', kleur=(80, 100, 120), uitleg='De cijfers vertellen hoeveel hokjes op rij gekleurd zijn. Kleur ze goed en er komt een plaatje uit. Twaalf eigen plaatjes.', knop='A = kleuren, B = kruisje, L/R = plaatje')
