# Computational material for Arithmetic rigidity in Wirsing's problem

Diego Marques. Proposed version 1.0.0, December 2026 (submission snapshot).

This repository accompanies the article and its technical supplement. The article announces the uniform lower bounds 5/6 and 171/200 for the algebraic approximation exponent divided by the degree. The mathematical reductions are in the article and its supplement; the computational files implement the finite comparisons specified there. Keep the article and supplement with the submission. This repository is not an independent proof of the analytic reductions.

| Directory | Purpose |
|---|---|
| `computations_5_6` | Static rational certificate, Bernstein and Sturm verifiers, search generator, recorded executions |
| `computations_855/sources` | Original C++17 generators/checkers for the smaller-degree tables, small degrees, and universal comparisons |
| `computations_855/supplied`, `generated` | Original and regenerated exact input tables and supplied log |
| `computations_855/independent_shiftcap` | Exact rational table verifier, traces, and results |
| `computations_855/logs` and JSON records | Complete original execution records, including the 10-strip replacement and one redundant interrupted invocation |
| `computations_855/COMPUTATIONAL_GUIDE.md` | Source-to-proof correspondence and acceptance rules |
| `computations_855/INTEGER_RANGE_AUDIT.md` | Integer range bounds and rounding audit |
| `verification_v2` | Limited re-execution and archive-consistency results from the consolidated revision |

The original computational directories are preserved byte-for-byte. Their SHA256 manifest records the supplied snapshot. Historical audit reports are provenance; no new independent audit of the entire analytic proof is implied.

## Quick verification (not a full universal replay)

Requires Python 3 and a C++17 compiler supporting signed `__int128` and the signed-overflow sanitizer. From the repository root:

```sh
python3 verify_quick.py
```

On macOS, select `--compiler clang++` if supported. This script rechecks both static 5/6 verifiers, the independent table traces (32,560 boxes and 520,960 corner checks), the 17 small degrees, and original hashes and recorded coverage. It works in a temporary copy for the 855 files. It does not re-execute the universal comparison.

## Full replay of 171/200

Preserve the supplied original records and work in a separate copy. The replay overwrites its outputs.

```sh
cp -R computations_855 /tmp/wirsing855-replay
cd /tmp/wirsing855-replay
python3 verify.py --partition-group3 --jobs 4 --sanitize
python3 summarize_verification.py --require-complete
```

Read `computations_855/README.md` for compiler flags, details of all 21 covered regions, and the closed partition replacement. All required comparisons must pass; unresolved branches must not be accepted. The selected archived full runs report 2,513 terminal boxes. The original universal executable constructs and verifies witnesses during execution; the summary logs are not a standalone independent certificate. `verify_quick.py` and the archive consistency script are not substitutes for this full replay or a proof audit. Keep assertions enabled and do not use Python `-O`.

## Citation

See `CITATION.cff` and `CITATION.bib`. This is a proposed local submission snapshot, not yet a published GitHub release or DOI deposit. Before releasing publicly, confirm the license and rights, choose the visibility, and review the historical reports/logs. After the actual version-specific DOI is issued, update the citation and the companion manuscript's `artifact-id.tex`. The paper references the archived computational material rather than a mutable branch. No license, DOI, or repository owner is asserted in this draft.
