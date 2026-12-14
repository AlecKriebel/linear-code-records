# Reporting the codes to codetables.de

New codes are reported to the maintainer of the tables by e-mail. The contact page of codetables.de gives the address as `codes [at] codetables.de` (Markus Grassl). Nothing in this repository sends anything: the message below is a draft to send by hand, with `codes/all_seventeen.magma` attached.

Before sending, check the name to be credited and, if you can, run `codes/all_seventeen.magma` in Magma and adjust the sentence about verification.

---

**To:** codes [at] codetables.de

**Subject:** 17 new linear codes over GF(5), GF(7), GF(8) and GF(9) (21 improved lower bounds)

Dear Dr. Grassl,

I would like to report 17 linear codes that improve lower bounds in your tables of best known linear codes, as read on 14 December 2026. Four further entries follow by puncturing. The value currently in the table is given in parentheses.

- GF(5): [57,11,32] (31), [100,11,63] (62)
- GF(7): [67,11,42] (41), [89,11,59] (58), [91,11,60] (59)
- GF(7), by puncturing [67,11,42] and [89,11,59]: [66,11,41] (40), [88,11,58] (57), [87,11,57] (56), [86,11,56] (55)
- GF(8): [92,9,66] (65)
- GF(9): [113,7,89] (88), [105,9,78] (77), [106,9,79] (78), [125,9,95] (94), [75,10,52] (51), [97,10,69] (68), [98,10,70] (69), [99,10,71] (70), [112,10,82] (81), [115,10,84] (83), [116,10,85] (84)

Construction. Eleven of the codes are quasi-cyclic codes with check polynomial (x-1)h(x) or (x-1)h1(x)h2(x), lengthened by one or two coordinates with Construction X, where the subcode is the quasi-cyclic code without the all-ones word and the auxiliary code is a repetition code. Five codes ([91,11,60] over GF(7); [97,10,69], [98,10,70], [99,10,71] and [115,10,84] over GF(9)) are extensions by one to three coordinates of codes of the same kind with parameters [90,11,59], [96,10,68] and [113,10,82], found by searching for coordinates that are nonzero on all codewords of low weight. [105,9,78] over GF(9) is a puncturing of [106,9,79].

Generator matrices in Magma format are in the attached file all_seventeen.magma. The same matrices, the complete weight distributions and all programs are at https://github.com/AlecKriebel/linear-code-records. A note describing the codes is archived with them at https://doi.org/10.5281/zenodo.25176033.

A second code. One of these parameter sets, [113,7,89] over GF(9), has also been published by S. Rajendiran (https://doi.org/10.5281/zenodo.25188090). That deposit appeared on 14 December 2026 at 10:52 UTC, seven and a half hours after my repository had been made public at 03:21 UTC. The two codes are not equivalent: counted with the same C program, that code has A_89 = 1,592 and mine has A_89 = 3,136.

Verification. The minimum distance of every code was computed by enumerating all codewords with a C program, and independently with GAP and GUAVA. I have not run Magma on them.

Disclosure. The codes were found and checked by an AI system (Claude, made by Anthropic) working autonomously in a session that I started on 13 December 2026. It also wrote the search programs. I have not yet repeated the checks myself.

If the codes are added, please credit them to Alec Kriebel.

Kind regards,
Alec Kriebel
