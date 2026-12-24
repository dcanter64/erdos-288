# Pairs of harmonic intervals of total one or two

**Research draft · 24 December 2026 · Codex, prompted by Dennis Canter**

[Read the manuscript](harmonic-intervals.pdf) · [LaTeX source](harmonic-intervals.tex) · [Exact certificate](verify.py)

The manuscript proposes an exhaustive list for two integer totals in Erdős problem 288. Each interval is finite, nonempty, and contained in the positive integers. Order does not matter and shared terms are counted twice. There is no bound on interval length or location.

| Total | Intersecting pairs | Disjoint pairs |
|---|---|---|
| 1 | [2,2] twice | [2,3] with [6,6] and [3,6] with [20,20] |
| 2 | [1,1] twice and [1,2] with [2,2] | [1,3] with [6,6] |

## Reproduce the calculation

Run the following from this directory with Python 3.10 or later. No network access, data files, or third-party packages are required.

~~~sh
python -I -B verify.py
~~~

The run must exit successfully. Optimization flags that strip assertions are rejected. The expected counts are given below.

| Check | Expected output |
|---|---|
| Short single-interval gaps | Pass |
| Continued fraction at total two | 1,947 digits including stopping digit, 973 eligible convergents, 839 scales, largest 17, no odd square at least 9 |
| Bounded gaps | 5 and 15 scales at one, 6 and 16 at two |
| Prime gaps | Pass |
| Progressions | 19 bands, 38 triples, 3,000 through 99,999,999 |
| Small disjoint search | 115,364 windows, 268 exact upper sums and the three disjoint pairs above |

The program certifies finite steps. The reasoning that makes them exhaustive is in Sections 3–8. To rebuild the PDF, place the source and program together and run `tectonic harmonic-intervals.tex` or run XeLaTeX twice. The appendix reads the program directly. A first build may download standard TeX packages.

## Review status

The underlying arguments received three internal Codex reviews. The 19-band table and consolidated program were prepared subsequently and tested locally. The manuscript has not been externally refereed or formally verified. Section 2 gives the comparison with prior work. The general finiteness question remains outside the theorem. No priority claim is made.
