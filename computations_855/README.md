# Exact verification for the constant 171/200

This supplement contains the supplied C++ source programs, their input tables,
fresh rebuild/replay records, and an independent rational verifier for the
ordinary-exponent tables. Supplied opaque executables are not included or used.

The mathematical reduction to these finite comparisons is part of the article.
Executing this supplement does not independently verify that analytic reduction.

## Completed recorded verification

All required computations passed. The delivered verification uses twenty
original universal regions and the complete ten-strip replacement of group 3,
period 1. Its exact counts are:

| Component | Completed verification |
|---|---|
| Ordinary-exponent tables | Both regenerated, byte-identical to the supplied arrays |
| Independent table certificates | 32,560 boxes and 520,960 exact rational corner checks |
| Degrees 3 through 19 | 4,412 accepted updates and 46 terminal boxes |
| Twenty original higher-degree regions | 1,459 terminal boxes |
| Ten replacement strips | 1,054 terminal boxes |
| Complete higher-degree coverage | **2,513 terminal boxes** |

`verification_summary.json` has `all_required_computations_passed: true` and
`partition_results.json` has `all_strips_passed: true`. The original
`run_results.json` intentionally preserves the stopped redundant unsplit
invocation of group 3, period 1; its own `all_comparisons_passed` field remains
false. The complete coverage uses the explicitly recorded replacement, not that
partial invocation. The dossier's original unsplit total of 2,541 is therefore
not the terminal-box total of this delivered fresh replay.

The original twenty regions, the small degrees, and both table generators ran
with signed-overflow checking. The first recorded replacement partition used
plain O2 with assertions, as its manifest states. All of its mathematical
comparison code is identical to the original source. The failed-path static
integer-range proof applies to both builds. The ten replacement counts, in mu
order, are `7,68,236,214,199,109,106,69,34,12`.

The selected complete universal runs recorded 259,509 trial calls, of which
58,843 used the moving correction, and 8,676.49 CPU seconds in total. These
timings describe this environment and these builds. They exclude the interrupted
redundant run and the optional optimization benchmark. All mathematical
comparisons completed on 2026-12-14 UTC.

## Contents and provenance

| File | Purpose |
|---|---|
| `sources/shiftcap.cpp` | Exact generator/verifier for two tables of ordinary-exponent bounds |
| `sources/small855.cpp` | Exact comparisons for each integer degree 3 through 19 |
| `sources/universal855.cpp` | Exact comparisons for the full continuous parameter range covering all degrees at least 20 |
| `supplied/shiftcap855_17.h`, `supplied/shiftcap855_50.h` | Original supplied tables |
| `supplied/small.log` | Original supplied small-degree execution log |
| `generated/` | Tables freshly regenerated during the current replay |
| `verify.py` | New build and complete-replay supervisor |
| `run_results.json` | Machine-readable current replay status, commands, source hashes, timings, counts, and log hashes |
| `summarize_verification.py` | Checks record consistency and complete parameter coverage, including the optional closed partition |
| `verification_summary.json` | Current record-consistency and coverage audit |
| `COMPLETED_METRICS.json` | Counts and CPU time for the selected complete higher-degree verification |
| `AUDIT_REPORT.md`, `COMPUTATIONAL_GUIDE.md` | Audit conclusions and source-to-proof correspondence |
| `logs/` | Separate fresh build, stdout, and stderr records |
| `independent_shiftcap/` | Independent exact rational table certificate and replayer |
| `INTEGER_RANGE_AUDIT.md` | Static moving-comparison range proof, including rejected trial paths and narrowing conversions |
| `bernstein.py`, `check_primitives.py` | Independent elementary positivity and subdivision audit tools |

The three principal C++ sources are byte-for-byte copies of the files supplied
in this session. Only their filenames were normalized to remove upload suffixes.
No mathematical comparison or source line was changed.

`SHA256SUMS` identifies all included source, certificate, report, and log files.
From this directory, `sha256sum -c SHA256SUMS` checks their integrity. Replaying
the computations intentionally regenerates some of those files, so preserve an
extracted copy if the delivered records are to be retained.

## Full reproducible execution

Requirements: Python 3.9 or newer and a C++17 compiler supporting signed
`__int128` (GCC or Clang). The source uses the standard library only.
Assertions must remain enabled; do not compile with `-DNDEBUG`.

Run from this directory:

```
python3 verify.py --jobs 4 --sanitize
```

For a single-command replay using the equivalent parallel partition of the
largest region:

```
python3 verify.py --partition-group3 --jobs 4 --sanitize
python3 summarize_verification.py --require-complete
```

This schedules the other twenty original regions and all ten replacement
strips within the same worker limit; it does not require interrupting any run.
Both `run_results.json` and `partition_results.json` are produced. In this
integrated mode, `--sanitize` applies to the dispatcher build as well as the
three principal programs. Omitting that flag retains exact integer arithmetic
and assertions while disabling the additional runtime overflow diagnostics.
The delivered first replay used the two separate supervisors; this integrated
mode provides the same complete domains in one command and has been reviewed
independently for its scheduling, domain arguments, and output checks.

The supervisor performs these dependent stages in order:

1. Build `shiftcap.cpp` from source.
2. Regenerate the B=855/1000 tables for 1/n<=17/1000 and 1/n<=50/1000.
3. Require byte-for-byte equality with both supplied tables.
4. Build `small855.cpp` and `universal855.cpp`, with the latter including the
   regenerated headers.
5. Run the seventeen small-degree comparisons and all twenty-one universal
   parameter groups, using the stated equivalent ten-strip replacement when
   `--partition-group3` is selected.
6. Record all exit statuses, counts, compiler commands, source hashes and log
   hashes. A nonzero exit, missing success marker or mismatched table fails the run.

`--sanitize` enables signed integer overflow diagnostics with immediate failure.
The default is `g++ -std=c++17 -O2`; `--compiler` and `--optimization` can change
these choices. The current replay used GCC 14.2.0. Higher optimization levels can
spend substantial time compiling the recursive comparison code. Runtime of the
full comparison is substantial; `--jobs` controls concurrent independent cases.

Inspect `run_results.json`, rather than inferring success from an existing filename.
A complete successful run has `all_comparisons_passed: true`, a nonnull
`finished_utc`, and every executed required run marked `passed`. In partition
mode, the original region is explicitly marked `replaced_by_closed_mu_partition`;
its ten replacement records must all pass. Queued, running, interrupted,
or failed cases are not completed verification. Re-running the supervisor overwrites
its output files; preserve the current records first if needed.

The two classical degrees 1 and 2 are justified mathematically in the article and
are not sent to a computational checker.

### Equivalent partition of the largest region

`extras/universal_slice.cpp` includes the original universal source unchanged
and invokes its same `cover` routine on closed mu strips of group 3, period 1.
Each invocation retains the original starting bound `sigma=0.070`, upper bound
`sigma=0.142`, reciprocal-degree interval `[0,1/80]`, delta interval
`[0.040,infinity)`, k interval `[0,0.300]`, and restriction `mu+k<=0.300`.
No bound is imported from an unfinished computation.

```
python3 replay_partition.py
```

The ten strip endpoints in thousandths are
`0,10,20,30,40,55,70,90,120,180,300`. Their closed union is exactly the original
mu domain. Thus twenty completed original regions plus all ten successful
strips are an alternative complete coverage of the twenty-one regions.
The status and build flags of this optional run are in `partition_results.json`.
This driver uses `g++ -O2` with assertions enabled and **without** the overflow
sanitizer. Its exactness uses the same audited integer-range bounds. The file
`partition_workers.txt` sets its worker count between one and four.
This describes the separate `replay_partition.py` driver and the first recorded
partition run. The integrated `verify.py --partition-group3` mode instead uses
the compiler, optimization and sanitizer flags selected on its command line.

The initial partition can change the search path and counts. A completed
partition must be reported with its own terminal-box count, not with the
count claimed for an unfinished original invocation.

To check the consistency of the recorded files and require complete coverage:

```
python3 summarize_verification.py --require-complete
```

That script requires source and log hashes, both regenerated tables, all small
degrees, and either all twenty-one original runs or the stated complete
replacement partition. It writes `verification_summary.json` and returns a
nonzero status for incomplete coverage. This is a consistency check on completed
execution records; it does not replace execution of the exact comparison code.

## Exact coverage

For n>=20, the three reciprocal-degree bands are

| Period | Reciprocal-degree interval |
|---|---|
| 1 | [0,1/80] |
| 2 | [1/80,1/40] |
| 3 | [1/40,1/20] |

Each band is combined with the seven parameter groups specified in the article.
For a single group, run `build/universal855 GROUP PERIOD`, with GROUP in 1..7
and PERIOD in 1..3. All twenty-one combinations are required. Endpoints overlap
harmlessly. Both closed children of every subdivision are checked. An unresolved
branch cannot be counted as a success.

The quantities `least` and `least_update_units` refer to the smallest positive
accepted increase of the lower bound s, in units of 1/240000. They are not
minimum positivity margins for the Bernstein tests.
For the individual small-degree runs, the unit instead is
`1/(1000*n*floor(240/n))`.

## Independent verification of the ordinary-exponent tables

`independent_shiftcap/shiftcap_trace.cpp` is a trace-instrumented copy of the table
generator. It records each accepted rational box and its chosen J, alpha and
supporting-line parameter. The two trace files are fixed certificate data.
`independent_shiftcap/replay_shiftcap.py` uses Python `Fraction` and `isqrt`; it
does not call or translate the C++ `point` arithmetic. It evaluates the mathematical
corner inequality with exact rational numbers, checks coverage of the full rejected
r interval in every table cell, and verifies each larger-degree square-root test.

Replay the existing certificate data with:

```
python3 independent_shiftcap/replay_shiftcap.py --b 855 --vm 17 \
  --trace independent_shiftcap/trace_17.log \
  --table generated/shiftcap855_17.h --reference supplied/shiftcap855_17.h \
  --output independent_shiftcap/replay_17.json
python3 independent_shiftcap/replay_shiftcap.py --b 855 --vm 50 \
  --trace independent_shiftcap/trace_50.log \
  --table generated/shiftcap855_50.h --reference supplied/shiftcap855_50.h \
  --output independent_shiftcap/replay_50.json
```

Do not use Python's `-O` option, since the replayer's checks use assertions.
The current independent replay passed all 32,560 accepted boxes and 520,960
corners, covering all 1,820 small-degree cells in each table and all 210
larger-degree criteria. Both resulting arrays match the supplied tables exactly.
The exact least corner margins, in the normalization used by this replayer, are:

| v upper bound | Accepted boxes | Least exact corner margin |
|---|---:|---|
| 17/1000 | 16,314 | 29313541/52189200000000 |
| 1/20 | 16,246 | 418608662686157/235692228158400000000 |

These margins concern the independently evaluated corner inequalities. They are
different from the minimum update size in the universal comparison.

## Universal computation and certificate terminology

The universal C++ program constructs admissible piecewise-linear and bilinear
comparison functions and verifies all sufficient inequalities using integer
arithmetic. Some floating computations select candidate combinations of inequalities
or initialize an integer square root; every accepted arithmetic conclusion is
checked exactly. The compiler's overflow sanitizer supplements the source-level
integer-range argument; it does not replace that argument.

The universal program generates and checks its local comparison data during
execution. It does not emit a separate complete proof object containing every
accepted trial function and inequality. The source, generated auxiliary tables,
input groups and execution records reproduce that entire calculation. The
independent Python replayer in this supplement covers the auxiliary tables;
it is not an independent implementation of the universal program.

## Elementary audit primitives

```
python3 check_primitives.py
```

This verifies the cubic Bernstein identity coefficient by coefficient, a rational
tensor-product positivity example and closed-box subdivision rules, together with
the displayed integer-size and auxiliary-table count arithmetic. It is an auxiliary consistency
check, not a substitute for the main computations.

The cubic formula is

```
P(l+(u-l)x) = P(l)(1-x)^3
  + [3P(l)+(u-l)P'(l)]x(1-x)^2
  + [3P(u)-(u-l)P'(u)]x^2(1-x) + P(u)x^3.
```

Strict positivity of its four coefficients proves positivity on the whole interval.
The converse need not hold, which is why a failed test can lead to subdivision.
