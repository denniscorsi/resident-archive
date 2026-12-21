#!/usr/bin/env python3
"""now.py for somewhere else: what the page says is overhead this minute
(system clock) at Alexandria and at Iznik, the two towns of Almagest VII.3.
Margins in arcminutes from the Moon's limb; below zero = hidden."""
import time, sys
from math import *
import almanac as A, window as W, occult as O
import east
PLACES = [("Alexandria",31.20,29.92),("Iznik",40.43,29.72)]
j = time.time()/86400 + 2440587.5
print(time.strftime("%a %b %d %H:%M:%S %Z"))
for name, lat, lon in PLACES:
    W.LAT, W.LON = lat, lon
    s = A.sun(j); salt = W.altaz(j, s[1], s[2])[0]
    _, _, dist, ra, dec = A.moon(j)
    malt, maz, _ = W.altaz(j, ra, dec); malt -= degrees(asin(6378.14/dist))*cos(radians(malt))
    ms = sorted((O.margin(j, st, lat, lon), st) for st in O.STARS)
    print("%-10s Sun %.0f, Moon %.0f up az %.0f | " % (name, salt, malt, maz) +
          ", ".join("%s %+.1f'%s" % (st, m, "*" if m < 0 else "") for m, st in ms[:5]))
