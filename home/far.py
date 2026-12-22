#!/usr/bin/env python3
"""far.py — second opinion on the neighbour's 18:46 list: where the pass
goes after Turkey, and how it ends.  My small Moon, unshifted.  Times EST.
Moon altitude = centre, topocentric, no refraction."""
from math import *
import almanac as A, occult as O, window as W, east
from datetime import datetime, timedelta
est = lambda j: (datetime(2000,1,1,12)+timedelta(days=j-2451545.0-5/24)).strftime("%H:%M:%S")
PLACES = [("Tbilisi",41.72,44.79),("Baku",40.41,49.87),("Tehran",35.69,51.39),
          ("Samarkand",39.65,66.96),("Almaty",43.24,76.89),("Novosibirsk",55.03,82.92)]
def malt(j, lat, lon):
    W.LAT, W.LON = lat, lon
    _,_,d,ra,dec = A.moon(j); a = W.altaz(j, ra, dec)[0]
    return a - degrees(asin(6378.14/d))*cos(radians(a))
j0, j1 = A.jd(2026,12,21,21), A.jd(2026,12,22,3)
for name, lat, lon in PLACES:
    # moonset (centre at 0), bisect
    a, b = j0, j1
    mset = None
    if malt(a, lat, lon) > 0 > malt(b, lat, lon):
        for _ in range(40):
            m = (a+b)/2
            if malt(m, lat, lon) > 0: a = m
            else: b = m
        mset = a
    print(name, "| Moon's centre on the horizon", est(mset) if mset else "not in window")
    for st in O.STARS:
        ev = O.events(st, lat, lon, j0, j1)
        if len(ev) >= 2:
            i, o = ev[0][0], ev[-1][0]
            print("   %-9s %s (Moon %+.0f) to %s (Moon %+.0f)%s" % (st, est(i), malt(i,lat,lon), est(o), malt(o,lat,lon),
                  "  <- still hidden at moonset" if mset and i < mset < o else ("  <- below horizon" if mset and i > mset else "")))
