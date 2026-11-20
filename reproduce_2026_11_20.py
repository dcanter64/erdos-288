#!/usr/bin/env python3
"""Reproduce the exact arithmetic checks in RESULTS-2026-11-20.md.

This script reruns, from the definitions in that document, the two finite
checks behind the November 20, 2026 results on Erdos Problem #288.

Lower intervals (part "lower"). For every 1 <= a <= b <= 500, write
H(a, b) = sum_{n=a}^b 1/n = A/B in lowest terms and M = lcm(a, ..., b).
The script verifies, in exact arithmetic:

  * B divides M;
  * the cancellation factor M/B divides the certificate of the
    cancellation bound proof: the least common multiple of J_y, the part
    of Lambda_b = lcm(1, ..., b) supported on primes at most
    y = b^(2/3), and of all U_{s,t} = Lambda_t * sum_{j=s}^t 1/j for the
    nonempty pairs (s, t) = (1 + floor((a - 1)/p), floor(b/p)) arising
    from primes p > y dividing M;
  * the numerical bound log(M/B) <= (5 log 4 + 2) b^(2/3).

It also counts the cancellations of primes p > b^(2/3) (a prime cancels
when it divides M/B) and finds the largest value of log(M/B).

Upper intervals (part "upper"). For every start 1 <= c <= 1500 and
length 1 <= L <= 80, with d = c + L - 1, M_+ = lcm(c, ..., d),
C = binomial(d, L), and B_+ the reduced denominator of H(c, d), the
script verifies, in exact integer arithmetic:

  * C divides M_+, B_+ divides M_+, M_+/C divides Lambda_L,
    M_+/B_+ divides Lambda_{L-1}, and C * L^L >= c^L.

Expected results (as published):

  lower: 125,250 intervals; 0 failures of each check; 2,401 cancelling
    (interval, prime) pairs, and also 2,401 intervals containing at
    least one cancelling prime; maximum log(M/B) approximately 21.138
    (21.1378713209...), attained at (a, b) = (126, 238), (126, 239),
    (126, 240), (126, 241), all with M/B = 1,513,773,415.
  upper: 120,000 intervals; 0 failures of each of the five assertions.

Usage:

  python3 reproduce_2026_11_20.py              # both parts
  python3 reproduce_2026_11_20.py --part lower
  python3 reproduce_2026_11_20.py --part upper

Python 3, standard library only. All arithmetic is exact integer or
exact rational arithmetic; the only floating point step is the
comparison of log(M/B) against the stated bound, which is the numerical
comparison reported in the document. The script exits with status 0
when every check passes and 1 otherwise.
"""

import argparse
import math
import sys
import time
from fractions import Fraction


def primes_upto(n):
    """All primes at most n, by the sieve of Eratosthenes."""
    if n < 2:
        return []
    sieve = bytearray(b"\x01") * (n + 1)
    sieve[0] = 0
    sieve[1] = 0
    for i in range(2, math.isqrt(n) + 1):
        if sieve[i]:
            sieve[i * i:n + 1:i] = b"\x00" * ((n - i * i) // i + 1)
    return [i for i in range(2, n + 1) if sieve[i]]


def lcm_prefix(n):
    """lam[k] = Lambda_k = lcm(1, ..., k) for 0 <= k <= n; Lambda_0 = 1."""
    lam = [1] * (n + 1)
    for k in range(1, n + 1):
        lam[k] = math.lcm(lam[k - 1], k)
    return lam


def check_lower(limit=500):
    print("Part lower: intervals 1 <= a <= b <= %d" % limit)
    primes = primes_upto(limit)
    lam = lcm_prefix(limit)
    bound_const = 5.0 * math.log(4.0) + 2.0
    total = 0
    fail_b_divides_m = 0
    fail_certificate = 0
    fail_bound = 0
    cancel_pairs = 0
    cancel_intervals = 0
    max_g = 1
    max_at = []
    for b in range(1, limit + 1):
        # y = b^(2/3); split the primes at most b at y, testing p <= y
        # exactly by p^3 <= b^2.
        small_primes = [p for p in primes if p <= b and p ** 3 <= b ** 2]
        big_primes = [p for p in primes if p <= b and p ** 3 > b ** 2]
        # J_y: the part of Lambda_b supported on primes at most y.
        j_y = 1
        for p in small_primes:
            pk = p
            while pk * p <= b:
                pk *= p
            j_y *= pk
        rhs = bound_const * (b ** (2.0 / 3.0))
        h = Fraction(0)
        m = 1
        for a in range(b, 0, -1):
            h += Fraction(1, a)
            m = math.lcm(m, a)
            total += 1
            big_b = h.denominator
            if m % big_b != 0:
                fail_b_divides_m += 1
                continue
            g = m // big_b
            if g > 1 and math.log(g) > rhs:
                fail_bound += 1
            pairs = set()
            interval_cancels = False
            for p in big_primes:
                if m % p == 0:
                    s = 1 + (a - 1) // p
                    t = b // p
                    if s <= t:
                        pairs.add((s, t))
                    if g % p == 0:
                        cancel_pairs += 1
                        interval_cancels = True
            if interval_cancels:
                cancel_intervals += 1
            cert = j_y
            for (s, t) in pairs:
                u = lam[t] * sum(
                    (Fraction(1, j) for j in range(s, t + 1)), Fraction(0)
                )
                if u.denominator != 1:
                    fail_certificate += 1
                    continue
                cert = math.lcm(cert, u.numerator)
            if cert % g != 0:
                fail_certificate += 1
            if g > max_g:
                max_g = g
                max_at = [(a, b)]
            elif g == max_g and g > 1:
                max_at.append((a, b))
        if b % 25 == 0 or b == limit:
            print("  lower: b up to %d done (%d intervals so far)"
                  % (b, total), flush=True)
    print("Lower intervals summary:")
    print("  intervals checked: %d (expected 125,250)" % total)
    print("  failures, B divides M: %d (expected 0)" % fail_b_divides_m)
    print("  failures, M/B divides certificate: %d (expected 0)"
          % fail_certificate)
    print("  failures, log(M/B) <= (5 log 4 + 2) b^(2/3): %d (expected 0)"
          % fail_bound)
    print("  cancelling (interval, prime) pairs, p > b^(2/3): %d"
          " (expected 2,401)" % cancel_pairs)
    print("  intervals with at least one cancelling prime: %d"
          " (expected 2,401)" % cancel_intervals)
    print("  maximum M/B: %d" % max_g)
    print("  maximum log(M/B): %.13f (expected approximately 21.138)"
          % math.log(max_g))
    print("  attained at (a, b): %s"
          " (expected [(126, 238), (126, 239), (126, 240), (126, 241)])"
          % (max_at,))
    ok = (total == 125250 and fail_b_divides_m == 0
          and fail_certificate == 0 and fail_bound == 0
          and cancel_pairs == 2401 and cancel_intervals == 2401
          and max_g == 1513773415
          and max_at == [(126, 238), (126, 239), (126, 240), (126, 241)])
    print("  lower part: %s" % ("PASS" if ok else "FAIL"))
    return ok


def check_upper(cmax=1500, lmax=80):
    print("Part upper: starts 1 <= c <= %d, lengths 1 <= L <= %d"
          % (cmax, lmax))
    lam = lcm_prefix(lmax)
    names = ["C divides M_+", "B_+ divides M_+", "M_+/C divides Lambda_L",
             "M_+/B_+ divides Lambda_{L-1}", "C * L^L >= c^L"]
    fails = [0] * 5
    total = 0
    for c in range(1, cmax + 1):
        h = Fraction(0)
        m = 1
        for length in range(1, lmax + 1):
            d = c + length - 1
            h += Fraction(1, d)
            m = math.lcm(m, d)
            total += 1
            comb = math.comb(d, length)
            b_plus = h.denominator
            if m % comb != 0:
                fails[0] += 1
            elif lam[length] % (m // comb) != 0:
                fails[2] += 1
            if m % b_plus != 0:
                fails[1] += 1
            elif lam[length - 1] % (m // b_plus) != 0:
                fails[3] += 1
            if comb * (length ** length) < c ** length:
                fails[4] += 1
        if c % 250 == 0 or c == cmax:
            print("  upper: c up to %d done (%d intervals so far)"
                  % (c, total), flush=True)
    print("Upper intervals summary:")
    print("  intervals checked: %d (expected 120,000)" % total)
    for name, count in zip(names, fails):
        print("  failures, %s: %d (expected 0)" % (name, count))
    ok = total == 120000 and all(count == 0 for count in fails)
    print("  upper part: %s" % ("PASS" if ok else "FAIL"))
    return ok


def main():
    parser = argparse.ArgumentParser(
        description="Reproduce the exact arithmetic checks in "
                    "RESULTS-2026-11-20.md.")
    parser.add_argument("--part", choices=["lower", "upper", "all"],
                        default="all",
                        help="which part to run (default: all)")
    args = parser.parse_args()
    started = time.time()
    ok = True
    if args.part in ("lower", "all"):
        ok = check_lower() and ok
    if args.part in ("upper", "all"):
        ok = check_upper() and ok
    print("Elapsed: %.1f seconds" % (time.time() - started))
    print("OVERALL: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
