# Kissing number in dimension 12: materials for a Physics Commons problem proposal

The problem: find at least 842 nonzero vectors in R^12 whose pairwise angles are all at least 60 degrees
(cosine at most 1/2). This would prove that the kissing number in dimension 12 is at least 842. The best
known lower bound is 841 (Takhanov, Assylbekov and Yun, [arXiv:2606.18984](https://arxiv.org/abs/2606.18984), 2026).

## Files

- `check_kissing.py`: exact checker (Python 3, standard library only). It reads one vector per line
  (integers, decimals or fractions, read exactly as written), or a JSON file with coordinates in Q(sqrt m).
  It checks every pair in exact arithmetic and reports the largest cosine.
- `gram_to_coords.py`: turns a Gram matrix into coordinates (needs numpy). Used for the published 842-point
  near miss, which is given as a Gram matrix.
- `run_tests.py` and `examples/`: five small test cases (the E8 roots in R^12, the 24-cell plus one vector,
  the regular hexagon with and without a seventh vector in Q(sqrt 3), the icosahedron in Q(sqrt 5)).

## Usage

```
python3 check_kissing.py arrangement.txt                  # dimension 12, target 842
python3 check_kissing.py arrangement.txt --target 841
python3 check_kissing.py arrangement.json --dim 12        # coordinates a + b*sqrt(m)
python3 run_tests.py
```

Exit code 0 means a kissing arrangement with at least the target number of vectors.

## Results on the published files

Files from [github.com/k-nic/841_in_12D](https://github.com/k-nic/841_in_12D) at commit
eba37f0368f62828780d1f9d90315b367d2a612f:

| File | Vectors | Kissing arrangement | Largest cosine (rounded up) | Pairs above 1/2 |
|---|---|---|---|---|
| gram841_coordinates.txt | 841 | yes | 0.499999937751433 | 0 |
| beyond841/Gram842.txt, converted with gram_to_coords.py | 842 | no | 0.500901018602247 | 10,937 |

The Gram matrix in Gram842.txt has rank 12: its 12th eigenvalue is 61.38 and its 13th is 1.6e-11. Its
largest off-diagonal entry is 0.500901018602. Each check takes under a second.

SHA-256 of the checked files: gram841_coordinates.txt
995264fe8be616cc546f04ef542dbf4ef6effe9ba5dfa4ceec1aa7e069f476a9, Gram842.txt
3ad70d99caa67a6ff2f572224246440b651391c274eb9f426d78f68246cd1f0a.
