# Eight new best-known linear codes over GF(7) and GF(9), and nine independent constructions

This repository gives generator matrices for 17 linear codes whose minimum distance is one higher than the lower bound in the tables of best known linear codes at [codetables.de](http://www.codetables.de) (maintained by Markus Grassl), as read on 14 December 2026.

- **Eight are new as far as can be told.** No other code with these parameters has been announced: [89, 11, 59] over GF(7), and [75, 10, 52], [97, 10, 69], [98, 10, 70], [99, 10, 71], [112, 10, 82], [115, 10, 84] and [116, 10, 85] over GF(9).
- **Nine are independent constructions.** For their parameters, two other authors made different codes public on 14 December 2026, some hours after this repository. One of them states that the codes had been e-mailed to the maintainer of the tables between 28 November and 11 December 2026, before the search here began. No priority is claimed for these nine. See [Codes of other authors](#codes-of-other-authors).

The codes were found and verified on 13 December 2026, between 19:02 and 23:48 UTC. This repository was first pushed on 14 December 2026 at 03:21 UTC. Its first version described all 17 codes as new; it was revised later that day, when the two other sources had become public.

**Status.** Every minimum distance below was confirmed by three exact computations that share no code: a C program that enumerates every codeword, GAP with the GUAVA package, and a JavaScript enumeration in a web browser. A check with Magma, the system the tables are built with, has not been run yet. The codes have not been confirmed by the maintainer of the tables or by anyone else. The constructions are standard (quasi-cyclic codes, Construction X, extension by coordinates); what is new is the eight codes.

If you know of an earlier claim for any of these parameters, or find an error, please open an issue.

**Note and archive.** The codes are described in a short note, [`paper/eight-new-linear-codes.pdf`](paper/eight-new-linear-codes.pdf). The note and a copy of this repository are archived at Zenodo: [doi:10.5281/zenodo.25176033](https://doi.org/10.5281/zenodo.25176033).

## The codes

`[n, k, d]` means length n, dimension k, minimum distance d. "Table" is the lower bound at codetables.de before these codes, "upper" is the table's upper bound, and "entry last changed" is the date shown on the table's page for that entry. A<sub>d</sub> is the number of codewords of minimum weight.

### Eight codes with no other known claim

| Code | Field | Table | Upper | Entry last changed | A<sub>d</sub> | How it was obtained | Files |
|---|---|---|---|---|---|---|---|
| [89, 11, **59**] | GF(7) | 58 | 67 | 2014-08-25 | 3,828 | Search: 8 blocks of length 11; check polynomial (x−1)·h, deg h = 10; 1 extra coordinate | [matrix](codes/q7_n89_k11_d59.mat) · [Magma](codes/q7_n89_k11_d59.magma) · [weights](codes/q7_n89_k11_d59.verify.txt) |
| [75, 10, **52**] | GF(9) | 51 | 59 | 2001-12-17 | 7,696 | Search: 2 blocks of length 37; check polynomial (x−1)·h, deg h = 9; 1 extra coordinate | [matrix](codes/q9_n75_k10_d52.mat) · [Magma](codes/q9_n75_k10_d52.magma) · [weights](codes/q9_n75_k10_d52.verify.txt) |
| [97, 10, **69**] | GF(9) | 68 | 78 | 2003-10-30 | 1,312 | Extension: 1 coordinate added to a [96,10,68] code (5 blocks of length 19; check polynomial (x−1)·h, deg h = 9; 1 extra coordinate) | [matrix](codes/q9_n97_k10_d69.mat) · [Magma](codes/q9_n97_k10_d69.magma) · [weights](codes/q9_n97_k10_d69.verify.txt) |
| [98, 10, **70**] | GF(9) | 69 | 79 | 2003-10-30 | 2,264 | Extension: 2 coordinates added to a [96,10,68] code (5 blocks of length 19; check polynomial (x−1)·h, deg h = 9; 1 extra coordinate) | [matrix](codes/q9_n98_k10_d70.mat) · [Magma](codes/q9_n98_k10_d70.magma) · [weights](codes/q9_n98_k10_d70.verify.txt) |
| [99, 10, **71**] | GF(9) | 70 | 80 | 2005-06-07 | 3,704 | Extension: 3 coordinates added to a [96,10,68] code (5 blocks of length 19; check polynomial (x−1)·h, deg h = 9; 1 extra coordinate) | [matrix](codes/q9_n99_k10_d71.mat) · [Magma](codes/q9_n99_k10_d71.magma) · [weights](codes/q9_n99_k10_d71.verify.txt) |
| [112, 10, **82**] | GF(9) | 81 | 91 | 2007-02-09 | 4,440 | Search: 3 blocks of length 37; check polynomial (x−1)·h, deg h = 9; 1 extra coordinate | [matrix](codes/q9_n112_k10_d82.mat) · [Magma](codes/q9_n112_k10_d82.magma) · [weights](codes/q9_n112_k10_d82.verify.txt) |
| [115, 10, **84**] | GF(9) | 83 | 94 | 2003-10-23 | 2,672 | Extension: 2 coordinates added to a [113,10,82] code (3 blocks of length 37; check polynomial (x−1)·h, deg h = 9; 2 extra coordinates) | [matrix](codes/q9_n115_k10_d84.mat) · [Magma](codes/q9_n115_k10_d84.magma) · [weights](codes/q9_n115_k10_d84.verify.txt) |
| [116, 10, **85**] | GF(9) | 84 | 95 | 2003-10-23 | 4,560 | Search: 6 blocks of length 19; check polynomial (x−1)·h, deg h = 9; 2 extra coordinates | [matrix](codes/q9_n116_k10_d85.mat) · [Magma](codes/q9_n116_k10_d85.magma) · [weights](codes/q9_n116_k10_d85.verify.txt) |

The eight are in one Magma file, [`codes/eight_new.magma`](codes/eight_new.magma).

### Nine codes whose parameters others have reached as well

| Code | Field | Table | Upper | Entry last changed | A<sub>d</sub> | How it was obtained | Files |
|---|---|---|---|---|---|---|---|
| [57, 11, **32**] | GF(5) | 31 | 37 | 2003-06-30 | 1,980 | Search: 5 blocks of length 11; check polynomial (x−1)·h₁·h₂, degrees 5 and 5; 2 extra coordinates | [matrix](codes/q5_n57_k11_d32.mat) · [Magma](codes/q5_n57_k11_d32.magma) · [weights](codes/q5_n57_k11_d32.verify.txt) |
| [100, 11, **63**] | GF(5) | 62 | 71 | 2003-07-10 | 2,112 | Search: 3 blocks of length 33; check polynomial (x−1)·h, deg h = 10; 1 extra coordinate | [matrix](codes/q5_n100_k11_d63.mat) · [Magma](codes/q5_n100_k11_d63.magma) · [weights](codes/q5_n100_k11_d63.verify.txt) |
| [67, 11, **42**] | GF(7) | 41 | 49 | 2014-08-27 | 2,574 | Search: 6 blocks of length 11; check polynomial (x−1)·h, deg h = 10; 1 extra coordinate | [matrix](codes/q7_n67_k11_d42.mat) · [Magma](codes/q7_n67_k11_d42.magma) · [weights](codes/q7_n67_k11_d42.verify.txt) |
| [91, 11, **60**] | GF(7) | 59 | 69 | 2007-02-12 | 1,728 | Extension: 1 coordinate added to a [90,11,59] code (8 blocks of length 11; check polynomial (x−1)·h, deg h = 10; 2 extra coordinates) | [matrix](codes/q7_n91_k11_d60.mat) · [Magma](codes/q7_n91_k11_d60.magma) · [weights](codes/q7_n91_k11_d60.verify.txt) |
| [92, 9, **66**] | GF(8) | 65 | 73 | 2003-07-23 | 3,003 | Search: 7 blocks of length 13; check polynomial (x−1)·h₁·h₂, degrees 4 and 4; 1 extra coordinate | [matrix](codes/q8_n92_k9_d66.mat) · [Magma](codes/q8_n92_k9_d66.magma) · [weights](codes/q8_n92_k9_d66.verify.txt) |
| [113, 7, **89**] | GF(9) | 88 | 95 | 2004-10-19 | 3,136 | Search: 4 blocks of length 28; check polynomial (x−1)·h₁·h₂, degrees 3 and 3; 1 extra coordinate | [matrix](codes/q9_n113_k7_d89.mat) · [Magma](codes/q9_n113_k7_d89.magma) · [weights](codes/q9_n113_k7_d89.verify.txt) |
| [105, 9, **78**] | GF(9) | 77 | 86 | 2004-10-19 | 7,000 | Puncturing: last coordinate of the [106,9,79] code deleted | [matrix](codes/q9_n105_k9_d78.mat) · [Magma](codes/q9_n105_k9_d78.magma) · [weights](codes/q9_n105_k9_d78.verify.txt) |
| [106, 9, **79**] | GF(9) | 78 | 87 | 2004-10-19 | 9,240 | Search: 3 blocks of length 35; check polynomial (x−1)·h₁·h₂, degrees 2 and 6; 1 extra coordinate | [matrix](codes/q9_n106_k9_d79.mat) · [Magma](codes/q9_n106_k9_d79.magma) · [weights](codes/q9_n106_k9_d79.verify.txt) |
| [125, 9, **95**] | GF(9) | 94 | 104 | 2008-10-07 | 8,856 | Search: 3 blocks of length 41; check polynomial (x−1)·h₁·h₂, degrees 4 and 4; 2 extra coordinates | [matrix](codes/q9_n125_k9_d95.mat) · [Magma](codes/q9_n125_k9_d95.magma) · [weights](codes/q9_n125_k9_d95.verify.txt) |

The codes of the other authors are listed under [Codes of other authors](#codes-of-other-authors). All 17 codes of this repository are in one Magma file, [`codes/all_seventeen.magma`](codes/all_seventeen.magma).

None of the 17 codes meets the upper bound, so none is known to be optimal.

### Four more parameter sets, by deleting coordinates

Deleting a coordinate lowers the minimum distance by at most one. For these four lengths that is still better than the table. All four are also reached by codes of the other repository (see [Codes of other authors](#codes-of-other-authors)) and are not claimed as new.

| Code | Field | Table | Obtained from | A<sub>d</sub> | Files |
|---|---|---|---|---|---|
| [66, 11, **41**] | GF(7) | 40 | [67, 11, 42] without its last coordinate | 1,716 | [matrix](codes/corollaries/q7_n66_k11_d41.mat) · [Magma](codes/corollaries/q7_n66_k11_d41.magma) · [weights](codes/corollaries/q7_n66_k11_d41.verify.txt) |
| [86, 11, **56**] | GF(7) | 55 | [89, 11, 59] without its last 3 coordinates | 1,026 | [matrix](codes/corollaries/q7_n86_k11_d56.mat) · [Magma](codes/corollaries/q7_n86_k11_d56.magma) · [weights](codes/corollaries/q7_n86_k11_d56.verify.txt) |
| [87, 11, **57**] | GF(7) | 56 | [89, 11, 59] without its last 2 coordinates | 1,776 | [matrix](codes/corollaries/q7_n87_k11_d57.mat) · [Magma](codes/corollaries/q7_n87_k11_d57.magma) · [weights](codes/corollaries/q7_n87_k11_d57.verify.txt) |
| [88, 11, **58**] | GF(7) | 57 | [89, 11, 59] without its last coordinate | 2,904 | [matrix](codes/corollaries/q7_n88_k11_d58.mat) · [Magma](codes/corollaries/q7_n88_k11_d58.magma) · [weights](codes/corollaries/q7_n88_k11_d58.verify.txt) |

Applying the other standard derivations (shortening, subcodes, adding a zero coordinate) to the 21 codes gives no further parameter set above the table.

### Six codes that others had already posted

The search also produced six codes that beat the table but match claims other people had published shortly before. They are not claimed here. They are kept in [`codes/rediscoveries/`](codes/rediscoveries/) only as a check that the search reproduces known results.

| Code | Field | Table | Posted first by | File |
|---|---|---|---|---|
| [33, 10, 17] | GF(5) | 16 | Listed in Chen's database of quasi-twisted codes, credited there to A. Canli | [matrix](codes/rediscoveries/q5_n33_k10_d17.mat) |
| [77, 9, 53] | GF(7) | 52 | Loop Studio, GitHub and Zenodo [10.5281/zenodo.24630884](https://doi.org/10.5281/zenodo.24630884), 27–28 November 2026 | [matrix](codes/rediscoveries/q7_n77_k9_d53.mat) |
| [95, 9, 68] | GF(8) | 67 | J. R. Crawford, Zenodo [10.5281/zenodo.24865344](https://doi.org/10.5281/zenodo.24865344), 8 December 2026; also S. Vivas, Zenodo [10.5281/zenodo.24962158](https://doi.org/10.5281/zenodo.24962158), 8 December 2026 | [matrix](codes/rediscoveries/q8_n95_k9_d68.mat) |
| [96, 9, 69] | GF(8) | 68 | J. R. Crawford, Zenodo [10.5281/zenodo.24865344](https://doi.org/10.5281/zenodo.24865344), 8 December 2026 | [matrix](codes/rediscoveries/q8_n96_k9_d69.mat) |
| [103, 9, 75] | GF(8) | 74 | J. R. Crawford, Zenodo [10.5281/zenodo.24865344](https://doi.org/10.5281/zenodo.24865344), 8 December 2026; also follows from a [104, 10, 75] code of S. Vivas, Zenodo [10.5281/zenodo.24962158](https://doi.org/10.5281/zenodo.24962158), 8 December 2026 | [matrix](codes/rediscoveries/q8_n103_k9_d75.mat) |
| [120, 9, 89] | GF(8) | 88 | J. R. Crawford, Zenodo [10.5281/zenodo.24865344](https://doi.org/10.5281/zenodo.24865344), 8 December 2026 | [matrix](codes/rediscoveries/q8_n120_k9_d89.mat) |

For [103, 9, 75] Crawford's collection has a [102, 9, 75] code, which is at least as good. The repository of eulari described below also contains [77, 9, 53] over GF(7) and [120, 9, 89] over GF(8), and a [105, 9, 77] code over GF(8), which gives [103, 9, 75].

## Codes of other authors

Two sources that became public on 14 December 2026, after this repository, contain codes for parameters listed above.

**The repository [eulari/codetables-linear-codes](https://github.com/eulari/codetables-linear-codes)** was made public at 13:42 UTC, ten hours after this one. It contains 111 codes over GF(5), GF(7), GF(8) and GF(9), each one above the table. Its author states that the codes were found independently, with AI coding agents, and e-mailed to the maintainer of the tables between 27 November and 13 December 2026, and that none had been entered in the tables by 14 December. Ten of its codes give the nine parameter sets of the second table above and the four obtained by deleting coordinates. According to that repository, these ten were sent to the maintainer between 28 November and 11 December 2026, before the search here began. Those dates cannot be verified from here; the maintainer can verify them.

**The Zenodo deposit of S. Rajendiran**, [doi:10.5281/zenodo.25188090](https://doi.org/10.5281/zenodo.25188090), appeared at 10:52 UTC, seven and a half hours after this repository. It contains a [113, 7, 89] code over GF(9): an evaluation code of length 81 (the polynomials of degree at most two and one cubic, at the points of the affine plane) with 32 further coordinates.

| Code here | Field | A<sub>d</sub> here | Code of another author | Its A<sub>d</sub> | Author | Sent to the maintainer, as stated by the author (2026, UTC) | Made public (2026, UTC) |
|---|---|---|---|---|---|---|---|
| [57, 11, 32] | GF(5) | 1,980 | [57, 11, 32] | 1,716 | eulari | 11 Dec, 18:04 | 14 Dec, 13:42 |
| [100, 11, 63] | GF(5) | 2,112 | [100, 11, 63] | 2,112 | eulari | 28 Nov, about 19:00 | 14 Dec, 13:42 |
| [67, 11, 42] | GF(7) | 2,574 | [67, 11, 42] | 4,422 | eulari | 11 Dec, 18:04 | 14 Dec, 13:42 |
| [91, 11, 60] | GF(7) | 1,728 | [92, 11, 61] | 3,372 | eulari | 11 Dec, 18:04 | 14 Dec, 13:42 |
| [92, 9, 66] | GF(8) | 3,003 | [92, 9, 66] | 3,374 | eulari | 2 Dec, 11:51 | 14 Dec, 13:42 |
| [113, 7, 89] | GF(9) | 3,136 | [113, 7, 89] | 4,592 | eulari | 28 Nov, about 19:00 | 14 Dec, 13:42 |
|  | |  | [114, 7, 90] | 4,240 | eulari | 2 Dec, 11:51 | 14 Dec, 13:42 |
|  | |  | [113, 7, 89] | 1,592 | S. Rajendiran | – | 14 Dec, 10:52 |
| [105, 9, 78] | GF(9) | 7,000 | [106, 9, 79] | 8,400 | eulari | 2 Dec, 11:51 | 14 Dec, 13:42 |
| [106, 9, 79] | GF(9) | 9,240 | [106, 9, 79] | 8,400 | eulari | 2 Dec, 11:51 | 14 Dec, 13:42 |
| [125, 9, 95] | GF(9) | 8,856 | [125, 9, 95] | 13,120 | eulari | 2 Dec, 11:51 | 14 Dec, 13:42 |
| [66, 11, 41] | GF(7) | 1,716 | [67, 11, 42] | 4,422 | eulari | 11 Dec, 18:04 | 14 Dec, 13:42 |
| [86, 11, 56] | GF(7) | 1,026 | [88, 11, 58] | 3,828 | eulari | 11 Dec, 18:04 | 14 Dec, 13:42 |
| [87, 11, 57] | GF(7) | 1,776 | [88, 11, 58] | 3,828 | eulari | 11 Dec, 18:04 | 14 Dec, 13:42 |
| [88, 11, 58] | GF(7) | 2,904 | [88, 11, 58] | 3,828 | eulari | 11 Dec, 18:04 | 14 Dec, 13:42 |

The codes of this repository were made public on 14 December 2026 at 03:21 UTC.

- **The other codes are real.** `verify/concurrent.py` and `verify/rebuild_concurrent.py` rebuild the eleven generator matrices from the published data, and `verify/mindist` counts their codewords. The minimum distances and the values of A<sub>d</sub> agree with those stated by their authors. The matrices and counts are in `tables/concurrent/`.
- **They are different codes.** Wherever another author's code has the same parameters as a code here, the two weight distributions differ, so the codes are not equivalent. For [100, 11, 63] over GF(5) both codes have 2,112 codewords of weight 63, and 5,676 (here) and 5,148 (there) of weight 64. The parameters [113, 7, 89] over GF(9) have been reached by three codes, no two of them equivalent.
- **Two of the other codes are better at the next length:** [92, 11, 61] over GF(7) and [114, 7, 90] over GF(9).
- **None of the other codes gives one of the eight parameter sets of the first table**, directly or by deleting coordinates, shortening or taking subcodes.

So for the nine parameter sets, the codes here were the first to be made public, and the codes of the other repository were, by its author's account, found and reported earlier. Which codes are entered in the tables is for the maintainer to decide.

## Checking the codes

Every code is a plain generator matrix, so the claim can be checked without trusting anything else in this repository.

**With Magma.** Each `.magma` file defines the code and calls `MinimumDistance`. The smaller codes should finish in the free [online calculator](http://magma.maths.usyd.edu.au/calc/); the calculator has a time limit, so the larger ones may need a local installation.

**With the C checker in this repository.** `verify/mindist.c` reads a matrix, checks its rank, enumerates every codeword up to scalar multiples and prints the full weight distribution. It shares no code with the search programs.

```sh
make                              # builds verify/mindist and the search programs (gcc, g++)
./verify/mindist < codes/q9_n116_k10_d85.mat
make check                        # recounts all 27 codes; about 8 minutes on one core
```

**With GAP.** `verify/gap/<code>.g` is a self-contained GAP script (it needs the GUAVA package) that prints `GAPMINDIST d ms t`. The outputs of the runs made here are next to the scripts. The 17 runs took between 2 seconds and 19 minutes each.

**Rebuilding the matrices.** `python3 tools/rebuild_all.py` regenerates all 27 matrices from the stored search output in `results/records.json` and compares them byte for byte with the files in `codes/`.

**Structure.** `verify/structure.py` checks the layout of each matrix (an all-ones row, a quasi-cyclic part, tail coordinates) and recounts the two quantities that give the minimum distance through Construction X; `verify/qc_structure.py` checks in GAP that the quasi-cyclic part is invariant under the block-wise cyclic shift and is generated by one word, and prints its check polynomial. Their results are in `results/structure.json` and `results/qc_structure.txt`.

**Other consistency checks that were run.** The weight distribution of each of the 17 codes was put through the MacWilliams identities, which must return non-negative integers that sum to q<sup>n−k</sup> (`verify/macwilliams.py`, results in `results/macwilliams.json`). The interactive page in `report/` repeats the enumeration in the browser; serve the folder with any static web server to use it.

### File formats

A `.mat` file starts with a line `q n k`, followed by k rows of n entries. For GF(5) and GF(7) the entries are the integers 0 to q−1. For GF(8) and GF(9), `-1` stands for 0 and `e` stands for w<sup>e</sup>, where w is a root of the Conway polynomial: w³ = w + 1 in GF(8) and w² = w + 1 in GF(9). This is the same w that Magma and GAP use. A `.verify.txt` file is the output of the C checker for that matrix.

## How the codes were found

**The family.** Take a block length m coprime to q and irreducible factors h, or h₁ and h₂, of x<sup>m</sup> − 1 other than x − 1. A quasi-cyclic code with L blocks of length m and check polynomial h, or h₁·h₂, is fixed by one seed per block and per factor. Adding the all-ones word gives a code of dimension one higher, whose check polynomial also contains x − 1. Construction X then appends one or two extra coordinates that are nonzero exactly on the codewords that involve the all-ones word. If the code without the all-ones word has minimum distance at least d, and every codeword that involves the all-ones word has weight at least d minus the number of extra coordinates, the lengthened code has minimum distance at least d.

**The search.** The weight of a block depends only on the class of its seed in a finite abelian group, so the weight of every codeword is a sum of table lookups (`src/qt.cpp`). For one block, the number of light codewords produced by every possible seed can be computed at once with fast Fourier transforms over that group (`src/br.py`, `src/br3.py`). The sweep programs (`src/sweepx.py`, `src/sweep3.py`) change one block at a time to the best seed, with a tabu rule to leave local optima, over all block lengths and factor choices for a field. Eleven of the 17 codes came directly out of these sweeps.

**Extension.** A code that only ties the table but has few codewords of minimum weight can sometimes be lengthened by t coordinates so that its distance grows by t. `src/ext.c` samples candidate coordinates and `src/ext3.c` tests every possible coordinate and searches for three that fit together. Five of the 17 codes were obtained this way. Their base codes are a [96, 10, 68] and a [113, 10, 82] code over GF(9), which equal the table's values, and a [90, 11, 59] code over GF(7), which equals a code already listed in Chen's database of quasi-twisted codes.

**Puncturing.** [105, 9, 78] over GF(9) is the [106, 9, 79] code without its last coordinate.

Everything a search program reports is treated as a claim only. A code is recorded after the separate checker has rebuilt its matrix and counted every codeword.

## What "new" was checked against

The eight codes of the first table count as new here because they beat all of the following.

- **codetables.de.** The full tables for GF(5), GF(7), GF(8) and GF(9) and the pages of the individual entries were read again on 14 December 2026 at 01:09 UTC, at 03:22 UTC, just after the first push, and at 03:50 UTC; the pages of the 21 entries were read again at 14:15 UTC and at 15:07 UTC. All 21 entries still showed the old values. The entry dates are in the table above; the oldest is from 2001.
- **MinT**, the database at mint.sbg.ac.at. For all 17 parameter sets its lower bound equals the table's or is lower (`results/mint.json`).
- **Chen's database of quasi-twisted codes** (`tables/chen_entries.json`).
- **Claims published in 2026 on GitHub, Zenodo and arXiv** that are not in the tables yet: about 1,800 parameter sets from some 40 sources, listed with their sources in `tables/overlay.json` and `tables/overlay2.json`. The lists were closed under puncturing, shortening, subcodes and lengthening before comparing. The GitHub sources were fetched again on 14 December 2026 at about 01:15 UTC and had not changed; Zenodo and arXiv were searched again at about the same time. All three were checked once more at about 03:25 UTC, just after the first push, with the same result, and Zenodo again between 03:51 and 03:56 UTC.
- Web searches for the exact parameters of each code.
- **A search after publication.** On 14 December 2026 between 14:15 and 14:45 UTC, the 21 parameter sets were looked for in the Zenodo records created since 12 December that mention codes of this kind, and in the README files, issues and pull requests of GitHub; the searches of Zenodo and of the README files were repeated between 15:07 and 15:11 UTC. The Zenodo collections of Bolívar Centeno, Crawford, Loop, Vivas and Volokitin had no new versions. These searches found the two sources described under [Codes of other authors](#codes-of-other-authors), and nothing else for the 21 parameter sets.

This area is moving quickly. Six of the 23 codes the search produced had already been posted by others, five of them within the previous three weeks; nine more had been found by another author who had not yet published them; and several new deposits about record codes appeared on Zenodo during the day of the search. The other repository also shows that codes are sent to the maintainer of the tables without being published, so one of the eight parameter sets may have been reached by someone else as well. A claim that is unpublished, or not indexed under the terms that were tried, cannot be excluded.

## Limits

- Each code is one above the table. The gaps to the upper bounds remain between 5 and 10.
- The result is incremental. It adds entries to a table with known methods and does not introduce a new construction.
- Only eight of the 17 codes are claimed as new, and that claim reaches only as far as the comparison described above.
- Nothing here has been peer-reviewed.
- The searches are heuristic. That they stopped finding codes says nothing about what exists.

## How this was produced

The search programs, the checks and the first version of this text were written and run by Claude, an AI model made by Anthropic, working autonomously in a cloud sandbox with four CPU cores during a single session of about six hours on 13 December 2026. The session was started by the owner of this repository with the instruction to find something new. No person had reviewed the code or the results when this repository was first committed. The logs of the session are in `logs/`; they contain paths from the sandbox and are kept as they were written. The note in `paper/`, the structure checks and the comparison with the codes of other authors were added in the same way on 14 December 2026. The interactive page in `report/` was revised after the comparison, also on 14 December 2026, and now says the same as this file. The logs were written before the comparison and still describe all 17 codes as new, and so does the copy of the page in the archive on Zenodo, which was made before the page was revised.

## Layout

| Path | Contents |
|---|---|
| `codes/` | The 17 codes: matrix, Magma input and checker output for each; `eight_new.magma` and `all_seventeen.magma` collect them. `corollaries/` and `rediscoveries/` hold the other ten. |
| `src/` | Search programs: `qt.cpp` (weight tables and matrix construction), `br.py`, `br3.py` (exact one-block search), the sweep drivers, `deep.py` (longer tabu search from near misses), `ext.c`, `ext3.c` (extension), `lit.py` (comparison with published claims). |
| `verify/` | `mindist.c` (independent checker), `mkmatrix.py` (search line to matrix), GAP scripts and outputs, MacWilliams and MinT checks, `concurrent.py` and `rebuild_concurrent.py` (comparison with the codes of other authors). |
| `results/` | `records.json` (every verified code with its search line, checker result and SHA-256 of its matrix), plus the files the pipeline wrote. |
| `tables/` | Search configurations and the lists of published claims; `concurrent/` holds the codes of other authors that reach the same parameters. The codetables.de bounds are not redistributed; `tools/fetch_codetables.py` downloads them. See `tables/README.md`. |
| `tools/` | `rebuild_all.py`, `check_all.sh`, `fetch_codetables.py`, `combine_magma.py`, `package.py`. |
| `report/` | The interactive page written during the session, and its builder. |
| `logs/` | Raw output of the searches. |
| `paper/` | The note: LaTeX source, PDF, and `make_tables.py`, which writes its tables and matrix appendix from the files above and can recover the matrices from the PDF for comparison. |
| `SUBMISSION.md` | Draft of the message reporting the codes to the maintainer of the tables. |
| `LICENSE.txt`, `CITATION.cff` | Licence and citation data. |

The sweeps need Python 3 with NumPy and SciPy and the bounds files from `tools/fetch_codetables.py`. Checking the codes needs only a C compiler.

## Citing and licence

Alec Kriebel, *Eight new best-known linear codes over GF(7) and GF(9), and nine independent constructions*, Zenodo, 2026, [doi:10.5281/zenodo.25176033](https://doi.org/10.5281/zenodo.25176033).

The note, the generator matrices, the text and the programs are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); see `LICENSE.txt`.

## Credits and references

- Markus Grassl, *Bounds on the minimum distance of linear codes and quantum codes*, online at <http://www.codetables.de>, accessed 13 and 14 December 2026. All "table" values above are from there.
- MinT, the online database for optimal parameters of (t, m, s)-nets, (t, s)-sequences, orthogonal arrays and linear codes, <http://mint.sbg.ac.at>.
- Eric Z. Chen's online database of quasi-twisted codes.
- The GAP system and the GUAVA package for error-correcting codes, used for the second check.
- The repository eulari/codetables-linear-codes (CC0 1.0) and the deposit of S. Rajendiran, Zenodo 10.5281/zenodo.25188090 (CC BY 4.0), whose codes are compared with the ones here; the matrices in `tables/concurrent/` are derived from them.
- The 2026 public releases of record codes that form the comparison lists; each entry of `tables/overlay.json` and `tables/overlay2.json` names its source. The largest are J. R. Crawford's collection (Zenodo 10.5281/zenodo.24865344) and the sources it tracks.
- Construction X: N. J. A. Sloane, S. M. Reddy and C.-L. Chen, *New binary codes*, IEEE Transactions on Information Theory 18 (1972). Extension of codes by coordinates that cover the minimum-weight codewords follows A. Kohnert, *(l, s)-extension of linear codes*, Discrete Mathematics 309 (2009).
