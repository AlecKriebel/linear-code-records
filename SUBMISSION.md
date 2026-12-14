# Reporting the codes to codetables.de

New codes are reported to the maintainer of the tables by e-mail. The contact page of codetables.de gives the address as `codes [at] codetables.de` (Markus Grassl). Nothing in this repository sends anything: the message below is a draft to send by hand, with `codes/eight_new.magma` attached.

Before sending, check the name to be credited and, if you can, run `codes/eight_new.magma` in Magma and adjust the sentence about verification.

---

**To:** codes [at] codetables.de

**Subject:** 8 new linear codes over GF(7) and GF(9)

Dear Dr. Grassl,

I would like to report eight linear codes that improve lower bounds in your tables of best known linear codes, as read on 14 December 2026. The value currently in the table is given in parentheses.

- GF(7): [89,11,59] (58)
- GF(9): [75,10,52] (51), [97,10,69] (68), [98,10,70] (69), [99,10,71] (70), [112,10,82] (81), [115,10,84] (83), [116,10,85] (84)

Construction. [89,11,59] over GF(7) and [75,10,52], [112,10,82] and [116,10,85] over GF(9) are quasi-cyclic codes with check polynomial (x-1)h(x), h irreducible, lengthened by one or two coordinates with Construction X, where the subcode is the quasi-cyclic code without the all-ones word and the auxiliary code is a repetition code. [97,10,69], [98,10,70], [99,10,71] and [115,10,84] over GF(9) are extensions by one to three coordinates of codes of the same kind with parameters [96,10,68] and [113,10,82], found by searching for coordinates that are nonzero on all codewords of low weight.

Generator matrices in Magma format are in the attached file eight_new.magma. The same matrices, the complete weight distributions and all programs are at https://github.com/AlecKriebel/linear-code-records. A note describing the codes is archived with them at https://doi.org/10.5281/zenodo.25176033.

Nine further codes, for which I claim no priority. The same search gave codes with the parameters [57,11,32] and [100,11,63] over GF(5), [67,11,42] and [91,11,60] over GF(7), [92,9,66] over GF(8), and [113,7,89], [105,9,78], [106,9,79] and [125,9,95] over GF(9). I made them public on 14 December 2026 at 03:21 UTC. Later that day I learned that others have reached these parameters as well. The repository https://github.com/eulari/codetables-linear-codes, public since 13:42 UTC on 14 December, contains codes that give all nine, and says that they were sent to you between 28 November and 11 December. S. Rajendiran published a [113,7,89] code over GF(9) at https://doi.org/10.5281/zenodo.25188090 at 10:52 UTC on 14 December. My nine codes were found without knowledge of those and are different codes: where the parameters agree, the weight distributions differ. They are in the repository and the note in case a second construction is of use.

Verification. The minimum distance of every code was computed by enumerating all codewords with a C program, and independently with GAP and GUAVA. I have not run Magma on them.

Disclosure. The codes were found and checked by an AI system (Claude, made by Anthropic) working autonomously in a session that I started on 13 December 2026. It also wrote the search programs and made the comparison with the codes of others. I have not yet repeated the checks myself.

If the eight codes are added, please credit them to Alec Kriebel.

Kind regards,
Alec Kriebel
