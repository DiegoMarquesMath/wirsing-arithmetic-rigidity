# Independent failed-path range audit: universal855.cpp

Audited source: `sources/universal855.cpp` (relative to this bundle).
This is a static audit of the moving comparison's numerical ranges, including
trial slopes and local scores that fail before a row is accepted. No source
was changed and no certificate computation was rerun.

**Conclusion:** the coarse bound `100*A` for every factor supplied to the
unwidened `mullo`/`mulhi` operations is valid on the prescribed executions,
including failed trial paths. The relevant quotients returned by `up` and
`down` fit signed 64-bit integers. No arithmetic source change is required.
The existing guide should replace its restriction to “accepted branches” with
the argument below. The induction must concern completed *rows*, while its
result bounds every attempted local trial on the next row.

## 1. Prescribed parameters

The only calls with an active moving correction have these `(N,grid)` pairs:

- `(400,100)`, `(800,125)`, `(1000,160)`, `(1600,200)`;

and these `(K/A,G/A,horizon/A)` choices:

- `(.36,.14,.65)`, `(.25,.18,.72)`, `(.32,.12,.70)`,
  `(.28,.20,.72)`, `(.29,.23,.72)`, `(.29,.22,.72)`.

The default horizon `.75` is not used by a moving call, but using it as an
upper bound is harmless. Thus `K<=.36A`, `G<=.23A`, `horizon<=.75A`,
`A/1600<=step<=A/400`, and `grid>=100`. The moving parameter boxes give
`.070A<=s<=.142A`, `0<=dl<=dh<=.040A`, `0<=v<=.050A`,
`Hmin>=1.070A`, `H<=1.25A`, `X<=1.20A`, and `alpha<.040A`.
The last two displayed upper bounds are also explicit assertions in `init`.
All trial slopes satisfy `0<=W<=CAP=.30A`. The cumulative value passed by
`go` and the rounded current contribution give

    0 <= P <= .30*t + 2.

This holds in unsuccessful `choose`/`local` trials as well. In `inactive`,
the height guard returns before setting `P,W` or doing the subsequent tests
when `p>ceil(w*t/A)`.

The fixed table entries are at most 908, so `env<=1.05A` (including its
large-column branch). After the explicit boundary replacement by `X`, the
factor `r` in `floorG` is at most `1.20A`.

## 2. The F-vertex invariant, including failures

A vertex is stored with denominator `A*N`. Initially

    before[j]/N <= .36*.75*1.20*A + 1 < .325A.

The update in `walk` is not reached until all the current scores have been
computed without restarting. If `w>0`, any score `m<=-.10A` restarts the
trial with a smaller slope. If `w=0`, a score `m<=-2A` returns failure
immediately. Consequently every score used in an actual update satisfies
`m>-2A`. A failed slope trial does not modify `before`.

Thus each completed row can increase a relevant stored vertex by at most
`2A`, or `2A/N` after dividing by N. The maximum operations in `after`
only propagate existing bounds or the smaller `floorG` prescription.
There are at most `.75N` rows. Therefore throughout every attempted run,
including the local tests of a row that will subsequently fail,

    0 <= before[j]/N < (.324+1.50)A + 1 < 2A,
    0 <= F = r.glo < 2A.

This induction only needs the vertex indices used in the next row. It is
not invalidated by reusing the vectors in a new `go` call: `init` overwrites
`before[0..grid]`; after each row, the updated range is `[a,b+2]`, and the
next row has nondecreasing a and a b that increases by at most one.
Hence every subsequently read `before[j]` and `before[j+1]` was initialized
or updated in the current run. All these indices lie below `grid`.

## 3. Division by T

The potentially large early ratio occurs in `local` before the guard on F.
It occurs only when `t<=A-sig`, where `sig=3s+.29A`. Since
`T=ceil(K*(horizon-tl)/A)` and `tl<t`, each actual parameter tuple gives

    T >= .054A.

The weakest tuple is `K=.36A`, `horizon=.65A`, `s=.070A`:
`.36*(.65-.71+3*.070)=.054`. The other tuples give larger bounds.
Consequently the early `U(F,T)` is below `38A`, including when that trial
subsequently fails. The other early quotient has denominator at least
`B=.855A`, so it is below `45A`; the safety denominator is the fixed
`mulhi(B,D0)=.2052A`, and its quotient has absolute value below `7A`.

Every later evaluation of `U(F,T)` occurs after

    if (F>=mulhi(T,X) && T) return ...;

On this path `F<ceil(T*X/A)` implies `F<T*X/A`, since F is integral.
The returned quotient is therefore at most X. Also `T>0`: the final row
still uses `horizon-tl>=step`, and the conservative minimum is
`floor(.25*A/1600)=625`. The endpoint `Tm=0` is explicitly guarded in
the separate `rhi` update.

The `rhi` quotients can be larger than `100A`, but are computed in signed
128-bit arithmetic and immediately clipped by X. Before clipping, the
invariant and the minimum positive denominator give the bound

    ceil(before[j]*A/(N*Tm)) <= 2*A*A/625 + 1
                             = 51,200,000,001.

The analogous denominator at `row` is at least as large. Thus even the
unclipped narrowing conversion to signed 64-bit is safe.

## 4. Square-root and penalty expressions

For every argument u supplied to `Ja`, whether an inactive trial or a local
trial, the largest possible choice is the inactive half-range endpoint.
It satisfies

    u <= (A-t+step)/2 + 1,
    Hmin-t-u >= (1.070-.87625)A-1 > .18A.

This is a geometric bound from the prescribed horizon and mesh. It holds
*before* the later `ang<=0` rejection and therefore also justifies the
preceding call to `Jup` on failed paths. The smaller third-range endpoints
used in `row` and `local` satisfy the same bound.

The stored shift in `Ja` is nonnegative and, using the P bound above,

    shift = ceil((t+u+v)*alpha/A) + P + ceil(W*u/A)
          <= .04*(t+u+v) + .30*(t+u) + 4
          < .301A.

Also `0<=low<.425A`. If `shift=0`, the function returns immediately.
Otherwise its denominator is at least `floor(sqrt(A*shift))>=2000`.
Writing this integer root as d gives

    ceil(A*shift/den) <= d+3 <= sqrt(A*shift)+3 < .55A.

It follows that `Ja<A`, hence `Jup<A`, throughout these paths. The calls
to `root` have nonnegative inputs at most `1.25A`; the floating-point
starting estimate is below five million, and the exact correction squares
are below `2e13`. The remaining root ratios and the factors `r.lp,r.lw`
are bounded by `2A`; using `4A` is a safe common bound.

The other safety quotients at the end of `local` have denominators
`D0=.24A` or `mulhi(B,D0)=.2052A` and numerators bounded in absolute
value by `2A`. Their absolute values are below `10A`.

## 5. Band and direct fixed-point products

All coefficients passed to `Band::test` satisfy the conservative bounds

    |x| < 3A,   |y| < 4A.

These follow from `u,h<= (A-t+step)/3+1`, `R<=X<=1.20A`,
`0<=P<=.30t+2`, `0<=E1<=.173A`, and `Jup<A`. Each endpoint stored
by Band is either an initial endpoint or one *single* incoming coefficient
pair; endpoints are not accumulated products. Thus subsequent calls,
including calls made after `ok` becomes false, still compare products of
magnitude at most `12A^2`, well inside signed 64-bit range.

The only larger factor entering a direct `mullo`/`mulhi` is the early
`U(F,T)<38A`. All other factors there are bounded by `10A`; in particular,
the coefficients in `cut` are bounded before its call to `Poly::add`.
Therefore the deliberately coarse common bound `100A` applies to every
direct multiplicative factor, including unsuccessful trial paths:

    |x*y| <= (100A)^2 = 160,000,000,000,000,000 < 2^63-1.

The negation and the addition of `A-1` in signed floor division also stay
strictly within range.

## 6. Elimination and remaining quotient conversions

The explicit `Poly::add` assertions bound each accepted entering coefficient
by `4A` before any elimination products are taken. Each first-elimination
coordinate is at most `32A^2=512,000,000,000,000`, so its direct 64-bit
products and differences are safe. The second elimination uses signed
128-bit intermediates. Its largest scaled numerator is bounded by
`2*(32A^2)^2*A<2^127-1`.

`Poly::finish` checks the sign of the denominator and then compares the
numerator with `2*denominator` and `-3*denominator` before calling `down`.
Thus the quotient actually converted is strictly between `-3A` and `2A`;
the exceptional branches return fixed bounded constants. The numerator
plus denominator adjustment in `up` is also below the signed 128-bit limit.

The conversion of `floorG` is at most `.324*A*N+1<2.1e9`;
the exceptional large `rhi` quotient is below `5.2e10` as above. All other
moving quotients are bounded by `45A`, or by the smaller constants already
listed. The remaining `up`/`down` calls in `go` and `cover` simply convert
bounded parameters or cumulative values between scales A and S; their
outputs are below `2A` or, for the argument q, below `100000`.

These source bounds are independent of the success of a candidate trial.
Assertions and the signed-overflow sanitizer remain useful additional
checks of the executed proof, but the failed-path range argument no longer
rests on successful output alone.
