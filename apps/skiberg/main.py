"""SKIBERG: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    def begin(self): self.x, self.y, self.h, self.ob, self.volg, self.v, self.law, self.rij, self.sp, self.sneeuw = 160.0, 0.0, 0.0, [], 220, 80.0, -260.0, 0, [], [[rnd() * 320, rnd() * 240] for _ in range(30)]; self.px = 160
    def stap(self, dt, nieuw):
        self.h += (self.dx * .95 - self.h) * min(1, dt * 5); top = (150 + self.y / 90) * (1.3 if "neer" in self.vast else 1) * (1 - abs(self.h) * .3); self.v += (top - self.v) * min(1, dt * 1.6); self.x = klem(self.x + math.sin(self.h) * self.v * 1.2 * dt, 10, 310); self.y += math.cos(self.h) * self.v * dt; self.sp = [(self.x, self.y)] + self.sp[:45]
        while self.volg < self.y + 260:
            self.px = klem(self.px + random.randint(-95, 95), 60, 260); self.ob.append([self.px, self.volg, "p", 0]); self.ob += [[x, self.volg + random.randint(18, 74), kies("bbbr"), 0] for x in (random.randint(8, 312) for _ in range(3 + int(self.y // 4000))) if abs(x - self.px) > 34]; self.volg += 92
        for o in self.ob:
            if o[2] == "p":
                if not o[3] and self.y >= o[1]:
                    o[3] = 1 if abs(self.x - o[0]) < 25 else 2
                    if o[3] == 1: self.rij += 1; self.score += min(10, self.rij); self.piep(500 + min(12, self.rij) * 50, .1, "sinus")
                    else: self.rij = 0; self.law += 70; self.piep(200, .2)
            elif raakt(o[0], o[1], self.x, self.y, 10) and not o[3]: o[3] = 1; self.v = 12; self.law += 75; self.rij = 0; self.boem(self.x, self.y, WIT, 25); self.piep(120, .3, "ruis")
        self.ob = [o for o in self.ob if o[1] > self.y - 110]; self.law = max(self.law + (118 + self.y / 95) * dt, self.y - 330)
        if self.law > self.y - 8: self.af("LAWINE!")
    def teken(self, d):
        d.vul((236, 242, 250)); c = self.y - 90
        for i in range(1, len(self.sp)): (a, b), (e, f) = self.sp[i - 1], self.sp[i]; d.lijn(a - 3, b - c, e - 3, f - c, (190, 206, 226)); d.lijn(a + 3, b - c, e + 3, f - c, (190, 206, 226))
        for s in self.sneeuw: s[1] -= self.v * .012; s[1] %= 240; d.blok(s[0], s[1], 2, 2, (200, 214, 232))
        for x, y, s, st in sorted(self.ob, key=lambda o: o[1]):
            y -= c
            if s == "p":
                for q in (-26, 26): k = GROEN if st == 1 else GRIJS if st == 2 else (ROOD if q < 0 else BLAUW); d.blok(x + q - 1, y - 18, 3, 18, DONKER); d.blok(x + q + (2 if q < 0 else -11), y - 18, 10, 8, k)
            elif s == "b": d.blok(x - 2, y - 2, 4, 6, BRUIN); [d.vorm([(x - 11 + i * 2, y - 2 - i * 7), (x + 11 - i * 2, y - 2 - i * 7), (x, y - 14 - i * 7)], (46, 116, 80)) for i in range(3)]; d.vorm([(x - 3, y - 24), (x + 3, y - 24), (x, y - 29)], WIT)
            else: d.vorm([(x - 9, y + 3), (x - 5, y - 6), (x + 4, y - 7), (x + 9, y + 3)], GRIJS)
        x, h = self.x, self.h * 7; d.lijn(x - 3 - h, 82, x - 3 + h, 98, ROOD, 2); d.lijn(x + 3 - h, 82, x + 3 + h, 98, ROOD, 2); d.blok(x - 4, 76, 9, 13, BLAUW); d.rond(x, 72, 5, ORANJE); d.lijn(x - 5, 80, x - 11 - h * .4, 92, DONKER); d.lijn(x + 5, 80, x + 11 - h * .4, 92, DONKER)
        l = self.law - c
        if l > -20: d.blok(0, 0, 320, max(0, l), WIT); [d.rond(i * 22, l + math.sin(i * 2 + self.y * .05) * 6, 14, (214, 226, 240)) for i in range(16)]
        self.teken_vonken(d, 0, c) if False else [d.blok(v[0], v[1] - c, 3, 3, (170, 190, 215)) for v in self.vonken]; self.kop(d, self.score, f"{int(self.y / 10)} m", f"{self.rij} op rij" if self.rij > 2 else ""); a = klem((self.y - self.law) / 330, 0, 1); d.blok(310, 22, 6, 100, LICHT); d.blok(310, 22 + 100 * (1 - a), 6, 100 * a, ROOD if a < .35 else GROEN)


start(App, id='skiberg', naam='SKIBERG', kleur=(120, 170, 210), uitleg='Ski de berg af, tussen de poortjes door. Mis er geen, ontwijk de bomen en vlucht voor de lawine!', knop='Links/rechts = sturen, neer = sneller')
