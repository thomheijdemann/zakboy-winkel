"""ENGELS KAARTJES: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    score = None; standen = ("Nederlands naar Engels", "Engels naar Nederlands")
    W = [q.split("=") for q in "hond=dog|kat=cat|huis=house|boom=tree|water=water|brood=bread|kaas=cheese|melk=milk|appel=apple|fiets=bicycle|auto=car|school=school|vriend=friend|broer=brother|zus=sister|vader=father|moeder=mother|dag=day|nacht=night|zon=sun|maan=moon|ster=star|regen=rain|sneeuw=snow|wind=wind|groot=big|klein=small|snel=fast|langzaam=slow|warm=warm|koud=cold|nieuw=new|oud=old|mooi=beautiful|lelijk=ugly|blij=happy|verdrietig=sad|boos=angry|moe=tired|rennen=to run|lopen=to walk|springen=to jump|zwemmen=to swim|vliegen=to fly|eten=to eat|drinken=to drink|slapen=to sleep|lezen=to read|schrijven=to write|praten=to talk|luisteren=to listen|kopen=to buy|geven=to give|spelen=to play|winnen=to win|verliezen=to lose|bouwen=to build|breken=to break|deur=door|raam=window|stoel=chair|tafel=table|bed=bed|sleutel=key|zwaard=sword|schild=shield|ridder=knight|draak=dragon|kasteel=castle|bos=forest|berg=mountain|rivier=river|zee=sea|eiland=island|vogel=bird|vis=fish|paard=horse|koe=cow|varken=pig|konijn=rabbit|spin=spider|hoofd=head|hand=hand|voet=foot|oog=eye|oor=ear|mond=mouth|links=left|rechts=right|boven=above|onder=under|morgen=tomorrow|gisteren=yesterday|altijd=always|nooit=never|misschien=maybe|omdat=because|geheim=secret|gevaar=danger|schat=treasure|sterk=strong|zwak=weak".split("|") for q in [q] if q.split("=")[0] != q.split("=")[1]]
    def begin(self): self.data.setdefault("b", {}); self.nr, self.goed, self.uit, self.t = 0, 0, None, 0; self.score = 0; self.nieuw_()
    def nieuw_(self):
        b = self.data["b"]; w = [[16, 9, 5, 2, 1][b.get(q[0], 0)] if q[0] in b else 5 for q in self.W]; self.q = random.choices(self.W, w)[0]; e = 1 - self.stand; self.vr = self.q[1 - e]; self.an = self.q[e]; f = [q[e] for q in self.W if q != self.q and q[e] != self.an]; g = [x for x in f if x.startswith("to ") == self.an.startswith("to ")] if e else f; self.k = random.sample(g, 3) + [self.an]; random.shuffle(self.k); self.uit = None; self.nr += 1
    def stap(self, dt, nieuw):
        self.t += dt
        if self.uit is not None:
            if self.t > (.8 if self.k[self.uit] == self.an else 2.2):
                if self.nr >= 20: self.score = self.goed; return self.af(f"{self.goed} VAN 20 GOED", self.goed > 14)
                self.nieuw_()
            return
        for k in nieuw:
            if k in RICHT: i = ["op", "links", "rechts", "neer"].index(k); g = self.k[i] == self.an; self.uit, self.t = i, 0; b = self.data["b"]; b[self.q[0]] = min(4, b.get(self.q[0], 0) + 1) if g else 0; self.goed += g; self.piep(600 if g else 180, .2, "sinus", 1000 if g else 90); return
    def teken(self, d):
        d.vul((36, 50, 80)); d.blok(64, 34, 200, 70, (200, 206, 220)); d.blok(60, 30, 200, 70, WIT); d.blok(60, 30, 200, 8, ORANJE if self.stand == 0 else ROOD); d.mid(self.vr, 54, 22, ZWART)
        for i, (x, y) in enumerate(((160, 112), (82, 142), (238, 142), (160, 172))): n = self.k[i]; k = GROEN if self.uit is not None and n == self.an else ROOD if self.uit == i else DONKER; d.blok(x - 72, y, 144, 26, k); d.mid(n, y + 5, 13, x=x)
        b = list(self.data["b"].values())
        for i in range(5): n = b.count(i); d.blok(14 + i * 60, 210, 54, 22, meng(ROOD, GROEN, i / 4)); d.mid(f"{n}", 213, 12, x=41 + i * 60)
        self.kop(d, f"Kaart {self.nr}/20", f"{self.goed} goed")


start(App, id='engels', naam='ENGELS KAARTJES', kleur=(50, 100, 170), uitleg='Leer Engelse woorden met kaartjes. Wat je fout hebt komt vanzelf vaker terug, en je kaartjes klimmen in vijf bakjes.', knop='Pijltje = antwoord kiezen')
