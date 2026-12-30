"""Wacht op de motor van een zwaar spel, met zo weinig mogelijk geheugen (geen pygame). Het startscherm heeft zichzelf hierdoor vervangen (execv, zelfde
procesnummer), en na het spel vervangen wij onszelf weer door het startscherm. Home-knop: ZAKBOY stuurt ons SIGTERM, wij wachten tot het spel bewaard heeft."""
import json
import os
import signal
import subprocess
import sys
import time

with open(sys.argv[1], encoding="utf-8") as f:
    werk = json.load(f)
kind, klaar = None, False


def stop(*_):
    """Home: het spel netjes laten stoppen (het bewaart dan). Na 5 tellen hard, want ZAKBOY geeft ons er 6."""
    global klaar
    klaar = True
    if kind:
        kind.send_signal(signal.SIGTERM)
        signal.alarm(5)


signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGALRM, lambda *_: kind and kind.kill())
begin, melding = time.monotonic(), ""
with open(werk["log"], "w", encoding="utf-8", errors="replace") as f:
    f.write(" ".join(werk["opdracht"]) + "\n")
    f.flush()
    try:
        kind = subprocess.Popen(werk["opdracht"], stdout=f, stderr=subprocess.STDOUT, env=dict(os.environ, **werk["omgeving"]))
        if klaar:                            # home ingedrukt terwijl het spel nog startte
            stop()
        code = kind.wait()
    except OSError as fout:
        code, melding = 1, f"Hij start niet: {fout.strerror}"
if klaar or os.getppid() == 1:               # home, of ZAKBOY zelf is weg: niet meer terug naar het startscherm
    os._exit(0)
if not melding and (code or time.monotonic() - begin < 3):
    with open(werk["log"], encoding="utf-8", errors="replace") as f:
        regels = [r.strip() for r in f.read().splitlines()[1:] if r.strip()]
    fout = [r for r in regels if "rror" in r or "ERROR" in r or "ailed" in r] or regels or [""]
    print("stopte:", code, fout[-1], flush=True)
    melding = f"Hij stopte vanzelf (code {code}).\n{fout[-1][:110]}"
os.environ["ZWAAR_MELDING"] = melding
os.execv(sys.executable, [sys.executable, "-u", *werk["terug"]])
