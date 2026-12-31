"""Instellingen (Geluid, Beeld, Wifi, Systeem), wifi, typen, reservekopie, bijwerken, vorige versie, over en uitzetten.

    self.os.duw(Typ(self.os, "Titel", klaar))       een woord typen; klaar(tekst) komt na Start. Zie Typ voor wachtwoorden en eerdere woorden.
"""
import json
import os
import re
import shutil
import threading
import time

import pygame

import reserve
from ui import KANT, Ui
from basis import B, DATA, HIER, HULP_Y, Instellingen, KLEUR, Lijst, PROEF, RAND, Scherm, THEMAS, THUIS, Bericht, Vraag, donker, draai, lees, op, schrijf_veilig, snelheid, zet_thema
from bord import Bord

KL = KLEUR["instellingen"]


def piep():
    """Een kort toontje om te horen hoe hard het geluid staat. Niet als er al muziek speelt."""
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(44100, buffer=2048)
        if pygame.mixer.music.get_busy() or pygame.mixer.get_busy():
            return
        import array
        import math
        hz, _, kan = pygame.mixer.get_init()
        n = hz // 9
        a = array.array("h")
        for i in range(n):
            a.extend([int(9000 * math.sin(i * 2 * math.pi * 660 / hz) * math.sin(math.pi * i / n))] * kan)
        pygame.mixer.Sound(buffer=a.tobytes()).play()
    except pygame.error as fout:
        print("piep:", fout, flush=True)


# --- de groepen --------------------------------------------------------------
class Groep(Lijst):
    """Een lijst met instellingen: (naam, wat, icoon, uitleg). A = kiezen of omzetten, links en rechts = veranderen."""
    kleur, RIJEN = KL, []
    AANUIT = ("menumuziek", "klok", "intro")
    vuil = False                             # het geluid is veranderd en nog niet bewaard

    def maak(self):
        return list(self.RIJEN)

    @property
    def hulp(self):
        wat = self.rij[1]
        a = "" if wat == "volume" else "Zet " + ("uit" if self.os.inst.get(wat, True) else "aan") if wat in self.AANUIT else "Draai" if wat == "draai" else "Open"
        pijl = "Harder of zachter" if wat in ("volume", "geluid") else "Verander" if wat in ("thema", "beeld") else ""
        return [("a", a), ("<>", pijl), ("b", "Terug")]

    def icoon(self, rij):
        return rij[2]

    def kant(self, rij):
        return dict(plaat=dict(naam=rij[0], kleur=Ui.accent, figuur=rij[2]), kop=self.os.net if rij[1] == "wifi" else "", tekst=rij[3])

    def teken_kant(self, u, kant, k, x=400):
        if self.rij[1] in ("volume", "geluid"):
            u.voortgang(x, 62 + KANT + 14, KANT, self.os.inst["volume"] / 100, k, 28)
            u.zet_kant(dict(kant["plaat"], kaal=True), x, 62)
            u.lap_past(kant["tekst"], x, 62 + KANT + 54, KANT, HULP_Y - 8 - 62 - KANT - 54, op(k))
        else:
            super().teken_kant(u, kant, k, x)

    def rechts_van(self, rij):
        i, wat = self.os.inst, rij[1]
        if wat in self.AANUIT:
            return "aan" if i.get(wat, True) else "uit"
        if wat in ("volume", "geluid"):
            return f"{i['volume']}%"
        if wat in ("thema", "beeld"):
            return i["thema"] if i.get("thema") in THEMAS else "Origineel"
        return {"wifi": self.os.net or "uit", "bijwerk": self.os.versie, "systeem": self.os.versie, "vorige": vorige_versie() or "geen",
                "draai": "op zijn kop" if i["draai"] in ("180", "90") else "gewoon"}.get(wat, "")

    def toets(self, k):
        wat = self.rij[1]
        if k in ("links", "rechts"):
            if wat in ("volume", "geluid"):
                self.os.volume(self.os.inst["volume"] + (10 if k == "rechts" else -10), bewaar=False)
                self.vuil = True
                piep()
            elif wat in self.AANUIT:
                self.kies(self.rij)
            elif wat in ("thema", "beeld"):
                kies_thema(self.os, 1 if k == "rechts" else -1)
            return
        if self.vuil and k != "a":
            self.vuil = False
            self.os.inst.bewaar()            # een keer, niet bij elke druk
        super().toets(k)

    def kies(self, rij):
        i, wat = self.os.inst, rij[1]
        if wat in self.AANUIT:
            i[wat] = not i.get(wat, True)
            i.bewaar()
            if wat == "menumuziek":
                self.os.thema()
        elif wat == "draai":
            self.os.draai_scherm()
        elif wat != "volume":
            self.os.duw({"geluid": Geluid, "beeld": Beeld, "wifi": Wifi, "systeem": Systeem, "thema": Kleuren, "bijwerk": Bijwerk,
                         "reserve": Reserve, "vorige": Vorige, "over": Over}[wat](self.os))


class Instel(Groep):
    titel = "Instellingen"
    RIJEN = [("Geluid", "geluid", "geluid", "Hoe hard, en het muziekje in het menu."), ("Beeld", "beeld", "kleur", "Kleuren, de klok en de intro."),
             ("Wifi", "wifi", "wifi", "Nodig voor de winkel, YouTube en grote games."), ("Systeem", "systeem", "instellingen", "Bijwerken, reservekopie en hoe het met je case gaat.")]


class Geluid(Groep):
    titel = "Geluid"
    RIJEN = [("Volume", "volume", "geluid", "Links is zachter, rechts is harder."), ("Menumuziek", "menumuziek", "muziek", "Het muziekje in dit menu.")]


class Beeld(Groep):
    titel = "Beeld"
    RIJEN = [("Kleuren", "thema", "kleur", "Geef het menu een andere kleur."), ("Klok", "klok", "klok", "De tijd bovenin. Die klopt als je wifi hebt."),
             ("Intro", "intro", "youtube", "Het filmpje als je hem aanzet. Een knop slaat hem over."), ("Scherm draaien", "draai", "draai", "Staat het beeld op zijn kop? Druk op A.")]


class Systeem(Groep):
    titel = "Systeem"
    RIJEN = [("Bijwerken", "bijwerk", "bijwerk", "Kijk of er een nieuwe ZAKBOY OS is."), ("Reservekopie", "reserve", "bewaar", "Bewaar je scores en je opgeslagen spellen."),
             ("Vorige versie", "vorige", "opnieuw", "Werkt de nieuwe niet goed? Ga terug. Je kunt altijd weer vooruit."), ("Over", "over", "info", "Versie, warmte, geheugen en stroom.")]


def kies_thema(os_, stap=0, naam=None):
    lijst, nu = list(THEMAS), os_.inst.get("thema")
    os_.inst["thema"] = naam or lijst[(lijst.index(nu) + stap) % len(lijst) if nu in lijst else 0]
    os_.inst.bewaar()
    zet_thema(os_.inst["thema"])


class Kleuren(Lijst):
    """Je ziet de kleur meteen als je erop staat. A houdt hem, B zet de oude terug."""
    titel, kleur, hulp = "Kleuren", KL, [("a", "Deze"), ("b", "Laat maar")]

    def __init__(self, os_):
        super().__init__(os_)
        self.oud = os_.inst.get("thema") if os_.inst.get("thema") in THEMAS else "Origineel"
        self.n = list(THEMAS).index(self.oud)

    def maak(self):
        return [(t,) for t in THEMAS]

    def toets(self, k):
        if k == "b":
            zet_thema(self.oud)
            return self.os.terug()
        super().toets(k)
        if self.os.stapel[-1] is self:
            zet_thema(self.rij[0])

    def kies(self, rij):
        kies_thema(self.os, naam=rij[0])
        self.os.terug()

    def kant(self, rij):
        return dict(plaat=dict(naam=rij[0], kleur=Ui.accent, figuur="kleur"), kop=rij[0], tekst="Zo ziet het hele menu eruit.")

    def teken(self, u):
        super().teken(u)
        for i, (menu, fel) in enumerate(THEMAS.values()):      # twee vakjes per rij: het menu en de felle kleur
            y = 62 + i * self.hoog + 9
            u.blok(304, y, 64, 28, (250, 250, 250))
            u.blok(306, y + 2, 30, 24, menu)
            u.blok(336, y + 2, 30, 24, fel)


# --- reservekopie --------------------------------------------------------------
class Reserve(Lijst):
    """Een reservekopie van scores, opgeslagen spellen en instellingen in ZAKBOY > reservekopie (een gewone zip)."""
    titel, kleur = "Reservekopie", KL

    @property
    def hulp(self):
        return [] if self.wakker else [("a", "Terugzetten" if self.rij[1] else "Bewaar"), ("b", "Terug")]

    def maak(self):
        return [("Nu bewaren", None)] + [(t[0].upper() + t[1:], p) for t, p in reserve.lijst(DATA)]

    def icoon(self, rij):
        return "opnieuw" if rij[1] else "bewaar"

    def kant(self, rij):
        return dict(plaat=dict(naam=rij[0], kleur=Ui.accent, figuur=self.icoon(rij)), kop="" if rij[1] else "Alles veilig",
                    tekst="Zet je spellen en scores terug zoals ze toen waren." if rij[1] else "Scores, opgeslagen spellen en instellingen. Je wifi gaat niet mee.")

    def toets(self, k):
        if not self.wakker:                  # hij schrijft op de kaart: even wachten
            super().toets(k)

    def doe(self, kop, werk):
        self.rijen, self.leeg, self.wakker = [], kop + "\nNiet uitzetten!", True

        def draad():
            m = werk()
            self.melding, self.n = m, 0
            self.rijen = self.maak()
            self.wakker = False
        threading.Thread(target=draad, daemon=True).start()

    def kies(self, rij):
        if rij[1]:
            return self.os.duw(Vraag(self.os, "Terugzetten", "Deze kopie terugzetten?\nNieuwere scores worden dan oud. Ik maak eerst een kopie van nu.",
                                     lambda: self.doe("Terugzetten", lambda: self.zet_terug(rij[1])), kleur=KL, icoon="opnieuw"))
        self.os.inst.bewaar()
        self.doe("Bewaren", self.bewaar)

    @staticmethod
    def bewaar():
        try:
            n, _ = reserve.maak(DATA, THUIS)
            return f"Bewaard! Er zitten {n} bestanden in."
        except Exception as fout:
            print("reserve:", fout, flush=True)
            return "Dat lukte niet. Is de kaart vol?"

    def zet_terug(self, naam):
        try:
            try:
                n = reserve.zet_terug(DATA, THUIS, naam)
                m = f"Klaar! {n} bestanden teruggezet."
            except reserve.Half as fout:
                m = f"Mislukt. Zet nr {int(reserve.NAAM.fullmatch(fout.args[0])[1])} terug: alles van net."
            self.os.inst.update(Instellingen())
            zet_thema(self.os.inst["thema"])
            self.os.volume(self.os.inst["volume"], bewaar=False)
            self.os.vergeet_platen()
            return m
        except Exception as fout:
            print("reserve:", repr(fout), flush=True)
            wat = "Deze kopie is stuk." if isinstance(fout, reserve.Stuk) else "De kaart is vol." if isinstance(fout, reserve.Vol) else "Dat lukte niet."
            return wat + " Er is niets veranderd."


# --- wifi ------------------------------------------------------------------------
def nm(*wat, wacht=20):
    return draai(["nmcli", *wat], wacht)


def velden(regel, n):
    """nmcli -t zet : tussen de velden en \\ voor een : die bij de naam hoort."""
    return [re.sub(r"\\(.)", r"\1", d) for d in re.split(r"(?<!\\):", regel, maxsplit=n - 1)]


def wifi_fout(t, naam, beveiliging=""):
    """Van de Engelse melding van nmcli naar (soort, kop + uitleg)."""
    k = t.lower()
    if "secrets were required" in k or "802-11-wireless-security" in k or "invalid passphrase" in k or "supplicant" in k:
        return "wachtwoord", "Het wachtwoord klopt niet\nLet op hoofdletters en op de 0 en de O."
    if "no network with ssid" in k or "could not be found" in k or "no wi-fi network" in k:
        return "weg", f"Ik zie {naam} niet meer\nGa dichter bij de wifi zitten."
    if "ip configuration" in k or "dhcp" in k or "ip-config" in k:
        return "adres", "De wifi geeft geen plek\nZet je wifi-kastje uit en weer aan."
    if "not running" in k or "no suitable device" in k or "no wi-fi device" in k:
        return "stuk", "De wifi van je case doet het niet\nZet de case uit en weer aan."
    if "WPA3" in beveiliging and "WPA2" not in beveiliging:
        return "anders", "Deze wifi past misschien niet\nHij gebruikt alleen WPA3. Zet WPA2 aan op je wifi-kastje."
    if "timeout" in k or "timed out" in k or "took too long" in k:
        return "traag", "Het duurde te lang\nGa dichter bij de wifi zitten en probeer het nog eens."
    return "anders", "Het lukte niet\nProbeer het nog een keer."


class Wifi(Lijst):
    """Rijen: (naam, verbonden, sterkte 0-100, beveiliging, bekend). De laatste rij is voor een wifi die zijn naam niet laat zien."""
    titel, kleur, leeg_icoon = "Wifi", KL, "geen_wifi"
    ANDER = ("Andere wifi...", False, -1, "", False)

    def __init__(self, os_):
        super().__init__(os_)
        self.nog, self.fout, self.vorig_ww = None, "", ""      # nog = (woord, functie) voor A als er geen lijst is
        self.zoek()

    @property
    def hulp(self):
        if self.wakker:
            return [("b", "Terug")]
        r = self.rij
        if not r:
            return [("a", self.nog[0] if self.nog else ""), ("x", "Zoek opnieuw"), ("b", "Terug")]
        return [("a", "" if r[1] else "Verbind"), ("x", "Zoek opnieuw"), ("y", "Vergeet" if r[4] else ""), ("b", "Terug")]

    # -- zoeken
    def zoek(self, melding=""):
        self.leeg, self.wakker, self.nog, self.fout, self.rijen = "Ik zoek wifi", True, None, "", []
        threading.Thread(target=self._zoek, args=(melding,), daemon=True).start()

    def _mis(self, tekst, nog=None):
        self.leeg, self.nog, self.rijen, self.wakker = tekst, nog, [], False

    def _zoek(self, melding=""):
        for keer in range(8):                # het menu is er eerder dan de wifi: net na het aanzetten even geduld
            ok, t = nm("-t", "-f", "WIFI", "radio")
            if ok or "not running" not in t.lower():
                break
            self.leeg = "De wifi start nog op\nEen paar tellen."
            if self not in self.os.stapel:
                return
            time.sleep(2)
        if not ok:
            print("wifi:", t[:200], flush=True)
            return self._mis("De wifi van je case doet het niet\nZet de case uit en weer aan.")
        if "disabled" in t:
            return self._mis("De wifi staat uit\nZal ik hem aanzetten?", ("Zet aan", self.zet_aan))
        ok, t = nm("-t", "-f", "IN-USE,SIGNAL,SECURITY,SSID", "dev", "wifi", "list", "--rescan", "yes", wacht=30)
        if not ok:
            print("wifi:", t[:200], flush=True)
            return self._mis("Zoeken lukte niet\nWacht even en zoek dan opnieuw.")
        bekend = {velden(r, 2)[0] for r in nm("-t", "-f", "NAME,TYPE", "connection", "show")[1].splitlines() if r.endswith("wireless")}
        netten = {}
        for r in t.splitlines():
            d = velden(r, 4)
            if len(d) == 4 and d[3]:
                sterk = int(d[1]) if d[1].isdigit() else 0
                oud = netten.get(d[3])
                if not oud or d[0] == "*" or not oud[1] and sterk > oud[2]:
                    netten[d[3]] = (d[3], d[0] == "*", sterk, d[2], d[3] in bekend)
        if not netten:
            return self._mis("Geen wifi gevonden\nDe case ziet alleen 2,4 GHz, geen 5 GHz.", ("Naam typen", lambda: self.kies(self.ANDER)))
        self.n, self.melding = 0, melding
        self.rijen = sorted(netten.values(), key=lambda n: (not n[1], not n[4], -n[2])) + [self.ANDER]
        self.wakker = False

    def zet_aan(self):
        self.leeg, self.wakker, self.nog = "Wifi aanzetten", True, None

        def werk():
            nm("radio", "wifi", "on")
            time.sleep(0 if PROEF else 3)    # even tot hij netwerken ziet
            self._zoek()
        threading.Thread(target=werk, daemon=True).start()

    # -- lijst
    def icoon(self, rij):
        return "plus" if rij[2] < 0 else "sterkte" + str(1 + (rij[2] >= 35) + (rij[2] >= 55) + (rij[2] >= 75))

    def rechts_van(self, rij):
        return "" if rij[2] < 0 else "verbonden" if rij[1] else "bekend" if rij[4] else "" if rij[3] else "open"

    def kant(self, rij):
        if rij[2] < 0:
            return dict(plaat=dict(naam="ander", kleur=Ui.accent, figuur="toetsen"), tekst="Voor een wifi die niet in de lijst staat. Je typt zelf de naam.")
        hoe = "Heel sterk" if rij[2] >= 75 else "Sterk" if rij[2] >= 55 else "Een beetje zwak" if rij[2] >= 35 else "Heel zwak"
        slot = "Je bent verbonden." if rij[1] else "Je case kent hem al." if rij[4] else "Met wachtwoord." if rij[3] else "Zonder wachtwoord. Iedereen kan erop."
        return dict(plaat=dict(naam=rij[0], kleur=Ui.accent, figuur=self.icoon(rij)), kop=rij[0], tekst=f"{hoe}\n{slot}")

    def toets(self, k):
        r = self.rij
        if k == "x" and not self.wakker:
            self.zoek()
        elif k in ("a", "start") and not r:
            if self.nog and not self.wakker:
                self.nog[1]()
        elif k == "y":
            if r and r[4]:
                self.os.duw(Vraag(self.os, "Wifi vergeten", f"{r[0]} vergeten?\nDaarna moet je het wachtwoord opnieuw typen.", lambda: self.vergeet(r[0]), ja_woord="Vergeet", icoon="weg"))
        else:
            super().toets(k)

    def vergeet(self, naam):
        self.leeg, self.wakker, self.rijen = f"{naam} vergeten", True, []

        def werk():
            nm("connection", "delete", "id", naam)
            self.os.kijk_net()
            self._zoek("Vergeten.")
        threading.Thread(target=werk, daemon=True).start()

    # -- verbinden
    def kies(self, rij):
        naam, aan, sterk, slot, bekend = rij
        if sterk < 0:
            self.os.duw(Typ(self.os, "Naam van de wifi", lambda n: self.vraag_ww(n.strip(), "WPA2", True) if n.strip() else None, onthoud=False))
        elif aan:
            return
        elif "802.1X" in slot:
            self.os.duw(Bericht(self.os, "Wifi", "Deze wifi is van een school of bedrijf.\nJe hebt er een naam en een wachtwoord voor nodig. Dat kan de case niet.", icoon="slot"))
        elif bekend or not slot:
            self.verbind(naam, None, slot)
        else:
            self.vraag_ww(naam, slot)

    def vraag_ww(self, naam, slot, verstopt=False, tekst=""):
        self.os.duw(Typ(self.os, naam, lambda w: self.verbind(naam, w, slot, verstopt), tekst=tekst, wachtwoord=True))

    def verbind(self, naam, wachtwoord, slot="", verstopt=False):
        self.leeg, self.wakker, self.nog, self.rijen = f"Verbinden\n{naam}", True, None, []

        def werk():
            if wachtwoord is not None:       # een oude met dezelfde naam zit anders in de weg
                nm("connection", "delete", "id", naam)
            ok, t = nm("-w", "40", "dev", "wifi", "connect", naam, *(["password", wachtwoord] if wachtwoord is not None else []), *(["hidden", "yes"] if verstopt else []), wacht=50)
            if ok:
                self.os.kijk_net()
                _, net = nm("-t", "-f", "CONNECTIVITY", "general")
                self._zoek("Deze wifi wil dat je inlogt. Open de Browser." if "portal" in net else "Verbonden, maar er is geen internet." if net.strip() in ("none", "limited")
                           else f"Verbonden met {naam}!")
                return
            print("verbinden:", t.replace(wachtwoord or "\0", "***")[:200], flush=True)
            if wachtwoord is not None:       # alleen wat we net zelf maakten; een bekende wifi blijft bewaard
                nm("connection", "delete", "id", naam)
            self.fout, tekst = wifi_fout(t, naam, slot)
            if self.fout == "wachtwoord":
                self._mis(tekst, ("Typ opnieuw", lambda: self.vraag_ww(naam, slot, verstopt, wachtwoord or "")))
            else:
                self._mis(tekst, ("Nog een keer", lambda: self.verbind(naam, wachtwoord, slot, verstopt)))
        threading.Thread(target=werk, daemon=True).start()


# --- typen -----------------------------------------------------------------------
class Typ(Scherm):
    """Een woord typen. klaar(tekst) wordt aangeroepen na Start.

    tekst        wat er al staat
    wachtwoord   wifi: minstens 8 tekens, R verbergt het, en het komt nooit bij de eerdere woorden
    eerder       woorden om uit te kiezen, naast wat je vroeger typte      onthoud = dit woord later ook voorstellen
    """
    kleur, HOEVEEL, stil = KL, 12, ("wis_op",)

    def __init__(self, os_, titel, klaar, kleur=KL, tekst="", wachtwoord=False, eerder=(), onthoud=True):
        super().__init__(os_)
        self.titel, self.klaar, self.t, self.kleur, self.begin = titel, klaar, tekst, kleur, tekst
        self.wachtwoord, self.onthoud, self.toon, self.melding = wachtwoord, onthoud and not wachtwoord, True, ""
        oud = os_.inst.get("woorden")
        oud = [w for w in oud if isinstance(w, str)] if isinstance(oud, list) and self.onthoud else []
        self.eerder = tuple(dict.fromkeys(w for w in [*eerder, *oud] if w.strip()))
        self.bord, self.plek, self.op_woord, self.wis_op = Bord(), (0, 0.5, "klein"), None, 0.0      # op_woord = je staat op een eerder woord

    @property
    def hulp(self):
        return [("a", "Kies" if self.op_woord is not None else "Typ"), ("b", "Wis" if self.t else "Terug"), ("start", "Klaar" if self.t else ""), ("select", "Stop")]

    @property
    def woorden(self):
        """Hooguit vier eerdere woorden die passen bij wat je al typte."""
        t = self.t.strip().lower()
        r = [w for w in self.eerder if w.lower() != t and w.lower().startswith(t)] or [w for w in self.eerder if len(t) > 1 and t in w.lower() and w.lower() != t]
        return r[:4]

    def tik(self, dt, knoppen):
        if "b" in self.os.vast and self.t:   # B vasthouden veegt door, maar gaat nooit vanzelf terug
            self.wis_op += dt
            if self.wis_op > 0.5:
                self.t, self.wis_op = self.t[:-1], 0.42
        else:
            self.wis_op = 0.0
        super().tik(dt, knoppen)
        self.plek = (self.bord.r, self.bord.x, self.bord.blad)

    def erbij(self, c):
        if len(self.t) < (63 if self.wachtwoord else 120):
            self.t += c

    def af(self):
        t = self.t
        if not t:
            return
        if self.wachtwoord and len(t) < 8:
            self.melding = "Een wifi-wachtwoord heeft minstens 8 tekens."
            return
        if self.onthoud and t.strip():
            i = self.os.inst
            oud = i.get("woorden")
            i["woorden"] = ([t.strip()[:30]] + [w for w in (oud if isinstance(oud, list) else []) if w != t.strip()[:30]])[:self.HOEVEEL]
            i.bewaar()
        self.os.terug()
        self.klaar(t)

    def toets(self, k):
        self.melding = ""
        w = self.woorden
        if self.op_woord is not None and (not w or k not in ("op", "neer", "links", "rechts", "a")):
            self.op_woord = None
        if self.op_woord is not None:
            if k == "a":
                self.t, self.op_woord = w[min(self.op_woord, len(w) - 1)], None
            elif k == "neer":
                self.op_woord, self.bord.r = None, 0
            elif k == "op":
                self.op_woord, self.bord.r = None, len(self.bord.rijen) - 1
            else:
                self.op_woord = (min(self.op_woord, len(w) - 1) + (1 if k == "rechts" else -1)) % len(w)
        elif k in ("op", "neer", "links", "rechts"):
            r = self.bord.r
            binnen = self.bord.beweeg(k)
            if w and (not binnen or k == "neer" and self.bord.r < r):
                self.op_woord = 0
        elif k == "a":
            c = self.bord.druk()
            if c == "klaar":
                self.af()
            elif c == "wis":
                self.t = self.t[:-1]
            elif c:
                self.erbij(c)
        elif k == "y":
            self.erbij(" ")
        elif k == "b":
            if not self.t:
                return self.os.terug()
            self.t = self.t[:-1]
        elif k == "x":
            self.bord.hoofd()
        elif k == "l":
            self.bord.tekens()
        elif k == "r" and self.wachtwoord:
            self.toon = not self.toon
        elif k == "start" and "select" not in self.os.vast:
            self.af()
        elif k == "select":
            if self.t in ("", self.begin):
                self.os.terug()
            else:
                self.os.duw(Vraag(self.os, "Stoppen", "Wil je stoppen?\nWat je typte is dan weg.", self.os.terug, ja_woord="Stop", nee_woord="Typ verder", kleur=self.kleur, icoon="toetsen"))

    def teken(self, u):
        k = self.balk(u)
        v, w = donker(k, 0.28), op(k)
        # het veld
        u.blok(RAND, 62, B - 2 * RAND, 52, w)
        ruimte = B - 2 * RAND - 32
        if self.wachtwoord:
            t = "Verberg" if self.toon else "Toon"
            b = u.breedte(t, 18) + 36
            ruimte -= b + 12
            x = B - RAND - b - 10
            u.blok(x, 76, 24, 24, k)
            u.tekst("R", x + 12, 76, 18, w, True, "midden", hoog=24)
            u.tekst(t, x + 31, 62, 18, k, hoog=52)
        x = RAND + 14
        if self.wachtwoord and not self.toon:
            n = min(len(self.t), int(ruimte // 20))
            for i in range(n):
                u.schijf(x + 6 + i * 20, 88, 6, k)
            x += n * 20
        else:
            t = self.t.replace(" ", "\u00a0")
            while u.breedte(t, 28) > ruimte:
                t = t[1:]
            x += u.tekst(t, x, 62, 28, k, hoog=52)
        u.blok(x + 3, 73, 3, 30, k)
        # eerdere woorden
        top, ww = 124, self.woorden
        if self.melding:                     # tussen het veld en de toetsen: zo ligt hij nergens overheen
            u.blok(RAND, top, B - 2 * RAND, 36, Ui.accent)
            u.tekst(self.melding, RAND + 12, top, 20, op(Ui.accent), True, breed=B - 2 * RAND - 24, hoog=36)
            top += 46
        elif self.eerder:
            x = RAND
            for i, t in enumerate(ww):
                b = min(230, u.breedte(t, 20, True) + 26)      # vet is breder: zo verspringt er niets
                if x + b > B - RAND:
                    break
                aan = i == self.op_woord
                kv = Ui.accent if aan else donker(k, 0.28)
                u.blok(x, top, b, 36, kv)
                u.tekst(t, x + 12, top, 20, op(kv), aan, breed=b - 24, hoog=36)
                x += b + 6
            top += 46
        # de toetsen
        rijen = self.bord.rijen
        kb, kh = (B - 2 * RAND + 5) / 10, (438 - top + 5) / len(rijen)
        for r, rij in enumerate(rijen):
            for toets in rij:
                soort, t, plek, breed = toets
                aan = self.op_woord is None and r == self.bord.r and toets == self.bord.toets
                x, y, b, h = round(RAND + plek * kb), round(top + r * kh), round(breed * kb) - 5, round(kh) - 5
                kv = Ui.accent if aan else v
                u.blok(x, y, b, h, kv)
                kl = op(kv)
                if soort == "teken":
                    u.tekst(t, x + b / 2, y, 28, kl, True, "midden", hoog=h)
                elif soort == "wis":
                    u.icoon("wis", x + (b - 28) / 2, y + (h - 28) / 2, 28, kl)
                else:
                    knop = {"hoofd": "X", "tekens": "L", "letters": "L", "spatie": "Y"}.get(soort)
                    if soort == "hoofd" and self.bord.blad == "groot":
                        t = "abc"
                    tb = u.breedte(t, 22, True) + (32 if knop else 0)
                    x += (b - tb) / 2
                    if knop:                 # deze toets heeft ook een eigen knop op de case
                        u.blok(x, y + (h - 24) // 2, 24, 24, kl)
                        u.tekst(knop, x + 12, y + (h - 24) // 2, 18, kv, True, "midden", hoog=24)
                        x += 32
                    u.tekst(t, x, y, 22, kl, True, hoog=h)


# --- over deze case ----------------------------------------------------------------
def stroom_tekst(ruw):
    """get_throttled in gewone woorden: (goed, tekst). Bit 0-3 = nu, bit 16-19 = sinds het aanzetten."""
    try:
        n = int(str(ruw).replace("throttled=", ""), 16)
    except ValueError:
        return True, "Kan ik niet meten"
    if n & 1:
        return False, "Te weinig! Laad hem op"
    if n & 0b1110:
        return False, "Hij is te warm en doet rustig aan" if n & 0b1100 else "Hij doet rustig aan"
    if n & 1 << 16:
        return False, "Zakte even weg. Bijna leeg?"
    if n & 0b1110 << 16:
        return True, "Goed. Hij was even te warm"
    return True, "Goed"


def warmte_tekst(graden):
    if not graden:
        return True, "Kan ik niet meten"
    return graden < 75, f"{graden} graden, " + ("lekker koel" if graden < 50 else "prima" if graden < 65 else "best warm" if graden < 75 else "te warm! Even pauze")


def grootte(n):
    return f"{n / 1e9:.1f} GB".replace(".", ",") if n >= 1e9 else f"{int(n // 1000000)} MB"


class Over(Scherm):
    titel, kleur, hulp, stil = "Over", KL, [("b", "Terug")], ("klok",)

    def __init__(self, os_):
        super().__init__(os_)
        self.klok, self.ip = 0.0, "geen wifi"
        self.r = self.meet()
        if not PROEF:
            threading.Thread(target=self._adres, daemon=True).start()

    def _adres(self):
        _, ip = draai(["hostname", "-I"])
        self.ip = (ip.split() or ["geen wifi"])[0]

    def meet(self):
        """[(icoon, naam, waarde, goed)]"""
        mem = {a: int(b) // 1024 for a, b in re.findall(r"(\w+):\s+(\d+)", lees("/proc/meminfo", ""))}
        vrij, alles = mem.get("MemAvailable", 0), mem.get("MemTotal", 0)
        graden = lees("/sys/class/thermal/thermal_zone0/temp", "0")
        warm = warmte_tekst(int(graden) // 1000 if graden.isdigit() else 0)
        kracht = stroom_tekst(lees("/sys/devices/platform/soc/soc:firmware/get_throttled", "?"))
        try:
            kaart = shutil.disk_usage(DATA).free
        except OSError:
            kaart = None
        return [("info", "Versie", f"ZAKBOY OS {self.os.versie}", True), ("accu", "Stroom", kracht[1], kracht[0]), ("warm", "Warmte", warm[1], warm[0]),
                ("apps", "Geheugen", f"{vrij} van {alles} MB vrij" if alles else "Kan ik niet meten", not alles or vrij > 60),
                ("bewaar", "Kaart", "Kan ik niet lezen" if kaart is None else grootte(kaart) + " vrij", kaart is not None and kaart > 200e6)]

    def tik(self, dt, knoppen):
        self.klok += dt
        if self.klok > 3:                    # warmte en stroom blijven meelopen
            self.klok, r = 0.0, self.meet()
            if r != self.r:
                self.r = r
        super().tik(dt, knoppen)

    def teken(self, u):
        k = self.balk(u)
        hoog = 54
        rijen = self.r + [("wifi" if self.os.net else "geen_wifi", "Adres", self.ip, True)]
        for i, (icoon, naam, waarde, goed) in enumerate(rijen):
            y = 66 + i * (hoog + 6)
            kv = donker(k, 0.28) if goed else Ui.accent
            kl = op(kv)
            u.blok(12, y, B - 24, hoog, kv)
            u.icoon(icoon if goed else "fout", 26, y + 14, 26, kl)
            u.tekst(naam, 66, y, 20, kl, hoog=hoog)
            u.tekst(waarde, 190, y, 22, kl, True, breed=B - 24 - 190, hoog=hoog)


# --- bijwerken en de vorige versie -------------------------------------------------------
BIJWERK_VRAAG = os.environ.get("ZAKBOY_BIJWERK_VRAAG", "/var/lib/zakboy-bijwerk/vraag")
BIJWERK_STAND = os.environ.get("ZAKBOY_BIJWERK_STAND", "/run/zakboy-bijwerk/stand.json")
VORIGE_MAP = os.environ.get("ZAKBOY_VORIGE", "/opt/zakboy-vorige")
KEUZE = os.path.join(THUIS, "versie-vorige")      # hierin staat welke oude versie start.sh moet starten; geen bestand = de nieuwste


def vorige_versie():
    """"1.5", of None als er geen vorige versie op de case staat."""
    if not os.path.isfile(os.path.join(VORIGE_MAP, "zakboy.py")):
        return None
    return lees(os.path.join(VORIGE_MAP, "VERSIE"), "onbekend") or "onbekend"


def ben_vorige():
    """Draaien we nu zelf als vorige versie? (Dan is er een nieuwere.)"""
    return os.path.realpath(HIER) == os.path.realpath(VORIGE_MAP)


class Vorige(Scherm):
    """Terug naar de vorige ZAKBOY OS, en weer vooruit. start.sh leest het bestandje KEUZE; de case moet daarvoor opnieuw starten.
    De oude versie kent dit scherm niet: daarom vraagt kies.py bij elke start of je weer naar de nieuwe wilt."""
    titel, kleur = "Vorige versie", KL

    def __init__(self, os_):
        super().__init__(os_)
        self.oud, self.vooruit, self.bezig, self.mis = vorige_versie(), ben_vorige(), False, ""

    @property
    def hulp(self):
        if self.bezig:
            return []
        return [("a", "" if not (self.oud or self.vooruit) else "Naar de nieuwe" if self.vooruit else f"Terug naar {self.oud}"), ("b", "Laat zo" if self.oud or self.vooruit else "Terug")]

    def toets(self, k):
        if self.bezig:
            return
        if k == "a" and (self.oud or self.vooruit):
            try:
                if self.vooruit:
                    if os.path.exists(KEUZE):
                        os.remove(KEUZE)
                else:
                    schrijf_veilig(KEUZE, self.oud)
            except OSError as fout:
                print("vorige:", fout, flush=True)
                self.mis = "Dat lukte niet. Is de kaart vol?"
                return
            self.os.inst.bewaar()
            self.bezig = True
            if not PROEF:                    # opnieuw starten, niet alleen de schil: net na bijwerken draait nog de oude start.sh
                threading.Thread(target=self._herstart, daemon=True).start()
        else:
            super().toets(k)

    def _herstart(self):
        ok, t = draai(["systemctl", "reboot"])
        if not ok:
            print("herstart:", t[:200], flush=True)
            self.bezig, self.mis = False, "Zet de case zelf uit en weer aan."

    def teken(self, u):
        k = self.balk(u)
        if self.bezig:
            u.staat("opnieuw", "Opnieuw starten", "Even geduld.", k)
        elif self.vooruit:
            u.staat("opnieuw", "Weer naar de nieuwe versie?", f"Je hebt nu {self.os.versie}. Je spellen en scores blijven staan.", k)
        elif not self.oud:
            u.staat("info", "Er is geen vorige versie", "Die komt er vanzelf als je bijwerkt. Dan kun je altijd terug.", k)
        else:
            u.staat("opnieuw", f"Terug naar ZAKBOY OS {self.oud}?",
                    f"Je spellen en scores blijven staan.\n\nWeer naar {self.os.versie}? Dat vraagt je case elke keer als je hem aanzet. Druk dan op A.", k)
        if self.mis:
            u.melding(self.mis, k)


class Bijwerk(Scherm):
    """ZAKBOY OS bijwerken via internet. Het echte werk doet de dienst zakboy-bijwerk (als root): die haalt de lijst van de
    winkel, controleert elk bestand en schakelt pas om als alles klopt. Dit scherm vraagt alleen en laat zien."""
    titel, kleur, stil = "Bijwerken", KL, ("klok",)

    def __init__(self, os_):
        super().__init__(os_)
        self.id, self.stand, self.klok = int(time.time() * 1000) % 10 ** 9, {}, 0.0
        self.vraag("kijk")

    def vraag(self, wat):
        self.id += 1
        self.stand, self.klok = {"stand": "wacht"}, 0.0
        try:
            schrijf_veilig(BIJWERK_VRAAG, json.dumps({"wat": wat, "id": self.id}))
        except OSError as fout:
            print("bijwerk:", fout, flush=True)
            self.stand = {"stand": "fout", "tekst": "Bijwerken kan nu niet\nZet de case uit en weer aan."}

    @property
    def wakker(self):
        return self.stand.get("stand") in ("wacht", "bezig")

    def tik(self, dt, knoppen):
        self.klok += dt
        if self.wakker and int(self.klok * 4) != int((self.klok - dt) * 4):
            try:
                with open(BIJWERK_STAND, encoding="utf-8") as f:
                    st = json.load(f)
                if st.get("id") == self.id and st != self.stand:
                    self.stand, self.klok = st, 0.0
            except (OSError, ValueError, AttributeError):
                pass
            if self.stand.get("stand") == "wacht" and self.klok > 40:
                self.stand = {"stand": "fout", "tekst": "Ik krijg geen antwoord\nZet de case uit en weer aan."}
            elif self.stand.get("stand") == "bezig" and self.klok > 180:      # drie minuten geen stap verder
                self.stand = {"stand": "fout", "tekst": "Het bijwerken staat stil\nZet de case uit en weer aan. De oude versie werkt nog."}
        super().tik(dt, knoppen)

    @property
    def hulp(self):
        return {"nieuw": [("a", "Bijwerken"), ("b", "Later")], "klaar": [("a", "Opnieuw starten")], "fout": [("a", "Nog een keer"), ("x", "Wifi"), ("b", "Terug")],
                "bezig": []}.get(self.stand.get("stand"), [("b", "Terug")])

    def toets(self, k):
        st = self.stand.get("stand")
        if k == "a" and st == "nieuw":
            self.vraag("doe")
        elif k == "a" and st == "fout":
            self.vraag("kijk")
        elif k == "x" and st == "fout":
            self.os.duw(Wifi(self.os))
        elif k == "a" and st == "klaar":
            self.os.inst.bewaar()
            raise SystemExit(0)              # start.sh start meteen de nieuwe versie
        elif k == "b" and st not in ("bezig", "klaar"):
            self.os.terug()

    def teken(self, u):
        k, st = self.balk(u), self.stand
        s, v = st.get("stand"), st.get("versie", "?")
        if s == "wacht":
            u.staat(None, "Even kijken op internet", f"Je hebt nu {self.os.versie}", k, self.os.tel)
        elif s == "bij":
            u.staat("vink", "Je hebt de nieuwste", f"ZAKBOY OS {self.os.versie}. Je hoeft niets te doen.", k)
        elif s == "nieuw":
            u.staat("bijwerk", f"Nieuw: ZAKBOY OS {v}", st.get("uitleg", ""), k)
        elif s == "bezig":
            van, klaar = max(1, st.get("van", 1)), st.get("klaar", 0)
            u.staat(None, f"Bijwerken naar {v}", f"{klaar} van {van} bestanden\nNiet uitzetten!", k, self.os.tel)
            u.voortgang(RAND, HULP_Y - 54, B - 2 * RAND, klaar / van, k, 28)
        elif s == "klaar":
            u.staat("vink", f"Klaar! {v} staat erop", "Druk op A om opnieuw te starten.", k)
        elif s == "fout":
            # de dienst zet soms een computernaam tussen haakjes erachter, zoals (URLError): die zegt niemand iets
            kop, _, rest = re.sub(r"\n\(\w+\)$|\n\w*(Error|Exception)\w*$", "", str(st.get("tekst", "Er ging iets mis."))).partition("\n")
            u.staat("fout", kop.rstrip(".:"), rest or "Er is niets veranderd.", k)


# --- uitzetten --------------------------------------------------------------------------
class Uit(Lijst):
    titel, kleur = "Uitzetten", KLEUR["uit"]

    @property
    def hulp(self):
        return [("a", "Zet uit" if self.rij[1] == "poweroff" else "Start opnieuw"), ("b", "Terug")] if self.rijen else []

    def maak(self):
        return [("Uitzetten", "poweroff"), ("Opnieuw starten", "reboot")]

    def icoon(self, rij):
        return "uit" if rij[1] == "poweroff" else "opnieuw"

    def kant(self, rij):
        return dict(plaat=dict(naam=rij[0], kleur=Ui.accent, figuur=self.icoon(rij)), tekst="Alles is bewaard. Wacht tot het scherm uit is en zet dan pas de schakelaar om."
                    if rij[1] == "poweroff" else "Doet hij raar? Dit helpt vaak.")

    def toets(self, k):
        if self.rijen:                       # hij gaat al uit: niets meer doen
            super().toets(k)

    def kies(self, rij):
        self.os.inst.bewaar()
        self.leeg, self.leeg_icoon = ("Tot zo!\nWacht tot het scherm uit is." if rij[1] == "poweroff" else "Tot zo!\nHij start opnieuw."), self.icoon(rij)
        self.rijen = []
        if not PROEF:
            threading.Thread(target=self._doe, args=(rij[1],), daemon=True).start()

    def _doe(self, wat):
        ok, t = draai(["systemctl", wat])
        if not ok:
            print("uit:", t[:200], flush=True)
            self.melding, self.rijen = "Dat lukte niet. Probeer het nog een keer.", self.maak()
