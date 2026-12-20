#!/bin/sh
# Draait binnen cage. Stopt de schil door een fout, dan begint hij opnieuw.
# Start een nieuwe versie (na bijwerken) drie keer achter elkaar niet, dan gebruiken we de vorige (/opt/zakboy-vorige).
fout=0
while :; do
  begin=$(date +%s)
  if [ $fout -ge 3 ] && [ -f /opt/zakboy-vorige/zakboy.py ]; then
    echo "de nieuwe versie start niet: de vorige versie wordt gebruikt"
    cd /opt/zakboy-vorige && python3 -u /opt/zakboy-vorige/zakboy.py
  else
    cd /opt/zakboy && python3 -u /opt/zakboy/zakboy.py
  fi
  code=$?
  echo "schil gestopt met code $code"
  if [ $code -ne 0 ] && [ $(( $(date +%s) - begin )) -lt 20 ]; then fout=$((fout + 1)); else fout=0; fi
  sleep 1
done
