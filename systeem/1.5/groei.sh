#!/bin/sh
# Eerste start: de schijf ZAKBOY (spellen en muziek) vult de rest van de kaart.
# Alles wat er al op staat gaat eerst naar een kopie; valt de stroom uit, dan gaat het de volgende keer verder.
set -eu
W=/var/lib/zakboy; K=$W/kopie
mkdir -p "$W"
DEEL=$(findmnt -no SOURCE /zakboy || blkid -L ZAKBOY || true)
WORTEL=$(findmnt -no SOURCE /)
SCHIJF=/dev/$(lsblk -no PKNAME "$WORTEL")
[ -n "$DEEL" ] || DEEL=$(lsblk -rnpo NAME,PARTN "$SCHIJF" | awk '$2 == 3 {print $1}')
NR=$(cat "/sys/class/block/$(basename "$DEEL")/partition")
[ "$NR" = 3 ] || { echo "onverwacht: $DEEL is geen deel 3"; exit 1; }

if [ ! -e "$K.klaar" ]; then
  # nooit wissen als de schijf niet gekoppeld is: dan zou de kopie leeg zijn
  mountpoint -q /zakboy || { echo "ZAKBOY is niet gekoppeld, volgende keer opnieuw"; exit 1; }
  nodig=$(du -sm /zakboy | cut -f1); vrij=$(df -m --output=avail / | tail -1)
  if [ "$nodig" -gt $((vrij - 200)) ]; then echo "te veel op ZAKBOY om te verplaatsen, laat zo"; touch "$W/gegroeid"; exit 0; fi
  rm -rf "$K"; cp -r /zakboy "$K"; sync; diff -r /zakboy "$K"; touch "$K.klaar"; sync
fi
mountpoint -q /zakboy && umount /zakboy
echo ", +" | sfdisk --no-reread --no-tell-kernel -N 3 "$SCHIJF"
partx -u --nr 3 "$SCHIJF"; udevadm settle
mkfs.vfat -F 32 -n ZAKBOY "$DEEL"; udevadm settle
mount /zakboy
cp -r "$K"/. /zakboy/; sync
touch "$W/gegroeid"; sync
rm -rf "$K" "$K.klaar"
df -h /zakboy
