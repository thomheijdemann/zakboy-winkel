"""Grote games: spellen die op je pc draaien en hier in beeld komen (motor: stroom.py). Roblox, Fortnite, Steam: alles wat in Sunshine staat.

Groot       het scherm zelf. Nog geen pc gekoppeld? Dan drie stappen: app, pc, code. Daarna een draaiende rij spellen met drie knoppen eronder.
Knoppen     een getekende case met wat elke knop doet; links en rechts = andere kaart.      Kwaliteit   zuinig, gewoon of mooi.
MijnPc      wakker maken, vernieuwen, opnieuw koppelen, adres typen, vergeten.             Hulp        wat je op je pc moet doen.
OpCase      zware spellen die juist op de case zelf draaien (uit de winkel).               Uitslag     na het spelen, alleen als het slecht liep.

Voor zakboy.py: kwaliteit(os) = de gekozen stand; na_spelen(os, voor) = kijk of er een uitslag te laten zien is (voor = tijd van de vorige uitslag).
"""
import threading
import time

from basis import B, GeenStroom, HULP_Y, KANT, KLEUR, Lijst, RAND, Scherm, Vraag, WIT, ZWART, donker, op
from doos import CX
from s_start import NAAM_Y, Rij
from ui import Ui

KL = KLEUR["groot"]
STANDEN = {
    "zuinig": ("Zuinig", "Voor zwakke wifi. Het beeld is wat minder scherp."),
    "gewoon": ("Gewoon", "Goed voor bijna alles. Begin hiermee."),
    "mooi": ("Mooi", "Vloeiend beeld. Kan te zwaar zijn voor je case."),
}
OVER_KAART = {
    "Roblox": "Voor Roblox. Houd L vast en kijk rond met de pijltjes.", "Schieten": "Voor schietspellen. Houd L vast om te richten.",
    "Racen": "Voor racespellen.", "Platform": "Voor springspellen, zoals Geometry Dash.",
    "Muis": "Voor je bureaublad en voor menu's op je pc.", "Controller": "Doet hij niets? Dan mist je pc ViGEmBus. Zie Hulp.",
}
# zware spellen en consoles uit de winkel (winkel/zwaar.py en de grote apps van eerder)
OP_CASE = ("librequake", "openarena", "neverball", "ps1", "md", "doom", "bouwblok")


def kwaliteit(os_):
    k = os_.inst.get("kwaliteit")
    return k if isinstance(k, str) and k in STANDEN else "gewoon"


def zet_kwaliteit(os_, k):
    os_.inst["kwaliteit"] = k
    os_.inst.bewaar()


def ding_van(g):
    return {"soort": "pc", "naam": g["naam"], "id": g["id"]}


def ga_wifi(os_):
    from s_instel import Wifi
    os_.duw(Wifi(os_))


def typ_adres(os_):
    from s_instel import Typ
    t = Typ(os_, "Adres van je pc", lambda a: os_.stroom.koppel(a.strip()), tekst=(os_.stroom.pc or {}).get("adres") or "192.168.")
    os_.duw(t)


class Groot(Rij):
    titel, kleur = "Grote games", KL
    STAPPEN = ("App", "Pc", "Code")

    def __init__(self, os_):
        super().__init__(os_)
        self.vak, self.t = 0, 0                      # vak 0 = de spellen, 1 = de knoppen eronder
        self.rijen, self.kaart = [], ""              # de spellen; de knoppenkaart van het gekozen spel
        self.wakker, self.melding = False, ""
        self.straks = None                           # dit spel starten zodra de pc klaar staat
        self.deel, self.haal_fout = None, ""         # de app halen: hoe ver, en wat er misging
        self.net_klaar = False                       # net gekoppeld: eerst even "klaar" zeggen
        self.keus, self.wacht = 0, 0.0
        self.st = self.games = self.nu = None
        h = os_.winkel.halen.get(os_.stroom.motor_app)
        if h and h.loopt:                            # je ging naar home tijdens het halen: verder kijken waar hij is
            self.deel = h.deel
            threading.Thread(target=lambda: self._klaar(self._volg(h)), daemon=True).start()
        self.kijk()
        if self.st.stand not in ("geen_motor", "koppelen"):
            self.st.ververs()
            self.kijk()

    # --- wat weten we
    def kijk(self):
        """Neemt over wat de motor nu weet. Verandert er een veld, dan wordt er vanzelf getekend."""
        st = self.os.stroom
        stand = st.stand
        if self.nu and self.nu[0] == "geen_motor" and stand != "geen_motor":
            st.ververs()                             # de app is er net (weer): meteen door naar je pc
            stand = st.stand
        nu = (stand, st.tekst or "", st.pin, getattr(st, "bezig", 0))
        if nu != self.nu:
            if self.nu and self.nu[0] in ("koppelen", "zoeken") and stand == "klaar" and not self.games and st.games:
                self.net_klaar = True
            self.nu, self.keus = nu, 0
        if st is not self.st or st.games is not self.games:
            self.st, self.games = st, st.games
            self.bij()
        self.wakker = self.deel is not None or stand == "zoeken" or bool(st.pin) or self.start_nog

    @property
    def start_nog(self):
        """De app is er wel, maar de motor is nog niet begonnen (de eerste tellen na het aanzetten)."""
        return isinstance(self.os.stroom, GeenStroom) and self.nu[0] == "geen_motor" and self.os.stroom.motor_app in self.os.winkel.heb and self.wacht < 12

    @property
    def begin(self):
        """Nog bezig met de drie stappen (of er is iets stuk), dus nog geen rij spellen."""
        return self.nu[0] in ("geen_motor", "koppelen", "fout") or not self.rijen or self.net_klaar

    def maak(self):
        fav = self.os.inst["fav"]
        return sorted(((g["naam"], g) for g in self.os.stroom.games), key=lambda r: "pc:" + r[1]["id"] not in fav)

    def bij(self, wie=None):
        if self.rijen and not wie:                   # je blijft staan waar je stond; komen de eerste spellen binnen, dan vooraan
            wie = self.os.sleutel_van(self.ding)
        self.rijen = self.maak()
        self.kaarten = [ding_van(r[1]) for r in self.rijen] + [
            {"soort": "tegel", "id": "erbij", "naam": "Spel erbij", "figuur": "plus", "kleur": "winkel"},
            {"soort": "tegel", "id": "case", "naam": "Zonder pc", "figuur": "spellen", "kleur": "spellen"}]
        self._sta_op(next((i for i, d in enumerate(self.kaarten) if self.os.sleutel_van(d) == wie), 0))
        self._kaart()

    def _kaart(self):
        g = self.game
        self.kaart = self.os.stroom.profiel(g) or "" if g else ""

    @property
    def ding(self):
        return self.kaarten[self.n]

    @property
    def game(self):
        return self.rijen[self.n][1] if self.n < len(self.rijen) else None

    @property
    def geen_wifi(self):
        return "geen wifi" in self.nu[1]

    def loopt(self, g):
        """Staat dit spel nog open op de pc?"""
        return bool(g and self.nu[3] and self.nu[3] == g.get("nr") and g["naam"] != "Bureaublad")

    @property
    def pcs(self):
        """Meer dan een pc gevonden: dan mag je kiezen."""
        p = getattr(self.os.stroom, "pcs", None) or []
        return p if len(p) > 1 and self.nu[0] == "koppelen" and not self.nu[2] else []

    # --- de drie stappen: (stap, plaatje, kop, uitleg, woord bij A)
    def stap(self):
        stand, tekst, pin, _ = self.nu
        if self.net_klaar:
            n = len(self.rijen)
            return 3, "vink", "Klaar!", f"Je case en je pc kennen elkaar nu. {n} {'spel staat' if n == 1 else 'spellen staan'} klaar.", "Naar je spellen"
        if self.deel is not None:
            return 0, "halen", "App halen...", "Niet uitzetten!", ""
        if self.start_nog:
            return 0, "groot", "Even wachten...", "Ik ben net wakker.", ""
        if stand == "geen_motor":
            if self.haal_fout:
                return 0, "fout", "Dat lukte niet", self.haal_fout, "Naar wifi" if "wifi" in self.haal_fout else "Nog een keer"
            if "bij" in tekst.lower().split():
                return 0, "bijwerk", "App bijwerken", "Er is een nieuwe versie van Mijn pc. Die heb je nodig.", "Werk bij"
            return 0, "winkel", "Speel Roblox op je case", "Je pc draait het spel, jij hebt de knoppen. Haal eerst een gratis app.", "Haal de app"
        if stand == "zoeken":
            return 1, "zoeken", "Even zoeken...", tekst, ""
        if stand == "koppelen":
            if self.pcs:
                return 1, "groot", "Welke pc is van jou?", "", "Deze"
            if not pin and tekst.startswith("Ik "):
                return 2, "groot", "Even wachten...", tekst, ""
            return 2, "toetsen", "Pc gevonden" if tekst.startswith("Gevonden") else "Nog niet gekoppeld", \
                f"{((self.os.stroom.pc or {}).get('naam') or 'Je pc')[:28]}\nKoppelen hoeft maar een keer.", "Koppel"
        if stand == "fout":
            return (2 if "oppel" in tekst else 1), "fout", "Dat lukte niet", tekst, "Naar wifi" if self.geen_wifi else "Nog een keer"
        if stand == "uit":
            if self.geen_wifi:
                return 1, "geen_wifi", "Geen wifi", tekst, "Naar wifi"
            return 1, "groot", "Je pc staat uit", tekst, "Zet pc aan"
        if stand == "klaar":
            return 3, "groot", "Nog geen spellen", "Je pc is gekoppeld, maar er staan geen spellen klaar. Druk op X.", "Vernieuw"
        return 1, "groot", "Nog geen pc gevonden", (tekst or "Zet je pc aan.") + "\nWeet je niet hoe? Kijk bij Hulp.", "Zoek mijn pc"

    @property
    def hulp(self):
        if self.begin:
            if self.nu[2]:
                return [("x", "Waar op mijn pc?"), ("b", "Stop")]
            a = self.stap()[4]
            if not a or self.net_klaar:
                return [("a", a), ("b", "Terug")]
            return [("a", a), ("^v", "Kies" if self.pcs else ""), ("x", "Spel erbij" if self.nu[0] == "klaar" else "Hulp"), ("y", "" if self.pcs else "Zonder pc"), ("b", "Terug")]
        if self.vak:
            return [("a", "Open"), ("<>", "Kies"), ("^v", "Naar je spellen"), ("b", "Terug")]
        d = self.ding
        if d["soort"] == "tegel":
            return [("a", "Open"), ("<>", "Kies"), ("^v", "Meer"), ("b", "Terug")]
        a = "" if self.straks else "Naar wifi" if self.geen_wifi else "Zet pc aan" if self.nu[0] == "uit" else "Verder" if self.loopt(self.game) else "Speel"
        return [("a", a), ("x", "Knoppen" if self.os.stroom.PROFIELEN else ""), ("y", "Ster weg" if self.os.sleutel_van(d) in self.os.inst["fav"] else "Ster"), ("^v", "Meer"), ("b", "Terug")]

    @property
    def leeg(self):
        """Wat er in woorden staat (voor proeven)."""
        if not self.begin:
            return self.status()
        kop, tekst = self.stap()[2:4]
        return (f"Typ deze code op je pc: {self.nu[2]}" if self.nu[2] else kop) + "\n" + tekst

    def status(self):
        """De regel onder de naam."""
        d = self.ding
        if d["soort"] == "tegel":
            return {"erbij": "Zo zet je Roblox en Steam-spellen erbij", "case": "Zware spellen die op je case zelf draaien"}[d["id"]]
        stand, tekst = self.nu[:2]
        if self.straks:
            return "Je pc wordt wakker. Dan start het spel." if "wakker" in tekst else "Even kijken of je pc klaar staat..."
        if self.loopt(self.game):
            return "Staat nog open op je pc"
        if stand == "klaar":
            return "Speelt op " + ((self.os.stroom.pc or {}).get("naam") or "je pc")[:30]
        return " ".join((tekst or "Je pc staat uit.").split())

    # --- knoppen
    def tik(self, dt, knoppen):
        self.wacht += dt if self.start_nog else 0
        self.kijk()
        if self.straks and self.nu[0] != "zoeken":
            wie, self.straks = self.straks, None
            if self.nu[0] == "klaar" and not knoppen:
                g = next((r[1] for r in self.rijen if r[1]["id"] == wie), None)
                if g:
                    return self.speel(g)
        super().tik(dt, knoppen)
        if self.os.stapel[-1] is self:
            self.kijk()                              # een knop kan iets veranderd hebben: dat hoort in hetzelfde beeld
        self._schuif_tik(dt)

    stil = ("wacht", "games")

    def toets(self, k):
        self.melding, self.straks = "", None
        if self.begin:
            return self.toets_begin(k)
        naar = {"links": -1, "rechts": 1}.get(k)
        if k in ("op", "neer"):
            self.vak = 1 - self.vak
        elif self.vak and k in ("a", "start"):
            self.open_vak()
        elif self.vak and naar:
            self.t = (self.t + naar) % 3
        elif naar or k in ("l", "r"):
            self.vak = 0
            n = self.n + (naar or (-3 if k == "l" else 3))
            self._schuif(n=n % len(self.kaarten) if naar or self.rond else max(0, min(len(self.kaarten) - 1, n)))
            self._kaart()
        elif k in ("a", "start"):
            if self.ding["soort"] == "tegel":
                self.os.duw((Erbij if self.ding["id"] == "erbij" else OpCase)(self.os))
            elif self.geen_wifi:
                ga_wifi(self.os)
            elif self.nu[0] == "klaar":
                self.speel(self.game)
            else:                                    # pc uit, of we kijken nog: starten zodra hij er is
                if self.nu[0] != "zoeken":
                    self.os.stroom.wek()
                self.straks = self.game["id"]
        elif k == "x" and self.game:
            self.open_knoppen()
        elif k == "y" and self.game:
            s, fav = self.os.sleutel_van(self.ding), self.os.inst["fav"]
            fav.remove(s) if s in fav else fav.append(s)
            self.os.inst.bewaar()
            self.bij(s)
        else:
            super().toets(k)

    def toets_begin(self, k):
        st, stand, pin = self.os.stroom, self.nu[0], self.nu[2]
        if self.net_klaar:
            if k in ("a", "b", "start"):
                self.net_klaar = False
        elif pin or stand == "koppelen" and self.wakker:
            if k == "b":
                st.stop_koppelen()
            elif k == "x":
                self.os.duw(Hulp(self.os))
        elif self.deel is not None or self.start_nog or not self.stap()[4]:
            if k == "b":
                self.os.terug()
        elif k == "x":
            self.os.duw((Erbij if stand == "klaar" else Hulp)(self.os))
        elif k == "y" and not self.pcs:
            self.os.duw(OpCase(self.os))
        elif k in ("op", "neer") and self.pcs:
            self.keus = (self.keus + (1 if k == "neer" else -1)) % len(self.pcs)
        elif k in ("a", "start"):
            if self.stap()[4] == "Naar wifi":
                self.haal_fout = ""
                ga_wifi(self.os)
            elif stand == "geen_motor":
                self.haal()
            elif self.pcs:
                st.koppel(self.pcs[self.keus]["adres"])
            elif stand == "koppelen" or stand == "fout" and st.pc and "oppel" in self.nu[1]:
                st.koppel()
            elif stand == "uit":
                st.wek()
            elif stand == "klaar":
                st.ververs()
            else:
                st.zoek()
        else:
            Scherm.toets(self, k)

    def open_vak(self):
        if self.t == 0:
            self.os.duw(Kwaliteit(self.os))
        elif self.t == 2:
            self.os.duw(MijnPc(self.os))
        elif self.game:
            self.open_knoppen()
        else:
            self.melding = "Kies eerst een spel."

    def open_knoppen(self):
        if self.os.stroom.PROFIELEN:
            self.os.duw(Knoppen(self.os, self.game, self._kaart))

    def speel(self, g):
        if not self.os.stroom.opdracht(g, kwaliteit(self.os)):       # de app is weg, of de pc kent ons niet meer
            self.os.stroom.ververs()
            self.melding = "Dat kan nu niet. Ik kijk het even na."
            return
        self.os.start_ding(ding_van(g))

    # --- de app halen, zonder omweg via de winkel
    def haal(self):
        self.deel, self.haal_fout = 0.0, ""
        w, wie = self.os.winkel, self.os.stroom.motor_app

        def werk():
            fout = ""
            try:
                try:
                    w.ververs()
                except Exception as f:               # geen verse lijst: misschien staat hij nog in de vorige
                    print("groot: winkel:", repr(f), flush=True)
                a = next((a for a in w.lijst if a["id"] == wie), None)
                if a is None:
                    fout = "De winkel gaat niet open. Heb je wifi?" if not w.lijst else "De app staat even niet in de winkel. Probeer het later nog eens."
                elif w.stand(a) == "heb" and self.nu[0] == "geen_motor" and " bij" in self.nu[1]:
                    fout = "De nieuwe versie staat nog niet in de winkel. Probeer het later nog eens."
                else:
                    fout = self._volg(w.vraag(a))
            except Exception as f:
                print("groot: halen:", repr(f), flush=True)
                fout = "Halen lukte niet. Heb je wifi?"
            self._klaar(fout)
        threading.Thread(target=werk, daemon=True).start()

    def _volg(self, h):
        """Meekijken tot de app er is. Geeft "" of wat er misging."""
        while h.loopt:
            self.deel = h.deel
            time.sleep(0.1)
        return "" if h.stand == "klaar" else h.tekst or "Het halen is gestopt."

    def _klaar(self, fout):
        self.haal_fout, self.deel = fout, None

    # --- tekenen
    def teken(self, u):
        if self.begin:
            return self.teken_begin(u)
        k = u.vlak(None)
        w = op(k)
        u.achtergrond(k, "leeg")
        u.balk(self.titel, k, self.os.klok, self.os.wifi, self.os.accu)
        self.teken_rij(u)
        u.tekst(self.ding["naam"], CX, NAAM_Y, 34, w, True, "midden", breed=B - 2 * RAND)
        uitleg, b = self.status(), B - 2 * RAND
        if u.breedte(uitleg, 22) <= b:
            u.tekst(uitleg, CX, NAAM_Y + 42, 22, w, lijn="midden")
        else:
            m = 20 if len(u.regels(uitleg, 20, b)) <= 2 else 18
            for i, r in enumerate(u.regels(uitleg, m, b, 2)):
                u.tekst(r, CX, NAAM_Y + 39 + i * 24, m, w, lijn="midden")
        vakken = [("Beeld", STANDEN[kwaliteit(self.os)][0]), ("Knoppen", self.kaart or "Kies een spel"),
                  ("Mijn pc", {"klaar": "Staat klaar", "zoeken": "Even kijken"}.get(self.nu[0], "Geen wifi" if self.geen_wifi else "Staat uit"))]
        for i, (naam, wat) in enumerate(vakken):
            aan = self.vak == 1 and i == self.t
            v = Ui.accent if aan else donker(k, 0.34)
            x = RAND + i * 200
            u.blok(x, 366, 192, 66, v)
            u.tekst(naam, x + 14, 370, 20, op(v))
            u.tekst(wat, x + 14, 396, 22, op(v), True, breed=166)
        if self.melding:
            u.melding(self.melding, k)
        u.hulp(self.hulp, k)

    def teken_begin(self, u):
        k = self.balk(u)
        w = op(k)
        stap, plaat, kop, tekst, _ = self.stap()
        for i, naam in enumerate(self.STAPPEN):      # waar ben je: 1 App, 2 Pc, 3 Code
            v = Ui.accent if i == stap else donker(k, 0.34)
            x = RAND + i * 200
            u.blok(x, 64, 192, 40, v)
            if i < stap:
                u.icoon("vink", x + 12, 74, 20, op(v))
            else:
                u.tekst(str(i + 1), x + 16, 64, 22, op(v), True, hoog=40)
            u.tekst(naam, x + 42, 64, 22, op(v), i == stap, hoog=40)
        if self.nu[2] and not self.net_klaar:
            return self.teken_pin(u, w)
        if self.pcs:
            u.tekst(kop, RAND, 122, 30, w, True)
            van = max(0, min(self.keus - 2, len(self.pcs) - 5))
            for i, p in enumerate(self.pcs[van:van + 5]):
                u.rij(12, 170 + i * 50, B - 24, 50, p["naam"], k, i + van == self.keus, p["adres"], "groot")
            return
        u.zet_kant(dict(naam=plaat, figuur=plaat, kleur=KL, kaal=True), B - RAND - KANT, 138)
        y = u.lap(kop, RAND, 146, 340, 32, w, 3, True) + 8
        y = u.lap(tekst, RAND, y, 340, 22, w, 6)
        if self.deel is not None:
            u.voortgang(RAND, 380, B - 2 * RAND, self.deel, k)
        elif self.wakker:
            u.bezig(RAND, 380, self.os.tel, k)

    def teken_pin(self, u, w):
        for i, c in enumerate(str(self.nu[2])[:4]):  # groot: ook van een afstand te lezen
            x = RAND + i * 112
            u.blok(x, 124, 100, 124, WIT)
            u.tekst(c, x + 50, 124, 92, ZWART, True, "midden", hoog=124)
        u.tekst("Jouw", 484, 142, 26, w, True)
        u.tekst("code", 484, 174, 26, w, True)
        for i, r in enumerate(("Open Sunshine op je pc.", "Klik bovenin op PIN.", "Typ deze code en klik op Send.")):
            genummerd(u, i + 1, r, 268 + i * 46, w)
        u.bezig(516, 366, self.os.tel, u.vlak(None))


def genummerd(u, nr, tekst, y, w, regels=1):
    u.blok(RAND, y, 34, 34, Ui.accent)
    u.tekst(str(nr), RAND + 17, y, 22, op(Ui.accent), True, "midden", hoog=34)
    if regels == 1:
        u.tekst(tekst, RAND + 48, y, 22, w, hoog=34, breed=B - 2 * RAND - 48)
        return y + 46
    return max(y + 46, u.lap(tekst, RAND + 48, y + 3, B - 2 * RAND - 48, 22, w, regels) + 12)


class Stappen(Scherm):
    """Een kort lijstje: eerst dit, dan dat."""
    kleur, regels, onder = KL, (), ""

    def teken(self, u):
        k, y = self.balk(u), 72
        for i, r in enumerate(self.regels):
            y = genummerd(u, i + 1, r, y, op(k), 3)
        u.lap(self.onder, RAND, y + 6, B - 2 * RAND, 20, op(k), max(1, (HULP_Y - y - 14) // 26))


class Hulp(Stappen):
    titel, hulp = "Wat doe je op je pc?", [("a", "Goed"), ("x", "Adres typen")]
    regels = ("Zet het gratis programma Sunshine op je pc: sunshine.lizardbyte.dev", "Zet je pc en je case op hetzelfde internet thuis.",
              "Sunshine staat rechtsonder bij de klok. Klik erop en kies Open Sunshine.", "Daar vind je PIN. Typ er de code van je case.")
    onder = "Kies je bij Knoppen de Controller, en doet hij niets? Zet dan ook ViGEmBus op je pc. Dat is gratis."

    def toets(self, k):
        if k == "x":
            self.os.terug()
            typ_adres(self.os)
        elif k in ("a", "b", "start"):
            self.os.terug()


class Erbij(Stappen):
    titel, hulp = "Spel erbij", [("a", "Vernieuw de lijst"), ("b", "Terug")]
    regels = ("Klik op je pc rechtsonder op Sunshine en kies Open Sunshine.", "Klik op Applications en dan op Add New. Typ de naam en kies je spel.", "Klik op Save. Kom dan hier terug.")
    onder = "Lukt dat niet? Kies Bureaublad. Dan start je het spel zelf, met de muis."

    def toets(self, k):
        if k in ("a", "start"):
            self.os.stroom.ververs()
            k = "b"
        super().toets(k)


class Kwaliteit(Scherm):
    titel, kleur, hulp = "Beeld", KL, [("a", "Kies"), ("^v", "Andere"), ("b", "Terug")]

    def __init__(self, os_):
        super().__init__(os_)
        self.n = list(STANDEN).index(kwaliteit(os_))

    def toets(self, k):
        if k in ("op", "neer"):
            self.n = (self.n + (1 if k == "neer" else -1)) % len(STANDEN)
        elif k in ("a", "start"):
            zet_kwaliteit(self.os, list(STANDEN)[self.n])
            self.os.terug()
        else:
            super().toets(k)

    def teken(self, u):
        k, nu = self.balk(u), kwaliteit(self.os)
        for i, (wie, (naam, uitleg)) in enumerate(STANDEN.items()):
            v, y = Ui.accent if i == self.n else donker(k, 0.34), 66 + i * 104
            u.blok(RAND, y, B - 2 * RAND, 96, v)
            u.tekst(naam, RAND + 18, y + 10, 30, op(v), True)
            u.tekst(uitleg, RAND + 18, y + 54, 20, op(v), breed=B - 2 * RAND - 36)
            if wie == nu:
                u.icoon("vink", B - RAND - 46, y + 16, 28, op(v))
        u.tekst("Dit geldt voor al je grote games.", RAND, 386, 20, op(k))


class Knoppen(Scherm):
    """Wat doet elke knop? De case is getekend; links en rechts bladert door de kaarten, A kiest er een voor dit spel."""
    kleur = KL
    LINKS, RECHTS = ("l", "pijltjes", "select", "select + r", "select + l", "select + start"), ("r", "x", "y", "a", "b", "start")
    CASE = (226, 78, 188, 318)                       # x, y, breed, hoog

    def __init__(self, os_, game, klaar=lambda: None):
        super().__init__(os_)
        self.game, self.klaar, self.titel = game, klaar, game["naam"]
        self.namen = list(os_.stroom.PROFIELEN)
        self.gekozen = os_.stroom.profiel(game)
        self.n = self.namen.index(self.gekozen) if self.gekozen in self.namen else 0

    @property
    def hulp(self):
        return [("a", "Klaar" if self.namen[self.n] == self.gekozen else "Neem deze"), ("<>", "Andere knoppen"), ("b", "Terug")]

    def toets(self, k):
        if k in ("links", "rechts", "l", "r"):
            self.n = (self.n + (1 if k in ("rechts", "r") else -1)) % len(self.namen)
        elif k in ("a", "start"):
            if self.namen[self.n] != self.gekozen:
                self.os.stroom.zet_profiel(self.game, self.namen[self.n])
                self.klaar()
            self.os.terug()
        else:
            super().toets(k)

    def teken(self, u):
        k = self.balk(u)
        w, doet, naam = op(k), dict(self.os.stroom.PROFIELEN[self.namen[self.n]]), self.namen[self.n]
        self.teken_case(u, naam)
        for x, kant in ((RAND, self.LINKS), (428, self.RECHTS)):
            for i, knop in enumerate(kant):
                if knop not in doet:
                    continue
                y = 70 + i * 55
                t = " + ".join(d.capitalize() for d in knop.split(" + "))
                if len(knop) == 1 or knop == "pijltjes":         # knopje met de uitleg ernaast
                    u.blok(x, y, 28, 28, w)
                    if knop == "pijltjes":
                        u.icoon("plus", x + 4, y + 4, 20, k)
                    else:
                        u.tekst(t, x + 14, y, 20, k, True, "midden", hoog=28)
                    r = u.regels(doet[knop], 18, 152, 2)
                    for j, q in enumerate(r):
                        u.tekst(q, x + 38, y + (0 if len(r) == 1 else -8) + j * 22, 18, w, hoog=28)
                else:                                            # breed knopje met de uitleg eronder
                    u.blok(x, y - 4, u.breedte(t, 18, True) + 14, 24, w)
                    u.tekst(t, x + 7, y - 4, 18, k, True, hoog=24)
                    u.tekst(doet[knop], x, y + 20, 18, w, breed=190)
        u.tekst(OVER_KAART.get(naam, ""), CX, 408, 20, w, lijn="midden", breed=B - 2 * RAND)

    def teken_case(self, u, naam):
        x, y, b, h = self.CASE
        lijf, rand, knop = (206, 208, 216), (150, 152, 164), (44, 46, 56)
        for i, t in ((x + 8, "L"), (x + b - 58, "R")):           # de schouderknoppen steken er bovenuit
            u.blok(i, y - 12, 50, 20, rand)
            u.tekst(t, i + 25, y - 13, 18, knop, True, "midden", hoog=20)
        u.blok(x, y + 8, b, h - 8, lijf)
        u.blok(x, y + h - 6, b, 6, rand)
        u.blok(x + 12, y + 20, b - 24, 124, knop)
        u.blok(x + 18, y + 26, b - 36, 112, Ui.menu)
        u.tekst(naam, x + b / 2, y + 48, 24, WIT, True, "midden", breed=b - 44)
        u.tekst(f"{self.n + 1} van {len(self.namen)}", x + b / 2, y + 84, 18, WIT, lijn="midden")
        u.icoon("links", x + 26, y + 88, 14, Ui.accent)
        u.icoon("rechts", x + b - 40, y + 88, 14, Ui.accent)
        cx, cy = x + 47, y + 204                                  # het kruisje
        u.blok(cx - 11, cy - 33, 22, 66, knop)
        u.blok(cx - 33, cy - 11, 66, 22, knop)
        cx = x + b - 47
        for t, dx, dy in (("X", 0, -26), ("Y", -26, 0), ("A", 26, 0), ("B", 0, 26)):
            u.schijf(cx + dx, cy + dy, 16, knop)
            u.tekst(t, cx + dx, cy + dy - 16, 18, WIT, True, "midden", hoog=32)
        for t, i in (("Select", x + 26), ("Start", x + b - 82)):
            u.blok(i, y + 264, 56, 10, knop)
            u.tekst(t, i + 28, y + 277, 18, knop, lijn="midden")


class MijnPc(Lijst):
    titel, kleur = "Mijn pc", KL
    UITLEG = {
        "wek": ("verder", "Lukt alleen als je pc slaapt en dit op je pc aan staat."), "ververs": ("opnieuw", "Kijkt welke spellen er nu op je pc staan."),
        "koppel": ("toetsen", "Voor als je pc je case niet meer kent."), "adres": ("zoeken", "Voor als zoeken je pc niet vindt."),
        "laatste": ("klok", "Hoe goed ging het de laatste keer?"), "hulp": ("info", "Wat je op je pc moet doen."), "weg": ("weg", "Dan kun je een andere pc kiezen."),
    }

    def __init__(self, os_):
        super().__init__(os_)
        self.nu = None

    def maak(self):
        st = self.os.stroom
        r = [("Zet mijn pc aan", "wek")] if st.stand == "uit" else []
        r += [("Vernieuw de lijst", "ververs"), ("Opnieuw koppelen", "koppel"), ("Adres typen", "adres")]
        r += [("De laatste keer", "laatste")] if st.laatste else []
        return r + [("Hulp", "hulp"), ("Vergeet deze pc", "weg")]

    def tik(self, dt, knoppen):
        st = self.os.stroom
        if self.nu != (st.stand, st.tekst):
            wie = self.rij[1]
            self.nu, self.rijen, self.wakker = (st.stand, st.tekst), self.maak(), st.stand == "zoeken"
            self.n = next((i for i, r in enumerate(self.rijen) if r[1] == wie), 0)
        super().tik(dt, knoppen)

    def icoon(self, rij):
        return self.UITLEG[rij[1]][0]

    def kant(self, rij):
        return dict(plaat=dict(naam="pc", figuur="groot", kleur=KL), kop=((self.os.stroom.pc or {}).get("naam") or "Je pc")[:30], tekst=self.UITLEG[rij[1]][1])

    def kies(self, rij):
        os_, st, wat = self.os, self.os.stroom, rij[1]
        if wat == "laatste":
            return os_.duw(Uitslag(os_, st.laatste))
        if wat == "hulp":
            return os_.duw(Hulp(os_))
        if wat == "weg":
            return os_.duw(Vraag(os_, self.titel, "Deze pc vergeten?\nJe spellen op je pc blijven gewoon staan. Je moet daarna opnieuw koppelen.", self.vergeet, ja_woord="Vergeet hem", kleur=KL, icoon="weg"))
        os_.terug()                                  # Grote games laat zien hoe het gaat
        if wat == "adres":
            typ_adres(os_)
        else:
            {"wek": st.wek, "ververs": st.ververs, "koppel": st.koppel}[wat]()

    def vergeet(self):
        self.os.stroom.vergeet()
        self.os.terug()


class OpCase(Lijst):
    """De zware spellen die GEEN pc nodig hebben. Ze komen gewoon uit de winkel."""
    titel, kleur, leeg_icoon = "Op je case zelf", KLEUR["spellen"], "spellen"

    def __init__(self, os_):
        super().__init__(os_)
        if len(self.rijen) < 3:
            self.laad()

    def maak(self):
        w = self.os.winkel
        alle = {a["id"]: a for a in list(w.heb.values()) + w.lijst}
        return [(alle[i]["naam"], alle[i]) for i in OP_CASE if i in alle]

    def laad(self):
        self.leeg, self.wakker = "Winkel openen...", True

        def werk():
            leeg = "Hier is nog niets\nKom later nog eens kijken."
            try:
                self.os.winkel.ververs()
            except Exception as fout:
                print("groot: winkel:", repr(fout), flush=True)
                leeg = "Geen verbinding\nHeb je wifi? Druk op Y om te kijken."
            self.leeg, self.wakker = leeg, False
            self.rijen = self.maak()
        threading.Thread(target=werk, daemon=True).start()

    @property
    def hulp(self):
        r = self.rij
        return [("a", ("Speel" if r[1]["id"] in self.os.winkel.heb else "Bekijk") if r else ""), ("x", "" if r or self.wakker else "Nog een keer"),
                ("y", "" if r or self.wakker else "Wifi"), ("b", "Terug")]

    def rechts_van(self, rij):
        return "Heb je" if rij[1]["id"] in self.os.winkel.heb else ""

    def kant(self, rij):
        from s_winkel import plaatje_app
        return dict(plaat=plaatje_app(rij[1]), kop=rij[0], tekst=rij[1].get("uitleg", ""))

    def toets(self, k):
        if k == "x" and not self.rijen and not self.wakker:
            self.laad()
        elif k == "y" and not self.rijen and not self.wakker:
            ga_wifi(self.os)
        else:
            super().toets(k)

    def kies(self, rij):
        a = self.os.winkel.heb.get(rij[1]["id"])
        self.os.start_winkel_app(a) if a else self.os.haal_app(rij[1]["id"])


class Uitslag(Scherm):
    """Na het spelen, als het niet lekker liep: wat er was en een ding dat je kunt doen."""
    titel, kleur = "Hoe ging het?", KL

    def __init__(self, os_, l):
        super().__init__(os_)
        self.tekst, self.tip = " ".join(str(l.get("tekst") or "").split()), str(l.get("advies") or "")
        self.spel, self.goed = str(l.get("spel") or "Je spel"), bool(l.get("goed")) and not self.tip
        self.actie, self.woord = self._actie(l)
        self.feiten = []
        if l.get("beelden"):
            self.feiten = [("Beelden per tel", str(l["beelden"])), ("Kwijt op de wifi", f"{l.get('verlies', 0)}%".replace(".", ",")), ("Gespeeld", self._duur(l.get("duur", 0)))]

    @staticmethod
    def _duur(s):
        return f"{int(s) // 60} min" if s >= 60 else f"{int(s)} tellen"

    def _actie(self, l):
        """Wat A doet: het advies meteen uitvoeren, als dat kan."""
        nu = kwaliteit(self.os)
        for naar, w in (("gewoon", "Kies Gewoon"), ("zuinig", "Kies Zuinig")):
            if w in self.tip and nu != naar and list(STANDEN).index(naar) < list(STANDEN).index(nu):
                return naar, "Zet op " + STANDEN[naar][0]
        if l.get("reden") in ACTIES:
            return ACTIES[l["reden"]]
        return "", ""

    @property
    def hulp(self):
        return [("a", self.woord), ("b", "Laat zo")] if self.woord else [("a", "Goed")]

    def toets(self, k):
        if k in ("a", "start", "b"):
            self.os.terug()
            if k == "b" or not self.actie:
                return
            if self.actie in STANDEN:
                zet_kwaliteit(self.os, self.actie)
                if self.os.stapel[-1].__class__ is Groot:
                    self.os.stapel[-1].melding = f"Beeld staat nu op {STANDEN[self.actie][0]}."
            elif self.actie == "wifi":
                ga_wifi(self.os)
            elif self.actie == "hulp":
                self.os.duw(Hulp(self.os))
            else:
                if not isinstance(self.os.stapel[-1], Groot):
                    self.os.duw(Groot(self.os))
                self.os.stroom.koppel()

    def teken(self, u):
        k = self.balk(u)
        w = op(k)
        u.icoon("vink" if self.goed else "info", RAND, 78, 60, w)
        u.tekst(self.spel, RAND + 80, 78, 28, w, True, breed=B - 2 * RAND - 80, hoog=60)
        y = u.lap(self.tekst, RAND, 156, B - 2 * RAND, 22, w, 3)
        if self.tip:
            y = u.lap(self.tip, RAND, y + 6, B - 2 * RAND, 24, w, 3, True)
        for i, (naam, wat) in enumerate(self.feiten):
            x, v = RAND + i * 200, donker(k, 0.34)
            u.blok(x, 352, 192, 72, v)
            u.tekst(naam, x + 14, 356, 20, op(v))
            u.tekst(wat, x + 14, 384, 26, op(v), True, breed=166)


ACTIES = {"niet_gekoppeld": ("koppel", "Koppel opnieuw"), "geen_wifi": ("wifi", "Naar wifi"), "muur": ("hulp", "Hulp")}


def na_spelen(os_, voor):
    """Net gestopt met een grote game. Liep het goed, dan zeggen we niets. Een gewone fout heeft het spelscherm zelf al getoond:
    hier alleen nog als er een tip is, of iets wat je in het menu kunt oplossen."""
    st = os_.stroom
    l = st.laatste
    if st.stand != "geen_motor":
        st.ververs(platen=False)                     # wat staat er nu nog open op de pc?
    if isinstance(l, dict) and l.get("tijd", 0) != voor and (l.get("advies") or l.get("reden") in ACTIES):
        os_.duw(Uitslag(os_, l))
