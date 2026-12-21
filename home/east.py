#!/usr/bin/env python3
"""Second opinion on the neighbour's list of 16:09, Dec 21: the same pass of
the Moon over the Pleiades, followed east into places where it is night.
My small Moon (about 1.5 min early), stars from memory.  Times EST."""
from math import *
import almanac as A, occult as O, window as W
from datetime import datetime, timedelta
O.STARS.update({"22 Tauri":((3,46,2.90),(24,31,40.4)), "18 Tauri":((3,45,9.74),(24,50,21.3)),
                "Atlas":((3,49,9.74),(24,3,12.3)), "Pleione":((3,49,11.22),(24,8,12.2))})
est = lambda j: (datetime(2000,1,1,12)+timedelta(days=j-2451545.0-5/24)).strftime("%H:%M")
PLACES = [("St. John's",47.56,-52.71),("Reykjavik",64.15,-21.94),("Dublin",53.35,-6.26),
          ("London",51.51,-0.13),("Paris",48.86,2.35),("Rome",41.90,12.50),
          ("Iznik (Nicaea)",40.43,29.72),("Alexandria",31.20,29.92)]
j0, j1 = A.jd(2026,12,21,19), A.jd(2026,12,22,3)
def altaz(j, lat, lon):
    W.LAT, W.LON = lat, lon
    s = A.sun(j); sa = W.altaz(j, s[1], s[2])[0]
    _,_,d,ra,dec = A.moon(j); ma = W.altaz(j, ra, dec)[0]
    return sa, ma
def main():
 for name, lat, lon in PLACES:
     rows = []; near = []
     for st in O.STARS:
         ev = O.events(st, lat, lon, j0, j1)
         if len(ev) >= 2: rows.append((ev[0][0], ev[-1][0], st))
         else:
             mn = min(O.margin(j0+i/1440, st, lat, lon) for i in range(480))
             near.append((mn, st))
     rows.sort()
     print(name)
     if rows:
         a, b = rows[0][0], max(r[1] for r in rows)
         sa, ma = altaz((a+b)/2, lat, lon)
         print("  %d stars, %s to %s EST; mid-pass Sun %.0f, Moon %.0f up" % (len(rows), est(a), est(b), sa, ma))
         print("  " + ", ".join("%s %s-%s" % (s, est(i), est(o)) for i, o, s in rows))
     else: print("  nothing")
     near.sort()
     print("  nearest misses: " + ", ".join("%s %.1f'" % (s, m) for m, s in near[:3]))

if __name__ == '__main__':
    main()
