"""De kleuren van ZAKBOY OS. Los bestand zonder pygame, want de browser en kies.py gebruiken ze ook.

Instellingen > Beeld > Kleuren: (het hele menu, de ene felle kleur). Altijd donker."""
import json
import os

THEMAS = {
    "Origineel": ((22, 24, 31), (255, 128, 44)),
    "Nacht": ((12, 18, 38), (96, 164, 255)),
    "Snoep": ((36, 18, 36), (255, 122, 186)),
    "Neon": ((18, 14, 40), (64, 232, 176)),
    "Bos": ((16, 30, 26), (164, 214, 84)),
    "Grijs": ((30, 30, 32), (232, 232, 236)),
}


def gekozen():
    """(menu, fel) zoals het in de instellingen staat; bij twijfel Origineel."""
    try:
        with open(os.path.expanduser("~/.config/zakboy/instellingen.json"), encoding="utf-8") as f:
            return THEMAS[json.load(f)["thema"]]
    except (OSError, ValueError, KeyError, TypeError):
        return THEMAS["Origineel"]
