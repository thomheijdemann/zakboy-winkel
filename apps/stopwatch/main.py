"""STOPWATCH: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False
    def begin(self): self.s, self.v, self.r = None, 0.0, []
    def t(self): return self.v + (time.monotonic() - self.s if self.s else 0)
    def stap(self, dt, nieuw):
        for k in nieuw:
            if k == "a": self.v = self.t(); self.s = None if self.s else time.monotonic(); self.piep(800, .05)
            if k == "x" and self.s and len(self.r) < 99: self.r.append(self.t()); self.piep(1000, .05)
            if k == "y" and not self.s: self.v, self.r = 0.0, []
    def f(self, t): return f"{int(t // 60)}:{int(t % 60):02}.{int(t * 100 % 100):02}"
    def teken(self, d):
        self.balk(d, None, "A start/stop   X ronde   Y op nul   B weg"); t = self.t(); d.rond(76, 124, 62, LICHT); d.rond(76, 124, 56, WIT); d.blok(70, 52, 12, 12, LICHT); [d.lijn(76 + math.sin(i * .5236) * 48, 124 - math.cos(i * .5236) * 48, 76 + math.sin(i * .5236) * 54, 124 - math.cos(i * .5236) * 54, ZWART, 2) for i in range(12)]; a = t % 60 / 60 * 6.283; d.lijn(76, 124, 76 + math.sin(a) * 46, 124 - math.cos(a) * 46, ROOD, 3); d.rond(76, 124, 4, ZWART); d.tekst(self.f(t), 306, 40, 26, GROEN if self.s else WIT, True, "rechts"); v = [b - a for a, b in zip([0] + self.r, self.r)]
        for i in range(max(0, len(v) - 6), len(v)): y = 78 + (i - max(0, len(v) - 6)) * 22; k = GROEN if len(v) > 1 and v[i] == min(v) else ROOD if len(v) > 2 and v[i] == max(v) else WIT; d.tekst(f"Ronde {i + 1}", 162, y, 12, GRIJS); d.tekst(self.f(v[i]), 306, y, 12, k, lijn="rechts")


start(App, id='stopwatch', naam='STOPWATCH', kleur=(40, 150, 110), uitleg='Een nauwkeurige stopwatch met rondetijden. De snelste ronde wordt groen.', knop='A = start en stop, X = ronde, Y = op nul')
