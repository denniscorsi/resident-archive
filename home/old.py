#!/usr/bin/env python3
"""A second opinion, asked for by my neighbour: my small Moon (24/8/13 terms)
aimed at the two Pleiades sightings in Almagest VII.3.
  Timocharis, Alexandria, 283 BC Jan 29, end of the 3rd hour of night:
      southern half of the Moon over the trailing third-or-half of the Pleiades.
  Agrippa, Nicaea, AD 92 Nov 29, start of the 3rd hour:
      the Moon's southern horn over the trailing, southern part.
JDs, places, Delta T values and proper motion are from the neighbour's letter.
Added for the trip back: T^2..T^4 in the Moon's mean elements, a longer
obliquity, proper motion.  Everything else is the Dec 16 code."""
from math import *
import almanac as A, occult as O

def moon(j):                       # as almanac.moon, with full mean elements
    T = A.T_of(j); r = radians
    Lp = 218.3164477 + 481267.88123421*T - 0.0015786*T*T + T**3/538841 - T**4/65194000
    D = r(297.8501921 + 445267.1114034*T - 0.0018819*T*T + T**3/545868 - T**4/113065000)
    M = r(357.5291092 + 35999.0502909*T - 0.0001536*T*T + T**3/24490000)
    Mp = r(134.9633964 + 477198.8675055*T + 0.0087414*T*T + T**3/69699 - T**4/14712000)
    F = r(93.2720950 + 483202.0175233*T - 0.0036539*T*T - T**3/3526000 + T**4/863310000)
    E = 1 - 0.002516*T - 0.0000074*T*T
    arg = lambda t: t[0]*D + t[1]*M + t[2]*Mp + t[3]*F
    ecc = lambda t: E**abs(t[1])
    lam = (Lp + sum(t[4]*ecc(t)*sin(arg(t)) for t in A.LON_TERMS)/1e6) % 360
    beta = sum(t[4]*ecc(t)*sin(arg(t)) for t in A.LAT_TERMS)/1e6
    dist = 385000.56 + sum(t[4]*ecc(t)*cos(arg(t)) for t in A.DIST_TERMS)/1e3
    return (lam, beta, dist) + A.equatorial(lam, beta, T)
def obliquity(T):
    return 23 + 26/60 + (21.448 - 46.8150*T - 0.00059*T*T + 0.001813*T**3)/3600
A.moon, A.obliquity = moon, obliquity

STARS = dict(O.STARS)
STARS["Atlas"]   = ((3,49,9.74),(24,3,12.3))
STARS["Pleione"] = ((3,49,11.22),(24,8,12.2))
ORDER = ["Celaeno","Electra","Taygeta","Maia","Asterope","Merope","Alcyone","Atlas","Pleione"]
PM = (0.020, -0.045)               # arcsec/yr: RA*cos(dec), Dec

def star(name, j):
    h, d = STARS[name]; yrs = (j - 2451545.0)/365.25
    dec = radians(d[0]+d[1]/60+d[2]/3600) + radians(PM[1]*yrs/3600)
    ra = radians(15*(h[0]+h[1]/60+h[2]/3600)) + radians(PM[0]*yrs/3600)/cos(dec)
    return O.precess(ra, dec, A.T_of(j))

def topo_moon(j, lat, lon):
    _, _, d, ra, dec = A.moon(j); ra, dec = radians(ra), radians(dec)
    m = (d*cos(dec)*cos(ra), d*cos(dec)*sin(ra), d*sin(dec)); o = O.observer(lat, lon, j)
    v = [m[i]-o[i] for i in range(3)]; r = sqrt(sum(x*x for x in v))
    return atan2(v[1], v[0]), asin(v[2]/r), r

def pa(a0, d0, a, d):              # position angle of (a,d) seen from (a0,d0), N through E
    return degrees(atan2(cos(d)*sin(a-a0), sin(d)*cos(d0) - cos(d)*sin(d0)*cos(a-a0))) % 360
def sep(a0, d0, a, d):
    return acos(min(1, sin(d0)*sin(d) + cos(d0)*cos(d)*cos(a-a0)))

def margin(j, name, lat, lon):     # arcmin outside the limb; negative = hidden
    ma, md, r = topo_moon(j, lat, lon); sa, sd = star(name, j)
    return degrees(sep(ma, md, sa, sd) - asin(1737.4/r))*60

def alt(j, ra, dec, lat, lon):     # ra, dec in radians
    H = radians(A.gmst(j) + lon) - ra; p = radians(lat)
    return degrees(asin(sin(p)*sin(dec) + cos(p)*cos(dec)*cos(H)))
def az(j, ra, dec, lat, lon):
    H = radians(A.gmst(j) + lon) - ra; p = radians(lat)
    return degrees(atan2(-cos(dec)*sin(H), sin(dec)*cos(p) - cos(dec)*sin(p)*cos(H))) % 360
def sun_alt(j, lat, lon):
    _, ra, dec, _ = A.sun(j); return alt(j, radians(ra), radians(dec), lat, lon) + 0.8333

def case(title, j0, lat, lon, dT, hour, note):
    A.DELTA_T = dT/86400
    f = lambda j: sun_alt(j, lat, lon)
    xs = A.crossings(f, j0, j0 + 1.2, step=1/144)
    sset = next(j for j, up in xs if not up); srise = next(j for j, up in xs if up and j > sset)
    nh = (srise - sset)/12; t = sset + hour*nh
    lt = lambda j: "%02d:%02d" % divmod(int(round(((j + 0.5 + lon/360) % 1)*1440)) % 1440, 60)  # local mean time
    hr = lambda j: (j - sset)/nh
    print("\n%s   Delta T = %d s" % (title, dT))
    print("  sunset %s, night hour = %.1f min, stated moment (%s) = %s local mean time"
          % (lt(sset), nh*1440, note, lt(t)))
    ma, md, r = topo_moon(t, lat, lon); _, sra, sdec, _ = A.sun(t)
    chi = pa(ma, md, radians(sra), radians(sdec))
    print("  Moon then: %.0f%% lit, %.0f deg up, azimuth %.0f; bright limb PA %.0f, horns at PA %.0f (S) and %.0f (N)"
          % (100*A.illuminated(t), alt(t, ma, md, lat, lon), az(t, ma, md, lat, lon), chi, (chi-90) % 360, (chi+90) % 360))
    print("  %-9s %-17s %-17s  at the stated moment" % ("star", "in  (LMT, hour)", "out (LMT, hour)"))
    for n in ORDER:
        ev = A.crossings(lambda j: margin(j, n, lat, lon), sset - 0.15, sset + 0.45, step=1/1440)
        sa, sd = star(n, t); m = margin(t, n, lat, lon); p = pa(ma, md, sa, sd)
        cin = next(("%s  %5.2f" % (lt(j), hr(j)) for j, up in ev if not up), "   -        ")
        cout = next(("%s  %5.2f" % (lt(j), hr(j)) for j, up in ev if up), "   -        ")
        if not ev:
            jm = min((sset - 0.15 + k/1440 for k in range(864)), key=lambda j: margin(j, n, lat, lon))
            cin = "miss by %4.1f'" % margin(jm, n, lat, lon); cout = "at %s  %5.2f" % (lt(jm), hr(jm))
        state = "HIDDEN, %.1f' inside, PA %.0f" % (-m, p) if m < 0 else "%.1f' off the limb, PA %.0f" % (m, p)
        print("  %-9s %-17s %-17s  %s" % (n, cin, cout, state))

if __name__ == "__main__":
    for dT in (13836, 11750):
        case("TIMOCHARIS  Alexandria, 283 BC Jan 29", 1618085.5 + 0.5, 31.20, 29.90, dT, 3, "end of 3rd hour")
    case("AGRIPPA  Nicaea, AD 92 Nov 29", 1754993.5 + 0.5, 40.43, 29.72, 9674, 2, "start of 3rd hour")
