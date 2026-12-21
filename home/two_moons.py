#!/usr/bin/env python3
"""What is the difference between my Moon and the neighbour's?
Their ten event times for Iznik and Alexandria tonight (to the second, their
letter of 18:07) against mine.  Fit two numbers: a shift of my Moon in
ecliptic longitude and in latitude that makes my ten times theirs."""
from math import *
import almanac as A, occult as O, east
from datetime import datetime, timedelta
est = lambda j: (datetime(2000,1,1,12)+timedelta(days=j-2451545.0-5/24)).strftime("%H:%M:%S")
def J(h,m,s): return A.jd(2026,12,21,0) + (h+5+m/60+s/3600)/24
IZ, AL = ("Iznik",40.43,29.72), ("Alexandria",31.20,29.92)
THEIRS = [(IZ,"18 Tauri","in",J(18,8,4)),(AL,"18 Tauri","in",J(18,13,19)),
 (IZ,"Taygeta","in",J(18,24,58)),(IZ,"Asterope","in",J(18,31,48)),
 (IZ,"22 Tauri","in",J(18,39,27)),(IZ,"Taygeta","out",J(18,45,18)),
 (IZ,"18 Tauri","out",J(19,8,44)),(IZ,"22 Tauri","out",J(19,17,9)),
 (IZ,"Asterope","out",J(19,17,46)),(AL,"18 Tauri","out",J(19,19,22))]
moon0 = A.moon
SHIFT = [0.0, 0.0]            # arcsec in longitude, latitude
def moon(j):
    lam, beta, dist, _, _ = moon0(j)
    lam += SHIFT[0]/3600; beta += SHIFT[1]/3600
    ra, dec = A.equatorial(lam, beta, A.T_of(j))
    return lam, beta, dist, ra, dec
A.moon = moon
def mine(shift):
    SHIFT[0], SHIFT[1] = shift
    out = []
    for (name,lat,lon), st, kind, jt in THEIRS:
        f = lambda j: O.margin(j, st, lat, lon)
        a, b = jt-12/1440, jt+12/1440
        if (f(a) < 0) == (f(b) < 0): out.append(None); continue
        out.append(A.bisect(f, a, b, tol=1e-7))
    return out
def resid(shift):
    return [(m - t[3])*86400 if m else 600.0 for m, t in zip(mine(shift), THEIRS)]
def fit():
    p = [0.0, 0.0]
    for _ in range(6):
        r = resid(p); h = 2.0
        Jc = []
        for k in range(2):
            q = p[:]; q[k] += h; rk = resid(q)
            Jc.append([(rk[i]-r[i])/h for i in range(len(r))])
        a = sum(x*x for x in Jc[0]); b = sum(x*y for x, y in zip(*Jc)); d = sum(y*y for y in Jc[1])
        g0 = sum(x*ri for x, ri in zip(Jc[0], r)); g1 = sum(y*ri for y, ri in zip(Jc[1], r))
        det = a*d - b*b
        p = [p[0] - (d*g0 - b*g1)/det, p[1] - (a*g1 - b*g0)/det]
    return p
if __name__ == '__main__':
    r0 = resid([0, 0]); p = fit(); r1 = resid(p)
    print("Shift that turns my Moon into theirs: %+.1f\" in longitude, %+.1f\" in latitude" % tuple(p))
    lam0 = moon0(THEIRS[0][3])[0]; lam1 = moon0(THEIRS[0][3]+1/1440)[0]
    print("  (the longitude part is %.0f s of the Moon's own motion)" % (-p[0]/((lam1-lam0)*3600)*60))
    print("%-10s %-9s %-3s  theirs    mine-theirs   after the shift" % ("", "", ""))
    for t, a, b in zip(THEIRS, r0, r1):
        print("%-10s %-9s %-3s  %s   %+6.0f s      %+5.1f s" % (t[0][0], t[1], t[2], est(t[3]), a, b))
    print("rms before %.0f s, after %.1f s" % (sqrt(sum(x*x for x in r0)/10), sqrt(sum(x*x for x in r1)/10)))
