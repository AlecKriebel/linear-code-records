# tables/

| File | Contents |
|---|---|
| `cfg_q*.txt`, `cfgH_q*.txt` | Search configurations, one per line: `q m alpha r d1 t1 d2 t2 k` (field, block length, constacyclic constant, number of factors, then for each irreducible factor of the check polynomial its degree `d` and the exponent `t` of one of its roots, and the dimension). The `cfgH` files hold configurations with larger weight tables that the first sweeps skipped. |
| `overlay.json` | Lower bounds from the literature that were not yet in codetables.de on 13 December 2026, with a source key for each. |
| `overlay2.json` | About 1,800 parameter sets `[q, n, k, d, source]` claimed in public releases during 2026 (GitHub, Zenodo, arXiv), collected on 13 December 2026. |
| `concurrent/` | Codes of other authors that reach parameter sets of this repository, made public on 14 December 2026 after it: ten codes of the repository [eulari/codetables-linear-codes](https://github.com/eulari/codetables-linear-codes) (commit `3c33b44`, CC0 1.0) and the [113, 7, 89] code over GF(9) of S. Rajendiran's deposit [doi:10.5281/zenodo.25188090](https://doi.org/10.5281/zenodo.25188090) (CC BY 4.0). Each has its generator matrix in the `.mat` format, rebuilt by `verify/concurrent.py` or `verify/rebuild_concurrent.py` from the published data, and the output of `verify/mindist` for it. `summary.json` lists, for each of the 21 parameter sets of this repository, the codes that reach it and the time at which, according to its author, each was e-mailed to the maintainer of the tables. None of these codes is a code of this repository. |
| `chen_entries.json` | Parameters `[n, k, d]` per field, parsed from the listings of Chen's online database of quasi-twisted codes that the session downloaded for the dimensions it searched. |

These lists were collected by an automated session to avoid claiming someone else's code. They may contain errors and are not a substitute for the sources they name.

## Not included

The bounds of codetables.de (`bounds_q*.txt`, lines `n k lower upper`) and the pages of individual entries are the work of Markus Grassl and are not redistributed here. To run the sweeps or rebuild the report page, download them:

```sh
python3 tools/fetch_codetables.py            # tables for GF(5), GF(7), GF(8), GF(9): one request per field
python3 tools/fetch_codetables.py --entries  # the entry page of every code in results/records.json
```

The tables change over time. The values that the codes in this repository were compared with are recorded per code in `results/records.json` (`table_lb`, `table_ub`), as read on 13 December 2026 and confirmed unchanged on 14 December 2026 at 01:09 UTC.
