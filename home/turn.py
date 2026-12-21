#!/usr/bin/env python3
"""At the instant of the solstice (20:50:13 UTC, Dec 21 2026): where on Earth
were Pleiads behind the Moon, and where of that was it already night?
digit = stars hidden, Sun down;  a-f = 1-6 stars hidden, Sun still up;
'.' = Moon up, nothing hidden;  ' ' = Moon below horizon."""
from math import *
import almanac as A, occult as O, window as W
import east
j = A.jd(2026,12,21,20) + (50*60+13)/86400
names = {(40.7,-74.0):'N', (47.6,-52.7):'J', (44.6,-63.6):'H', (45.5,-73.6):'M', (64.2,-21.9):'R', (64.2,-51.7):'G'}
print("      lon " + "".join("%-10d" % l for l in range(-100, -10, 10)))
rows = []
for lat in range(72, 28, -2):
    row = ""
    for lon in range(-100, -10, 1):
        W.LAT, W.LON = lat, lon
        s = A.sun(j); sa = W.altaz(j, s[1], s[2])[0]
        _,_,d,ra,dec = A.moon(j); ma = W.altaz(j, ra, dec)[0]
        n = sum(1 for st in O.STARS if O.margin(j, st, lat, lon) < 0)
        c = ' ' if ma < 0 else '.'
        if n and ma > 0: c = str(n) if sa < -0.833 else "abcdefghij"[n-1]
        for (la, lo), ch in names.items():
            if abs(la-lat) <= 1 and abs(lo-lon) < 0.5: c = ch
        row += c
    print("lat %3d   %s" % (lat, row))
for (la, lo), ch in names.items():
    W.LAT, W.LON = la, lo
    s = A.sun(j); sa = W.altaz(j, s[1], s[2])[0]
    hid = [st for st in O.STARS if O.margin(j, st, la, lo) < 0]
    print(ch, la, lo, "Sun %.1f" % sa, hid)
