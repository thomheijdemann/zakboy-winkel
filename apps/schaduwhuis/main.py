"""schaduwhuis: eigen 3D-spel voor ZAKBOY. Het spel zelf is een klein C-programma (OpenGL ES 2); dit bestandje start het."""
import os
import stat
import sys

SPEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schaduwhuis")
os.chmod(SPEL, os.stat(SPEL).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
os.environ.setdefault("SDL_VIDEO_WAYLAND_ALLOW_LIBDECOR", "0")
sys.stdout.flush()
os.execv(SPEL, [SPEL] + sys.argv[1:])        # zelfde proces: Select + Start stopt (en bewaart) het spel netjes
