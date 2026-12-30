"""Winkel, Apps en Zoeken. De lijst en het halen: winkel.py, de plaatjes: platen.py."""
import os
import threading

import winkel
from basis import B, HULP_Y, KANT, KLEUR, Lijst, Bericht, RAND, SYSTEMEN, Scherm, Ui, Vraag, donker, groep_van, op, zoek_muziek
from s_spellen import Spellen, ding_van

GROOT = 15_000_000                          # zo grote apps haal je los, niet met "Haal alle"
_winkel = None                              # de Winkel van de schil (koppel); plaatje_app wordt ook zonder os geroepen


def koppel(os_):
    """Een keer bij het starten: een plaatje dat binnenkomt terwijl je ernaar kijkt, moet meteen op het scherm."""
    global _winkel
    _winkel = os_.winkel

    def klaar():
        if getattr(os_, "u", None):
            os_.vergeet_platen()
            os_.u.vers += 1

    def gewijzigd():
        if getattr(os_, "u", None):
            os_.u.vers += 1
    os_.winkel.platen.klaar = klaar
    os_.winkel.gewijzigd = gewijzigd
    os_.winkel.platen.bezet = lambda: bool(getattr(os_, "app", None))      # tijdens een spel niets halen


def stil_verversen(os_):
    """Een keer per keer dat de case aan staat, zodra er wifi is: de lijst en de plaatjes van wat je hebt. Zie zakboy._net_lus."""
    if not os_.net or getattr(os_.winkel, "vers", False):
        return
    try:
        os_.winkel.ververs()
        os_.winkel.vers = True
        os_.winkel.platen.vul([os_.winkel.nieuwste(a) for a in list(os_.winkel.heb.values())])
    except Exception as fout:                # geeft niet: dan doet de winkel het als je hem opent
        print("winkel:", repr(fout), flush=True)


def plaatje_app(a):
    """Het plaatje van een app, zoals ui.py het wil. Haalt zelf niets op: dat doet platen.py, en dan wordt er opnieuw getekend."""
    if _winkel:
        pad, onderweg = _winkel.platen.pad(_winkel.nieuwste(a))
        if pad:
            return dict(naam=a["naam"], pad=pad)
        if onderweg:                         # nog even: voor alle apps hetzelfde rustige vlak
            return dict(naam="?", figuur="halen", kleur=(62, 66, 82), kaal=True)
    return dict(naam=a["naam"])


def maat_tekst(maat):
    return "" if not maat else f"{max(1, maat // 1024)} kB" if maat < 1e6 else f"{maat / 1e6:.1f} MB".replace(".", ",") if maat < 1e7 else f"{round(maat / 1e6)} MB"


class SoortLijst(Lijst):
    """Een lijst met een strook soorten erboven: links en rechts = de volgende soort."""
    top, zie, soort, soorten = 108, 7, "Alles", ("Alles",)

    def zet_soorten(self, apps, extra=()):
        self.soorten = ["Alles", *extra] + sorted({groep_van(a) for a in apps})
        if self.soort not in self.soorten:
            self.soort = "Alles"

    def blader(self, k):
        s = self.soorten
        self.soort = s[(s.index(self.soort) + (1 if k == "rechts" else -1)) % len(s)]
        self.n, self.van, self.rijen = 0, 0, self.maak()

    def boven(self, u, k):
        if not self.rijen:
            return
        s, i, y, h = self.soorten, self.soorten.index(self.soort), 62, 36
        u.blok(0, y, B, h, donker(k, 0.34))
        maten = [u.breedte(t, 20, True) + 28 for t in s]
        plek, totaal = sum(maten[:i]) + maten[i] / 2, sum(maten)
        x = RAND if totaal <= B - 2 * RAND else RAND - max(0, min(totaal - (B - 2 * RAND), plek - B / 2))      # de gekozen soort in het midden
        for t, b in zip(s, maten):
            if x + b > 0 and x < B:
                aan = t == self.soort
                if aan:
                    u.blok(x, y, b, h, Ui.accent)
                u.tekst(t, x + b / 2, y, 20, op(Ui.accent) if aan else op(k), True, "midden", hoog=h)
            x += b


class Apps(SoortLijst):
    """Wat je uit de winkel hebt."""
    titel, kleur, leeg_icoon = "Apps", KLEUR["apps"], "apps"
    leeg = "Nog geen apps\nIn de winkel staan er heel veel. Ze zijn gratis."

    def __init__(self, os_):
        super().__init__(os_)
        self.aantal = len(os_.winkel.heb)

    @property
    def hulp(self):
        if not self.rijen:
            return [("a", "Naar de winkel"), ("b", "Terug")]
        return [("a", "Open"), ("y", "Ster weg" if self.icoon(self.rij) else "Ster"), ("x", "Weg"), ("<>", "Soort"), ("b", "Terug")]

    def maak(self):
        a = self.os.winkel.apps()
        self.zet_soorten(a)
        return self.fav_eerst([(q["naam"], q) for q in a if self.soort in ("Alles", groep_van(q))])

    def sleutel(self, rij):
        return "app:" + rij[1]["id"]

    def kant(self, rij):
        return dict(plaat=plaatje_app(rij[1]), kop=rij[0], tekst=rij[1].get("uitleg", ""))

    def tik(self, dt, knoppen):
        if self.aantal != len(self.os.winkel.heb):         # iets gehaald of weggegooid
            self.rijen, self.aantal = self.maak(), len(self.os.winkel.heb)
        super().tik(dt, knoppen)

    def toets(self, k):
        if not self.rijen:
            return self.os.open("winkel") if k in ("a", "start") else super().toets(k)
        if k == "x":
            weggooien(self.os, self.rij[1])
        elif k == "y":
            self.ster()
        elif k in ("links", "rechts"):
            self.blader(k)
        else:
            super().toets(k)

    def kies(self, rij):
        self.os.start_winkel_app(self.os.winkel.heb[rij[1]["id"]])


class Store(SoortLijst):
    titel, kleur, leeg_icoon = "Winkel", KLEUR["winkel"], "winkel"

    def __init__(self, os_):
        super().__init__(os_)
        self.oud = False                     # True = geen verbinding, dit is de lijst van de vorige keer
        self.laad()

    @property
    def hulp(self):
        if not self.rijen:
            return [("x", "" if self.wakker else "Nog een keer"), ("y", "Wifi" if self.oud and not self.wakker else ""), ("b", "Terug")]
        return [("a", "Bekijk" if self.rij[1] else "Bijwerken"), ("<>", "Soort"), ("y", "Bezig" if self.os.winkel.lopend() else "Haal alle"), ("x", "Vernieuw"), ("b", "Terug")]

    def maak(self):
        w = self.os.winkel
        nieuw = [a for a in w.lijst if a.get("nieuw") is True]
        self.zet_soorten(w.lijst, ["Nieuw"] if nieuw else [])
        kies = nieuw if self.soort == "Nieuw" else w.lijst if self.soort == "Alles" else [a for a in w.lijst if groep_van(a) == self.soort]
        r = sorted(((a["naam"], a) for a in kies), key=lambda r: (w.stand(r[1]) != "update", r[1].get("nieuw") is not True, r[0].lower()))
        n = len(w.updates())
        return [(f"{n} apps bijwerken", None)] + r if n > 1 and self.soort == "Alles" else r

    def laad(self):
        self.leeg, self.wakker = "Winkel openen...", True

        def werk():
            try:
                self.os.winkel.ververs()
                self.os.winkel.vers = True
                self.leeg, self.oud, m = "De winkel is nog leeg\nKom later nog eens kijken.", False, ""
            except Exception as fout:
                print("winkel:", fout, flush=True)
                self.leeg, self.oud = "Geen verbinding\nHeb je wifi? Druk op Y om te kijken.", True
                m = "Geen verbinding. Dit is de vorige lijst."
            self.ververst(m)
            if not self.oud:
                self.os.winkel.platen.vul([r[1] for r in self.rijen if r[1]] + self.os.winkel.lijst)
        threading.Thread(target=werk, daemon=True).start()

    def ververst(self, m=""):
        """Nieuwe lijst, maar je blijft staan op de app waar je stond."""
        r = self.rij
        rijen = self.maak()
        self.n = next((i for i, q in enumerate(rijen) if r and r[1] and q[1] and q[1]["id"] == r[1]["id"]), 0)
        self.rijen, self.wakker = rijen, False
        self.melding = m if rijen else ""

    def rechts_van(self, rij):
        if not rij[1]:
            return ""
        h = self.os.winkel.halen.get(rij[1]["id"])
        if h and h.loopt:
            return "Halen" if h.stand == "bezig" else "Wacht"
        s = self.os.winkel.stand(rij[1])
        return "Bijwerken" if s == "update" else "Heb je" if s == "heb" else "Nieuw" if rij[1].get("nieuw") is True else ""

    def icoon(self, rij):
        return None if rij[1] else "bijwerk"

    def kant(self, rij):
        if not rij[1]:
            return dict(plaat=dict(naam="Bijwerken", figuur="bijwerk", kleur=KLEUR["instellingen"]), kop="Alles bijwerken", tekst="In een keer. Je scores blijven staan.")
        return dict(plaat=plaatje_app(rij[1]), kop=rij[0], tekst=rij[1].get("uitleg", ""))

    def tik(self, dt, knoppen):
        super().tik(dt, knoppen)
        if self.os.stapel[-1] is self and not self.wakker and self.rijen and not self.rijen[0][1] and len(self.os.winkel.updates()) < 2:
            self.rijen = self.maak()         # alles is net bijgewerkt: de bovenste rij is klaar

    def toets(self, k):
        if k == "x" and not self.wakker:
            self.laad()
        elif k in ("links", "rechts") and self.rijen:
            self.blader(k)
        elif k == "y" and not self.rijen and self.oud and not self.wakker:
            from s_instel import Wifi
            self.os.duw(Wifi(self.os))
        elif k == "y" and self.os.winkel.lopend():
            hs = self.os.winkel.lopend()
            self.os.duw(HaalAlles(self.os, "Halen", [h.a for h in hs], hs=hs))
        elif k == "y" and self.rijen:
            wil = [r[1] for r in self.rijen if r[1] and self.os.winkel.stand(r[1]) != "heb"]
            nodig = [a for a in wil if not a.get("proef") and self.os.winkel.maat(a) <= GROOT]
            los = len(wil) - len(nodig)
            if nodig:
                self.os.duw(HaalAlles(self.os, self.soort, nodig, los))
            else:
                self.os.duw(Bericht(self.os, self.soort, "Deze zijn groot of nog een proef.\nHaal ze een voor een: kies er een en druk op A." if wil else "Je hebt ze allemaal al!", self.kleur, "info" if wil else "vink"))
        else:
            super().toets(k)

    def kies(self, rij):
        self.os.duw(AppScherm(self.os, rij[1]) if rij[1] else HaalAlles(self.os, "Bijwerken", self.os.winkel.updates(), 0, True))


class HaalAlles(Scherm):
    """Veel apps in een keer halen, een voor een. Stoppen kan altijd: wat er al is blijft. Het halen zelf doet winkel.py: home stopt het niet,
    en met Y in de winkel kom je hier weer terug (hs = wat er dan loopt)."""
    kleur = KLEUR["winkel"]

    def __init__(self, os_, soort, apps, los=0, bijwerken=False, hs=None):
        super().__init__(os_)
        self.titel, self.apps, self.los, self.bijwerken, self.hs = soort, apps, los, bijwerken, hs

    @property
    def stand(self):
        return "vraag" if self.hs is None else "bezig" if any(h.loopt for h in self.hs) else "klaar"

    @property
    def hulp(self):
        return {"vraag": [("a", "Bijwerken" if self.bijwerken else "Halen"), ("b", "Terug")], "bezig": [("b", "Stop")], "klaar": [("a", "Goed")]}[self.stand]

    @property
    def wakker(self):
        return self.stand == "bezig"

    def toets(self, k):
        stand = self.stand
        if k == "a" and stand == "vraag":
            self.hs = [self.os.winkel.vraag(a) for a in self.apps]
        elif k == "b" and stand == "bezig":
            self.os.winkel.stop(*(a["id"] for a in self.apps))
        elif k in ("a", "b") and stand != "bezig":
            self.os.terug()

    def teken(self, u):
        k, n, w, stand = self.balk(u), len(self.apps), self.os.winkel, self.stand
        naam = lambda n: f"{n} app" + ("" if n == 1 else "s")
        if stand == "vraag":
            t = f"Samen {maat_tekst(sum(w.maat(a) for a in self.apps))}." + (" Je scores blijven staan." if self.bijwerken else " Je kunt " + ("hem" if n == 1 else "ze los") + " weer weggooien.")
            if self.los:
                t += f"\n{naam(self.los)} haal je los: die " + ("is" if self.los == 1 else "zijn") + " groot of nog een proef."
            u.staat("bijwerk" if self.bijwerken else "halen", naam(n) + (" bijwerken?" if self.bijwerken else " halen?"), t, k)
        elif stand == "bezig":
            nu = next((h for h in self.hs if h.stand == "bezig"), None)
            a, i = (nu or next((h for h in self.hs if h.loopt), self.hs[-1])).a, sum(not h.loopt for h in self.hs)
            u.zet_plaat(dict(plaatje_app(a), kaal=True), RAND, 84, KANT)
            x = RAND + KANT + 28
            y = u.lap(a["naam"], x, 92, B - x - RAND, 30, op(k), 3, True) + 8
            u.lap(f"{min(i + 1, n)} van {n}\nZet de case niet uit.", x, y, B - x - RAND, 22, op(k), 3)
            u.bezig(x, 268, self.os.tel, k)
            u.voortgang(RAND, 372, B - 2 * RAND, (i + (nu.deel if nu else 0)) / n, k, 28)
        else:
            goed, mis = sum(w.stand(a) == "heb" for a in self.apps), [h.tekst.split("\n")[0] for h in self.hs if h.stand == "fout"]
            klaar = goed == n
            u.staat("vink" if klaar else "fout" if mis else "info", f"{goed} van {n} " + ("is klaar" if goed == 1 else "zijn klaar"),
                    "Je vindt ze bij Apps en Spellen." if klaar else f"Niet alles lukte. {mis[-1]}" if mis else "Gestopt. Wat er al is, blijft staan.", k)


def weggooien(os_, a, klaar=None):
    def doe():
        os_.winkel.weg(a)
        os_.vergeet_platen()
        if klaar:
            klaar()
    os_.duw(Vraag(os_, "Weggooien", f"{a['naam']} weggooien?\nJe kunt hem later gratis weer halen.", doe, ja_woord="Weg ermee", kleur=KLEUR["winkel"], icoon="weg"))


class AppScherm(Scherm):
    """Een app uit de winkel: groot plaatje, uitleg, halen, bijwerken, openen, weggooien."""
    kleur, PLAAT = KLEUR["winkel"], 320      # de plaatjes zijn 320 bij 320: zo staan ze er zonder schalen, dus scherp

    def __init__(self, os_, a):
        super().__init__(os_)
        self.a, self.titel, self.tekst = a, a["naam"], ""      # tekst = iets wat dit scherm zelf wil zeggen
        if self.h and not self.h.loopt and self.h.gezien:
            del os_.winkel.halen[a["id"]]

    @property
    def h(self):
        """Hoe het halen gaat, of ging (winkel.Haal). Dat staat in de winkel en niet hier: zo klopt het ook nog als je weg was."""
        return self.os.winkel.halen.get(self.a["id"])

    @property
    def deel(self):
        """Hoe ver het halen is (0 tot 1), of None als er niets gehaald wordt."""
        h = self.h
        return h.deel if h and h.loopt else None

    @property
    def melding(self):
        h = self.h
        if self.tekst or not h or h.loopt:
            return self.tekst
        if h.stand == "klaar":
            return "Klaar! Hij staat nu bij " + ("Spellen." if self.a["soort"] == "spel" else "Grote games." if self.a["id"] == self.os.stroom.motor_app else "Apps.")
        return "Gestopt. Er is niets veranderd." if h.stand == "gestopt" else h.tekst.replace("\n", " ")

    @property
    def wakker(self):
        return self.deel is not None

    @property
    def hulp(self):
        if self.deel is not None:
            return [("b", "Stop")]
        return {"nieuw": [("a", "Halen"), ("b", "Terug")], "update": [("a", "Bijwerken"), ("y", "Openen"), ("x", "Weggooien"), ("b", "Terug")],
                "heb": [("a", "Openen"), ("x", "Weggooien"), ("b", "Terug")]}[self.os.winkel.stand(self.a)]

    def toets(self, k):
        w = self.os.winkel
        if self.deel is not None:
            if k == "b":
                w.stop(self.a["id"])
            return
        stand = w.stand(self.a)
        if k == "x" and stand != "nieuw":
            weggooien(self.os, self.a, lambda: setattr(self, "tekst", "Weggegooid."))
        elif k == "a" and stand == "heb" or k == "y" and stand == "update":
            self.os.start_winkel_app(w.heb[self.a["id"]])
        elif k == "a":
            self.tekst = ""
            w.vraag(self.a)
        else:
            super().toets(k)

    def teken(self, u):
        k, a, w, m = self.balk(u), self.a, self.os.winkel, self.PLAAT
        c, x, y0, onder = op(k), RAND + m + 22, 64, 392
        u.zet_plaat(dict(plaatje_app(a), kaal=True), RAND, y0, m)
        b, maat, stand = B - x - RAND, w.maat(a), w.stand(a)
        soort = SYSTEMEN[a["systeem"]][4] if a["soort"] == "spel" else "Website, wifi nodig" if a["soort"] == "site" else groep_van(a)
        feit = [" · ".join(t for t in (soort, maat_tekst(maat)) if t)]
        if a.get("proef"):
            feit.append("Proef: kan nog haperen")
        if stand != "nieuw":
            feit.append("Er is een nieuwere" if stand == "update" else "Staat op je case")
        elif a.get("nieuw") is True:
            feit.append("Nieuw in de winkel")
        y = y0
        for i, r in enumerate(feit):
            y = u.lap(r, x, y, b, 20, Ui.accent if i and i == len(feit) - 1 else c, 2, bool(i))
        van, y = u.regels("Van " + str(a.get("maker", "?")), 18, b, 2), y + 10
        ruim = onder - 26 * len(van) - y
        for lm in (22, 20, 18):              # lange uitleg: iets kleinere letters, nooit afgekapt als het anders kan
            if len(u.regels(a.get("uitleg", ""), lm, b)) * round(lm * 1.32) <= ruim:
                break
        u.lap(a.get("uitleg", ""), x, y, b, lm, c, max(1, int(ruim // round(lm * 1.32))))
        u.lap("\n".join(van), x, onder - 24 * len(van), b, 18, c, 2)
        deel, h = self.deel, self.h
        if deel is not None:
            u.voortgang(RAND, HULP_Y - 44, B - 2 * RAND - 200, deel, k, 32)
            u.tekst("Even wachten" if h and h.stand == "wacht" else f"{maat_tekst(int(maat * deel)) or '0 kB'} van {maat_tekst(maat)}" if maat > 1e6 else f"{round(deel * 100)}%", B - RAND, HULP_Y - 44, 18, c, lijn="rechts", hoog=32, breed=190)
        elif self.melding:
            u.melding(self.melding, k)
            if h:
                h.gezien = True


class Zoek(Lijst):
    """Een woord typen: spellen, apps, muziek en de winkel in een lijst."""
    titel, kleur, leeg_icoon = "Zoeken", KLEUR["zoeken"], "zoeken"
    leeg = "Wat zoek je?\nDruk op X en typ een paar letters."
    SOORT = {"spel": ("Spel", "spellen"), "app": ("App", "apps"), "muziek": ("Muziek", "muziek"), "store": ("Winkel", "winkel")}

    def __init__(self, os_):
        self.woord, self.gevraagd = "", False
        super().__init__(os_)

    @property
    def hulp(self):
        return [("a", "Open" if self.rijen else ""), ("x", "Ander woord" if self.woord else "Typ"), ("b", "Terug")]

    def _typ(self):
        from s_instel import Typ
        self.os.duw(Typ(self.os, "Wat zoek je?", self.vind, self.kleur))

    def tik(self, dt, knoppen):
        if not self.woord and not self.gevraagd:
            self.gevraagd = True
            return self._typ()
        super().tik(dt, knoppen)

    def vind(self, t):
        self.woord, self.n, self.van = t.strip().lower(), 0, 0
        self.rijen, self.leeg = self.maak(), f"Niets gevonden\nEr is niets met '{t.strip()[:28]}'. Probeer een korter woord."
        self.titel = "Zoek: " + t.strip()

    def maak(self):
        if not self.woord:
            return []
        w, s = self.os.winkel, Spellen(self.os)
        r = [(q[0], "spel", q) for q in s.rijen] + [(a["naam"], "app", a) for a in w.apps()]
        r += [(os.path.splitext(os.path.basename(p))[0], "muziek", p) for p in zoek_muziek()]
        r += [(a["naam"], "store", a) for a in w.lijst if w.stand(a) == "nieuw"]
        r = [q for q in r if self.woord in q[0].lower() or q[1] in ("app", "store") and self.woord in (groep_van(q[2]) + " " + q[2].get("uitleg", "")).lower()]
        return sorted(r, key=lambda q: (not q[0].lower().startswith(self.woord), self.woord not in q[0].lower()))

    def icoon(self, rij):
        return self.SOORT[rij[1]][1]

    def kant(self, rij):
        naam, wat, q = rij
        if wat == "spel":
            d = ding_van(*q)
            return dict(plaat=self.os.plaatje(d), kop=naam, tekst=self.os.uitleg(d, waar=True))
        if wat == "muziek":
            return dict(plaat=dict(naam=naam, kleur=KLEUR["muziek"], figuur="muziek"), kop=naam, tekst="Muziek")
        return dict(plaat=plaatje_app(q), kop=naam, tekst=("Staat in de winkel. " if wat == "store" else "") + q.get("uitleg", ""))

    def toets(self, k):
        if k == "x":
            self._typ()
        else:
            super().toets(k)

    def kies(self, rij):
        wat, q = rij[1:]
        if wat == "spel":
            Spellen(self.os).kies(q)
        elif wat == "app":
            self.os.start_winkel_app(q)
        elif wat == "muziek":
            self.os.speel(None if self.os.nummer == q else q, [q])
        else:
            self.os.duw(AppScherm(self.os, q))
