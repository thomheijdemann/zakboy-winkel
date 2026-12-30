"""BOTER KAAS X: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    score = None; standen = ("Tegen de case", "Met z'n tweeen")
    def begin(self): self.z, self.c, self.nu, self.w, self.t = [[], []], [1, 1], 0, 0, 0; self.score = None; self.data.setdefault("w", [0, 0])
    W = [{0, 1, 2}, {3, 4, 5}, {6, 7, 8}, {0, 3, 6}, {1, 4, 7}, {2, 5, 8}, {0, 4, 8}, {2, 4, 6}]
    def doe(self, z, s, p): n = [z[0][:], z[1][:]]; n[s] = (n[s] + [p])[-3:]; return n
    def zoek(self, z, s, n):
        if set(z[1 - s]) in self.W: return -10 - n
        if n == 0: return rnd() - .5
        return max(-self.zoek(self.doe(z, s, p), 1 - s, n - 1) for p in range(9) if p not in z[0] and p not in z[1])
    def stap(self, dt, nieuw):
        self.t += dt; p = None
        if self.nu == 1 and self.stand == 0:
            self.w += dt
            if self.w > .6: v = [p for p in range(9) if p not in self.z[0] and p not in self.z[1]]; p = max(v, key=lambda p: -self.zoek(self.doe(self.z, 1, p), 0, 3)) if rnd() < .85 else kies(v)
        else:
            for k in nieuw:
                self.loop(k, self.c, 3, 3); q = self.c[1] * 3 + self.c[0]
                if k == "a" and q not in self.z[0] and q not in self.z[1]: p = q; break
        if p is not None:
            s = self.nu; self.z = self.doe(self.z, s, p); self.piep(400 if s == 0 else 280, .1, "snaar"); self.nu, self.w = 1 - s, 0
            if set(self.z[s]) in self.W: self.data["w"][s] += 1; self.af(("JIJ WINT!" if s == 0 else "DE CASE WINT") if self.stand == 0 else ["BOTER", "KAAS"][s] + " WINT", s == 0 or self.stand == 1)
    def teken(self, d):
        d.vul((70, 50, 40)); T = 64; ox, oy = 64, 32
        for i in range(9):
            X, Y = ox + i % 3 * T, oy + i // 3 * T; d.blok(X + 2, Y + 2, T - 4, T - 4, (236, 214, 180)); cx, cy = X + T / 2, Y + T / 2
            for s in (0, 1):
                if i in self.z[s]:
                    oud = len(self.z[s]) == 3 and self.z[s][0] == i and self.nu == s and self.modus == "spel"; f = .55 if oud else 0; g = (236, 214, 180)
                    if s == 0: k = meng(BLAUW, g, f); d.lijn(cx - 16, cy - 16, cx + 16, cy + 16, k, 8); d.lijn(cx + 16, cy - 16, cx - 16, cy + 16, k, 8)
                    else: k = meng(ORANJE, g, f); d.vorm([(cx - 20, cy + 14), (cx + 20, cy + 14), (cx + 20, cy - 4), (cx - 6, cy - 18), (cx - 20, cy - 2)], k); [d.rond(cx + a, cy + b, 3.5, meng(k, ZWART, .25)) for a, b in ((-8, 6), (6, -2), (12, 8))]
            if [i % 3, i // 3] == self.c and (self.nu == 0 or self.stand): d.rand(X, Y, T, T, ROOD, 3)
        self.kop(d, f"Jij {self.data['w'][0]}" if self.stand == 0 else "", f"Case {self.data['w'][1]}" if self.stand == 0 else "", ["Kruis is", "Kaas is"][self.nu]); d.mid("Lichte stukken gaan zo weg", 227, 9, LICHT)


start(App, id='boterkaas', naam='BOTER KAAS X', kleur=(230, 150, 60), uitleg='Boter, kaas en eieren met een draai: je hebt er maar drie. Zet je een vierde, dan verdwijnt je oudste! Gelijkspel bestaat niet.', knop='Pijltjes = kiezen, A = zetten')
