#!/usr/bin/env python3
"""Run check_kissing.py on the small examples and compare with known answers."""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = [
    # file, dim, target, expected exit code, expected largest cosine (15 decimals, rounded up)
    ("e8_in_r12.txt", 12, 240, 0, "0.500000000000000"),
    ("d4_plus_one.txt", 4, 25, 1, "0.707106781186548"),
    ("hexagon_sqrt3.json", 2, 6, 0, "0.500000000000000"),
    ("hexagon_plus_one_sqrt3.json", 2, 7, 1, "0.965925826289069"),
    ("icosahedron_sqrt5.json", 3, 12, 0, "0.447213595499958"),
]

failed = 0
for name, dim, target, code, cos in CASES:
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "check_kissing.py"),
                        os.path.join(HERE, "examples", name), "--dim", str(dim), "--target", str(target)],
                       capture_output=True, text=True)
    ok = r.returncode == code and f"largest cosine: {cos} " in r.stdout
    failed += not ok
    print(("ok    " if ok else "FAIL  ") + f"{name}: exit {r.returncode}, " +
          next((l for l in r.stdout.splitlines() if l.startswith("largest cosine")), "no cosine line"))
print("all tests passed" if failed == 0 else f"{failed} test(s) failed")
sys.exit(1 if failed else 0)
