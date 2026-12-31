"""De app store van ZAKBOY OS: lijst ophalen, apps binnenhalen, nakijken en weggooien. Zonder scherm (dat doet zakboy.py).

Elk bestand moet precies de vingerafdruk (sha256) hebben die in de lijst staat, anders komt het er niet op.
Halen gaat via een rij: vraag(app) geeft een Haal terug (hoe ver, gelukt of niet) en loopt door, ook als je een ander scherm opent. Nooit twee tegelijk.
Soorten: spel (een rom in ZAKBOY > spellen), python (een eigen programma), site (een website als app).
"""
import errno
import hashlib
import itertools
import json
import os
import re
import shutil
import threading

from platen import Platen

ADRES = os.environ.get("ZAKBOY_WINKEL", "https://thomheijdemann.github.io/zakboy-winkel/winkel.json")
MAX = 40 * 1024 * 1024
SOORTEN = ("spel", "python", "site")
SYSTEEM = {"gb": ".gb", "gbc": ".gbc", "gba": ".gba", "nes": ".nes", "snes": ".sfc"}


class Fout(Exception):
    """Een fout die je zo aan de speler kunt laten zien."""


class Gestopt(Fout):
    """Je drukte op Stop."""


class Haal:
    """Een app die gehaald wordt. stand: wacht, bezig, klaar, fout of gestopt."""

    def __init__(self, a):
        self.a, self.deel, self.stand, self.tekst, self.gezien = a, 0.0, "wacht", "", False

    @property
    def loopt(self):
        return self.stand in ("wacht", "bezig")


def _open(url, wacht=25):
    if not url.startswith("https://") and not os.environ.get("ZAKBOY_WINKEL"):
        raise Fout("Dit adres is niet veilig.")
    import urllib.request                    # pas hier: dit laden kost bij het opstarten te veel tijd
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ZAKBOY-OS"}), timeout=wacht)


def klopt(a):
    """Alleen nette regels uit de lijst: zo kan een app nooit buiten zijn eigen map schrijven."""
    try:
        if not re.fullmatch(r"[a-z0-9-]{1,40}", a["id"]) or a["soort"] not in SOORTEN or not isinstance(a["versie"], int) or not a["naam"]:
            return False
        for b in a.get("bestanden", []):
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._-]{0,60}", b["naam"]) or not re.fullmatch(r"[0-9a-f]{64}", b["sha256"]):
                return False
            if not 0 < b["maat"] <= MAX or not isinstance(b["url"], str):
                return False
        if a["soort"] == "spel":
            return len(a["bestanden"]) == 1 and a["bestanden"][0]["naam"].endswith(SYSTEEM[a["systeem"]])
        if a["soort"] == "python":
            return any(b["naam"] == "main.py" for b in a["bestanden"])
        return a["url"].startswith("https://")
    except (KeyError, TypeError, AttributeError):
        return False


class Winkel:
    def __init__(self, data, thuis):
        self.data, self.thuis = data, thuis
        self.map = os.path.join(os.path.dirname(os.path.dirname(thuis)), ".local", "share", "zakboy-apps")
        self.lijst_pad, self.heb_pad = os.path.join(thuis, "winkel.json"), os.path.join(thuis, "apps.json")
        self.slot, self._lijst_slot, self._ververst = threading.RLock(), threading.Lock(), 0      # slot = heb, apps.json, de mappen en de rij
        self.halen, self._rij, self._nu, self._mis, self._wissers, self._teller = {}, [], None, 0, [], itertools.count(1)
        self.gewijzigd = lambda: None        # de schil zet hier iets neer: er is een app begonnen, klaar of gestopt
        self.heb = {i: a for i, a in self._lees(self.heb_pad, {}).items() if klopt(a)}
        self._herstel()
        self.lijst = [a for a in self._lees(self.lijst_pad, []) if klopt(a)]
        self.platen, self._per = Platen(os.path.join(os.path.dirname(self.map), "zakboy-platen")), (None, {})

    def _herstel(self):
        """Viel de stroom uit tijdens het halen of weggooien? Zet de oude app terug en ruim de resten op."""
        rest = []
        for map_ in (self.map, os.path.join(self.data, "zwaar")):
            try:
                namen = os.listdir(map_)
            except OSError:
                continue
            for n in namen:
                app, _, soort = n.partition(".")
                if soort == "oud" and app not in namen:
                    try:
                        os.rename(os.path.join(map_, n), os.path.join(map_, app))
                    except OSError as fout:
                        print("winkel: herstel:", n, fout, flush=True)
                elif re.fullmatch(r"oud|(nieuw|weg)\d*", soort):
                    rest.append(os.path.join(map_, n))
        for s in SYSTEEM:
            try:
                rest += [os.path.join(self.data, "spellen", s, n) for n in os.listdir(os.path.join(self.data, "spellen", s)) if n.endswith(".nieuw")]
            except OSError:
                pass
        # een programma dat er niet meer is, hoort niet bij wat je hebt: dan kun je het gewoon opnieuw halen
        self.heb = {i: a for i, a in self.heb.items() if a["soort"] != "python" or os.path.isfile(os.path.join(self.app_map(a), "main.py"))}
        self._wis(rest)

    def _wis(self, paden):
        """Grote mappen wissen duurt lang op een kaart: dat gebeurt ernaast."""
        def werk():
            for p in paden:
                if os.path.isdir(p):
                    shutil.rmtree(p, ignore_errors=True)
                else:
                    try:
                        os.remove(p)
                    except OSError:
                        pass
        if paden:
            d = threading.Thread(target=werk, daemon=True)
            self._wissers = [x for x in self._wissers if x.is_alive()] + [d]
            d.start()

    @staticmethod
    def _lees(pad, anders):
        try:
            with open(pad, encoding="utf-8") as f:
                r = json.load(f)
            return r if isinstance(r, type(anders)) else anders
        except (OSError, ValueError):
            return anders

    @staticmethod
    def _schrijf(pad, wat):
        """Alleen aanroepen met het slot van dat bestand: twee draden tegelijk pakken anders elkaars .nieuw af."""
        os.makedirs(os.path.dirname(pad), exist_ok=True)
        with open(pad + ".nieuw", "w", encoding="utf-8") as f:
            json.dump(wat, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(pad + ".nieuw", pad)

    def ververs(self):
        """Haalt de nieuwste lijst op. Lukt dat niet, dan blijft de vorige staan. Is een andere draad al bezig, dan wachten we op die."""
        was = self._ververst
        with self._lijst_slot:
            if self._ververst != was:
                return
            with _open(ADRES) as r:
                ruw = json.loads(r.read(2_000_000))
            self.lijst = [a for a in ruw.get("apps", []) if klopt(a)]
            self._schrijf(self.lijst_pad, self.lijst)
            heb = self.heb
            self.platen.opruimen(self.lijst + [a for i, a in heb.items() if i not in self._ids()])
            self._ververst += 1

    def _ids(self):
        if self._per[0] is not self.lijst:
            self._per = (self.lijst, {a["id"]: a for a in self.lijst})
        return self._per[1]

    def nieuwste(self, a):
        """Dezelfde app zoals hij nu in de winkel staat (naam, soort, plaatje). Staat hij er niet meer in, dan de app zelf."""
        return self._ids().get(a["id"], a)

    def updates(self):
        return [a for a in self.lijst if self.stand(a) == "update"]

    def stand(self, a):
        """'nieuw' (heb je niet), 'heb' of 'update'."""
        mijn = self.heb.get(a["id"])
        if not mijn:
            return "nieuw"
        return "update" if a["versie"] > mijn["versie"] else "heb"

    def maat(self, a):
        return sum(b["maat"] for b in a.get("bestanden", []))

    def _pad_spel(self, a):
        return os.path.join(self.data, "spellen", a["systeem"], a["bestanden"][0]["naam"])

    def app_map(self, a):
        return os.path.join(self.map, a["id"])

    # --- de rij: een voor een halen, ook als je intussen iets anders doet
    def vraag(self, a):
        """Zet een app in de rij en geeft zijn Haal. Staat hij er al in, dan krijg je die."""
        with self.slot:
            h = self.halen.get(a["id"])
            if h and h.loopt:
                return h
            if not self._nu:
                self._mis = 0
            h = self.halen[a["id"]] = Haal(a)
            self._rij.append(h)
            self._volgende()
        self.gewijzigd()
        return h

    def lopend(self):
        """Wat er nu gehaald wordt en wat er nog wacht."""
        with self.slot:
            return ([self._nu] if self._nu else []) + self._rij

    def stop(self, *ids):
        """Meteen: hangt het internet, dan loopt die draad zonder ons af en ruimt hij zelf zijn resten op."""
        with self.slot:
            for h in self.lopend():
                if h.a["id"] in ids:
                    h.stand = "klaar" if self.heb.get(h.a["id"]) is h.a else "gestopt"
                    if h is self._nu:
                        self._nu = None
                    else:
                        self._rij.remove(h)
            self._volgende()
        self.gewijzigd()

    def _volgende(self):
        if self._nu is None and self._rij:
            self._nu = self._rij.pop(0)
            self._nu.stand = "bezig"
            threading.Thread(target=self._werk, args=(self._nu,), daemon=True).start()

    def _werk(self, h):
        def voortgang(deel):
            if h.stand != "bezig":
                raise Gestopt("Gestopt.")
            h.deel = deel
        stand, tekst = "klaar", ""
        try:
            self.haal(h.a, voortgang)
        except Gestopt:
            return
        except Fout as fout:
            stand, tekst = "fout", str(fout)
        except Exception as fout:
            print("winkel:", h.a["id"], repr(fout), flush=True)
            stand, tekst = "fout", "Halen lukt niet. Heb je wifi?"
        with self.slot:
            if self._nu is not h:            # intussen gestopt: dan is er allang iets anders bezig
                return
            h.stand, h.tekst, self._nu = stand, tekst, None
            self._mis = self._mis + 1 if stand == "fout" else 0
            if self._mis >= 3:               # drie keer achter elkaar mis: de rest lukt dan ook niet
                for r in self._rij:
                    r.stand = "gestopt"
                self._rij.clear()
            self._volgende()
        self.gewijzigd()

    def _past(self, plek, ruim):
        vrij = shutil.disk_usage(plek).free
        if vrij < ruim:
            raise Fout(f"Te weinig ruimte: {ruim // 1048576} MB nodig, {vrij // 1048576} MB vrij.")

    def haal(self, a, voortgang=lambda deel: None):
        """Haalt een app meteen, in deze draad. De schermen gebruiken vraag()."""
        if not klopt(a):
            raise Fout("Deze app klopt niet.")
        for d in self._wissers:              # net iets groots weggegooid: eerst die ruimte vrij laten komen
            d.join()
        nodig, gehad, nr = self.maat(a), 0, next(self._teller)
        self._past(self.data if a["soort"] == "spel" else os.path.expanduser("~"), nodig * 3 + 20 * 1024 * 1024)
        if type(a.get("zwaar")) is int:      # bij de eerste start gaan de grote bestanden naar ZAKBOY (vlak.verhuis): dat moet dan ook passen
            self._past(self.data, a["zwaar"] + 60 * 1024 * 1024)
        tijdelijk, rom = f"{self.app_map(a)}.nieuw{nr}", None
        os.makedirs(tijdelijk)
        try:
            for b in a.get("bestanden", []):
                voortgang(gehad / nodig)
                som, n, doel = hashlib.sha256(), 0, os.path.join(tijdelijk, b["naam"])
                with _open(b["url"]) as r, open(doel, "wb") as f:
                    while stuk := r.read(65536):
                        n += len(stuk)
                        if n > b["maat"]:
                            break
                        som.update(stuk)
                        f.write(stuk)
                        voortgang((gehad + n) / nodig)
                if n != b["maat"] or som.hexdigest() != b["sha256"]:
                    raise Fout("Het bestand klopt niet.\nEr is niets veranderd.")
                gehad += n
                if b["naam"].endswith(".tgz"):
                    import tarfile
                    with tarfile.open(doel) as t:
                        t.extractall(tijdelijk, filter="data")
                    os.remove(doel)
            if a["soort"] == "spel":
                os.makedirs(os.path.dirname(self._pad_spel(a)), exist_ok=True)
                rom = f"{self._pad_spel(a)}.{nr}.nieuw"
                shutil.copyfile(os.path.join(tijdelijk, a["bestanden"][0]["naam"]), rom)
            sync = getattr(os, "sync", lambda: None)
            sync()                           # alles staat echt op de kaart, dan pas omwisselen
            with self.slot:
                voortgang(1.0)               # intussen op Stop gedrukt? Dan verandert er niets
                self._zet_neer(a, tijdelijk, rom)
            sync()
            self._wis([p for p in [self.app_map(a) + ".oud"] if os.path.isdir(p)])
        except OSError as fout:
            if fout.errno == errno.ENOSPC:
                raise Fout("De kaart is vol. Gooi eerst iets weg.") from fout
            raise
        finally:
            shutil.rmtree(tijdelijk, ignore_errors=True)
            if rom and os.path.exists(rom):
                os.remove(rom)

    def _zet_neer(self, a, tijdelijk, rom):
        """Omwisselen met hernoemen. Valt de stroom hiertussen uit, dan zet _herstel de oude app terug."""
        app, heb = self.app_map(a), dict(self.heb)
        heb[a["id"]] = a
        if a["soort"] == "python":
            if os.path.isdir(app):
                shutil.rmtree(app + ".oud", ignore_errors=True)
                os.rename(app, app + ".oud")
            try:
                os.rename(tijdelijk, app)
                self._schrijf(self.heb_pad, heb)
            except OSError:
                if os.path.isdir(app + ".oud"):
                    shutil.rmtree(app, ignore_errors=True)
                    os.rename(app + ".oud", app)
                raise
        else:
            if rom:
                os.replace(rom, self._pad_spel(a))
            self._schrijf(self.heb_pad, heb)
        self.heb = heb

    def weg(self, a):
        """Meteen uit de lijst; het wissen zelf gebeurt ernaast."""
        self.stop(a["id"])
        with self.slot:
            mijn, heb, rest = self.heb.get(a["id"]), dict(self.heb), []
            if not mijn:
                return
            del heb[a["id"]]
            self.heb, bewaard = heb, False
            for keer in range(2):            # op een volle kaart lukt het schrijven pas als de app weg is
                try:
                    self._schrijf(self.heb_pad, heb)
                    bewaard = True
                except OSError as fout:
                    print("winkel: weg:", fout, flush=True)
                if keer == 0:
                    if mijn["soort"] == "spel":      # je opgeslagen spel (in ZAKBOY > opgeslagen) blijft staan
                        try:
                            os.remove(self._pad_spel(mijn))
                        except OSError:
                            pass
                    else:
                        rest = [self._opzij(p) for p in (self.app_map(mijn), os.path.join(self.data, "zwaar", mijn["id"])) if os.path.isdir(p)]      # zwaar = de grote bestanden
                if bewaard:
                    break
                for p in rest:
                    shutil.rmtree(p, ignore_errors=True)
        self._wis(rest)
        self.gewijzigd()

    def _opzij(self, pad):
        naar = f"{pad}.weg{next(self._teller)}"
        try:
            os.rename(pad, naar)
            return naar
        except OSError:
            return pad

    def apps(self):
        """Wat er in het menu Apps hoort: alles behalve spellen, die staan al bij Spellen."""
        r = []
        for a in list(self.heb.values()):
            if a["soort"] != "spel":
                n = self.nieuwste(a)         # naam, soort en uitleg van nu; de rest blijft van de versie die je hebt
                r.append(dict(a, **{k: n[k] for k in ("naam", "groep", "uitleg", "maker") if k in n}))
        return sorted(r, key=lambda a: a["naam"].lower())
