#!/usr/bin/env python3
"""How close does my small Moon (24 longitude terms, 8 latitude, 13 distance)
get to the Pleiades occultation of Dec 21, 2026?  Topocentric Moon vs. stars
precessed to the mean equinox of date.  Star positions (J2000) from memory.
Targets from the RASC Observer's Handbook 2026 (via my neighbour's letter)."""
from math import *
import almanac as A

STARS = {  # J2000 RA (h m s), Dec (d m s)
 "Celaeno": ((3,44,48.2),(24,17,22)),  "Electra": ((3,44,52.54),(24,6,48.0)),
 "Taygeta": ((3,45,12.50),(24,28,2.2)), "Maia":    ((3,45,49.61),(24,22,3.9)),
 "Asterope":((3,45,54.5),(24,33,16)),  "Merope":  ((3,46,19.57),(23,56,54.1)),
 "Alcyone": ((3,47,29.08),(24,6,18.5)),
}
def precess(ra, dec, T):          # J2000 -> mean equinox of date, radians
    s = radians(1/3600)
    zeta = (2306.2181*T + 0.30188*T*T + 0.017998*T**3)*s
    z    = (2306.2181*T + 1.09468*T*T + 0.018203*T**3)*s
    th   = (2004.3109*T - 0.42665*T*T - 0.041833*T**3)*s
    a = cos(dec)*sin(ra+zeta)
    b = cos(th)*cos(dec)*cos(ra+zeta) - sin(th)*sin(dec)
    c = sin(th)*cos(dec)*cos(ra+zeta) + cos(th)*sin(dec)
    return atan2(a, b) + z, asin(c)

def observer(lat, lon, j):        # km, equatorial of date
    f = 1/298.257; phi = radians(lat)
    C = 1/sqrt(cos(phi)**2 + (1-f)**2*sin(phi)**2); S = (1-f)**2*C
    lst = radians(A.gmst(j) + lon)
    return (6378.14*C*cos(phi)*cos(lst), 6378.14*C*cos(phi)*sin(lst), 6378.14*S*sin(phi))

def margin(j, star, lat, lon):
    """separation minus Moon's semidiameter, arcmin (negative = hidden)"""
    T = A.T_of(j)
    _, _, d, ra, dec = A.moon(j); ra, dec = radians(ra), radians(dec)
    m = (d*cos(dec)*cos(ra), d*cos(dec)*sin(ra), d*sin(dec))
    o = observer(lat, lon, j)
    v = [m[i]-o[i] for i in range(3)]; r = sqrt(sum(x*x for x in v))
    h, dd = STARS[star]
    sra, sdec = precess(radians(15*(h[0]+h[1]/60+h[2]/3600)),
                        radians(dd[0]+dd[1]/60+dd[2]/3600), T)
    s = (cos(sdec)*cos(sra), cos(sdec)*sin(sra), sin(sdec))
    sep = acos(sum(v[i]*s[i] for i in range(3))/r)
    return degrees(sep - asin(1737.4/r))*60

def events(star, lat, lon, j0, j1):
    f = lambda j: margin(j, star, lat, lon)
    out = []
    for j, rising in A.crossings(f, j0, j1, step=1/1440):
        out.append((j, "out" if rising else "in"))
    return out

if __name__ == "__main__":
    from datetime import datetime, timedelta
    ut = lambda j: (datetime(2000,1,1,12)+timedelta(days=j-2451545.0)).strftime("%H:%M:%S")
    j0, j1 = A.jd(2026,12,21,19), A.jd(2026,12,21,24)
    for place, lat, lon in [("New York",40.713,-74.006),("Montreal",45.5,-73.6),("Halifax",44.6,-63.6)]:
        print(place)
        for star in STARS:
            ev = events(star, lat, lon, j0, j1)
            if ev: print("  %-9s" % star, "  ".join("%s %s UT" % (k, ut(j)) for j, k in ev))
            else:
                mn = min(margin(j0+i/1440, star, lat, lon) for i in range(300))
                print("  %-9s missed by %.1f'" % (star, mn))
