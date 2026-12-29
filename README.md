# forms — binary quadratic forms

A pure-Python library and interactive CLI for binary quadratic forms
`f(x, y) = ax² + bxy + cy²`, following David Cox, _Primes of the Form x² + ny²_
(Chapters 1–3): Gauss reduction with explicit `SL₂(Z)` witnesses, proper and
improper equivalence, Dirichlet composition and the class group, genus theory,
Legendre/Jacobi/Kronecker symbols computed from scratch, and representation of
primes by `x² + ny²`.

**Standard library only** (no dependencies). Requires Python ≥ 3.8.

## About this repository

This repository is a monorepo following David Cox, _Primes of the Form
x² + ny²_, chapter by chapter:

- **Chapters 1–3 (done)** — the `forms` package: Gauss reduction with
  `SL₂(Z)` witnesses, Dirichlet composition and the class group, genus
  theory, Legendre/Jacobi/Kronecker symbols, and representation of primes
  by `x² + ny²`, plus a CLI and a 226-test suite;
- **`notes/`** — the lecture notes in Typst (`main.typ` plus its template),
  compiled to PDF in CI;
- **`demos/`** — VHS tapes and rendered GIF demos of the CLI;
- **Later chapters (planned)** — ideals in quadratic fields, zeta
  functions and Dirichlet series, modular forms, and elliptic curves,
  each added to this repository as a new package.

This is an independent study implementation, not affiliated with the
author or publisher. No text, figures, or exercises from the book are
reproduced; the mathematics and algorithms are implemented from scratch
and cited in the module docstrings.

## Chapter status

| Cox chapters | Topic                                                                                  | Notes | Code | Tests | Done       |
| ------------ | -------------------------------------------------------------------------------------- | :---: | :--: | :---: | ---------- |
| 1–3          | Motivation, from Fermat to Gauss: reciprocity, binary quadratic forms, class groups, genus theory | ✅    | ✅   | ✅    | **v1.3.0** |
| 4–9          | Ideals in quadratic fields, zeta functions and Dirichlet series, modular forms, elliptic curves | —     | —    | —     | planned    |

The table is the living record of chapter state. Chapters in progress ship
with status-suffixed tags (`-notes`, `-code`, `-incomplete`, `-rc.N`), which
GitHub marks as pre-releases; MINOR tracks the latest complete chapter —
chapters 1–3 ship as `v1.3.0`. Every tag attaches the compiled notes PDF to
its GitHub Release as `cox-primes-notes-<tag>.pdf`, with the title and body
sliced from [CHANGELOG.md](CHANGELOG.md).

```
forms/
├── number_theory.py   gcd, CRT, factorization, Legendre/Jacobi/Kronecker
│                      symbols with reciprocity traces, modular square roots
├── form.py            Form dataclass, Gauss reduction, equivalence witnesses
├── class_group.py     reduced-form enumeration, Dirichlet composition,
│                      class number, group structure, prime classification
├── genus.py           genus characters, genus signatures, principal genus
├── cli.py             the python -m forms command line interface
└── __main__.py
notes/
├── main.typ               Lecture notes (Cox, Ch. 1–3)
└── landscape-template.typ Notes template
demos/
├── *.tape                 VHS tapes for the CLI demos
└── *.gif                  Rendered demos (embedded in the CLI section)
CHANGELOG.md               Versioning scheme and per-tag release notes
.github/workflows/         ci.yml (tests, notes PDF) and release.yml (tag → release + PDF asset)
pyproject.toml             uv-managed packaging metadata
```

## Quick start

```console
$ python -m forms reduce 3 -3 1
form:        (3, -3, 1)   (D = -3)
reduced:     (1, 1, 1)
witness M = [[0, -1], [1, -1]]  (det = 1)
verification: f1 . M = (1, 1, 1)  OK
reduced form satisfies |b| <= a <= c with the sign convention
```

Or from Python:

```python
from forms import Form, compose, group_structure, genus_signature, genera

f = Form(3, -3, 1)                 # discriminant D = b² − 4ac = −3
reduced, M = f.reduce()            # M in SL2(Z) with f.apply_transform(M) == reduced
# reduced == Form(1, 1, 1),  M == ((0, -1), (1, -1))

compose(Form(2, -1, 3), Form(2, 1, 3))   # == Form(1, 1, 6)  (D = −23)
group_structure(-56)                       # == [4]      (C(−56) = Z/4Z)
group_structure(-84)                       # == [2, 2]   (Klein four-group)
genus_signature(Form(2, 2, 3))             # == (-1, -1)
```

## CLI

`python -m forms <subcommand> [args]` — run
`python -m forms <subcommand> --help` for full flags. Exit status is `0` on
success, `1` for "not equivalent" answers, and nonzero with a message on errors.

Every subcommand below has a demo recorded with
[VHS](https://github.com/charmbracelet/vhs); the tapes live in
[`demos/`](demos/) and can be re-rendered from the repo root with
`vhs demos/<name>.tape`.

### `reduce a b c` — Gauss reduction with witness

Reduces a positive definite form and prints the reduced form together with the
matrix `M ∈ SL₂(Z)` such that `f(px + qy, rx + sy)` equals the reduced form.
`--trace` shows each shift/swap step.

```console
$ python -m forms reduce 3 -3 1 --trace
reducing (3, -3, 1) (D = -3):
  step 1: swap (x, y) -> (-y, x):  (a, b, c) -> (c, -b, a)
  step 2: shift (x, y) -> (x + -1 y, y):  b: 3 -> 1, c: 3 -> 1
  result: (1, 1, 1), witness M = ((0, -1), (1, -1))
...
```

![reduce demo](demos/reduce.gif)

### `equiv a1 b1 c1 a2 b2 c2` — proper equivalence

Compares two forms of the same discriminant. Prints the witness matrix and
verifies `f₁ · M = f₂`. `--improper` tests improper equivalence (via the
opposite form), and exits `1` with a message when the forms are in different
classes or have different discriminants.

```console
$ python -m forms equiv 2 2 3 2 -2 3
(2, 2, 3) and (2, -2, 3) ARE properly equivalent (D = -20)
witness M = [[1, -1], [0, 1]]  (det = 1)
verification: f1 . M = (2, -2, 3)  OK
```

![equiv demo](demos/equiv.gif)

### `compose a1 b1 c1 a2 b2 c2` — Dirichlet composition

Multiplies two classes of the same (positive definite) discriminant and reduces
the result.

```console
$ python -m forms compose 2 -1 3 2 1 3
(2, -1, 3) * (2, 1, 3) = (1, 1, 6)   (D = -23)
the product is the principal form: the classes are inverse to each other
```

![compose demo](demos/compose.gif)

### `class-group D` — the class group C(D)

Lists the primitive reduced forms of discriminant `D` and the class number.
Flags: `--orders` (order of every element), `--structure` (invariant factor
decomposition), `--table` (multiplication table).

```console
$ python -m forms class-group -56 --structure
discriminant D = -56
class number h(D) = 4
principal form: (1, 0, 14)
reduced forms:
  (1, 0, 14)  <- principal
  (2, 0, 7)
  (3, -2, 5)
  (3, 2, 5)
group structure: C(D) = Z/4Z
```

![class-group demo](demos/class-group.gif)

### `genera D` — genera of C(D)

Groups the reduced forms into genera by their assigned characters.
`--congruences` gives the classical residue description of each genus.

```console
$ python -m forms genera -56
discriminant D = -56: 2 genera of class group of order 4
  genus [epsilon=-1, (7)=-1] of D=-56: (3, -2, 5), (3, 2, 5)
  genus [epsilon=+1, (7)=+1] of D=-56: (1, 0, 14), (2, 0, 7)  <- principal genus (= C(D)^2)

$ python -m forms genera -20 --congruences
...
  genus (-1, -1): v = [3, 7] (mod 20)
  genus (1, 1): v = [1, 9] (mod 20)
```

The last line is Cox's classical statement: an odd prime `p` is of the form
`x² + 5y²` if and only if `p ≡ 1, 9 (mod 20)`.

![genera demo](demos/genera.gif)

### `reciprocity n m` — Legendre/Jacobi/Kronecker symbol

Computes `(n/m)` from scratch. The Kronecker symbol accepts any integer `m`
(including even and negative moduli). `--trace` prints the reciprocity descent
steps.

```console
$ python -m forms reciprocity -1 13 --trace
(-1/13) computed by Kronecker reciprocity:
  reduce numerator mod m: n = 12 (mod 13)
  (2/13) = -1 since m = 5 (mod 8); strip a factor 2
  ...
result: (-1/13) = 1
```

![reciprocity demo](demos/reciprocity.gif)

### `prime p n` — primes represented by x² + ny²

Classifies an odd prime `p` for the form `x² + ny²` (discriminant `−4n`): inert,
ramified, or split — and when split, whether `p` is represented by the
_principal_ form.

```console
$ python -m forms prime 43 5
prime p = 43, n = 5  (D = -20), h(D) = 2
...
(-20/43) = 1: p is split; p is NOT of the form x^2 + 5y^2 (represented by
other form(s) of discriminant -20)

$ python -m forms prime 29 5
...
(-20/29) = 1: p is split; p = 1x^2 + 0xy + 5y^2 via (3, -2)
```

![prime demo](demos/prime.gif)

## Library API

All public names are exported from the `forms` package.

### `forms.form`

| Name                                | Description                                                                         |
| ----------------------------------- | ----------------------------------------------------------------------------------- |
| `Form(a, b, c)`                     | immutable dataclass; validates `D = b²−4ac ≡ 0,1 (mod 4)`                           |
| `f.discriminant()`                  | the discriminant `D`                                                                |
| `f.is_primitive()`                  | `gcd(a, b, c) == 1`                                                                 |
| `f.is_positive_definite()`          | `D < 0` and `a > 0`                                                                 |
| `f.is_reduced()`                    | `\|b\| ≤ a ≤ c` with the sign convention                                            |
| `f.evaluate(x, y)`                  | `ax² + bxy + cy²`                                                                   |
| `f.represents(m, primitive=False)`  | does `f` represent `m`, and if primitively                                          |
| `f.reduce(trace=False)`             | Gauss reduction; returns `(reduced_form, M)` with `f.apply_transform(M) == reduced` |
| `f.apply_transform(M)`              | `f(px + qy, rx + sy)` for `M = [[p, q], [r, s]]`                                    |
| `f.opposite()`                      | `(a, −b, c)`                                                                        |
| `principal_form(D)`                 | `(1, 0, −D/4)` or `(1, 1, (1−D)/4)`                                                 |
| `are_properly_equivalent(f1, f2)`   | `(bool, M ∈ SL₂(Z) or None)`                                                        |
| `are_improperly_equivalent(f1, f2)` | `(bool, M with det −1 or None)`                                                     |
| `mat_mult / mat_det / mat_inv`      | 2×2 integer matrix helpers                                                          |

Matrices act on column vectors; the step matrices of the reduction are the shift
`[[1, m], [0, 1]]` and the swap `[[0, −1], [1, 0]]`.

### `forms.number_theory`

`gcd`, `lcm`, `extended_gcd`, `modinv`, `crt`, `is_prime` (Miller–Rabin),
`factor`, `prime_divisors`, `find_representation`, `sqrt_mod_prime`,
`solve_neg_n_mod_p`, and the symbols `legendre(a, p)`, `jacobi(a, n)`,
`kronecker(a, n)` — each with an optional `trace=True` that also returns the
reciprocity steps as strings — plus `reciprocity_steps(n, m)`.

### `forms.class_group`

| Name                         | Description                                         |
| ---------------------------- | --------------------------------------------------- |
| `enumerate_reduced_forms(D)` | all primitive reduced forms, sorted by `(a, b)`     |
| `class_number(D)`            | `h(D)`, the number of primitive classes             |
| `compose(f1, f2)`            | Dirichlet composition (positive definite, same `D`) |
| `form_order(f)`              | order of the class of `f`                           |
| `multiplication_table(D)`    | `dict[(f1, f2), product]`                           |
| `group_structure(D)`         | invariant factors of `C(D)`, e.g. `[2, 2]`          |
| `classify_prime(p, n)`       | split/ramified/inert classification for `x² + ny²`  |

### `forms.genus`

`genus_characters(D)` (the assigned Legendre symbols), `is_fundamental(D)`,
`values_coprime_to_D(f, limit)`, `genus_signature(f)`, `genera(D)`,
`principal_genus(D)`, `principal_genus_is_squares(D)` (verifies that the
principal genus equals `C(D)²`), and `genus_congruences(genus)` giving the
classical `(modulus, residues)` description.

## Mathematics notes

- The discriminant of `ax² + bxy + cy²` is `D = b² − 4ac`, which is always
  `≡ 0, 1 (mod 4)` for integer coefficients; the constructor enforces this.
- Reduced means `|b| ≤ a ≤ c`, and `b ≥ 0` when `|b| = a` or `a = c`. Positive
  definite forms of discriminant `D < 0` have finitely many reduced forms, and
  `|b| ≤ a ≤ √(|D|/3)`.
- Composition is Dirichlet's: candidates `B ≡ b₁ (mod 2a₁)`, `B ≡ b₂ (mod 2a₂)`
  via CRT, `C = (B² − D)/(4a₁a₂)`, with an equivalence replacement when
  `gcd(a₁, a₂, (b₁+b₂)/2) > 1`, then reduction.
- `group_structure` returns invariant factors `[d₁, d₂, …]` with `d₁ | d₂ | …`;
  it is empty when `h(D) = 1`.
- Only _primitive_ forms are counted by `enumerate_reduced_forms` and
  `class_number`. Reduction, equivalence, composition, and genus theory
  currently cover positive definite forms; non-positive-definite inputs raise
  `ValueError` (equivalence tests) or `NotImplementedError` (composition).
- Genus characters for fundamental `D` come from its factorization into prime
  discriminants (`−4, ±8, ±p`); the principal genus is exactly the group of
  squares `C(D)²` (verified for every fundamental `D < 0` with `h(D) > 1` in the
  test suite).

## Tests

226 pytest tests check the implementation against known values from Cox, Chapter
1 (and the genus chapters):

- `h(−4n) = 1` for `n = 1, 2, 3, 4, 7` (one class per genus, Euler);
- `h(−20) = 2`: `p = x² + 5y²` iff `p ≡ 1, 9 (mod 20)`;
- `h(−24) = 2`, `h(−56) = 4` cyclic `Z/4Z` with 2 genera of size 2, `h(−84) = 4`
  Klein four-group with 4 genera of size 1;
- reduction witnesses verified by `f.apply_transform(M) == reduced` on hundreds
  of random forms; proper vs. improper equivalence examples (`2x² ± 2xy + 3y²`,
  ambiguous forms);
- Kronecker/Legendre/Jacobi symbols against reciprocity traces;
- the exact CLI output of every subcommand.

Run them with:

```console
$ uv run pytest         # after `uv sync`; plain `python -m pytest` works too
226 passed
```

## Development

The project is managed with [uv](https://docs.astral.sh/uv/); there are
no runtime dependencies and `pytest` is the only dev dependency:

```console
$ uv sync                              # create .venv from the committed uv.lock
$ uv run pytest                        # 226 tests
$ uv run python -m forms class-group -56 --structure
```

The lecture notes are written in [Typst](https://typst.app):

```console
$ typst compile notes/main.typ notes/main.pdf   # or: typst watch notes/main.typ
```

GitHub Actions runs the test suite on Python 3.8 and 3.13 and builds the
notes PDF on every push. Every `v*` tag triggers the Release workflow: it
verifies the tag against `pyproject.toml`, re-runs the tests, and publishes
a GitHub Release with the notes PDF attached and the title and body sliced
from [CHANGELOG.md](CHANGELOG.md).
