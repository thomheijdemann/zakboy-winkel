"""RAAD EN RED: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    W = {"Dieren": "olifant giraffe schildpad vlinder krokodil papegaai dolfijn eekhoorn pinguin kangoeroe nijlpaard spin wesp egel zebra hamster konijn walvis uil sprinkhaan", "Eten": "pannenkoek spaghetti tomaat boterham aardbei komkommer appelmoes chocolade frikandel kroket yoghurt pindakaas hagelslag watermeloen broccoli wafel", "In huis": "koelkast wasmachine bank lamp tafel trap gordijn kussen televisie stofzuiger badkamer sleutel spiegel zolder deurbel", "Onderweg": "vliegtuig fiets trein helikopter vrachtwagen brommer rotonde zeilboot metro stoplicht snelweg tractor raket step skateboard", "Computer": "toetsenbord muis scherm robot printer wachtwoord internet spelletje batterij geheugen luidspreker"}
    AB = "abcdefghijklmnopqrstuvwxyz"
    def begin(self): self.n, self.leven = 0, 6; self.nieuw_()
    def nieuw_(self): self.soort = kies(list(self.W)); self.w = kies([w for w in self.W[self.soort].split() if w != getattr(self, "w", "")]); self.g, self.c, self.t = set(), [0, 0], 0; self.n += 1
    def stap(self, dt, nieuw):
        self.t += dt
        if set(self.w) <= self.g:
            if self.t > 1.3: self.nieuw_()
            return
        for k in nieuw:
            self.loop(k, self.c, 9, 3)
            if k == "a":
                i = self.c[1] * 9 + self.c[0]
                if i > 25 or self.AB[i] in self.g: continue
                l = self.AB[i]; self.g.add(l)
                if l in self.w:
                    self.piep(600, .1, "sinus", 900)
                    if set(self.w) <= self.g: self.score += 10 + len(self.w); self.leven = min(6, self.leven + 1); self.t = 0; self.boem(230, 90, GROEN, 30); return
                else:
                    self.leven -= 1; self.piep(200, .2, naar=90)
                    if self.leven <= 0: return self.af(self.w.upper())
    def teken(self, d):
        d.vul((30, 44, 44)); d.mid(self.soort, 24, 12, GEEL, x=220); T = min(20, 214 / len(self.w)); x0 = 210 - len(self.w) * T / 2
        for i, l in enumerate(self.w): X = x0 + i * T; d.blok(X + 1, 88, T - 2, 3, LICHT); d.mid(l.upper(), 66, 15 if T > 15 else 12, x=X + T / 2) if l in self.g or self.modus == "af" else 0
        k = GROEN if self.leven > 3 else ORANJE if self.leven > 1 else ROOD; y = 40 + math.sin(self.t * 3) * 2; d.blok(26, y, 50, 36, LICHT); d.blok(31, y + 6, 40, 20, ZWART); d.blok(37, y + 11, 8, 8 if self.leven > 1 else 3, k); d.blok(57, y + 11, 8, 8 if self.leven > 1 else 3, k); d.blok(49, y - 8, 3, 8, GRIJS); d.rond(50, y - 9, 4, k); d.blok(30, y + 40, 42, 40, GRIJS); d.rand(37, y + 46, 28, 28, ZWART, 2); [d.blok(40, y + 70 - i * 4, 22, 3, k) for i in range(self.leven)]; d.blok(18, y + 44, 9, 24, LICHT); d.blok(75, y + 44, 9, 24, LICHT)
        for i in range(27):
            X, Y = 18 + i % 9 * 32, 134 + i // 9 * 29; op = [i % 9, i // 9] == self.c
            if i < 26: l = self.AB[i]; d.blok(X, Y, 28, 26, WIT if op else DONKER if l not in self.g else GROEN if l in self.w else (30, 34, 40)); d.mid(l.upper(), Y + 4, 14, ZWART if op else WIT if l not in self.g or l in self.w else GRIJS, x=X + 14)
            elif op: d.rand(X, Y, 28, 26, GRIJS)
        self.teken_vonken(d); self.kop(d, self.score, f"Batterij {self.leven}/6", f"Woord {self.n}")


start(App, id='robotraad', naam='RAAD EN RED', kleur=(80, 130, 110), uitleg='Raad het woord, letter voor letter. Bij elke fout verliest robot Bliek een stuk batterij. Houd hem aan!', knop='Pijltjes = letter, A = raden')
