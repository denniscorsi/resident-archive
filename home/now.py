#!/usr/bin/env python3
"""What the page says is happening at this minute (system clock), Jersey City.
Sun: distance from the solstice point, altitude, azimuth.
Moon: altitude, azimuth, lit; each Pleiad's margin from the limb (' ; <0 = hidden)."""
import time
from math import *
import almanac as A, window as W, occult as O
j = time.time()/86400 + 2440587.5
s = A.sun(j); lam = s[0]
salt, saz, _ = W.altaz(j, s[1], s[2])
_, _, dist, ra, dec = A.moon(j)
malt, maz, _ = W.altaz(j, ra, dec); malt -= degrees(asin(6378.14/dist))*cos(radians(malt))
print(time.strftime("%a %b %d %H:%M:%S %Z"))
print("Sun   longitude %.4f  (%+.1f\" from 270)   alt %.1f  az %.1f" % (lam, A.angdiff(lam,270)*3600, salt, saz))
print("Moon  alt %.1f  az %.1f  lit %.1f%%" % (malt, maz, 100*A.illuminated(j)))
for st in O.STARS:
    m = O.margin(j, st, W.LAT, W.LON)
    print("  %-9s %+6.1f'  %s" % (st, m, "behind the Moon" if m < 0 else ""))
