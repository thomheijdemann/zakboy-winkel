"""STROOM: de motor voor grote games. Ze draaien op je pc (Sunshine) en de case toont het beeld (moonlight, zit in de winkel-app "mijn-pc").

Hier zit GEEN tekenwerk en geen pygame. Alles wat even duurt gaat in een draad; het menu leest alleen pc, stand, tekst, pin en games.
Dit bestand staat twee keer: hier en in winkel/apps/mijn-pc/ (die app werkt ook los, op ZAKBOY 1.5). test/stroom.py kijkt of ze gelijk zijn;
`python test/stroom.py gelijk` zet deze versie in de app.

stand:  geen_motor (app nog halen)   geen_pc (niets gevonden)   zoeken   uit (bekend, maar geeft geen antwoord)
        koppelen (pin = None: gevonden, nog niet gekoppeld; pin = "1234": typ die code op je pc)   klaar   fout
"""
import concurrent.futures
import hashlib
import http.client
import json
import os
import re
import secrets
import selectors
import socket
import ssl
import struct
import subprocess
import threading
import time
import urllib.parse
import xml.etree.ElementTree as ET

HIER = os.path.dirname(os.path.abspath(__file__))
POORT, POORT_VEILIG = 47989, 47984
APP = "mijn-pc"
ADRES = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9.-]{0,98}[A-Za-z0-9])?")
# plaatjes die Sunshine zelf geeft als een spel er geen heeft: dan liever onze eigen hoes
STANDAARD = {"d9164ebd069b5f735eb8efc557801778498da37f572ef70e3d35604739e6c613", "d78b2200827aee21f1d5549e229d8629d711558348737b1dd6456ebf30b1a418",
             "477c3fbcd1e9c796a0e23bd201220706c30cd787e5be5753f9e0d385b7577761", "ed59b134e64597baeb109a3567ad7c29936e77d0074398a5ad23606fb48d3108"}     # box, desktop, desktop-alt, steam

# --- kwaliteit ---------------------------------------------------------------
# Beeld is altijd 640x480 (zo groot is het scherm). De Zero 2 W heeft alleen 2,4 GHz wifi: Sunshine doet er nog 20% herstelpakjes bij, dus blijf laag.
# Pakjes van 1200 passen altijd heel over het net; grotere worden soms geknipt en gaan dan vaker stuk.
KWALITEIT = {"zuinig": dict(beelden=30, kbps=1500), "gewoon": dict(beelden=30, kbps=3500), "mooi": dict(beelden=60, kbps=6500)}
PAKJE = 1200

# --- knoppen -----------------------------------------------------------------
# De case heeft geen stickjes. Vijf van de zes kaarten sturen toetsen en muis: dat werkt op elke pc, zonder extra stuurprogramma.
# Alleen "Controller" speelt een Xbox-controller na; daar heeft Windows ViGEmBus voor nodig.
# Per knop: (uitleg, wat er gebeurt). k<nr> = toets inhouden, b<nr> = muisknop inhouden (1 links, 3 rechts), w<stap> = scrollen, t<nr+nr> = toetsen even samen
# indrukken, kijk = ingehouden kijk je rond met de pijltjes, rol = ingehouden scroll je met op en neer, c<naam> = knop van de controller.
W, A, S, D, SPATIE, SHIFT, CTRL, ESC, ENTER, TAB = 0x57, 0x41, 0x53, 0x44, 0x20, 0xA0, 0xA2, 0x1B, 0x0D, 0x09
WIN, PLUS, LINKS, OP, RECHTS, NEER = 0x5B, 0xBB, 0x25, 0x26, 0x27, 0x28
WASD = {"op": [W], "neer": [S], "links": [A], "rechts": [D]}
PIJLEN = {"op": [OP], "neer": [NEER], "links": [LINKS], "rechts": [RECHTS]}
KAARTEN = {
    "Roblox": dict(pijl=WASD, pijl_uitleg="Lopen", kijk_muisknop=3, knoppen={
        "a": ("Springen", [f"k{SPATIE}"]), "b": ("Gebruiken (E)", ["k69"]), "x": ("Slaan of schieten", ["b1"]), "y": ("Ding pakken (1)", ["k49"]),
        "r": ("Slaan of schieten", ["b1"]), "l": ("Inhouden: rondkijken", ["kijk"]), "select": ("Inhouden: rondkijken", ["kijk"]), "start": ("Menu", [f"k{ESC}"])}),
    "Schieten": dict(pijl=WASD, pijl_uitleg="Lopen", knoppen={
        "a": ("Springen", [f"k{SPATIE}"]), "b": ("Bukken (Ctrl)", [f"k{CTRL}"]), "x": ("Herladen (R)", ["k82"]), "y": ("Ander wapen", ["w-120"]),
        "r": ("Schieten", ["b1"]), "l": ("Inhouden: richten", ["kijk"]), "select": ("Tik: gebruiken (E)", ["kijk", "t69"]), "start": ("Menu", [f"k{ESC}"])}),
    "Racen": dict(pijl={"op": [OP], "neer": [NEER], "links": [A, LINKS], "rechts": [D, RECHTS]}, pijl_uitleg="Sturen en kiezen", knoppen={
        "a": ("Gas (W)", [f"k{W}"]), "b": ("Rem (S)", [f"k{S}"]), "x": ("Handrem (spatie)", [f"k{SPATIE}"]), "y": ("Camera (C)", ["k67"]),
        "r": ("Turbo (Shift)", [f"k{SHIFT}"]), "l": ("Terugzetten (R)", ["k82"]), "select": ("Kiezen (Enter)", [f"t{ENTER}"]), "start": ("Menu", [f"k{ESC}"])}),
    "Platform": dict(pijl=PIJLEN, pijl_uitleg="Lopen", knoppen={
        "a": ("Springen (spatie)", [f"k{SPATIE}"]), "b": ("Terug (Esc)", [f"k{ESC}"]), "x": ("X", ["k88"]), "y": ("C", ["k67"]),
        "r": ("Klikken", ["b1"]), "l": ("Rennen (Shift)", [f"k{SHIFT}"]), "select": ("Tab", [f"t{TAB}"]), "start": ("Kiezen (Enter)", [f"k{ENTER}"])}),
    "Muis": dict(pijl="muis", pijl_uitleg="Muis bewegen", knoppen={
        "a": ("Klikken", ["b1"]), "b": ("Rechts klikken", ["b3"]), "x": ("Terug (Esc)", [f"k{ESC}"]), "y": ("Toetsenbord op je pc", [f"t{WIN}+{CTRL}+79"]),
        "r": ("Vergrootglas", ["loep"]), "l": ("Inhouden: scrollen", ["rol"]), "select": ("Tab", [f"t{TAB}"]), "start": ("Enter", [f"k{ENTER}"])}),
    "Controller": dict(pijl="stick", pijl_uitleg="Linker stickje", knoppen={
        "a": ("A", ["cA"]), "b": ("B", ["cB"]), "x": ("X", ["cX"]), "y": ("Y", ["cY"]), "r": ("Rechter trekker", ["cRT"]),
        "l": ("Inhouden: rondkijken", ["kijk"]), "select": ("Tik: Back", ["kijk", "cBACK"]), "start": ("Start", ["cSTART"])}),
}
VAST = [("select + r", "Andere knoppen"), ("select + l", "Muis aan of uit"), ("select + start", "Stoppen")]
VOLGORDE = ["pijltjes", "a", "b", "x", "y", "l", "r", "select", "start"]
# wat je op het scherm laat zien: {naam: [(knop, wat hij doet), ...]}
PROFIELEN = {n: [("pijltjes", k["pijl_uitleg"])] + [(b, k["knoppen"][b][0]) for b in VOLGORDE[1:]] + VAST for n, k in KAARTEN.items()}
RADEN = [("Roblox", r"roblox"), ("Muis", r"desktop|bureaublad|steam big|^steam$|browser|chrome"), ("Racen", r"forza|racing|racer|\bf1\b|kart|speed|beamng|trackmania|assetto|dirt|rocket league"),
         ("Platform", r"geometry dash|celeste|cuphead|hollow|undertale|terraria|platform|mario|sonic|rayman")]


def raad_profiel(naam):
    n = naam.lower()
    return next((p for p, r in RADEN if re.search(r, n)), "Schieten")


class Fout(Exception):
    """Een fout met een zin die je zo aan de speler kunt laten zien."""


# --- bestanden ---------------------------------------------------------------
def lees_json(pad, anders):
    try:
        with open(pad, encoding="utf-8") as f:
            r = json.load(f)
        return r if isinstance(r, type(anders)) else anders
    except (OSError, ValueError):
        return anders


def schrijf(pad, wat):
    """Eerst ernaast, dan omwisselen: stroom eraf halverwege maakt niets stuk."""
    os.makedirs(os.path.dirname(pad), mode=0o700, exist_ok=True)
    tijdelijk = f"{pad}.{os.getpid()}.{threading.get_ident()}.nieuw"
    with open(tijdelijk, "wb") as f:
        f.write(wat if isinstance(wat, bytes) else json.dumps(wat, ensure_ascii=False).encode())
    os.replace(tijdelijk, pad)


# --- het net op --------------------------------------------------------------
def eigen_ip():
    """Mijn adres in het thuisnet, of None zonder wifi. Er gaat niets het net op."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 9))
            ip = s.getsockname()[0]
        except OSError:
            return None
    return None if ip.startswith(("127.", "0.")) else ip


def thuisnet(ip):
    """Alleen gewone thuisadressen tasten we af, nooit een net van een ander."""
    d = [int(x) for x in ip.split(".")]
    return d[0] == 10 or d[0] == 192 and d[1] == 168 or d[0] == 172 and 16 <= d[1] <= 31


def _dns_naam(d, i):
    delen, sprong, terug = [], 0, None
    while True:
        n = d[i]
        if n >= 0xC0:
            if sprong > 20:
                raise ValueError("kringetje")
            terug, i, sprong = terug or i + 2, (n & 0x3F) << 8 | d[i + 1], sprong + 1
        elif n:
            delen.append(d[i + 1:i + 1 + n].decode("utf-8", "replace"))
            i += n + 1
        else:
            return ".".join(delen), terug or i + 1


def lees_mdns(d):
    """Uit een mDNS-antwoord: poorten en adressen van pc's met _nvstream._tcp. Rommel geeft een lege lijst."""
    try:
        vragen, *rest = struct.unpack(">4H", d[4:12])
        i, soort, srv, adr, goed = 12, "_nvstream._tcp.local", [], {}, False
        for _ in range(min(vragen, 20)):
            i = _dns_naam(d, i)[1] + 4
        for _ in range(min(sum(rest), 60)):
            naam, i = _dns_naam(d, i)
            t, _, _, n = struct.unpack(">HHIH", d[i:i + 10])
            i += 10
            if i + n > len(d):
                break
            if t == 33 and naam.lower().endswith(soort):
                srv.append((_dns_naam(d, i + 6)[0].lower(), struct.unpack(">H", d[i + 4:i + 6])[0]))
            elif t == 1 and n == 4:
                adr.setdefault(naam.lower(), []).append(socket.inet_ntoa(d[i:i + 4]))
            goed = goed or naam.lower().endswith(soort)
            i += n
        return [(a, p) for h, p in srv for a in adr.get(h, [None])] or ([(None, POORT)] if goed else [])
    except (IndexError, struct.error, ValueError):
        return []


def zoek_mdns(ip, tijd=1.6):
    """Roept in het thuisnet: wie heeft er Sunshine? Geeft adressen (ip, poort). Van een gewone poort, dus avahi mag gewoon draaien."""
    vraag = struct.pack(">6H", 0, 0, 1, 0, 0, 0) + b"".join(bytes([len(x)]) + x for x in (b"_nvstream", b"_tcp", b"local")) + b"\0" + struct.pack(">HH", 12, 0x8001)
    uit = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton(ip))
            s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 255)
            s.bind((ip, 0))
            begin, gestuurd = time.monotonic(), 0
            while (nu := time.monotonic() - begin) < tijd:
                if nu >= gestuurd * tijd / 3:
                    s.sendto(vraag, ("224.0.0.251", 5353))
                    gestuurd += 1
                s.settimeout(max(0.05, min(0.3, tijd - nu)))
                try:
                    d, van = s.recvfrom(9000)
                except socket.timeout:
                    continue
                uit += [x for x in ((a or van[0], p) for a, p in lees_mdns(d)) if x not in uit]
        except OSError:
            pass
    return uit


def tast_af(ip, poort=POORT, tijd=0.7, tegelijk=64):
    """Klopt bij alle 254 adressen van het eigen net aan op de poort van Sunshine."""
    if not thuisnet(ip):
        return []
    begin = ip.rsplit(".", 1)[0]
    rij = [f"{begin}.{i}" for i in range(1, 255) if f"{begin}.{i}" != ip][::-1]
    uit, open_ = [], {}
    with selectors.DefaultSelector() as sel:
        while rij or open_:
            while rij and len(open_) < tegelijk:
                adres, s = rij.pop(), socket.socket()
                s.setblocking(False)
                try:
                    s.connect_ex((adres, poort))
                    sel.register(s, selectors.EVENT_WRITE)
                    open_[s] = (adres, time.monotonic() + tijd)
                except (OSError, ValueError):
                    s.close()
            klaar = {k.fileobj for k, _ in sel.select(0.05)}
            for s, (adres, tot) in list(open_.items()):
                if s in klaar or time.monotonic() > tot:
                    if s in klaar and s.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR) == 0:
                        uit.append((adres, poort))
                    sel.unregister(s)
                    s.close()
                    del open_[s]
    return uit


def _haal(adres, poort, pad, sleutels=None, wacht=4, maximaal=1 << 20):
    """Vraagt iets aan Sunshine. Met sleutels (cert, key) via https. Geeft (bytes, vingerafdruk van de pc of None)."""
    if sleutels:
        c = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)      # het papiertje van Sunshine is door de pc zelf gemaakt: we onthouden de vingerafdruk
        c.check_hostname, c.verify_mode = False, ssl.CERT_NONE
        c.load_cert_chain(*sleutels)
        v = http.client.HTTPSConnection(adres, poort, timeout=wacht, context=c)
    else:
        v = http.client.HTTPConnection(adres, poort, timeout=wacht)
    try:
        v.connect()
        vinger = hashlib.sha256(v.sock.getpeercert(True)).hexdigest() if sleutels else None
        v.request("GET", pad, headers={"User-Agent": "ZAKBOY-OS"})
        r = v.getresponse()
        d = r.read(maximaal + 1)
        if r.status != 200 or len(d) > maximaal:
            raise OSError(f"antwoord {r.status}, {len(d)} bytes")
        return d, vinger
    except http.client.HTTPException as fout:
        raise OSError(repr(fout)) from fout
    finally:
        v.close()


def lees_xml(d):
    if b"<!DOCTYPE" in d or b"<!ENTITY" in d:
        raise OSError("rare lijst")
    try:
        return ET.fromstring(d)
    except ET.ParseError as fout:
        raise OSError("rare lijst") from fout


def _mac(m):
    m = (m or "").lower()
    return m if re.fullmatch(r"([0-9a-f]{2}:){5}[0-9a-f]{2}", m) and m != "00:00:00:00:00:00" else None


def mac_van(adres):
    """Het netwerknummer van de pc, uit de lijst van Linux zelf (voor wakker maken)."""
    try:
        with open("/proc/net/arp", encoding="ascii") as f:
            return next((_mac(r.split()[3]) for r in f if r.split()[0] == adres), None)
    except (OSError, IndexError):
        return None


def info(adres, poort=POORT, sleutels=None, wacht=4):
    """Wie is deze pc? dict(naam, id, mac, veilig, gekoppeld, bezig, vinger). OSError als er geen Sunshine antwoordt."""
    d, vinger = _haal(adres, poort, f"/serverinfo?uniqueid={ID}&uuid={secrets.token_hex(16)}", sleutels, wacht, 1 << 17)
    x = lees_xml(d)
    if not x.findtext("hostname") or not x.findtext("uniqueid"):
        raise OSError("dit is geen Sunshine")

    def getal(naam, anders=0):
        t = x.findtext(naam) or ""
        return int(t) if t.isdigit() else anders
    return dict(naam=x.findtext("hostname")[:40], id=x.findtext("uniqueid")[:64], mac=_mac(x.findtext("mac")) or mac_van(adres), veilig=getal("HttpsPort", POORT_VEILIG),
                gekoppeld=x.findtext("PairStatus") == "1", bezig=getal("currentgame"), vinger=vinger)


ID = "0123456789ABCDEF"           # Sunshine kijkt naar het papiertje van de case, niet naar dit nummer (moonlight doet het ook zo)


def maak_wakker(mac, adres=None):
    """Wake-on-LAN: werkt alleen als het op de pc aan staat en de pc aan een kabel zit."""
    pakje = b"\xff" * 6 + bytes.fromhex(mac.replace(":", "")) * 16
    naar = ["255.255.255.255"]
    ip = eigen_ip()
    if ip:
        naar.append(ip.rsplit(".", 1)[0] + ".255")
    if adres and re.fullmatch(r"\d+(\.\d+){3}", adres):
        naar.append(adres)
    goed = 0
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        for a in naar:
            for p in (9, 7, POORT):
                try:
                    goed += s.sendto(pakje, (a, p)) > 0
                except OSError:
                    pass
    return goed


# --- de uitslag van een keer spelen --------------------------------------------
class Uitslag:
    """Leest wat moonlight zegt (regels "ZAK ..." van bouw/moonlight/zakboy.c) en maakt er na afloop een verhaaltje van."""
    TEKST = {
        "klaar": "Je bent zelf gestopt.",
        "pc_stopte": "Het spel op je pc is gestopt.",
        "weg": "De verbinding viel weg.\nZit je ver van de wifi, of ging je pc uit?",
        "uit": "Je pc geeft geen antwoord.\nStaat hij aan?",
        "geen_wifi": "Je case heeft geen wifi.\nKijk bij Instellingen, Wifi.",
        "niet_gekoppeld": "Je pc kent deze case niet meer.\nKoppel ze opnieuw.",
        "muur": "Je pc houdt het beeld tegen.\nLaat Sunshine door de firewall van Windows.",
        "geen_beeld": "Je pc kan geen beeld sturen.\nZet het scherm van je pc aan en log in.",
        "spel_weg": "Dit spel staat niet meer op je pc.\nVernieuw de lijst.",
        "fout": "Het beeld starten lukte niet.\nProbeer het nog een keer.",
    }

    def __init__(self):
        self.begin, self.eind = time.monotonic(), None
        self.verbonden = self.beeld = self.zelf = self.te_lang = False
        self.lijn_slecht, self.stil, self.keren_slecht = False, 0, 0
        self.decoder, self.decoder_terug, self.einde, self.mislukt, self.fout, self.geluid = None, None, None, None, None, True
        self.som = dict(n=0, net=0.0, scherm=0.0, kwijt=0, dec=0.0, rtt=0.0, cpu=0.0, kbps=0.0)
        self.nu, self.zinnen = {}, []

    def regel(self, r):
        """Eentje tegelijk. Geeft terug wat er veranderde: "beeld", "slecht", "goed", "stil", "terug" of None."""
        r = r.strip()
        if not r.startswith("ZAK "):
            self.zinnen = (self.zinnen + [r])[-60:]
            return None
        w = r.split()
        if len(w) < 2:
            return None
        if w[1] == "verbonden":
            self.verbonden = True
        elif w[1] == "beeld":
            self.beeld = True
            return "beeld"
        elif w[1] == "decoder" and len(w) > 2:
            if len(w) > 3:
                self.decoder_terug = w[3]
            self.decoder = w[2]
        elif w[1] == "lijn" and len(w) > 2:
            was, self.lijn_slecht = self.lijn_slecht, w[2] == "slecht"
            self.keren_slecht += self.lijn_slecht and not was
            return w[2] if was != self.lijn_slecht else None
        elif w[1] == "einde" and len(w) > 2:
            self.einde = int(w[2]) if re.fullmatch(r"-?\d+", w[2]) else -1
        elif w[1] == "mislukt" and len(w) > 2:
            self.mislukt = int(w[2]) if w[2].isdigit() else 0
        elif w[1] == "fout":
            self.fout = " ".join(w[2:])[:80]
        elif w[1] == "geen_geluid":
            self.geluid = False
        elif w[1] == "st":
            return self._meting(w[2:])
        return None

    def _meting(self, w):
        m = {}
        for x in w:
            k, _, v = x.partition("=")
            try:
                m[k] = float(v)
            except ValueError:
                pass
        self.nu = m
        if not self.beeld:
            return None
        if not m.get("net"):
            self.stil += 1
            return "stil" if self.stil == 3 else None
        terug, self.stil = self.stil >= 3, 0
        self.som["n"] += 1
        for k in self.som:
            if k != "n":
                self.som[k] += m.get(k, 0)
        return "terug" if terug else None

    def opgeven(self):
        """Wachten heeft geen zin meer: 8 tellen geen beeld tijdens het spelen, of na 30 tellen nog nooit beeld gehad."""
        self.te_lang = self.te_lang or (self.stil >= 8 if self.beeld else time.monotonic() - self.begin > 30)
        return self.te_lang

    def reden(self):
        alles = "\n".join(self.zinnen)
        if self.zelf:
            return "klaar"
        if "must pair" in alles:
            return "niet_gekoppeld"
        if "Can't connect to server" in alles or "Gamestream error: Could" in alles or "Gamestream error: Timeout" in alles:
            return "uit" if eigen_ip() else "geen_wifi"
        if "Can't find app" in alles:
            return "spel_weg"
        if self.mislukt or self.einde == -100 or self.te_lang and self.verbonden and not self.beeld:      # de webpoort is open, maar die van het beeld niet
            return "muur"
        if self.einde == 0:
            return "pc_stopte"
        if self.einde in (-102, -103) or "Gamestream error" in alles:
            return "geen_beeld"
        if self.beeld:
            return "weg"
        return "fout"

    def klaar(self, spel, soort):
        """De dict die als Stroom.laatste te lezen is."""
        n, r = self.som["n"], self.reden()
        gem = {k: self.som[k] / n if n else 0 for k in self.som}
        aangekomen = self.som["net"]
        kwijt = 100 * self.som["kwijt"] / max(1, aangekomen + self.som["kwijt"])
        wil = KWALITEIT[soort]["beelden"]
        advies = ""
        if n >= 5:
            if (kwijt > 2 or self.keren_slecht > 1) and soort != "zuinig":
                advies = "De wifi was zwak. Kies Zuinig, of zit dichter bij de wifi."
            elif kwijt > 2:
                advies = "De wifi was zwak. Ga dichter bij de wifi zitten."
            elif gem["scherm"] < 0.75 * min(wil, gem["net"]):
                advies = "Dit was te zwaar voor de case. Kies Gewoon of Zuinig." if soort == "mooi" else "De case kon het niet bijhouden. Kies Zuinig."
        return dict(spel=spel, kwaliteit=soort, tijd=int(time.time()), duur=int((self.eind or time.monotonic()) - self.begin), reden=r, tekst=self.TEKST[r], goed=r in ("klaar", "pc_stopte"),
                    beelden=round(gem["scherm"]), beelden_net=round(gem["net"]), verlies=round(kwijt, 1), reactie=round(gem["rtt"]), uitpakken=round(gem["dec"], 1),
                    rekenen=round(gem["cpu"]), kbps=round(gem["kbps"]), chip=self.decoder == "hard", geluid=self.geluid, advies=advies)


# --- de motor zelf ---------------------------------------------------------------
class Stroom:
    PROFIELEN = PROFIELEN
    motor_app = APP

    def __init__(self, os_=None, thuis=None, apps=None, cache=None, motor=None):
        self.os = os_
        self.map = thuis or os.path.expanduser("~/.config/zakboy/mijn-pc")
        self.app_map = motor or os.path.join(apps or os.path.expanduser("~/.local/share/zakboy-apps"), APP)
        self.cache = cache or os.path.expanduser("~/.cache/zakboy/stroom")
        self.slot = threading.RLock()
        self._beurt, self._proces, self._motor_tijd, self._motor = 0, None, -9.0, "geen"
        self.pin, self._stand, self._tekst, self.pcs, self.bezig = None, "geen_pc", "", [], 0        # bezig = nummer van het spel dat nu op de pc draait
        w = lees_json(self._pad("pc.json"), {})             # die van versie 1 had alleen adres en klaar
        adres = w.get("adres")
        self._pc = w if isinstance(adres, str) and ADRES.fullmatch(adres) else None
        self.poort = w.get("poort") if isinstance(w.get("poort"), int) else POORT
        self.games = [g for g in lees_json(self._pad("games.json"), []) if self._net_spel(g)] if self._pc else []
        for g in self.games:
            if g["plaat"] and not os.path.isfile(g["plaat"]):
                g["plaat"] = None
        if self._pc:
            self._stand, self._tekst = "zoeken", "Ik kijk of je pc aan staat."
            if os_ is not None and self.motor() == "goed":
                self.ververs()
            elif os_ is not None:                             # de app is even weg: niet eeuwig "zoeken" als hij straks weer terug is
                self._stand, self._tekst = "uit", "Ik weet nog niet of je pc aan staat."

    # --- wat het menu leest
    @property
    def pc(self):
        p = self._pc
        return dict(naam=p.get("naam") or p["adres"], adres=p["adres"], mac=p.get("mac"), gekoppeld=bool(p.get("klaar"))) if p else None

    @property
    def stand(self):
        return "geen_motor" if self.motor() != "goed" else self._stand

    @property
    def tekst(self):
        m = self.motor()
        if m == "goed":
            return self._tekst
        return "Haal eerst de app Mijn pc." if m == "geen" else "Werk de app Mijn pc bij in de winkel."

    @property
    def laatste(self):
        return lees_json(self._pad("laatste.json"), {}) or None

    def motor(self):
        """geen, oud (de app van voor 2.0) of goed. Hooguit elke 2 tellen echt gekeken."""
        if time.monotonic() - self._motor_tijd > 2:
            ml = os.path.isfile(os.path.join(self.app_map, "moonlight", "bin", "moonlight"))
            self._motor = "goed" if ml and os.path.isfile(os.path.join(self.app_map, "stuur.py")) else "oud" if ml else "geen"
            self._motor_tijd = time.monotonic()
        return self._motor

    # --- knoppenkaarten
    @staticmethod
    def _naam(game):
        return (game.get("echt") or game.get("id") or game.get("naam")) if isinstance(game, dict) else str(game)

    def profiel(self, game):
        p = lees_json(self._pad("knoppen.json"), {}).get(self._naam(game))
        return p if p in KAARTEN else raad_profiel(self._naam(game))

    def zet_profiel(self, game, naam):
        if naam in KAARTEN:
            alle = lees_json(self._pad("knoppen.json"), {})
            alle[self._naam(game)] = naam
            schrijf(self._pad("knoppen.json"), alle)

    # --- wat je ermee doet
    def opdracht(self, game, stand="gewoon"):
        """De regel voor os.open_app, of [] als het niet kan (dan het scherm Grote games tonen)."""
        if self.motor() != "goed" or not self._pc or not self._pc.get("klaar"):
            return []
        return ["/usr/bin/env", "PYTHONPATH=" + HIER, "/usr/bin/python3", "-u", os.path.join(self.app_map, "main.py"),
                "--spel", self._naam(game), "--stand", stand if stand in KWALITEIT else "gewoon"]

    def zoek(self):
        self._werk("zoeken", "Ik zoek je pc. Staat hij aan?", self._zoek)

    def kies(self, pc):
        """Uit self.pcs, als er meer dan een pc gevonden is."""
        self._werk("zoeken", "Even kijken...", lambda b: self._neem(b, pc["adres"], pc.get("poort", POORT)))

    def koppel(self, adres=None):
        adres = (adres or "").strip() or (self._pc or {}).get("adres", "")
        if not ADRES.fullmatch(adres):
            return self._zet(None, "fout", "Dat is geen goed adres.\nBijvoorbeeld 192.168.1.20")
        self._werk("koppelen", "Ik praat met je pc...", lambda b: self._koppel(b, adres))

    def stop_koppelen(self):
        with self.slot:
            self._beurt += 1
            p, self._proces, self.pin = self._proces, None, None
            self._stand, self._tekst = ("koppelen", "Nog niet gekoppeld.") if self._pc else ("geen_pc", "")
        if p and p.poll() is None:
            p.kill()

    def ververs(self, platen=True):
        if self._pc:
            self._werk("zoeken", "Ik kijk of je pc aan staat.", lambda b: self._ververs(b, platen))
        else:
            self.zoek()

    def wek(self):
        if not self._pc:
            return self.zoek()
        self._werk("zoeken", "Ik maak je pc wakker.\nDat duurt even.", self._wek)

    def vergeet(self):
        self.stop_koppelen()
        with self.slot:
            self._pc, self.games, self._stand, self._tekst, self.pcs = None, [], "geen_pc", "", []
        for n in ("pc.json", "games.json"):
            try:
                os.remove(self._pad(n))
            except OSError:
                pass

    # --- binnenkant
    def _pad(self, naam):
        return os.path.join(self.map, naam)

    @staticmethod
    def _net_spel(g):
        return isinstance(g, dict) and all(isinstance(g.get(k), str) and g[k] for k in ("id", "naam")) and "plaat" in g and isinstance(g.get("nr"), int)

    def _zet(self, beurt, stand, tekst="", pin=None):
        """Alleen de nieuwste opdracht mag iets veranderen: een trage zoektocht van net praat er niet doorheen."""
        with self.slot:
            if beurt is not None and beurt != self._beurt:
                return False
            self._stand, self._tekst, self.pin = stand, tekst, pin
            return True

    def _werk(self, stand, tekst, doe):
        with self.slot:
            self._beurt += 1
            b, p, self._proces = self._beurt, self._proces, None
            self._stand, self._tekst, self.pin = stand, tekst, None
        if p and p.poll() is None:
            p.kill()

        def draai():
            try:
                doe(b)
            except Fout as fout:
                self._zet(b, "fout", str(fout))
            except Exception as fout:                        # een kapot antwoord mag het menu nooit stukmaken
                print("stroom:", repr(fout), flush=True)
                self._zet(b, "fout", "Er ging iets mis.\nProbeer het nog een keer.")
        threading.Thread(target=draai, daemon=True).start()

    @property
    def sleutels(self):
        s = (self._pad("client.pem"), self._pad("key.pem"))
        return s if all(os.path.isfile(x) for x in s) else None

    def info(self, adres=None, poort=None, wacht=4):
        """Eerst gewoon vragen, dan met de sleutel: alleen zo weten we zeker of we gekoppeld zijn (en wat er draait)."""
        i = info(adres or self._pc["adres"], poort or self.poort, wacht=wacht)
        i["gekoppeld"] = False
        if self.sleutels:
            try:
                v = info(adres or self._pc["adres"], i["veilig"], self.sleutels, wacht)
                bekend = (self._pc or {}).get("vinger") if (self._pc or {}).get("id") == i["id"] else None
                if v["gekoppeld"] and v["id"] == i["id"] and bekend in (None, v["vinger"]):
                    v["veilig"] = i["veilig"]
                    v["mac"] = v["mac"] or i["mac"]
                    return v
            except (OSError, ssl.SSLError):
                pass
        return i

    def _bewaar(self, adres, poort, i):
        oud = self._pc or {}
        zelfde = oud.get("id") in (None, i["id"])
        with self.slot:
            self.poort = poort
            self._pc = dict(adres=adres, poort=poort, naam=i["naam"], id=i["id"], mac=i["mac"] or (oud.get("mac") if zelfde else None), veilig=i["veilig"], klaar=i["gekoppeld"],
                            vinger=i["vinger"] if i["gekoppeld"] else None)
            if not zelfde:
                self.games = []
            schrijf(self._pad("pc.json"), self._pc)

    def _overal(self, ip):
        """mDNS en het hele net tegelijk; dan elk adres vragen wie hij is. Geeft [(adres, poort, info)]."""
        with concurrent.futures.ThreadPoolExecutor(8) as p:
            a, b = p.submit(zoek_mdns, ip), p.submit(tast_af, ip)
            uit, gezien = [], set()
            for plek in dict.fromkeys(a.result() + b.result()):
                try:
                    i = info(*plek, wacht=3)
                except OSError:
                    continue
                if i["id"] not in gezien:
                    gezien.add(i["id"])
                    uit.append((*plek, i))
        return uit

    def _zoek(self, b):
        ip = eigen_ip()
        if not ip:
            raise Fout("Je case heeft geen wifi.\nKijk bij Instellingen, Wifi.")
        gevonden = self._overal(ip)
        if b != self._beurt:
            return
        self.pcs = [dict(naam=i["naam"], adres=a, poort=p, id=i["id"]) for a, p, i in gevonden]
        mijn = (self._pc or {}).get("id")
        plek = next((g for g in gevonden if g[2]["id"] == mijn), gevonden[0] if gevonden else None)
        if plek:
            return self._neem(b, plek[0], plek[1])
        if self._pc:
            return self._zet(b, "uit", "Je pc geeft geen antwoord.\nStaat hij aan?")
        self._zet(b, "geen_pc", "Ik vind geen pc met Sunshine.\nStaat je pc aan?")

    def _neem(self, b, adres, poort, platen=True):
        """Deze pc antwoordt: onthouden, en is hij gekoppeld, dan de spellen halen."""
        i = self.info(adres, poort)
        with self.slot:
            if b != self._beurt:
                return
            self._bewaar(adres, poort, i)
            self.bezig = i["bezig"] if i["gekoppeld"] else 0
        if not i["gekoppeld"]:
            return self._zet(b, "koppelen", f"Gevonden: {i['naam'][:28]}\nNog niet gekoppeld.")
        self._haal_games(b, platen)

    def _ververs(self, b, platen=True):
        try:
            return self._neem(b, self._pc["adres"], self.poort, platen)
        except OSError:
            pass
        ip = eigen_ip()
        if not ip:
            return self._zet(b, "uit", "Je case heeft geen wifi.\nKijk bij Instellingen, Wifi.")
        if self._pc.get("id"):                               # nieuw adres van de router? Zoek dezelfde pc op zijn eigen nummer
            for adres, poort, i in self._overal(ip):
                if i["id"] == self._pc["id"] and b == self._beurt:
                    return self._neem(b, adres, poort, platen)
        self._zet(b, "uit", "Je pc geeft geen antwoord.\nStaat hij aan?")

    def _wek(self, b, tijd=75):
        mac = _mac(self._pc.get("mac"))
        if not mac:
            return self._zet(b, "uit", "Ik weet nog niet hoe dat moet.\nZet je pc zelf een keer aan.")
        begin, volgende = time.monotonic(), 0
        while time.monotonic() - begin < tijd and b == self._beurt:
            if time.monotonic() >= volgende:
                maak_wakker(mac, self._pc["adres"])
                volgende = time.monotonic() + 8
            try:
                info(self._pc["adres"], self.poort, wacht=2)
                return self._ververs(b)
            except OSError:
                time.sleep(1.5)
        self._zet(b, "uit", "Je pc wordt niet wakker.\nZet hem zelf aan.")

    def moonlight(self, *op):
        """Start de motor zonder scherm (koppelen, stoppen). Met tekst als uitvoer."""
        ml = os.path.join(self.app_map, "moonlight")
        os.makedirs(self.map, mode=0o700, exist_ok=True)
        return subprocess.Popen([os.path.join(ml, "bin", "moonlight"), *op, "-keydir", self.map, "-port", str(self.poort), self._pc["adres"]],
                                env=dict(os.environ, LD_LIBRARY_PATH=os.path.join(ml, "lib")), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")

    def _koppel(self, b, adres):
        poort = self.poort if adres == (self._pc or {}).get("adres") else POORT
        try:
            i = self.info(adres, poort)
        except OSError:
            if not eigen_ip():
                raise Fout("Je case heeft geen wifi.\nKijk bij Instellingen, Wifi.")
            raise Fout("Op dit adres is geen Sunshine.\nStaat je pc aan?")
        with self.slot:
            if b != self._beurt:
                return
            self._bewaar(adres, poort, i)
        if i["gekoppeld"]:
            return self._haal_games(b)
        pin = str(1000 + secrets.randbelow(9000))
        p = self.moonlight("pair", "-pin", pin)
        with self.slot:
            if b != self._beurt:
                p.kill()
                return
            self._proces = p
        self._zet(b, "koppelen", "Open Sunshine op je pc en kies PIN.\nTyp daar deze code.", pin)
        klok = threading.Timer(300, p.kill)
        klok.daemon = True
        klok.start()
        alles = p.communicate()[0]
        klok.cancel()
        if b != self._beurt:
            return
        print("stroom: koppelen:", alles.strip()[-300:], flush=True)
        if "ccesfully paired" in alles or "ccessfully paired" in alles or "lready paired" in alles:
            i = self.info(adres, poort)
            if i["gekoppeld"]:
                self._bewaar(adres, poort, i)
                return self._haal_games(b)
        raise Fout("Koppelen lukte niet.\nKlopte de code? Probeer het nog eens.")

    def _haal_games(self, b, platen=True):
        p = self._pc
        ruw, vinger = _haal(p["adres"], p["veilig"], f"/applist?uniqueid={ID}&uuid={secrets.token_hex(16)}", self.sleutels)
        if vinger != p.get("vinger"):
            raise Fout("Dit is een andere pc dan eerst.\nKoppel hem opnieuw.")
        oud, games, namen = {g["id"]: g for g in self.games}, [], set()
        for a in lees_xml(ruw).iter("App"):
            naam, nr = " ".join((a.findtext("AppTitle") or "").split()), a.findtext("ID") or ""
            if not naam or naam in namen or not re.fullmatch(r"-?\d{1,12}", nr) or len(games) >= 300:
                continue
            namen.add(naam)
            toon = {"desktop": "Bureaublad", "steam big picture": "Steam"}.get(naam.lower(), naam)
            games.append(dict(id=naam, nr=int(nr), naam=toon, plaat=oud.get(naam, {}).get("plaat")))
        games.sort(key=lambda g: g["naam"] == "Bureaublad")          # je spellen eerst, het bureaublad achteraan
        with self.slot:
            if b != self._beurt:
                return
            self.games = games
            schrijf(self._pad("games.json"), games)
            self._zet(b, "klaar", f"{p['naam'][:32]} staat klaar.")
        if platen:
            self._haal_platen(b, games)

    def _haal_platen(self, b, games):
        """Daarna pas de plaatjes, een voor een. Heeft een spel er geen, dan blijft plaat None (het menu tekent dan zelf een hoes)."""
        p, nieuw, sommen = self._pc, False, {}
        for g in games:
            if b != self._beurt:
                return
            sleutel = hashlib.sha256(f"{p['id']}|{g['nr']}|{g['id']}".encode()).hexdigest()[:20]
            leeg = os.path.join(self.cache, sleutel + ".geen")
            pad = next((x for x in (os.path.join(self.cache, sleutel + e) for e in (".png", ".jpg")) if os.path.isfile(x)), None)
            if not pad and not (os.path.isfile(leeg) and time.time() - os.path.getmtime(leeg) < 86400):
                try:
                    d, _ = _haal(p["adres"], p["veilig"], f"/appasset?uniqueid={ID}&appid={g['nr']}&AssetType=2&AssetIdx=0", self.sleutels, 6, 8 << 20)
                except (OSError, ssl.SSLError):
                    d = b""
                ext = ".png" if d.startswith(b"\x89PNG\r\n\x1a\n") else ".jpg" if d.startswith(b"\xff\xd8\xff") else ""
                som = hashlib.sha256(d).hexdigest()
                if ext and som not in STANDAARD:
                    pad = os.path.join(self.cache, sleutel + ext)
                    schrijf(pad, d)
                else:
                    schrijf(leeg, b"")
            if pad:
                with open(pad, "rb") as f:
                    sommen.setdefault(hashlib.sha256(f.read()).hexdigest(), []).append((g, pad))
        for rij in sommen.values():
            for g, pad in rij:
                goed = pad if len(rij) == 1 else None         # twee spellen met hetzelfde plaatje: dan is het geen hoes maar een invulplaatje
                nieuw, g["plaat"] = nieuw or g["plaat"] != goed, goed
        with self.slot:
            if b == self._beurt and nieuw:
                schrijf(self._pad("games.json"), games)
                self.games = list(games)
                getattr(self.os, "vergeet_platen", lambda: None)()

    # --- voor de app zelf (main.py)
    def stop_spel(self):
        """Sluit wat er nu op de pc draait (alleen als je daar ja op zei)."""
        p = self.moonlight("quit")
        try:
            p.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            p.kill()

    def decoder(self):
        """auto (eerst de chip van de Pi proberen) of zacht (die deed het hier niet)."""
        d = lees_json(self._pad("decoder.json"), {})
        return "zacht" if d.get("keus") == "zacht" and time.time() - d.get("tijd", 0) < 14 * 86400 else "auto"

    def bewaar_uitslag(self, u, spel, soort):
        if u.decoder_terug and self.decoder() == "auto":
            schrijf(self._pad("decoder.json"), dict(keus="zacht", reden=u.decoder_terug, tijd=int(time.time())))
        r = u.klaar(spel, soort)
        schrijf(self._pad("laatste.json"), r)
        return r

    def stroom_opdracht(self, game, stand):
        k, ml = KWALITEIT[stand], os.path.join(self.app_map, "moonlight")
        op = [os.path.join(ml, "bin", "moonlight"), "stream", "-app", f"#{game['nr']}", "-width", "640", "-height", "480", "-fps", str(k["beelden"]), "-bitrate", str(k["kbps"]),
              "-codec", "h264", "-packetsize", str(PAKJE), "-platform", "sdl", "-keydir", self.map, "-port", str(self.poort), self._pc["adres"]]
        return op, dict(os.environ, LD_LIBRARY_PATH=os.path.join(ml, "lib"), ZAKBOY_DECODER=self.decoder())
