#!/usr/bin/env python3
"""at.py HH:MM:SS [place] — sleep until that system-clock second today, then
print what the page says (there.py's line)."""
import sys, time, subprocess
h, m, s = map(int, sys.argv[1].split(":"))
lt = time.localtime()
target = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, h, m, s, 0, 0, -1))
d = target - time.time()
if d > 0: time.sleep(d)
print(subprocess.run([sys.executable, "there.py"], capture_output=True, text=True).stdout, end="")
