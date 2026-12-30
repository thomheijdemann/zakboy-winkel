"""SCHUIFBEELD: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    laag, eenheid, standen = True, " zetten", ("3 x 3", "4 x 4")
    def begin(self):
        self.n = 3 + self.stand; n = self.n; self.b = list(range(n * n)); self.z = 0; self.pl = random.randrange(4); self.p = None; g = n * n - 1; vor = -1
        for _ in range(60 * n * n):
            o = [g + a for a, ok in ((1, g % n < n - 1), (-1, g % n), (n, g < n * n - n), (-n, g >= n)) if ok and g + a != vor]; q = kies(o); self.b[g], self.b[q] = self.b[q], self.b[g]; vor, g = g, q
        self.kl = list(range(n * n))
    def plaat(self, d, X, Y, x0, y0, m):
        s = pygame.Surface((int(200 * d.f), int(200 * d.f))); e = D(s); e.f = d.f; e.ox = e.oy = 0; p = self.pl
        if p == 0: e.blok(0, 0, 200, 200, (120, 190, 240)); e.rond(150, 45, 24, GEEL); e.vorm([(0, 150), (60, 50), (120, 150)], (120, 110, 130)); e.vorm([(42, 80), (60, 50), (79, 82)], WIT); e.vorm([(70, 150), (140, 80), (200, 150)], (96, 90, 112)); e.blok(0, 145, 200, 55, (90, 170, 90)); e.blok(30, 130, 34, 34, ROOD); e.vorm([(24, 130), (70, 130), (47, 108)], BRUIN); e.blok(42, 146, 10, 18, WIT); e.blok(130, 140, 8, 30, BRUIN); e.rond(134, 130, 18, (50, 130, 70))
        if p == 1: e.blok(0, 0, 200, 200, (20, 20, 50)); [e.blok(i * 47 % 200, i * 31 % 200, 2, 2, WIT) for i in range(50)]; e.rond(60, 60, 36, ORANJE); e.lijn(10, 78, 110, 42, GEEL, 5); e.rond(150, 140, 26, CYAAN); e.rond(142, 134, 8, BLAUW); e.vorm([(100, 90), (116, 130), (100, 122), (84, 130)], LICHT); e.vorm([(94, 126), (106, 126), (100, 146)], ROOD)
        if p == 2: e.blok(0, 0, 200, 200, (30, 120, 160)); e.blok(0, 170, 200, 30, (220, 190, 130)); [e.blok(20 + i * 40, 120 + i * 17 % 30, 8, 70, (40, 150, 90)) for i in range(5)]; e.rond(105, 85, 42, ORANJE); e.vorm([(140, 85), (185, 50), (185, 120)], ORANJE); e.blok(86, 45, 12, 80, WIT); e.blok(114, 46, 12, 78, WIT); e.rond(76, 74, 7, WIT); e.rond(75, 74, 3, ZWART); e.rond(40, 50, 6, WIT, 2); e.rond(30, 28, 9, WIT, 2)
        if p == 3: e.blok(0, 0, 200, 200, (240, 200, 210)); e.vorm([(50, 70), (56, 24), (90, 56)], GRIJS); e.vorm([(150, 70), (144, 24), (110, 56)], GRIJS); e.rond(100, 100, 58, GRIJS); e.rond(78, 90, 11, GROEN); e.rond(122, 90, 11, GROEN); e.blok(76, 82, 5, 17, ZWART); e.blok(120, 82, 5, 17, ZWART); e.vorm([(93, 110), (107, 110), (100, 118)], ROZE); [e.lijn(100 + s * 14, 116 + i * 5, 100 + s * 62, 108 + i * 12, WIT, 2) for s in (-1, 1) for i in range(3)]; e.blok(70, 160, 60, 40, GRIJS); e.blok(66, 154, 68, 9, ROOD); e.rond(100, 164, 7, GEEL)
        self.p = s
    def stap(self, dt, nieuw):
        n = self.n
        for k in nieuw:
            if k == "x": self.pl = (self.pl + 1) % 4; self.p = None
            if k in RICHT:
                g = self.b.index(n * n - 1); x, y = g % n - RICHT[k][0], g // n - RICHT[k][1]
                if 0 <= x < n and 0 <= y < n:
                    q = y * n + x; self.b[g], self.b[q] = self.b[q], self.b[g]; self.z += 1; self.piep(200, .05, "ruis")
                    if self.b == self.kl: self.score = self.z; return self.af("HET KLOPT WEER", True)
    def teken(self, d):
        if not self.p or self.p.get_width() != int(200 * d.f): self.plaat(d, 0, 0, 0, 0, 0)
        d.vul((36, 50, 56)); n = self.n; m = 200 / n; f = d.f; heel = "a" in self.vast or self.modus == "af"
        for i, s in enumerate(self.kl if heel else self.b):
            if s == n * n - 1 and not heel: continue
            x, y = i % n, i // n; d.s.blit(self.p, d.p(60 + x * m, 26 + y * m), (round(s % n * m * f), round(s // n * m * f), round(m * f) - (0 if heel else 2 * f), round(m * f) - (0 if heel else 2 * f)))
        self.kop(d, "Plaatje " + str(self.pl + 1), f"{self.z} zetten")


start(App, id='schuifbeeld', naam='SCHUIFBEELD', kleur=(70, 140, 150), uitleg='Schuif de stukken tot het plaatje weer klopt. Vier eigen plaatjes, in 3x3 of 4x4.', knop='Pijltjes = schuiven, A vasthouden = voorbeeld, X = ander plaatje')
