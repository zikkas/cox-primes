# Changelog

This repository follows David Cox, _Primes of the Form x² + ny²_, chapter
by chapter. Tags use `vMAJOR.MINOR.PATCH[-status]`:

- **MINOR is the latest Cox chapter the release covers** — `v1.3.0` is
  chapters 1–3, chapter 4 lands as `v1.4.0`, and so on;
- **PATCH** is for fixes between milestones;
- **MAJOR** is reserved for breaking redesigns;
- an optional **status suffix** marks a chapter in progress and makes the
  GitHub release a pre-release: `-notes` (notes only), `-code`
  (implementation exists, unfinished), `-incomplete` (work in progress —
  the exact state goes in the release title and the README status
  table), `-rc.N` (polish candidate). No suffix means the chapter is
  done.

Each section below is one tag: `.github/workflows/release.yml` slices its
heading into the release title and its bullets into the release body, and
attaches the compiled notes PDF as `cox-primes-notes-<tag>.pdf`. The
authoritative version lives in `pyproject.toml`; a release fails if the
tag disagrees with it.

## v1.3.0 — Chapters 1–3 complete: forms, class groups, genus theory

- `forms` package: Gauss reduction with explicit SL₂(Z) witnesses, proper
  and improper equivalence, Dirichlet composition and the class group,
  genus theory, Legendre/Jacobi/Kronecker symbols, and representation of
  primes by `x² + ny²`
- Interactive CLI (`python -m forms`) with seven subcommands, each with a
  rendered GIF demo in `demos/`
- 226-test suite checked against known values from Cox
- Lecture notes in Typst (`notes/`), compiled on every push and attached
  to every release