#!/usr/bin/env python3
"""Exact checker for kissing arrangements (Python 3, standard library only).

A finite set X of nonzero vectors in R^d is a kissing arrangement if
    <x, y> <= |x| |y| / 2    for all distinct x, y in X,
that is, <x, y> <= 0 or 4 <x, y>^2 <= |x|^2 |y|^2. The vectors need not be
normalised. Every pair is checked in exact arithmetic.

Usage:
    python3 check_kissing.py FILE [--dim 12] [--target 842]

Input formats
  Text file: one vector per line, DIM numbers separated by spaces or commas.
      Each number is an integer, a decimal (0.25, -3e-4) or a fraction (p/q).
      Numbers are read exactly as written, so a file of decimals printed by an
      optimiser is checked exactly as printed. Blank lines and lines starting
      with # are ignored.
  JSON file (.json): {"sqrt": m, "vectors": [[[a, b], ...], ...]}, where each
      coordinate is a + b*sqrt(m) for one squarefree integer m > 1 and a, b are
      integers, decimals or fractions (as strings or numbers). Use this for
      exact arrangements with irrational coordinates.

Output: the number of vectors, whether the set is a kissing arrangement, the
largest cosine between two vectors (rounded up in the last printed digit) with
the pair that attains it, and the number of pairs with cosine above 1/2.
Exit code 0 if the set is a kissing arrangement with at least TARGET vectors,
1 if it is not, 2 if the input cannot be read.
"""

import argparse
import json
import math
import sys
from decimal import Decimal, getcontext, ROUND_CEILING
from fractions import Fraction
from operator import mul

getcontext().prec = 60


def parse_number(tok):
    tok = str(tok).strip()
    if not tok:
        raise ValueError("empty number")
    return Fraction(tok)  # exact; rejects nan and inf


def lcm(a, b):
    return a // math.gcd(a, b) * b


def scale_to_integers(fracs):
    """Multiply by the lcm of the denominators: same direction, integer entries."""
    L = 1
    for f in fracs:
        L = lcm(L, f.denominator)
    return [f.numerator * (L // f.denominator) for f in fracs]


def read_text(path, dim):
    vecs = []
    with open(path, encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            toks = line.replace(",", " ").split()
            if len(toks) != dim:
                raise ValueError(f"line {lineno}: {len(toks)} numbers, expected {dim}")
            try:
                fr = [parse_number(t) for t in toks]
            except (ValueError, ZeroDivisionError) as e:
                raise ValueError(f"line {lineno}: {e}")
            vecs.append(scale_to_integers(fr))
    return vecs


def is_squarefree(m):
    if m < 2:
        return False
    k = 2
    while k * k <= m:
        if m % (k * k) == 0:
            return False
        k += 1
    return True


def read_json(path, dim):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    m = int(data["sqrt"])
    if not is_squarefree(m):
        raise ValueError(f"sqrt must be a squarefree integer > 1, got {m}")
    vecs = []
    for i, v in enumerate(data["vectors"]):
        if len(v) != dim:
            raise ValueError(f"vector {i}: {len(v)} coordinates, expected {dim}")
        flat = []
        for c in v:
            if len(c) != 2:
                raise ValueError(f"vector {i}: each coordinate must be [a, b]")
            flat += [parse_number(c[0]), parse_number(c[1])]
        ints = scale_to_integers(flat)
        vecs.append((ints[0::2], ints[1::2]))
    return m, vecs


def sign_quadratic(p, q, m):
    """Sign of p + q*sqrt(m) for integers p, q and squarefree m > 1."""
    if q == 0:
        return (p > 0) - (p < 0)
    if p == 0:
        return (q > 0) - (q < 0)
    if p > 0 and q > 0:
        return 1
    if p < 0 and q < 0:
        return -1
    d = p * p - m * q * q  # nonzero, since sqrt(m) is irrational
    return ((d > 0) - (d < 0)) if p > 0 else ((d < 0) - (d > 0))


def ceil_decimal(x, places=15):
    return x.quantize(Decimal(1).scaleb(-places), rounding=ROUND_CEILING)


def check_rational(vecs):
    norms = [sum(c * c for c in v) for v in vecs]
    for i, n in enumerate(norms):
        if n == 0:
            raise ValueError(f"vector {i + 1} is zero")
    n_vec = len(vecs)
    bad = 0
    best = None  # (s, Ni*Nj, i, j) with s > 0, maximising s^2/(Ni*Nj)
    best_nonpos = None  # largest cosine when no inner product is positive
    for i in range(n_vec):
        vi, ni = vecs[i], norms[i]
        for j in range(i + 1, n_vec):
            s = sum(map(mul, vi, vecs[j]))
            if s <= 0:
                if best is None:
                    c = Decimal(s) / Decimal(ni * norms[j]).sqrt()
                    if best_nonpos is None or c > best_nonpos[0]:
                        best_nonpos = (c, i, j)
                continue
            nn = ni * norms[j]
            if 4 * s * s > nn:
                bad += 1
            if best is None or s * s * best[1] > best[0] * best[0] * nn:
                best = (s, nn, i, j)
    if best is not None:
        s, nn, i, j = best
        cos = Decimal(s) / Decimal(nn).sqrt()
        return bad, ceil_decimal(cos), (i + 1, j + 1)
    if best_nonpos is not None:
        c, i, j = best_nonpos
        return bad, ceil_decimal(c), (i + 1, j + 1)
    return bad, None, None


def check_quadratic(m, vecs):
    rm = Decimal(m).sqrt()

    def dot(u, v):
        (a1, b1), (a2, b2) = u, v
        p = sum(map(mul, a1, a2)) + m * sum(map(mul, b1, b2))
        q = sum(map(mul, a1, b2)) + sum(map(mul, b1, a2))
        return p, q

    norms = [dot(v, v) for v in vecs]
    for i, (p, q) in enumerate(norms):
        if p == 0 and q == 0:
            raise ValueError(f"vector {i + 1} is zero")
    n_vec = len(vecs)
    bad = 0
    best = None
    for i in range(n_vec):
        for j in range(i + 1, n_vec):
            p, q = dot(vecs[i], vecs[j])
            (x1, x2), (y1, y2) = norms[i], norms[j]
            exact_half = False
            if sign_quadratic(p, q, m) > 0:
                # D = |x|^2 |y|^2 - 4 <x,y>^2 in Z[sqrt m]
                d1 = x1 * y1 + m * x2 * y2 - 4 * (p * p + m * q * q)
                d2 = x1 * y2 + x2 * y1 - 8 * p * q
                sd = sign_quadratic(d1, d2, m)
                if sd < 0:
                    bad += 1
                exact_half = sd == 0
            if exact_half:
                cos = Decimal("0.5")
            else:
                cos = (Decimal(p) + Decimal(q) * rm) / (
                    (Decimal(x1) + Decimal(x2) * rm) * (Decimal(y1) + Decimal(y2) * rm)).sqrt()
            if best is None or cos > best[0]:
                best = (cos, i, j)
    if best is None:
        return bad, None, None
    cos, i, j = best
    return bad, ceil_decimal(cos), (i + 1, j + 1)


def main():
    ap = argparse.ArgumentParser(description="Exact checker for kissing arrangements.")
    ap.add_argument("file")
    ap.add_argument("--dim", type=int, default=12)
    ap.add_argument("--target", type=int, default=842)
    args = ap.parse_args()
    try:
        if args.file.endswith(".json"):
            m, vecs = read_json(args.file, args.dim)
            bad, cos, pair = check_quadratic(m, vecs)
            field = f"Q(sqrt({m}))"
        else:
            vecs = read_text(args.file, args.dim)
            bad, cos, pair = check_rational(vecs)
            field = "Q"
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"input error: {e}")
        return 2
    n = len(vecs)
    print(f"file: {args.file}")
    print(f"vectors: {n} in dimension {args.dim}, exact arithmetic in {field}")
    if cos is not None:
        print(f"largest cosine: {cos} (vectors {pair[0]} and {pair[1]}, numbered from 1)")
    print(f"pairs with cosine above 1/2: {bad}")
    valid = bad == 0
    print("kissing arrangement: " + ("yes" if valid else "no"))
    if valid and n >= args.target:
        print(f"result: valid kissing arrangement with {n} >= {args.target} vectors")
        return 0
    if valid:
        print(f"result: valid, but {n} < {args.target} vectors")
    else:
        print("result: not a kissing arrangement")
    return 1


if __name__ == "__main__":
    sys.exit(main())
