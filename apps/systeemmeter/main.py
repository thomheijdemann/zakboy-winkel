"""METERKAST: een eigen app van ZAKBOY OS."""
from zak import *


class App(Zak):
    spel = False; fps = 10
    def begin(self): self.t, self.h, self.w, self.o = 9, [], {}, None
    def lees(self, p):
        try:
            with open(p) as f: return f.read()
        except OSError: return ""
    def stap(self, dt, nieuw):
        self.t += dt
        if self.t < 1: return
        self.t = 0; s = self.lees("/proc/stat").split("\n")[0].split()[1:]; w = {}
        if s: s = list(map(int, s)); a, r = sum(s), s[3] + s[4]; w["druk"] = 100 * (1 - (r - self.o[1]) / max(1, a - self.o[0])) if self.o else 0; self.o = (a, r)
        t = self.lees("/sys/class/thermal/thermal_zone0/temp").strip(); w["warm"] = int(t) / 1000 if t.isdigit() else None
        m = {r.split(":")[0]: int(r.split()[1]) for r in self.lees("/proc/meminfo").split("\n") if ":" in r and len(r.split()) > 1}; w["geh"] = (m["MemTotal"] - m["MemAvailable"]) / m["MemTotal"] * 100 if "MemAvailable" in m else None; w["totaal"] = m.get("MemTotal", 0) // 1024
        q = self.lees("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq").strip(); w["mhz"] = int(q) // 1000 if q.isdigit() else None
        try: import shutil; u = shutil.disk_usage(DATA if os.path.isdir(DATA) else "/"); w["schijf"] = u.used / u.total * 100; w["vrij"] = u.free / 1e9
        except OSError: w["schijf"] = None
        r = [q.split() for q in self.lees("/proc/net/wireless").split("\n")[2:] if q.strip()]; w["wifi"] = min(100, float(r[0][2].rstrip(".")) / 70 * 100) if r and len(r[0]) > 2 else None
        u = self.lees("/proc/uptime").split(); w["aan"] = float(u[0]) if u else None; self.w = w; self.h = (self.h + [w.get("druk") or 0])[-60:]
    def teken(self, d):
        self.balk(d, None, "B weg"); w = self.w; R = [("Warmte", w.get("warm"), 85, f"{w.get('warm') or 0:.0f} graden"), ("Druk", w.get("druk"), 100, f"{w.get('druk') or 0:.0f}%"), ("Geheugen", w.get("geh"), 100, f"{w.get('geh') or 0:.0f}% van {w.get('totaal')} MB"), ("Kaart", w.get("schijf"), 100, f"{w.get('vrij') or 0:.1f} GB vrij"), ("Wifi", w.get("wifi"), 100, f"{w.get('wifi') or 0:.0f}%")]
        for i, (n, v, m, t) in enumerate(R):
            y = 32 + i * 24; d.tekst(n, 8, y + 2, 12); d.blok(80, y + 3, 130, 14, DONKER)
            if v is not None: f = klem(v / m, 0, 1); d.blok(80, y + 3, 130 * f, 14, (GROEN if f > .4 else ORANJE) if n == "Wifi" else GROEN if f < .7 else ORANJE if f < .88 else ROOD)
            d.tekst(t if v is not None else "geen" if n == "Wifi" else "onbekend", 312, y + 3, 10, LICHT, lijn="rechts")
        d.blok(8, 156, 304, 50, DONKER); [d.blok(8 + i * 5.05, 206 - v * .5, 4, v * .5, CYAAN) for i, v in enumerate(self.h)]; d.tekst("Druk, laatste minuut", 12, 158, 9, GRIJS); d.tekst((f"{w['mhz']} MHz" if w.get("mhz") else "") + (f"      Aan sinds {tijd(w['aan'])}" if w.get("aan") else ""), 8, 210, 10, GRIJS)


start(App, id='systeemmeter', naam='METERKAST', kleur=(90, 100, 120), uitleg='Hoe gaat het met je case? Zie de warmte, drukte, geheugen, opslag en wifi, live in een grafiek.', knop='Kijken maar')
