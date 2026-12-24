"""Erdos 288, totals 1 and 2. Python 3.10+, no external files or packages."""
from bisect import bisect_left
from fractions import Fraction as Q
from math import factorial, isqrt, lcm

if not __debug__:
    raise RuntimeError("Enable assertions")

def sieve(n):
    flags = bytearray([1])*(n+1)
    flags[0:2] = b'\0\0'
    for p in range(2, isqrt(n)+1):
        if flags[p]:
            flags[p*p::p] = bytes((n-p*p)//p+1)
    return [p for p, flag in enumerate(flags) if flag]


primes = sieve(420000)


def prime_gaps():
    # Every integer x in [1000,396738] has a prime p with x<p<=x+x/21.
    assert primes[-1] > 396738
    for p, q in zip(primes, primes[1:]):
        if q > 1000 and p <= 396738:
            assert 21*q <= 22*max(p,1000)
    # For small b, any run of ceil(b/2) integers in (b,22b] contains a prime.
    for b in range(100,1000):
        last = b
        for p in primes[bisect_left(primes,b+1):]:
            assert min(22*b,p-1)-last < (b+1)//2
            if p>22*b:
                break
            last = p
    print("prime gaps passed")


def small(stop=2999):
    L = 1
    hits = []
    windows = exact = 0
    for b in range(1, stop+1):
        L = lcm(L,b)
        top = primes[bisect_left(primes,b+1)-1] if b>=2 else 0
        if b>=100:
            assert top*5 >= 4*b
        smax = (b-1)//2 if b>=100 else b-1
        num = 0
        for a in range(b,0,-1):
            num += L//a
            if num>=2*L:
                break
            m = num//L+1
            gap = m*L-num
            if gap*(b+1)>smax*L:
                continue
            use_top = b>=100 and a<=top
            if use_top and gap*(top*(top-1)-smax+1)>smax*L:
                continue
            for s in range(1,smax+1):
                # s/d <= gap/L <= s/(d-s+1).
                base, rem = divmod(s*L,gap)
                lo = max(b+s,base+bool(rem))
                hi = base+s-1
                if use_top:
                    lo = max(lo,top*(top-1))
                    r = (lo+top)%(top*top)
                    if r>=s:
                        lo += top*top-r
                if lo>hi:
                    continue
                windows += 1
                for d in range(lo,hi+1):
                    if any(L%n for n in range(d,d-s,-1)):
                        continue
                    exact += 1
                    if sum(L//n for n in range(d-s+1,d+1))==gap:
                        hits.append((m,a,b,d-s+1,d))
        if b in (99,499,999,1999):
            print("through",b,"windows",windows,"exact sums",exact)
    print("small through",stop,"windows",windows,"rational sums",exact,"hits",hits)
    assert sorted(hits)==[(1,2,3,6,6),(1,3,6,20,20),(2,1,3,6,6)]


def gap():
    # Work with the same normalized quantity for either m.
    fac = factorial(160)
    el = Q(sum(fac//factorial(j) for j in range(161)),fac)
    eu = el+Q(1,80*fac)
    for m in (1,2):
        t0,t1 = el**m,eu**m
        lo,hi = (el,eu) if m==1 else ((t0-1)/(t0+1),(t1-1)/(t1+1))
        k0,k1 = (t0-1/t0)/(6*m),(t1-1/t1)/(6*m)
        for limit,C in [(10**11,16),(10**30,10000)]:
            x,y = lo.as_integer_ratio()
            X,Y = hi.as_integer_ratio()
            r,p,s,q = 0,1,1,0
            count = scales = 0
            while True:
                a,xrem = divmod(x,y)
                A,Xrem = divmod(X,Y)
                assert a==A
                r,p,s,q = p,r+a*p,q,s+a*q
                if q>2*limit:
                    break
                x,y,X,Y = y,xrem,Y,Xrem
                if p<=q*lo:
                    assert p<q*lo
                    continue
                assert p>q*hi
                if (m==1 and p*q%2==0) or (m==2 and (p+q)%2==0):
                    continue
                count += 1
                g = 1
                while g*g*q*(p-hi*q)<=k1:
                    scales += 1
                    if g*q>=600:
                        assert g*g*q*(p-lo*q)<k0-Q(2,m*C), (m,limit,p,q,g)
                    g += 2
            print("gap",m,limit,"eligible convergents",count,"scales",scales)


def zeta_bounds():
    # Bound sinh(2) between its positive partial sum and that sum plus twice
    # the next term. After 2^j/j!, j >= 1, successive ratios are at most 2/3.
    # The ratio after the *first omitted term* here is much smaller than 1/2.
    term, partial = Q(2), Q(0)
    for j in range(1, 1600, 2):
        partial += term
        term *= Q(4, (j + 1)*(j + 2))
    return (1 + 6/(partial + 2*term))/4, (1 + 6/partial)/4


def check_convergents(limit=2*10**1000):
    lo, hi = zeta_bounds()
    x, y = lo.as_integer_ratio()
    X, Y = hi.as_integer_ratio()
    p0, p, q0, q = 0, 1, 1, 0
    digits = tested = scales = 0
    widest = 0
    while True:
        a, r = divmod(x, y)
        A, R = divmod(X, Y)
        assert a == A
        p0, p, q0, q = p, a*p + p0, q, a*q + q0
        digits += 1
        if q > limit:
            break
        x, y, X, Y = y, r, Y, R
        if digits % 2 == 0:
            continue
        tested += 1
        # alpha = q(q*zeta-p) > numerator / lo.denominator.
        numerator = q*(q*lo.numerator-p*lo.denominator)
        assert numerator > 0
        upper = isqrt(3*lo.denominator//(8*numerator))
        widest = max(widest, upper)
        for d in range(1, upper + 1):
            scales += 1
            G = d*q
            g = isqrt(G)
            if g >= 3 and g % 2 and g*g == G:
                raise ValueError(("odd square before residue test", p, q, d))
    print("digits including first above limit", digits, "even convergents", tested,
          "scales", scales, "largest scale tested", widest, "no odd square >= 9")


# Inclusive upper endpoint, first prime of wide triple, step, first prime
# of narrow triple. Both triples are arithmetic progressions.
ROWS = [
    (3536, 2879, 60, 2957),
    (4355, 3407, 60, 3457),
    (5515, 4229, 60, 4127),
    (8032, 5351, 66, 5471),
    (13037, 7829, 90, 7867),
    (25385, 12809, 114, 12967),
    (49341, 25057, 132, 24671),
    (97893, 48947, 192, 49031),
    (194601, 97301, 270, 97571),
    (387625, 193813, 384, 193871),
    (773085, 386543, 540, 387077),
    (1543173, 771587, 726, 772847),
    (3082101, 1541051, 1038, 1543007),
    (6158413, 3079207, 1440, 3081691),
    (12308677, 6154339, 2034, 6157597),
    (24605725, 12302863, 2904, 12307741),
    (49195081, 24597541, 4068, 24603647),
    (98366973, 49183487, 5790, 49191271),
    (99999999, 98350711, 8106, 98364811),
]


def check():
    low = 3000
    for high, wide, step, narrow in ROWS:
        assert low <= high
        # First possible integer d, since d > b^2/2.
        first = low**2 // 2 + 1
        for x, k in ((wide, step), (narrow, 6)):
            assert k > 0 and 2*x > high and x + 2*k <= low
            for p in (x, x+k, x+2*k):
                assert p > 1 and all(p % i for i in range(2, isqrt(p)+1))
            assert 3*first*k*k*x > (x+2*k)**4
            last = ((x-2)*x**3 - 1) // (6*k*k)
            assert last >= first
            first = last + 1
        assert first > 8*high**3 + high
        low = high + 1
    assert low == 10**8
    print(len(ROWS), "bands,", 2*len(ROWS), "prime triples, 3000 through", low-1)


def short_gaps():
    for b in range(1, 500):
        h = Q(0)
        for a in range(b, 0, -1):
            h += Q(1, a)
            assert abs(h-2)*1000*b**4 > 1
            if b >= 200:
                assert abs(h-1)*1000*b**4 > 1
    print("short gaps passed")


if __name__ == "__main__":
    short_gaps()
    check_convergents()
    gap()
    prime_gaps()
    check()
    small()
