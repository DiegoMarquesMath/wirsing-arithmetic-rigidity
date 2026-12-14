# Computational proof guide for the constant 171/200

This guide explains the exact computations used by the proof and how to reproduce them. It distinguishes the mathematical reduction, the executable tests, and the evidence of a completed run. The delivered complete replay uses twenty original universal regions plus the ten closed strips described in Section 11, with 2,513 terminal boxes in total. Both tables and all seventeen small degrees also passed. The complete status is recorded in `verification_summary.json`; `run_results.json` separately retains the explicitly interrupted redundant unsplit invocation.

## 1. What the computation proves

Under the contrary assumption `w_n^*(xi) < (171/200)n`, the analytical argument constructs parameters satisfying explicit algebraic inequalities. The programs exclude those parameters. They do not sample transcendental numbers, search for their algebraic approximations, or extrapolate from a finite list of degrees.

There are three computational obligations:

1. **Lower-degree ordinary exponents.** Generate two arrays of upper bounds for `Omega_l/n`, with `1/n <= 17/1000` and `1/n <= 1/20`. These bounds are used by the link between consecutive prefixes.
2. **Individual small degrees.** Exclude the scalar obstruction separately for every integer `n=3,...,19`.
3. **All higher degrees.** Exclude seven parameter regions on each of three closed intervals for `v=1/n`. This covers every `n>=20`, including the limit endpoint `v=0` used for a closed uniform enclosure.

The classical degrees `n=1,2` are mathematical inputs, not computational tests. The relevant manuscript interface is Theorem `uc:criterion`. Its hypotheses must all be discharged before the numerical main theorem follows.

## 2. Files and their roles

The paths below are relative to the root of the computational bundle.

| File or directory | Role |
|---|---|
| `sources/shiftcap.cpp` | Exact generation of both ordinary-exponent arrays. |
| `sources/small855.cpp` | Exact scalar checks for degrees 3 through 19. |
| `sources/universal855.cpp` | Exact scalar and moving comparison for the twenty-one higher-degree regions. |
| `supplied/shiftcap855_17.h`, `supplied/shiftcap855_50.h` | The author-supplied arrays against which regeneration is compared. |
| `generated/shiftcap855_17.h`, `generated/shiftcap855_50.h` | Arrays produced afresh by the checker; these are the headers used to build the higher-degree program. |
| `verify.py` | Builds from source, generates and compares the tables, runs every required check, saves exit statuses and hashes. |
| `logs/` | Build logs and separate standard-output/standard-error logs for each run. |
| `run_results.json` | Machine-readable provenance, commands, status, timing, counts and hashes. |
| `supplied/small.log` | Earlier small-degree output, retained for comparison; it is not a substitute for the fresh run. |

An executable supplied by an earlier session is not used as evidence. The replay script rebuilds the three programs from the source files in the bundle.

## 3. Code-to-equation correspondence

The identifiers in the last column are LaTeX labels in the manuscript source. They remain stable even when printed theorem numbers change during editing.

| Code component | Mathematical operation | Manuscript labels |
|---|---|---|
| `shiftcap.cpp: large` | Sufficient square-root inequality for ordinary exponents in moderately large degrees. | `sc:large`, `mcq:diff` |
| `shiftcap.cpp: point` | Clears positive denominators in a strict reverse of the amplified counting inequality, after a supporting-line lower bound and an upper bound for each quadratic maximum. | `sc:amplified`, `sc:amplified-inequality`, `sc:lower-count` |
| `shiftcap.cpp: box` | Checks the sixteen corners of a box on which the test difference is separately concave in four variables. | `sc:table` and “Exact generation of the tables” |
| `shiftcap.cpp: certify`, `small` | Excludes the ordinary-exponent variable from above by closed subdivisions; an unresolved interval retains its upper endpoint as a safe bound. | `sc:table-bound` |
| `small855.cpp: J::positive` | Endpoint value and adjacent cubic Bernstein coefficient. | `tp:section-comparison` |
| `small855.cpp: Test::point`, `box` | Exact polynomial sufficient conditions for the scalar obstruction; subdivision certifies whole intervals. | `rl:scalar`, `tp:trial` |
| `small855.cpp: Test::exclude`, `run` | Builds a trial function and checks every candidate slope before accepting it. | `tp:mesh`, `tp:comparison` |
| `small855.cpp: cover` | Closed coverage of the small-degree parameter domain and justified updates of its lower bound for sigma. | `tp:certificate` |
| `universal855.cpp: Test` | The same scalar comparison, with the finite translation and the chosen layer-cost lower bound. | `uc:layercost`, `uc:trialclaim`, `uc:terminal` |
| `universal855.cpp: Moving::env` | Converts the two certified arrays into a nondecreasing envelope for lower-degree exponents. | `uc:Rinput`, `sc:table-bound` |
| `universal855.cpp: Moving::floorG`, `row` | Lower prescription for the two-dimensional function F, the time strips, and enclosures of u on each cell. | `uc:Fbounds` |
| `universal855.cpp: Moving::Ja`, `Jup` | Upper bounds for the square-root penalty. | `uc:penalty`, `uc:Jbound` |
| `universal855.cpp: Moving::inactive`, `Band::test` | Short-shift exclusion followed by an exact intersection of necessary intervals for D. | `uc:Amargin`, `uc:shorttest-a`, `uc:shorttest-b`, `uc:inactive-lines` |
| `universal855.cpp: Moving::local` | Necessary inequalities at an active first failure, including optional derivative-variable cuts. | `uc:active-necessary`, `uc:active-safety`, `uc:earlyactive`, `uc:rowform` |
| `universal855.cpp: Poly::add`, `cost`, `finish` | Nonnegative elimination of 1/D and a/D, producing an exact lower bound on a putative derivative parameter M. | `uc:rowform` and the elimination following it |
| `universal855.cpp: Moving::walk` | Rational vertex update which enforces the certified derivative scores, followed by a fresh inactive test. | `uc:firstfailure`, `uc:Fbounds` |
| `universal855.cpp: go` | Joins the moving initial segment to the scalar tail; a failed continuation may lower the initial trial pointwise before retrying. | `uc:trialclaim`, `uc:correctedclaim` |
| `universal855.cpp: cover`, `main` | Complete recursive parameter coverage, terminal gain, and final pass/fail status. | `uc:terminal`, `uc:criterion` |

### The table calculation

For the small-degree table columns, `shiftcap.cpp` stores `1000 H`, `1000 v`, `1000 mu`, and `1000 r` as integers, takes `E=8`, and searches over `alpha=L/8` and `tau=p/1000`. Its strict comparison is

```text
(A*g + a)*pd > Y*g*(pd-pn).
```

Here `pn/pd` is a lower bound for the factor Phi in the manuscript, `a/g` is the scaled supporting expression, and `Y` is an upward bound for the sum of the quadratic maxima. All cleared denominators are positive. At `mu=0`, the linear branch of the quadratic-maximum formula is used, so no division by zero occurs.

The larger table columns use integer square roots rounded down in millionths. Each integer root is checked by squaring. The final running maximum over columns makes each table row nondecreasing and can only weaken an upper bound.

### The scalar polynomial calculation

For a polynomial P of degree at most three on `[a,b]`, the checker uses

```text
P(a)>0,
3P(a)+(b-a)P'(a)>0,
P(b)>0,
3P(b)+(a-b)P'(b)>0.
```

These are sufficient conditions for positivity on the whole interval: they are the four Bernstein coefficients, up to positive factors. The program subdivides intervals when these sufficient conditions do not settle a case. It never infers positivity from sampled point values.

The scalar past-variable interpolation also has an exact cross-condition. `Test::box` requires the same available certificate at both interval ends, including the corresponding inward-derivative signs. A failed test rejects that trial or triggers subdivision; it is not treated as evidence of the theorem.

## 4. All twenty-one higher-degree regions

Every row below also has

```text
0 <= k <= 0.300,     k = mathfrak_m - mu,     0 <= mu,     mu+k <= 0.300.
```

All decimal endpoints are exact rationals. All intervals are closed. Shared boundaries are intentional.

| Run arguments `(group, period)` | sigma | mu | delta | v=1/n | Moving correction allowed |
|---|---|---|---|---|---|
| `(1,1)` | `[0,0.070]` | `[0,0.300]` | `[0,infinity)` | `[0,1/80]` | No |
| `(2,1)` | `[0.142,0.238]` | `[0,0.300]` | `[0,infinity)` | `[0,1/80]` | No |
| `(3,1)` | `[0.070,0.142]` | `[0,0.300]` | `[0.040,infinity)` | `[0,1/80]` | No |
| `(4,1)` | `[0.070,0.142]` | `[0,0.055]` | `[0,0.040]` | `[0,1/80]` | Yes |
| `(5,1)` | `[0.070,0.142]` | `[0.055,0.090]` | `[0,0.040]` | `[0,1/80]` | Yes |
| `(6,1)` | `[0.070,0.142]` | `[0.090,0.120]` | `[0,0.040]` | `[0,1/80]` | Yes |
| `(7,1)` | `[0.070,0.142]` | `[0.120,0.300]` | `[0,0.040]` | `[0,1/80]` | No |
| `(1,2)` | `[0,0.070]` | `[0,0.300]` | `[0,infinity)` | `[1/80,1/40]` | No |
| `(2,2)` | `[0.142,0.238]` | `[0,0.300]` | `[0,infinity)` | `[1/80,1/40]` | No |
| `(3,2)` | `[0.070,0.142]` | `[0,0.300]` | `[0.040,infinity)` | `[1/80,1/40]` | No |
| `(4,2)` | `[0.070,0.142]` | `[0,0.055]` | `[0,0.040]` | `[1/80,1/40]` | Yes |
| `(5,2)` | `[0.070,0.142]` | `[0.055,0.090]` | `[0,0.040]` | `[1/80,1/40]` | Yes |
| `(6,2)` | `[0.070,0.142]` | `[0.090,0.120]` | `[0,0.040]` | `[1/80,1/40]` | Yes |
| `(7,2)` | `[0.070,0.142]` | `[0.120,0.300]` | `[0,0.040]` | `[1/80,1/40]` | No |
| `(1,3)` | `[0,0.070]` | `[0,0.300]` | `[0,infinity)` | `[1/40,1/20]` | No |
| `(2,3)` | `[0.142,0.238]` | `[0,0.300]` | `[0,infinity)` | `[1/40,1/20]` | No |
| `(3,3)` | `[0.070,0.142]` | `[0,0.300]` | `[0.040,infinity)` | `[1/40,1/20]` | No |
| `(4,3)` | `[0.070,0.142]` | `[0,0.055]` | `[0,0.040]` | `[1/40,1/20]` | Yes |
| `(5,3)` | `[0.070,0.142]` | `[0.055,0.090]` | `[0,0.040]` | `[1/40,1/20]` | Yes |
| `(6,3)` | `[0.070,0.142]` | `[0.090,0.120]` | `[0,0.040]` | `[1/40,1/20]` | Yes |
| `(7,3)` | `[0.070,0.142]` | `[0.120,0.300]` | `[0,0.040]` | `[1/40,1/20]` | No |

The analytic upper bound is `sigma <= 71/300 < 0.238`; using the larger endpoint does not omit a possible parameter. The three v-intervals cover `0 <= v <= 1/20`, hence every integer degree at least 20. The infinitely many degrees are covered by these continuous interval arguments, not individually enumerated.

A negative delta upper endpoint in the code represents positive infinity. `cover` splits an unbounded interval into a bounded part and a remaining unbounded part, both closed at the splitting endpoint. It never discards the upper tail merely because it is large.

## 5. Exact arithmetic and the limited use of floating point

### Integer scales

- The universal scalar comparison uses `S=240000` for parameters and slopes, and `S^2` for trial values.
- The moving comparison uses `A=4000000`; its F-vertices use denominator `A*N`, where `N` is the time-mesh size.
- The small-degree program uses the degree-dependent scale

```text
S_n = 1000*n*floor(240/n).
```

This makes both the degree grid and the rational parameters exact. One must not assign the universal scale 240000 to every small-degree output.

### Directed operations

In the moving program, `up` and `down` implement ceiling and floor division with positive denominator. `M`, `mulhi`, and `V` round upwards; `F`, `mullo`, and `U` round downwards. Their behavior for negative numerators is intentional and is needed for signed coefficients.

`root` starts with a floating-point square-root estimate, but then corrects it using exact integer squares until it satisfies

```text
h^2 <= A*x < (h+1)^2.
```

Thus the accepted root is an exact downward integer bound, independently of the quality of the initial estimate.

In `Poly::cost`, floating-point comparisons choose promising pairs of inequalities. Every accepted bound is then formed by exact integer combinations with nonnegative coefficients and downward division. A poor floating-point choice can lose a useful certificate or make the search slower; it cannot validate an invalid inequality.

The displayed CPU-time measurements and progress ratios also use floating point. They have no role in any acceptance condition.

### Why the optional derivative cut is safe

The additional restriction `r <= rstar` is available only when the true slope satisfies `w < mathfrak_m`. The box supplies `m0 <= mathfrak_m`.

- In the inactive test, `W<m0` and `w<W` imply `w<mathfrak_m`; only then is the cut used.
- In the active test, the w-domain is split at `m0`. The lower interval uses the extra cut. Its common endpoint is also covered by the upper interval, where the cut is absent.
- If `m0` is above the slope cap, the upper interval degenerates at the cap, still covering that endpoint without the extra cut.
- The optional multiplier lambda is clipped to be nonnegative and no larger than either of the two available coefficients. The remaining coefficient is therefore nonnegative.

In a mixed row, `price0` is an upper bound for `b_beta`. It appears both in the left term `-b_beta W` and in the right multiplier of `w-W`. Their net contribution is `-b_beta w`. Because `w>=0`, the upper rounding is in the safe direction. Checking the right multiplier in isolation would miss this coupling.

The special zero-kernel branch of `Test::point` drops a positive finite-v contribution to the Br term while retaining the larger negative eta coefficient. This is a deliberate conservative relaxation, confirmed against the scalar proof.

## 6. Integer range audit

Exact-arithmetic claims require exclusion of machine overflow, not merely the use of integer types.

### Moving linear elimination

`Poly::add` asserts that every entering coefficient has absolute value at most `4A`, and that the right multiplier lies between 0 and `4A`. After eliminating `1/D`, each coordinate is bounded by

```text
32*A^2 = 512000000000000,
```

which fits signed 64-bit arithmetic. The second elimination and its final fixed-point scaling use signed 128-bit products, bounded by

```text
2*(32*A^2)^2*A < 2^127-1.
```

The numerical left side is approximately `2.10e36`, whereas `2^127-1` is approximately `1.70e38`. These are bounds on the integer products; they are not floating-point proof tests.

The fixed arrays check their capacities before insertion. The `Band` interval comparisons use products of bounded coefficients and interval numerators/denominators, of order `A^2`, within signed 64-bit range.

### Remaining 64-bit products

The direct products in `mullo` and `mulhi` are evaluated before division in signed 64-bit arithmetic. Their factors have absolute value at most `100A` on every prescribed execution, including unsuccessful trial slopes and failed local checks; hence their products have absolute value at most

```text
(100*A)^2 = 160000000000000000 < 2^63-1.
```

The bound follows from the prescribed parameter ranges, slope caps, and the following induction and guards. A complete derivation, including failed paths and reused vertex arrays, is in `INTEGER_RANGE_AUDIT.md`.

- Every score used in an actual vertex update exceeds `-2A`; a failed slope trial does not update the vertices. Starting below `.325A`, with at most `.75N` completed rows, each increasing a vertex by at most `2A/N`, the current value always satisfies `0<=F<2A`. This bounds the next attempted local check even if it fails.
- The actual early-row parameter tuples give `T>=.054A`, so the preguard quotient `U(F,T)` is below `38A`. This estimate does not assume that the trial succeeds.
- On later rows, the integral guard `F>=ceil(T*X/A)` exits before the ratio is formed; on the remaining path it bounds the quotient by X. The relevant positive T is at least 625.
- The square-root expressions satisfy `Hmin-t-u>.18A` before any later rejection. The shift in `Ja` is below `.301A`, giving `Jup<A`; these estimates also apply to failed local checks.
- The `Band` coefficients have absolute bounds `3A` and `4A`. Stored endpoints are single incoming coefficient pairs, so their cross-products are at most `12A^2` rather than accumulated products.
- The potentially large `rhi` ratios use signed 128-bit intermediates. Before clipping, the quotient is at most `51,200,000,001`, which also makes its 128-to-64-bit narrowing safe.

`up` and `down` return signed 64-bit quotients. Their result bounds matter independently of overflow in the widened product. In `Poly::finish`, the sign and ratio guards restrict the actually converted quotient to `(-3A,2A)`; exceptional branches return bounded constants. The other quotients are bounded in the separate range audit. A signed-overflow sanitizer alone does not certify narrowing conversions.

### Scalar and table products

The scalar cubic tests use signed 128-bit values and derivatives. The bound used in their proof is

```text
10^5 * 240000^6 < 2^127-1.
```

The small-degree scale is no larger than 240000. The table program also uses signed 128-bit cross-products, with its permitted search ranges bounded explicitly in the manuscript's table-generation section.

The recommended fresh replay enables signed-integer-overflow checking and retains assertions. An assertion failure, sanitizer abort, unresolved branch, or nonzero exit status prevents certification. The sanitizer is an additional check of the executed paths; it does not replace the source-to-inequality argument or the static range bounds.

## 7. How to reproduce the verification

Required software is Python 3 and a C++17 compiler supporting signed 128-bit integers and the requested sanitizer. No third-party Python package is required by `verify.py`.

From the computational bundle's root, run:

```bash
python3 verify.py --sanitize --jobs 4
```

An integrated accelerated mode schedules twenty original regions and the ten
equivalent strips described in Section 11, all within one worker limit:

```bash
python3 verify.py --partition-group3 --sanitize --jobs 4
python3 summarize_verification.py --require-complete
```

This mode writes both manifests without any manual interruption. The selected
compiler flags, including `--sanitize` when present, apply to its dispatcher
build as well. The three original comparison sources remain unchanged.

The number of jobs controls only the parallel execution of independent checks. To repeat with another suitable compiler:

```bash
python3 verify.py --sanitize --compiler clang++ --optimization 2 --jobs 4
```

Use a separate extracted copy if both runs and their logs are to be retained: the script writes fresh results into `generated`, `build`, `logs`, and `run_results.json`.

For a single universal region after a successful build:

```bash
./build/universal855 5 2
```

This means group 5 on the second v-interval. A single region cannot certify the universal theorem.

The replay script performs the following sequence:

1. Hash the source files and record the compiler version and flags.
2. Compile `shiftcap.cpp` from source.
3. Generate both tables and compare their bytes with the supplied headers.
4. Build `small855.cpp` and `universal855.cpp`, using the regenerated headers.
5. Run the small-degree checker and every pair `(group,period)` in `{1,...,7} x {1,2,3}`.
6. Check exit statuses and the complete expected output records, and save hashes of the resulting logs.

A completed unsplit replay must have a non-null completion time and `all_comparisons_passed: true`. Check additionally that both table records passed, all seventeen small degrees occur in order, and all twenty-one distinct universal pairs have passed records. Alternatively, the complete closed partition in Section 11 can discharge group 3 in period 1. Queued, running, interrupted, missing, or failed entries do not count as success.

## 8. What the reported counters mean

| Counter | Exact interpretation |
|---|---|
| `shiftcap: boxes` | Number of interval boxes accepted by the corner test during table construction. |
| `shiftcap: endpoint evaluations` | Number of calls to its exact corner inequality. This is not the number of table entries. |
| `small855: tests` | Number of accepted improvements of the current lower bound for sigma. It is not the number of all polynomial sign tests. |
| `small855: leaf` | Number of nonempty terminal parameter boxes accepted for that degree. |
| `small855: least` | Minimum accepted increase of sigma's lower bound in units of `1/S_n`. |
| `universal855: calls` | Number of attempted whole trials, including unsuccessful search attempts. |
| `universal855: moving` | Number of those trial attempts which use the moving correction. |
| `universal855: nodes` | Number of visited nonempty recursive coverage nodes after the immediate parameter trimming. |
| `universal855: leaves` | Number of nonempty terminal boxes eliminated by a justified lower bound for sigma exceeding the input upper endpoint. |
| `universal855: least` | Minimum accepted increase of the lower bound for sigma, in units of `1/240000`. |

**Neither form of `least` is a lower bound for every polynomial, determinant, or linear-elimination sign margin.** For example, a universal `least` of 1 means that an accepted update improved the current lower bound for sigma by at least one mesh unit; it does not certify a universal positivity margin of `1/240000` for the underlying inequalities.

Empty boxes rejected by the preliminary parameter trimming do not contribute to the reported terminal-leaf count. Counts can vary with a different search implementation even when the mathematical coverage is the same.

## 9. Evidence, certificates, and independent verification

The bundle supplies a reproducible exact-checking computation: source files, regenerated arrays, a replay driver, execution logs, and provenance hashes. The arrays are finite mathematical data certified by their generator. The twenty-one-group checker both searches for a comparison and verifies its proposed steps internally.

The standard universal-comparison logs are **not a standalone proof certificate consisting of every trial vertex and every nonnegative linear-combination witness**. They contain progress and summary data rather than all such witnesses. Accordingly, independent verification of the universal comparison with the supplied bundle means rebuilding and rerunning its exact checks, while separately reviewing their correspondence with the mathematical inequalities. It does not mean checking the summary lines with a second, short, independently implemented proof-trace verifier.

This distinction should remain explicit in the article. A separately exported witness format and a smaller independent verifier would be a useful further reproducibility improvement, but should not be claimed unless those files are actually produced and replayed.

Hashes identify the exact files and help detect changes. They do not establish the mathematics. Likewise, an independent execution with another compiler adds implementation evidence; it is not an independent proof of the analytical lemmas. The full argument consists of the proved reduction, the audited exact acceptance rules, and complete successful execution of every required check.


## 10. Independent rational certificates for the auxiliary tables

The directory `independent_shiftcap/` supplies accepted-box traces and a separate
Python verifier using arbitrary-precision rational arithmetic. It evaluates the
mathematical corner expression independently of the C++ `point` routine, checks
all sixteen corners, verifies complete interval coverage in each small-degree
cell, and verifies the larger-degree square-root criteria. Both current replays
passed: 32,560 boxes and 520,960 corners in total. The exact minimum corner margins
are recorded in `replay_17.json` and `replay_50.json`. These margins are not the
minimum scalar update size denoted `least` by the universal program.

See the bundle README for the two independent replay commands. No claim of an
independent Python implementation of the universal moving comparison is made.

## 11. Optional parallel coverage of the largest region

`extras/universal_slice.cpp` includes the original universal source unchanged and
dispatches a closed interval of mu within group 3, period 1. It retains
`v in [0,1/80]`, `sigma in [0.070,0.142]`, `delta in [0.040,infinity)`,
`k in [0,0.300]`, and the restriction `mu+k<=0.300`. Every subrun begins with
the original lower bound `sigma>=0.070`; none imports a partially established
bound from an unfinished original run.

`replay_partition.py` dispatches the intervals whose endpoints, in thousandths,
are `0,10,20,30,40,55,70,90,120,180,300`. Consecutive closed intervals share
only an endpoint, and their union is exactly `[0,300]`. Thus, if every strip
passes, their union excludes the original period-1/group-3 region. The other
twenty original regions remain necessary. The live status is recorded in
`partition_results.json`; a pending partition is not a completed certificate.

The wrapper can change the search path and terminal-box counts because each
strip starts independently. Counts from this variant must not be reported as
the counts of a completed original unsplit invocation.

To repeat this partition, run `python3 replay_partition.py`. Its recorded build
uses `g++ -O2` and assertions enabled, without the overflow sanitizer. Do not
describe these replacement strips as sanitizer-instrumented runs. The unchanged
comparison code and the static integer-range argument apply to each strip.
The later integrated `verify.py --partition-group3` mode is distinct: it uses
the same selected compiler flags for every program, including its dispatcher.
Consult the command and sanitizer fields in the relevant manifest for the
flags of that particular execution.

The command `python3 summarize_verification.py --require-complete` validates
the record and log hashes, all table and small-degree results, and either
twenty-one successful original regions or twenty original regions plus all ten
replacement strips with the same comparison source hash. Its output is
`verification_summary.json`. A nonzero exit reports inconsistent or incomplete
recorded coverage. This summary check does not rerun the arithmetic comparisons.
