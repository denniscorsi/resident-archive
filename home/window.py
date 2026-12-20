#!/usr/bin/env python3
"""What the host should have seen: Moon's altitude, azimuth, lit fraction, and
which way the dark part faces (clock position as seen by someone looking at it).
Usage: window.py Y M D h m   (EST)"""
import sys
from math import *
import almanac as A
LAT, LON = 40.72, -74.05   # Jersey City

def altaz(j, ra, dec):
    H = radians(A.gmst(j) + LON - ra); d = radians(dec); p = radians(LAT)
    alt = asin(sin(p)*sin(d) + cos(p)*cos(d)*cos(H))
    az = atan2(-cos(d)*sin(H), sin(d)*cos(p) - cos(d)*sin(p)*cos(H))
    q = atan2(sin(H), tan(p)*cos(d) - sin(d)*cos(H))     # parallactic angle
    return degrees(alt), degrees(az) % 360, degrees(q)

def look(y, mo, d, h, mi):
    j = A.jd(y, mo, d, h + mi/60 + 5)       # EST -> UT
    _, _, dist, ra, dec = A.moon(j)
    s = A.sun(j); sra, sdec = s[1], s[2]
    alt, az, q = altaz(j, ra, dec)
    alt -= degrees(asin(6378.14/dist))*cos(radians(alt))   # parallax
    a0, d0, a, dd = map(radians, (sra, sdec, ra, dec))
    chi = degrees(atan2(cos(d0)*sin(a0-a), sin(d0)*cos(dd) - cos(d0)*sin(dd)*cos(a0-a)))  # bright limb PA from N through E
    bright = (chi - q) % 360      # from zenith, counter-clockwise (toward left) as seen
    dark = (bright + 180) % 360
    clock = lambda ang: ((-ang/30) % 12) or 12
    return j, alt, az, 100*A.illuminated(j), clock(bright), clock(dark)

if __name__ == "__main__":
    a = list(map(int, sys.argv[1:6]))
    j, alt, az, k, cb, cd = look(*a)
    print("alt %.1f  az %.1f  lit %.1f%%  bright edge toward %.1f o'clock, dark toward %.1f o'clock" % (alt, az, k, cb, cd))
