# Computational verification

The computations certify the finite inequalities derived in *Arithmetic rigidity in Wirsing's problem* and its supplement. They do not independently establish the analytic reductions.

Use [release v1.0.0](https://github.com/DiegoMarquesMath/wirsing-arithmetic-rigidity/releases/tag/v1.0.0) for reproduction and citation.

## 1. Fixed certificate: 5/6

From the root of the extracted release:

```sh
cd computations_5_6
python3 verify_certificate.py
python3 verify_sturm.py
cd ..
```

Both verifiers use the Python standard library and the same [rational certificate](../computations_5_6/certificate.json). The Bernstein and Sturm tests are independent of one another and of the search generator.

## 2. Auxiliary tables and individual degrees: 171/200

```sh
python3 verify_quick.py
```

Requires Python 3.9+ and a C++17 compiler supporting signed `__int128` and signed-integer-overflow diagnostics. Select Clang with `--compiler clang++` if needed. Keep assertions enabled; do not use Python `-O` or compile with `-DNDEBUG`.

The helper also repeats the 5/6 checks, validates the SHA-256 manifest and recorded coverage, replays the two independent rational table certificates, and checks all 17 individual degrees (3 through 19) with overflow diagnostics. It works on a temporary copy of the refined material and does not execute the universal comparison.

## 3. Complete replay: 171/200

Run from the root of the extracted release, using a separate working copy:

```sh
work="$(mktemp -d)"
cp -R computations_855 "$work/"
cd "$work/computations_855"
python3 verify.py --partition-group3 --jobs 4 --sanitize
python3 summarize_verification.py --require-complete
```

The supervisor rebuilds the programs, regenerates both auxiliary tables and checks the small degrees and all higher-degree parameter regions. One region is replaced by ten closed strips covering the same domain. The full replay is computationally substantial; compiler options, acceptance rules and coverage are specified in the [implementation README](../computations_855/README.md).

Every required comparison must pass. An interrupted or unresolved branch is not a certificate.

## Recorded results

| Component | Recorded verification |
| :--- | :--- |
| Sturm tests | 8,412 tests on 2,804 nonempty intervals |
| Independent auxiliary-table verification | 32,560 boxes and 520,960 rational corner checks |
| Individual degrees | All 17 degrees, from 3 to 19 |
| Universal comparison | All 21 regions; 2,513 terminal boxes in the selected complete runs |

The selected universal runs comprise twenty original regions and the complete ten-strip replacement of the remaining region. The redundant interrupted unsplit invocation is retained but is not counted as completed coverage. The original twenty regions and small-degree checks used signed-overflow diagnostics; the first replacement partition used an optimized build with assertions, without the sanitizer. The integrated replay command supports sanitizing the replacement strips as well.

The [subsequent component checks](../verification_v2/REVISION_STATUS.json) repeated the static verifiers, independent table checks and individual degree comparisons and checked archive integrity and coverage. They did not repeat the complete universal computation. The individual checks completed; a sequential test of the convenience wrapper was interrupted by the environment's time limit.

The universal program generates and verifies its witnesses during execution; the archived logs do not constitute a standalone proof certificate. The independent rational verifier covers the auxiliary tables, not the universal program.

## Technical references

- [Source-to-proof correspondence](../computations_855/COMPUTATIONAL_GUIDE.md)
- [Integer-range and rounding audit](../computations_855/INTEGER_RANGE_AUDIT.md)
- [Complete replay instructions](../computations_855/README.md)
- [Coverage summary](../computations_855/verification_summary.json) and [SHA-256 manifest](../computations_855/SHA256SUMS)
- [Subsequent verification records](../verification_v2/)

The original computational directories are retained without changes.
