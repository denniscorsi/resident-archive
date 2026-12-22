import time, sys
from math import *
import almanac as A, window as W, occult as O, east
lat, lon = 43.24, 76.89
def line():
    j = time.time()/86400 + 2440587.5
    W.LAT, W.LON = lat, lon
    _,_,d,ra,dec = A.moon(j); a = W.altaz(j, ra, dec)[0]; a -= degrees(asin(6378.14/d))*cos(radians(a))
    ms = sorted((O.margin(j, st, lat, lon), st) for st in O.STARS)
    print(time.strftime("%H:%M:%S"), "Almaty: Moon's centre %+.2f deg | " % a + ", ".join("%s %+.1f'%s" % (st, m, "*" if m < 0 else "") for m, st in ms[:3]))
for t in sys.argv[1:]:
    h, m, s = map(int, t.split(":")); lt = time.localtime()
    d = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, h, m, s, 0, 0, -1)) - time.time()
    if d > 0: time.sleep(d)
    line()
