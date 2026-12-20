"""Weer: nu en de komende dagen voor jouw plaats. Gegevens: open-meteo.com (CC BY 4.0)."""
import json
import os
import threading
import urllib.parse
import urllib.request

from app import App, WIT, GRIJS, ZWART
from toetsen import Bord

BLAUW = (32, 104, 196)
BEWAAR = os.path.expanduser("~/.config/zakboy/weer.json")
SOORT = {0: "Zonnig", 1: "Bijna zonnig", 2: "Half bewolkt", 3: "Bewolkt", 45: "Mist", 48: "Mist", 51: "Motregen", 53: "Motregen", 55: "Motregen", 56: "IJzel", 57: "IJzel",
         61: "Beetje regen", 63: "Regen", 65: "Veel regen", 66: "IJzel", 67: "IJzel", 71: "Beetje sneeuw", 73: "Sneeuw", 75: "Veel sneeuw", 77: "Sneeuw",
         80: "Buien", 81: "Buien", 82: "Zware buien", 85: "Sneeuwbuien", 86: "Sneeuwbuien", 95: "Onweer", 96: "Onweer", 99: "Onweer"}
DAGEN = ["ma", "di", "wo", "do", "vr", "za", "zo"]


def haal(url, **v):
    with urllib.request.urlopen(url + "?" + urllib.parse.urlencode(v), timeout=20) as r:
        return json.load(r)


class Weer:
    def __init__(self):
        self.a, self.w, self.tekst, self.bord, self.t = App(15), None, "", None, ""
        try:
            with open(BEWAAR, encoding="utf-8") as f:
                self.plaats = json.load(f)
        except (OSError, ValueError):
            self.plaats = None
        if self.plaats:
            self.laad()
        else:
            self.bord = Bord()

    def achter(self, werk):
        def veilig():
            try:
                werk()
            except Exception as fout:
                print("weer:", fout, flush=True)
                self.tekst = "Lukt niet. Heb je wifi?"
        threading.Thread(target=veilig, daemon=True).start()

    def laad(self):
        self.tekst = "Laden..."

        def werk():
            p = self.plaats
            self.w = haal("https://api.open-meteo.com/v1/forecast", latitude=p["lat"], longitude=p["lon"], timezone="auto", forecast_days=5,
                          current="temperature_2m,weather_code,wind_speed_10m", daily="weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max")
            self.tekst = ""
        self.achter(werk)

    def zoek(self, t):
        self.tekst, self.w = "Zoeken...", None

        def werk():
            r = haal("https://geocoding-api.open-meteo.com/v1/search", name=t, count=1, language="nl").get("results")
            if not r:
                self.tekst = "Die plaats ken ik niet. X = opnieuw"
                return
            # afgerond op een tiende graad: genoeg voor het weer, en niemand hoeft te weten waar je precies woont
            self.plaats = {"naam": r[0]["name"], "lat": round(r[0]["latitude"], 1), "lon": round(r[0]["longitude"], 1)}
            os.makedirs(os.path.dirname(BEWAAR), exist_ok=True)
            with open(BEWAAR, "w", encoding="utf-8") as f:
                json.dump(self.plaats, f)
            self.laad()
        self.achter(werk)

    def toets(self, k):
        if self.bord:
            if k in ("op", "neer", "links", "rechts"):
                self.bord.beweeg(k)
            elif k == "a":
                self.t += self.bord.teken
            elif k == "y":
                self.t += " "
            elif k == "x":
                self.bord.wissel()
            elif k == "b":
                if not self.t:
                    self.bord = None
                    if not self.plaats:
                        self.a.stop()
                self.t = self.t[:-1]
            elif k == "start" and self.t.strip():
                t, self.t, self.bord = self.t, "", None
                self.zoek(t)
        elif k == "b":
            self.a.stop()
        elif k == "x":
            self.bord = Bord()
        elif k == "a" and self.plaats:
            self.laad()

    def teken(self):
        a, d = self.a, self.a.doek
        if self.bord:
            a.balk("Plaats", BLAUW, "A typ   B wis   Y spatie   Start klaar")
            d.blok(8, 36, 304, 28, WIT)
            d.tekst(self.t[-28:] + "_", 14, 41, 14, ZWART)
            for r, rij in enumerate(self.bord.rijen):
                for k, c in enumerate(rij):
                    op = (r, k) == (self.bord.r, self.bord.k)
                    d.blok(10 + k * 30, 76 + r * 35, 29, 34, WIT if op else (44, 44, 50))
                    d.tekst(c, 24.5 + k * 30, 82 + r * 35, 15, ZWART if op else WIT, lijn="midden")
        else:
            a.balk(d.knip(self.plaats["naam"] if self.plaats else "Weer", 16, 290, True), BLAUW, "A vernieuw   X andere plaats   B terug      open-meteo.com")
            if self.w and not self.tekst:
                nu, dag = self.w["current"], self.w["daily"]
                d.tekst(f"{nu['temperature_2m']:.0f}\u00b0", 12, 34, 44)
                d.tekst(SOORT.get(nu["weather_code"], "?"), 130, 42, 16)
                d.tekst(f"Wind {nu['wind_speed_10m']:.0f} km/u", 130, 66, 11, GRIJS)
                import datetime
                for i, t in enumerate(dag["time"]):
                    y, n = 100 + i * 24, DAGEN[datetime.date.fromisoformat(t).weekday()]
                    d.tekst("nu" if i == 0 else n, 12, y, 12)
                    d.tekst(SOORT.get(dag["weather_code"][i], "?"), 46, y, 12)
                    d.tekst(f"{dag['precipitation_probability_max'][i] or 0}%", 232, y, 11, (110, 170, 240), lijn="rechts")
                    d.tekst(f"{dag['temperature_2m_min'][i]:.0f}/{dag['temperature_2m_max'][i]:.0f}\u00b0", 310, y, 12, lijn="rechts")
            else:
                d.tekst(self.tekst or "X = kies een plaats", 160, 110, 12, lijn="midden")
        a.toon()

    def lus(self):
        while self.a.open:
            for k in self.a.knoppen():
                self.toets(k)
            self.teken()


if __name__ == "__main__":
    Weer().lus()
