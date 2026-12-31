#!/bin/sh
# Draait als root, helemaal aan het begin van het opstarten (zakboy-vroeg.service). Niets wacht op dit script: gaat het mis, dan start alles gewoon als vroeger.
# 1. het scherm, het paneel en het geluid nu al laten beginnen, in plaats van op hun beurt te wachten
modprobe -a -q vc4 panel-simple snd-bcm2835 xpad &
# 2. alles wat het menu straks nodig heeft vast van de kaart lezen, terwijl de rest van het systeem nog opstart
exec ionice -c 3 python3 -I -S /opt/zakboy/voorlees.py lees
