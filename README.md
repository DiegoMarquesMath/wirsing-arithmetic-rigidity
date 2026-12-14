# Arithmetic rigidity in Wirsing's problem

**Diego Marques** · Universidade de Brasília

Computational companion to the manuscript (2026).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/bound-dark.svg">
    <img src="docs/bound-light.svg" width="280" alt="w_n^*(ξ) ≥ (171/200)n">
  </picture>
</p>

The manuscript establishes this lower bound for the exponent of approximation by real algebraic numbers, for every transcendental real ξ and every positive integer n.

[Release v1.0.0](https://github.com/DiegoMarquesMath/wirsing-arithmetic-rigidity/releases/tag/v1.0.0) · [Reproduction guide](docs/verification.md) · [Citation](CITATION.bib)

## Verification

| Bound | Computational material |
| :--- | :--- |
| 5/6 | [Rational certificate and independent Bernstein and Sturm verifiers](computations_5_6/) |
| 171/200 | [Exact comparison programs and auxiliary tables](computations_855/) |

```sh
git clone --branch v1.0.0 https://github.com/DiegoMarquesMath/wirsing-arithmetic-rigidity.git
cd wirsing-arithmetic-rigidity
python3 verify_quick.py
```

Requires Python 3.9+ and a C++17 compiler with signed 128-bit integers and overflow diagnostics.

The quick check verifies the fixed certificates, auxiliary tables, small degrees and archived coverage. For a complete universal replay, follow the [reproduction guide](docs/verification.md).

The [archived verification](computations_855/verification_summary.json) covers all 21 parameter regions. The universal program generates and checks its witnesses during execution; its logs are not a standalone certificate. The analytic reductions are in the manuscript and its supplement.

## Citation

D. Marques, *Arithmetic rigidity in Wirsing's problem: computational material*, version 1.0.0 (2026). [Release](https://github.com/DiegoMarquesMath/wirsing-arithmetic-rigidity/releases/tag/v1.0.0) · [BibTeX](CITATION.bib)
