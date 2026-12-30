"""PIXELTENNIS: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    standen = ("Makkelijk", "Gewoon", "Lastig")
    def begin(self): self.y, self.c, self.p, self.q, self.sm = 128.0, 128.0, 0, 0, 0; self.serve(1)
    def serve(self, k): self.bx, self.by, self.vx, self.vy, self.w, self.sp = 160.0, 128.0, 150 * k, (rnd() - .5) * 120, .8, []
    def stap(self, dt, nieuw):
        self.y = klem(self.y + self.dy * 175 * dt, 42, 216); self.sm -= dt
        if "a" in nieuw and self.sm < -.3: self.sm = .25
        s = [82, 118, 160][self.stand]; doel = self.by if self.vx > 0 else 128; self.c += klem(doel + math.sin(self.bx * .03) * 12 - self.c, -s * dt, s * dt); self.w -= dt
        if self.w > 0: return
        self.sp = [(self.bx, self.by)] + self.sp[:6]; self.bx += self.vx * dt; self.by += self.vy * dt
        if self.by < 26 or self.by > 232: self.by = klem(self.by, 26, 232); self.vy *= -1; self.piep(300, .04)
        for x, y, k in ((22, self.y, 1), (298, self.c, -1)):
            if abs(self.bx - x) < 9 and abs(self.by - y) < 26 and self.vx * k < 0:
                v = min(370, abs(self.vx) * 1.06); v = v * 1.35 if k > 0 and self.sm > 0 else v; self.vx = v * k; self.vy = (self.by - y) * 8.5 + self.vy * .2; self.piep(500 if k > 0 else 400, .07); self.boem(self.bx, self.by, WIT, 5)
        if self.bx < -8 or self.bx > 328:
            ik = self.bx > 160; self.p += ik; self.q += not ik; self.piep(700 if ik else 180, .3, "sinus"); self.serve(-1 if ik else 1); self.score = self.p
            if max(self.p, self.q) >= 7: self.score = max(0, (self.p - self.q) * 10 * (self.stand + 1)); self.af(f"{self.p} - {self.q}", self.p > self.q)
    def teken(self, d):
        d.vul((40, 90, 150)); d.rand(8, 20, 304, 216, WIT, 2); [d.blok(159, 24 + i * 16, 2, 9, WIT) for i in range(13)]; d.tekst(str(self.p), 120, 26, 30, (120, 170, 220), True, "midden"); d.tekst(str(self.q), 200, 26, 30, (120, 170, 220), True, "midden")
        d.blok(16, self.y - 20, 8, 40, GEEL if self.sm > 0 else GROEN); d.blok(296, self.c - 20, 8, 40, ROOD); [d.rond(x, y, max(1, 5 - i * .7), meng(GEEL, (40, 90, 150), i / 7)) for i, (x, y) in enumerate(self.sp)]; d.rond(self.bx, self.by, 6, GEEL); self.teken_vonken(d)


start(App, id='tennis', naam='PIXELTENNIS', kleur=(60, 110, 190), uitleg='Sla de bal langs de ander. Raak hem met de rand voor een scherpe hoek. Wie het eerst 7 heeft wint.', knop='Op/neer = lopen, A = harde klap')
