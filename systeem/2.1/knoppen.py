"""De knoppen van de GPi Case. De case is voor Linux een gewoon Xbox 360-kussentje (USB).

Gemeten op een echte GPi Case 2W: A=304, B=305, X=307, Y=308, Select=314, Start=315, vlaggetje=316 (home).
De oude GPi Case heeft geen home-knop: daar is het Select + Start samen vasthouden.
"""
import os
import select
import time

try:
    import evdev
    from evdev import ecodes as e
except ImportError:          # op de pc: alleen het toetsenbord
    evdev = None

KNOP = {304: "a", 305: "b", 307: "x", 308: "y", 310: "l", 311: "r", 314: "select", 315: "start", 316: "home"}
RICHTING = ("op", "neer", "links", "rechts")
HERHAAL_NA, HERHAAL_ELKE = 0.35, 0.09
HOME_NA = 0.7


class Knoppen:
    def __init__(self):
        self.dev = None
        self.vast = {}           # knop -> tijd van indrukken
        self.volgende = {}       # richting -> tijd van de volgende herhaling
        self.as_stand = {}       # as -> knop die nu door die as vast zit
        self.home_gedaan = False
        self.zoek_na = 0
        self.zoek()

    def zoek(self):
        if not evdev or self.dev or time.monotonic() < self.zoek_na:
            return
        self.zoek_na = time.monotonic() + 1
        for pad in evdev.list_devices():
            try:
                d = evdev.InputDevice(pad)
                if e.BTN_SOUTH in d.capabilities().get(e.EV_KEY, []):
                    self.dev = d
                    self.assen = {c: i for c, i in d.capabilities().get(e.EV_ABS, [])}
                    print("knoppen:", d.name, pad, flush=True)
                    return
                d.close()
            except OSError:
                pass

    def fileno(self):
        return self.dev.fd if self.dev else -1

    def _in(self, knop, uit):
        if knop in self.vast:
            return
        nu = time.monotonic()
        self.vast[knop] = nu
        if knop in RICHTING:
            self.volgende[knop] = nu + HERHAAL_NA
        uit.append(knop)

    def _los(self, knop):
        self.vast.pop(knop, None)
        self.volgende.pop(knop, None)

    def _as(self, code, waarde, uit):
        if code in (e.ABS_HAT0X, e.ABS_X):
            min_, plus = "links", "rechts"
        elif code in (e.ABS_HAT0Y, e.ABS_Y):
            min_, plus = "op", "neer"
        else:
            return
        if code in (e.ABS_X, e.ABS_Y):
            i = self.assen.get(code)
            bereik = max(1, (i.max - i.min) / 2) if i else 32767
            midden = (i.max + i.min) / 2 if i else 0
            waarde = (waarde - midden) / bereik
            if abs(waarde) < 0.5:
                waarde = 0
        nieuw = plus if waarde > 0 else min_ if waarde < 0 else None
        oud = self.as_stand.get(code)
        if nieuw == oud:
            return
        if oud:
            self._los(oud)
        self.as_stand[code] = nieuw
        if nieuw:
            self._in(nieuw, uit)

    def wacht(self, tijd):
        """Slaapt tot er een knop beweegt, of tot de tijd om is."""
        if not self.dev:
            return time.sleep(min(tijd, 0.05))
        if self.vast:            # ingehouden knoppen herhalen op tijd
            tijd = min(tijd, 0.03)
        try:
            select.select([self.dev.fd], [], [], tijd)
        except (OSError, ValueError):
            time.sleep(0.05)

    def lees(self):
        """Geeft de knoppen die nu (opnieuw) ingedrukt zijn. 'home' komt er ook uit bij Select + Start."""
        uit = []
        self.zoek()
        if self.dev:
            try:
                while select.select([self.dev.fd], [], [], 0)[0]:
                    for ev in self.dev.read():
                        if ev.type == e.EV_KEY and ev.code in KNOP:
                            if ev.value == 1:
                                self._in(KNOP[ev.code], uit)
                            elif ev.value == 0:
                                self._los(KNOP[ev.code])
                        elif ev.type == e.EV_ABS:
                            self._as(ev.code, ev.value, uit)
            except OSError:
                print("knoppen: weg, opnieuw zoeken", flush=True)
                self.dev, self.vast, self.volgende, self.as_stand = None, {}, {}, {}
        nu = time.monotonic()
        for k, t in list(self.volgende.items()):
            if nu >= t:
                self.volgende[k] = nu + HERHAAL_ELKE
                uit.append(k)
        if "select" in self.vast and "start" in self.vast:
            if not self.home_gedaan and nu - max(self.vast["select"], self.vast["start"]) > HOME_NA:
                self.home_gedaan = True
                uit.append("home")
        else:
            self.home_gedaan = False
        return uit
