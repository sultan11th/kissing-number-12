#!/usr/bin/env python3
"""Turn a Gram matrix of unit vectors into coordinates (needs numpy).

Usage:
    python3 gram_to_coords.py GRAM.txt OUT.txt [--dim 12]

Reads an N x N Gram matrix (whitespace separated), keeps the DIM largest
eigenvalues and writes one vector per line with 17 significant digits. It
prints the eigenvalue after the kept ones, which should be close to zero when
the matrix has rank DIM. The output is a floating-point approximation of the
vectors behind the matrix: check it with check_kissing.py, which reads the
printed decimals exactly.
"""

import argparse

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gram")
    ap.add_argument("out")
    ap.add_argument("--dim", type=int, default=12)
    args = ap.parse_args()
    G = np.loadtxt(args.gram)
    if G.ndim != 2 or G.shape[0] != G.shape[1]:
        raise SystemExit("not a square matrix")
    G = (G + G.T) / 2
    w, V = np.linalg.eigh(G)
    w, V = w[::-1], V[:, ::-1]
    d = args.dim
    print(f"matrix {G.shape[0]} x {G.shape[0]}, eigenvalue {d}: {w[d - 1]:.6e}, "
          f"eigenvalue {d + 1}: {w[d]:.6e}, smallest: {w[-1]:.6e}")
    X = V[:, :d] * np.sqrt(np.maximum(w[:d], 0.0))
    with open(args.out, "w") as fh:
        for row in X:
            fh.write(" ".join(f"{x:.17g}" for x in row) + "\n")
    print(f"wrote {X.shape[0]} vectors to {args.out}")


if __name__ == "__main__":
    main()
