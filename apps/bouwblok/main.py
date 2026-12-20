"""BOUWBLOK: eigen 3D-blokkenspel voor ZAKBOY. Het spel zelf is een klein C-programma (bouwblok, OpenGL ES 2);
dit bestandje maakt het uitvoerbaar en start het. Wereld en plek worden bewaard in ZAKBOY > bouwblok.
"""
import os
import stat
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
SPEL = os.path.join(HIER, "bouwblok")
os.chmod(SPEL, os.stat(SPEL).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
os.environ.setdefault("SDL_VIDEO_WAYLAND_ALLOW_LIBDECOR", "0")
sys.stdout.flush()
os.execv(SPEL, [SPEL] + sys.argv[1:])        # zelfde proces: Select + Start van ZAKBOY stopt (en bewaart) het spel netjes
