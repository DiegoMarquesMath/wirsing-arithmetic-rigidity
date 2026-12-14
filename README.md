# Arithmetic rigidity in Wirsing's problem

**Diego Marques** · Universidade de Brasília

*Computational companion to the manuscript*

[Version 1.0.0](https://github.com/DiegoMarquesMath/wirsing-arithmetic-rigidity/releases/tag/v1.0.0) · [Reproduce the computations](#reproduce-the-computations) · [Verification records](#verification-records) · [Citation](#citation)

---

## Mathematical setting

Wirsing's problem asks whether $w_n^*(\xi)\ge n$ for every transcendental real number $\xi$ and every positive integer $n$. The exponent $w_n^*(\xi)$ measures approximation by real algebraic numbers of degree at most $n$.

The accompanying manuscript obtains the bound

$$
w_n^*(\xi)\ge \frac{171}{200}\,n.
$$

The argument proceeds through the intermediate bound $5n/6$. It uses primitive polynomial relations, Hankel lattice covolumes and divisibility between consecutive polynomial families. The computations certify the finite inequalities obtained from the analytic reductions in the manuscript and its technical supplement.

## Computational material

| Component | Method | Files |
| :--- | :--- | :--- |
| **$5/6$** | Fixed rational certificate; Bernstein and Sturm verification | [Certificate and verifiers](computations_5_6/) |
| **$171/200$** | Exact integer comparisons, with independent rational verification of auxiliary tables | [Source and replay guide](computations_855/README.md) |
| **Verification records** | Archived executions and subsequent component checks | [Records and status](verification_v2/REVISION_STATUS.json) |

For the correspondence between the mathematical inequalities and their implementation, see the [computational guide](computations_855/COMPUTATIONAL_GUIDE.md) and the [integer-range audit](computations_855/INTEGER_RANGE_AUDIT.md).

## Reproduce the computations

Use the versioned release for reproduction and citation. The default branch may receive documentation updates.

```sh
git clone --branch v1.0.0 https://github.com/DiegoMarquesMath/wirsing-arithmetic-rigidity.git
cd wirsing-arithmetic-rigidity
```

**Requirements:** Python 3.9 or later. The refined computations additionally require a C++17 compiler (GCC or Clang) supporting signed `__int128` and, for instrumented runs, signed-integer-overflow diagnostics. Keep assertions enabled; do not use Python's `-O` flag or compile with `-DNDEBUG`.

### 1. Verify the bound 5/6

```sh
cd computations_5_6
python3 verify_certificate.py
python3 verify_sturm.py
cd ..
```

Both verifiers read the same fixed [rational certificate](computations_5_6/certificate.json). The first checks Bernstein positivity; the second independently uses Sturm sequences. Neither requires the search program or any third-party Python package.

### 2. Check the auxiliary data and small degrees for 171/200

From the repository root:

```sh
python3 verify_quick.py
```

This also checks the two $5/6$ verifiers, the auxiliary ordinary-exponent tables, degrees $3\le n\le19$, archived hashes and recorded universal coverage. Use `--compiler clang++` to select Clang if needed.

The helper works on a temporary copy of the refined computational material. It **does not rerun the universal comparison**.

### 3. Replay the complete 171/200 comparison

The following commands use a separate working copy so that the archived records remain unchanged. Run them from the repository root.

```sh
work="$(mktemp -d)"
cp -R computations_855 "$work/"
cd "$work/computations_855"
python3 verify.py --partition-group3 --jobs 4 --sanitize
python3 summarize_verification.py --require-complete
```

The supervisor rebuilds the programs from source, regenerates the auxiliary tables, checks the individual degrees and covers the full parameter domain for $n\ge20$. The partitioned mode replaces one region by ten closed strips without changing its mathematical domain. The full replay is computationally substantial; see the [detailed instructions](computations_855/README.md) for compiler options, acceptance rules and coverage.

Success requires every required comparison to pass. An interrupted or unresolved branch is not a certificate.

## Verification records

The archived computations and subsequent component checks report:

| Verification | Recorded result |
| :--- | ---: |
| Sturm positivity tests for $5/6$ | 8,412 tests on 2,804 nonempty intervals |
| Independent rational checks of the two auxiliary tables | 32,560 boxes; 520,960 corner checks |
| Individual degree comparisons for $171/200$ | All 17 degrees, from 3 to 19 |
| Higher-degree parameter coverage | All 21 regions; 2,513 terminal boxes in the selected complete runs |

The higher-degree total uses twenty original regions and the complete ten-strip replacement of the remaining region. The redundant interrupted unsplit run is retained for provenance and is not counted as a completed region. The [coverage summary](computations_855/verification_summary.json) records the selected runs.

The original twenty regions and small-degree runs used signed-overflow checking; the first recorded replacement partition used an optimized build with assertions, without the overflow sanitizer. The integrated replay command above supports sanitizing the replacement strips as well.

The subsequent [revision status](verification_v2/REVISION_STATUS.json) records successful re-execution of the static verifiers, independent table checks and individual degrees, together with archive integrity and coverage checks. It does not record a new complete universal replay. The individual checks were completed; a sequential test of the convenience wrapper was interrupted by the environment's time limit.

**Scope.** The universal program constructs and checks comparison witnesses during execution. Its logs are records of that computation, not a standalone proof certificate. The independent table verifier checks the auxiliary tables, not the entire universal program. Neither these computations nor the archive audit independently establish the analytic reductions in the manuscript.

## Repository map

```text
computations_5_6/      Fixed certificate and independent sign tests
computations_855/      Refined comparison
  sources/             C++17 source
  supplied/            Original input tables
  generated/           Regenerated tables
  independent_shiftcap/ Rational table certificates and replayer
  logs/                Archived execution records
verification_v2/       Subsequent component checks
verify_quick.py        Convenience verification entry point
CITATION.cff           Citation metadata
CITATION.bib           BibTeX reference
```

The original computational directories and their [SHA-256 manifest](computations_855/SHA256SUMS) are retained for reproducibility.

## Citation

D. Marques, *Arithmetic rigidity in Wirsing's problem: computational material*, version 1.0.0 (2026). [GitHub release](https://github.com/DiegoMarquesMath/wirsing-arithmetic-rigidity/releases/tag/v1.0.0).

```bibtex
@misc{MarquesComputations,
  author = {Marques, Diego},
  title  = {Arithmetic rigidity in {Wirsing}'s problem: computational material},
  year   = {2026},
  note   = {Version 1.0.0},
  url    = {https://github.com/DiegoMarquesMath/wirsing-arithmetic-rigidity/releases/tag/v1.0.0}
}
```

See [CITATION.cff](CITATION.cff) and [CITATION.bib](CITATION.bib). Cite the accompanying manuscript separately when referring to the mathematical results.

For questions concerning reproduction, please use the repository's [issue tracker](https://github.com/DiegoMarquesMath/wirsing-arithmetic-rigidity/issues), indicating the release, compiler and relevant execution output.
