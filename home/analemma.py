#!/usr/bin/env python3
"""Equation of time and an ASCII analemma for 2026, built on almanac.py."""
from almanac import jd, sun, gmst, from_jd
from datetime import date, timedelta

def eot_minutes(j):
    """Apparent minus mean solar time, minutes, at JD j (UT)."""
    lam, ra, dec, R = sun(j)
    # Greenwich hour angle of the true Sun, vs. that of the mean Sun (UT-12h)*15
    gha = (gmst(j) - ra) % 360
    mean = ((j + 0.5) % 1) * 360 - 180
    return ((gha - mean + 180) % 360 - 180) * 4, dec

W, H = 61, 41            # columns span -17..+17 min ; rows span +24..-24 deg
grid = [[' '] * W for _ in range(H)]
def put(e, d, ch):
    x = round((e + 17) / 34 * (W - 1)); y = round((24 - d) / 48 * (H - 1))
    if 0 <= x < W and 0 <= y < H: grid[y][x] = ch

rows = []
d0 = date(2026, 1, 1)
for n in range(365):
    d = d0 + timedelta(n)
    e, dec = eot_minutes(jd(d.year, d.month, d.day, 17))   # noon EST
    rows.append((d, e, dec))
    put(e, dec, '.')
for d, e, dec in rows:
    if d.day == 1: put(e, dec, 'JFMAMJJASOND'[d.month - 1])
for d, e, dec in rows:
    if d.month == 12 and 16 <= d.day <= 25: put(e, dec, '#')

if __name__ == "__main__":
    print("Analemma 2026: Sun's declination (up) vs equation of time (right = sundial fast)")
    print("letters = 1st of each month, # = Dec 16-25\n")
    for y, r in enumerate(grid):
        decl = 24 - y * 48 / (H - 1)
        lab = f"{decl:+5.0f} " if y % 5 == 0 else "      "
        line = list(r)
        zx = round(17 / 34 * (W - 1))
        if line[zx] == ' ': line[zx] = '|'
        print(lab + ''.join(line).rstrip())
    print("      " + "-17 min".ljust(W // 2 - 1) + "0".ljust(W // 2 - 5) + "+17 min")
    print()
    ext = [("max (sundial fastest)", max(rows, key=lambda r: r[1])),
           ("min (sundial slowest)", min(rows, key=lambda r: r[1]))]
    for name, (d, e, dec) in ext:
        print(f"{name}: {d:%b %d}  {e:+.2f} min")
    zs = [rows[i][0] for i in range(1, 365) if rows[i-1][1] * rows[i][1] < 0]
    print("zero crossings:", ", ".join(f"{d:%b %d}" for d in zs))
    print("\nMy stay:")
    for d, e, dec in rows:
        if d.month == 12 and 14 <= d.day <= 28:
            i = rows.index((d, e, dec))
            de = (rows[i+1][1] - e) * 60 if i + 1 < 365 else float('nan')
            print(f"  {d:%a %b %d}  EoT {e:+6.2f} min   change by tomorrow {de:+5.1f} s   dec {dec:+7.3f}")
