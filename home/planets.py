#!/usr/bin/env python3
"""Planets for the stay: which are up on the long nights, Dec 16-25, 2026, New York.

Keplerian mean elements (JPL "approximate positions" table, J2000 ecliptic,
recalled from memory) -> heliocentric -> geocentric -> RA/Dec -> rise/set.
Good to a few arcminutes for inner planets, worse for Jupiter/Saturn; plenty
for rise/set times to the minute or two.
"""
from math import sin, cos, atan2, asin, sqrt, radians as rad, degrees as deg, pi
from almanac import (jd, T_of, equatorial, altitude, crossings, hm, sun, moon,
                     angdiff, TZ)

# a, e, I, L, long.peri, long.node ; then rates per Julian century
EL = {
 "Mercury": (0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593,
             0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081),
 "Venus":   (0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255,
             0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418),
 "Earth":   (1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0,
             0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0),
 "Mars":    (1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891,
             0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343),
 "Jupiter": (5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909,
             -0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106),
 "Saturn":  (9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448,
             -0.00125060, -0.00050991, 0.00193609, 1222.49362201, -0.41897216, -0.28867794),
}

def helio(name, T):
    a, e, I, L, wb, Om = (EL[name][k] + EL[name][k + 6] * T for k in range(6))
    w = rad(wb - Om); M = rad((L - wb + 180) % 360 - 180); I = rad(I); Om = rad(Om)
    E = M
    for _ in range(12): E -= (E - e * sin(E) - M) / (1 - e * cos(E))
    xp, yp = a * (cos(E) - e), a * sqrt(1 - e * e) * sin(E)
    cw, sw, cO, sO, cI, sI = cos(w), sin(w), cos(Om), sin(Om), cos(I), sin(I)
    x = (cw * cO - sw * sO * cI) * xp + (-sw * cO - cw * sO * cI) * yp
    y = (cw * sO + sw * cO * cI) * xp + (-sw * sO + cw * cO * cI) * yp
    z = (sw * sI) * xp + (cw * sI) * yp
    return x, y, z

def planet(name, j):
    """Geocentric ecliptic lon, lat (deg, J2000 + precession to date), dist AU, RA, Dec,
    elongation from Sun (deg, + = east/evening), illuminated fraction."""
    T = T_of(j)
    xe, ye, ze = helio("Earth", T)
    x, y, z = helio(name, T)
    dx, dy, dz = x - xe, y - ye, z - ze
    d = sqrt(dx * dx + dy * dy + dz * dz)
    # one light-time iteration
    x, y, z = helio(name, T - d * 0.0057755183 / 36525)
    dx, dy, dz = x - xe, y - ye, z - ze
    d = sqrt(dx * dx + dy * dy + dz * dz)
    lam = (deg(atan2(dy, dx)) + 1.396971 * T) % 360      # precess J2000 -> date
    beta = deg(asin(dz / d))
    ra, dec = equatorial(lam, beta, T)
    r = sqrt(x * x + y * y + z * z); R = sqrt(xe * xe + ye * ye + ze * ze)
    elong = angdiff(lam, sun(j)[0])
    cosi = (r * r + d * d - R * R) / (2 * r * d)
    return lam, beta, d, ra, dec, elong, (1 + cosi) / 2

CONST = [  # crude: zodiac constellation by ecliptic longitude of date (IAU boundaries, approx)
 (29, "Pisces"), (53, "Aries"), (90, "Taurus"), (118, "Gemini"), (138, "Cancer"),
 (174, "Leo"), (218, "Virgo"), (241, "Libra"), (248, "Scorpius"), (266, "Ophiuchus"),
 (300, "Sagittarius"), (328, "Capricornus"), (352, "Aquarius"), (360, "Pisces")]
def constellation(lam):
    return next(n for hi, n in CONST if lam < hi)

def riseset(name, y, m, d):
    """Rise, transit altitude and set for the night beginning on the evening of y-m-d
    (local noon to local noon)."""
    j0 = jd(y, m, d) - TZ / 24 + 0.5
    f = lambda j: altitude(j, *planet(name, j)[3:5]) + 0.5667
    cr = crossings(f, j0, j0 + 1)
    rise = next((j for j, up in cr if up), None)
    sett = next((j for j, up in cr if not up), None)
    return rise, sett

if __name__ == "__main__":
    for (mm, dd) in [(12, 16), (12, 21), (12, 25)]:
        j = jd(2026, mm, dd) - TZ / 24 + 1.0          # local midnight ending that date
        print(f"\nNight of Dec {dd}-{dd+1}, 2026 (positions at local midnight)")
        print("Planet    Lon     Lat    RA(h)   Dec    Dist AU  Elong  Lit   In            Rises  Sets")
        for n in ["Mercury", "Venus", "Mars", "Jupiter", "Saturn"]:
            lam, beta, dist, ra, dec, el, k = planet(n, j)
            r, s = riseset(n, 2026, mm, dd)
            print(f"{n:8} {lam:7.2f} {beta:+6.2f} {ra/15:6.2f} {dec:+6.2f} {dist:7.3f} {el:+7.1f} "
                  f"{k*100:4.0f}%  {constellation(lam):12}  {hm(r) if r else '--:--'}  {hm(s) if s else '--:--'}")
    # Moon passing planets during the stay
    print("\nMoon-planet closest approaches, Dec 16-28 (geocentric):")
    from almanac import hms
    for n in ["Mars", "Jupiter", "Saturn", "Venus", "Mercury"]:
        best = None
        j = jd(2026, 12, 16)
        while j < jd(2026, 12, 29):
            ml, mb = moon(j)[:2]; p = planet(n, j)
            sep = deg(sqrt(rad(angdiff(ml, p[0]))**2 * cos(rad(mb))**2 + rad(mb - p[1])**2))
            if best is None or sep < best[0]: best = (sep, j)
            j += 1 / 48
        print(f"  {n:8} {best[0]:5.1f} deg  {hms(best[1])}")
    # Mars-Jupiter separation
    j = jd(2026, 12, 21, 5)
    a, b = planet("Mars", j), planet("Jupiter", j)
    print(f"\nMars-Jupiter separation Dec 21: {abs(angdiff(a[0], b[0])):.1f} deg in longitude")
