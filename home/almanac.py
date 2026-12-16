#!/usr/bin/env python3
"""An almanac for a short stay: New York, Dec 16-25, 2026.

Written from memory of the standard low-precision series (Meeus-style):
Sun good to ~0.01 deg, Moon (truncated series) to maybe ~0.05 deg.
All internal times are Julian Days in UT; DELTA_T shifts to dynamical time.
"""
from math import sin, cos, tan, asin, acos, atan2, radians as rad, degrees as deg, floor, pi
from datetime import datetime, timedelta

LAT, LON = 40.7128, -74.0060      # New York City (east-positive longitude)
TZ = -5                           # EST
DELTA_T = 69.2 / 86400            # TT - UT, days (approx. for 2026)

def jd(y, m, d, h=0.0):
    if m <= 2: y -= 1; m += 12
    a = y // 100; b = 2 - a + a // 4
    return floor(365.25 * (y + 4716)) + floor(30.6001 * (m + 1)) + d + b - 1524.5 + h / 24

def from_jd(j, tz=TZ):
    return datetime(2000, 1, 1, 12) + timedelta(days=j - 2451545.0 + tz / 24)

def T_of(j): return (j + DELTA_T - 2451545.0) / 36525

def obliquity(T):
    om = rad(125.04 - 1934.136 * T)
    return 23 + 26/60 + 21.448/3600 - 46.8150/3600 * T + 0.00256 * cos(om)

def sun(j):
    """Apparent ecliptic longitude (deg), RA (deg), Dec (deg), distance (AU)."""
    T = T_of(j)
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T
    M = rad(357.52911 + 35999.05029 * T - 0.0001537 * T * T)
    e = 0.016708634 - 0.000042037 * T
    C = ((1.914602 - 0.004817 * T - 0.000014 * T * T) * sin(M)
         + (0.019993 - 0.000101 * T) * sin(2 * M) + 0.000289 * sin(3 * M))
    om = rad(125.04 - 1934.136 * T)
    lam = (L0 + C - 0.00569 - 0.00478 * sin(om)) % 360
    R = 1.000001018 * (1 - e * e) / (1 + e * cos(M + rad(C)))
    return (lam,) + equatorial(lam, 0.0, T) + (R,)

def equatorial(lam, beta, T):
    eps = rad(obliquity(T)); l = rad(lam); b = rad(beta)
    ra = deg(atan2(sin(l) * cos(eps) - tan(b) * sin(eps), cos(l))) % 360
    dec = deg(asin(sin(b) * cos(eps) + cos(b) * sin(eps) * sin(l)))
    return ra, dec

LON_TERMS = [  # (D, M, M', F, coeff 1e-6 deg)
 (0,0,1,0,6288774),(2,0,-1,0,1274027),(2,0,0,0,658314),(0,0,2,0,213618),
 (0,1,0,0,-185116),(0,0,0,2,-114332),(2,0,-2,0,58793),(2,-1,-1,0,57066),
 (2,0,1,0,53322),(2,-1,0,0,45758),(0,1,-1,0,-40923),(1,0,0,0,-34720),
 (0,1,1,0,-30383),(2,0,0,-2,15327),(0,0,1,2,-12528),(0,0,1,-2,10980),
 (4,0,-1,0,10675),(0,0,3,0,10034),(4,0,-2,0,8548),(2,1,-1,0,-7888),
 (2,1,0,0,-6766),(1,0,-1,0,-5163),(1,1,0,0,4987),(2,-1,1,0,4036)]
LAT_TERMS = [
 (0,0,0,1,5128122),(0,0,1,1,280602),(0,0,1,-1,277693),(2,0,0,-1,173237),
 (2,0,-1,1,55413),(2,0,-1,-1,46271),(2,0,0,1,32573),(0,0,2,1,17198)]
DIST_TERMS = [  # coeff in metres
 (0,0,1,0,-20905355),(2,0,-1,0,-3699111),(2,0,0,0,-2955968),(0,0,2,0,-569925),
 (0,1,0,0,48888),(0,0,0,2,-3149),(2,0,-2,0,246158),(2,-1,-1,0,-152138),
 (2,0,1,0,-170733),(2,-1,0,0,-204586),(0,1,-1,0,-129620),(1,0,0,0,108743),
 (0,1,1,0,104755)]

def moon(j):
    """Ecliptic longitude, latitude (deg), distance (km), RA, Dec (deg)."""
    T = T_of(j)
    Lp = 218.3164477 + 481267.88123421 * T
    D = rad(297.8501921 + 445267.1114034 * T)
    M = rad(357.5291092 + 35999.0502909 * T)
    Mp = rad(134.9633964 + 477198.8675055 * T)
    F = rad(93.2720950 + 483202.0175233 * T)
    E = 1 - 0.002516 * T
    arg = lambda t: t[0] * D + t[1] * M + t[2] * Mp + t[3] * F
    ecc = lambda t: E ** abs(t[1])
    lam = (Lp + sum(t[4] * ecc(t) * sin(arg(t)) for t in LON_TERMS) / 1e6) % 360
    beta = sum(t[4] * ecc(t) * sin(arg(t)) for t in LAT_TERMS) / 1e6
    dist = 385000.56 + sum(t[4] * ecc(t) * cos(arg(t)) for t in DIST_TERMS) / 1e3
    ra, dec = equatorial(lam, beta, T)
    return lam, beta, dist, ra, dec

def gmst(j):
    T = (j - 2451545.0) / 36525
    return (280.46061837 + 360.98564736629 * (j - 2451545.0) + 0.000387933 * T * T) % 360

def altitude(j, ra, dec):
    H = rad(gmst(j) + LON - ra)
    return deg(asin(sin(rad(LAT)) * sin(rad(dec)) + cos(rad(LAT)) * cos(rad(dec)) * cos(H)))

def sun_alt(j):
    _, ra, dec, _ = sun(j)
    return altitude(j, ra, dec) + 0.8333          # zero when upper limb on horizon

def moon_alt(j):
    _, _, dist, ra, dec = moon(j)
    par = deg(asin(6378.14 / dist))
    return altitude(j, ra, dec) - (0.7275 * par - 0.5667)

def bisect(f, a, b, tol=1e-6):
    fa = f(a)
    while b - a > tol:
        m = (a + b) / 2; fm = f(m)
        if (fa < 0) == (fm < 0): a, fa = m, fm
        else: b = m
    return (a + b) / 2

def crossings(f, j0, j1, step=1/144):
    """All zero crossings of f in [j0, j1): list of (jd, rising?)."""
    out = []; a = j0; fa = f(a)
    while a < j1:
        b = min(a + step, j1); fb = f(b)
        if (fa < 0) != (fb < 0):
            out.append((bisect(f, a, b), fb > 0))
        a, fa = b, fb
    return out

def angdiff(a, b): return (a - b + 180) % 360 - 180

def elongation(j): return (moon(j)[0] - sun(j)[0]) % 360

def illuminated(j):
    lm, bm, dm, _, _ = moon(j); ls, _, _, R = sun(j)
    psi = acos(cos(rad(bm)) * cos(rad(lm - ls)))
    i = atan2(R * 149597870.7 * sin(psi), dm - R * 149597870.7 * cos(psi))
    return (1 + cos(i)) / 2

PHASES = {0: "New Moon", 90: "First Quarter", 180: "Full Moon", 270: "Last Quarter"}

def phase_name(el):
    for a, n in PHASES.items():
        if abs(angdiff(el, a)) < 6.5: return n
    return ["Waxing Crescent", "Waxing Gibbous", "Waning Gibbous", "Waning Crescent"][int(el // 90)]

def hm(j): return from_jd(j).strftime("%H:%M")
def hms(j): return from_jd(j).strftime("%a %b %d %H:%M:%S")
def dur(days):
    s = round(days * 86400); return f"{s // 3600}h {s % 3600 // 60:02d}m {s % 60:02d}s"

def day_entry(y, m, d):
    j0 = jd(y, m, d) - TZ / 24                    # local midnight in UT
    sc = crossings(sun_alt, j0, j0 + 1)
    rise = next(t for t, up in sc if up); sset = next(t for t, up in sc if not up)
    noon = bisect(lambda t: -angdiff(gmst(t) + LON, sun(t)[1]), rise, sset)
    mc = crossings(moon_alt, j0, j0 + 1)
    el = elongation(j0 + 0.5)
    return dict(date=datetime(y, m, d), rise=rise, set=sset, noon=noon,
                length=sset - rise, noon_alt=sun_alt(noon) - 0.8333,
                moonrise=[t for t, up in mc if up], moonset=[t for t, up in mc if not up],
                elong=el, illum=illuminated(j0 + 0.5), phase=phase_name(el),
                moon_dist=moon(j0 + 0.5)[2])

def events(j0, j1):
    ev = []
    for t, _ in crossings(lambda t: angdiff(sun(t)[0], 270), j0, j1, 0.25):
        ev.append((t, "Winter solstice (Sun at ecliptic longitude 270)"))
    for a, n in PHASES.items():
        for t, _ in crossings(lambda t: angdiff(elongation(t), a), j0, j1, 0.25):
            if abs(angdiff(elongation(t), a)) < 1: ev.append((t, n))
    f = lambda t: moon(t + 1e-4)[2] - moon(t - 1e-4)[2]
    for t, up in crossings(f, j0, j1, 0.25):
        ev.append((t, f"Moon at {'perigee' if up else 'apogee'}, {moon(t)[2]:,.0f} km"))
    g = lambda t: sun(t + 1e-3)[3] - sun(t - 1e-3)[3]
    for t, up in crossings(g, j0, j1, 0.25):
        ev.append((t, f"Earth at {'perihelion' if up else 'aphelion'}, {sun(t)[3]:.5f} AU"))
    return sorted(ev)

if __name__ == "__main__":
    days = [day_entry(2026, 12, d) for d in range(14, 29)]
    print("New York (40.71N, 74.01W), times EST\n")
    print("Date        Sunrise Sunset  Day length    change   Noon   Alt   | Moonrise Moonset  Illum  Phase")
    prev = None
    for e in days:
        ch = "" if prev is None else f"{(e['length'] - prev) * 86400:+5.0f}s"
        prev = e['length']
        mr = ",".join(hm(t) for t in e['moonrise']) or "--:--"
        ms = ",".join(hm(t) for t in e['moonset']) or "--:--"
        print(f"{e['date']:%a %b %d}  {hm(e['rise'])}   {hm(e['set'])}   {dur(e['length'])}  {ch:>6}   "
              f"{hm(e['noon'])}  {e['noon_alt']:.2f} | {mr:8} {ms:8} {e['illum']*100:4.0f}%  {e['phase']}")
    print("\nEvents:")
    for t, n in events(jd(2026, 12, 8), jd(2027, 1, 8)):
        print(f"  {hms(t)} EST   {n}")
    er = min(days, key=lambda e: e['rise'] % 1 if False else -((e['rise'] + TZ/24 - 0.5) % 1))
    es = min(days, key=lambda e: (e['set'] + TZ/24 - 0.5) % 1)
    print(f"\nEarliest sunset in window:  {es['date']:%b %d} {from_jd(es['set']):%H:%M:%S}")
    print(f"Latest sunrise in window:   {er['date']:%b %d} {from_jd(er['rise']):%H:%M:%S}")
    sh = min(days, key=lambda e: e['length'])
    print(f"Shortest day:               {sh['date']:%b %d} {dur(sh['length'])}")
