"""The class group C(D) of primitive positive definite forms of discriminant D.

This module implements Gauss's composition of binary quadratic forms
(the Dirichlet composition, as in Cox, *Primes of the Form x^2 + n y^2*,
Chapter 1-2): enumeration of reduced forms, the class number, an explicit
composition law with witness, form orders, multiplication tables, and the
structure of the finite abelian group C(D) via invariant factors.

Only the Python standard library is used.

References
----------
D. A. Cox, *Primes of the Form x^2 + n y^2*, Chapter 1.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from .form import Form, are_properly_equivalent, mat_inv, mat_mult
from .number_theory import factor, gcd

__all__ = [
    "enumerate_reduced_forms",
    "class_number",
    "compose",
    "form_order",
    "multiplication_table",
    "group_structure",
    "classify_prime",
]

_SWAP = ((0, -1), (1, 0))


# ---------------------------------------------------------------------------
# Enumeration of reduced forms
# ---------------------------------------------------------------------------


def enumerate_reduced_forms(D: int) -> List[Form]:
    """All reduced primitive positive definite forms of discriminant D.

    A reduced form ``(a, b, c)`` satisfies ``3 a^2 <= |D|`` (for D < 0),
    so the search is finite.  Forms with D >= 0 admit no reduced positive
    definite representative and the list is empty.  Results are sorted by
    ``(a, b)``.
    """
    if D % 4 not in (0, 1):
        raise ValueError(f"invalid discriminant {D}: must be 0 or 1 mod 4")
    out: List[Form] = []
    if D >= 0:
        return out
    a = 1
    while 3 * a * a <= -D:
        for b in range(-a, a + 1):
            if (b * b - D) % (4 * a):
                continue
            c = (b * b - D) // (4 * a)
            if c < a:
                continue
            f = Form(a, b, c)
            if f.is_reduced() and f.is_primitive():
                out.append(f)
        a += 1
    return sorted(out, key=lambda f: (f.a, f.b))


def class_number(D: int) -> int:
    """The class number h(D): the number of proper equivalence classes of
    primitive positive definite forms of discriminant D."""
    return len(enumerate_reduced_forms(D))


# ---------------------------------------------------------------------------
# Composition
# ---------------------------------------------------------------------------


def _candidate_forms(g: Form) -> List[Form]:
    """Representatives of the class of ``g`` usable as the left factor in a
    composition: ``g`` itself, ``g`` followed by the swap, and (only when
    the class is ambiguous, i.e. g ~ g.opposite()) the two opposite forms.
    """
    cands = [g, g.apply_transform(_SWAP)]
    opp = g.opposite()
    if are_properly_equivalent(g, opp)[0]:
        cands += [opp, opp.apply_transform(_SWAP)]
    return cands


def compose(f1: Form, f2: Form) -> Form:
    """Dirichlet composition ``f1 * f2`` in the class group C(D).

    Both forms must be positive definite with the same discriminant D.
    The result is the unique reduced form properly equivalent to the
    composition; the composition law is well defined on classes.

    Algorithm (Cox, Chapter 1): choose representatives ``(a1, b1, c1)`` and
    ``(a2, b2, c2)`` of the two classes with
    ``gcd(a1, a2, (b1 + b2)/2) = 1``.  Find ``B`` with

        B = b1 (mod 2 a1),   B^2 = D (mod 4 a1 a2),

    then ``C = (B^2 - D) / (4 a1 a2)`` and ``(a1 a2, B, C)`` is a form of
    discriminant D in the composite class; reduce it.
    """
    D = f1.discriminant()
    if f2.discriminant() != D:
        raise ValueError(
            f"forms must have the same discriminant ({D} vs {f2.discriminant()})"
        )
    if not f1.is_positive_definite() or not f2.is_positive_definite():
        raise ValueError("composition is only implemented for positive definite forms")

    for g1 in _candidate_forms(f1):
        a1, b1 = g1.a, g1.b
        for g2 in _candidate_forms(f2):
            a2, b2 = g2.a, g2.b
            if gcd(gcd(a1, a2), (b1 + b2) // 2) != 1:
                continue
            # scan B = b1 + 2 a1 t (mod 2 a1 a2) for B^2 = D (mod 4 a1 a2)
            found = None
            for t in range(2 * a2):
                B = b1 + 2 * a1 * t
                if (B * B - D) % (4 * a1 * a2):
                    continue
                if B % (2 * a2) == b2 % (2 * a2):
                    found = B
                    break
                if found is None:
                    found = B  # remember a first solution as a fallback
            if found is None:
                continue
            B = found
            C = (B * B - D) // (4 * a1 * a2)
            h = Form(a1 * a2, B, C)
            if h.discriminant() != D or not h.is_primitive():
                continue
            reduced, _ = h.reduce()
            return reduced
    raise ArithmeticError(
        "composition failed: no compatible pair of representatives found"
    )


# ---------------------------------------------------------------------------
# Group structure
# ---------------------------------------------------------------------------


def form_order(f: Form) -> int:
    """The order of the class of ``f`` in C(D) (smallest k > 0 with
    ``f^k`` properly equivalent to the principal form)."""
    D = f.discriminant()
    principal = Form.principal_form(D)
    identity, current = principal, f
    k = 1
    while True:
        if are_properly_equivalent(current, identity)[0]:
            return k
        current = compose(current, f)
        k += 1
        if k > class_number(D) + 1:
            raise ArithmeticError(f"order of {f} not found within h(D) steps")


def multiplication_table(D: int) -> Dict[Tuple[Form, Form], Form]:
    """The Cayley table of C(D): ``table[(f1, f2)] = f1 * f2`` for all
    reduced forms ``f1, f2`` of discriminant D."""
    forms = enumerate_reduced_forms(D)
    return {(f1, f2): compose(f1, f2) for f1 in forms for f2 in forms}


def group_structure(D: int) -> List[int]:
    """Invariant factors of the finite abelian group C(D).

    Returns the list ``[d1, d2, ...]`` with ``d1 | d2 | ...`` such that
    ``C(D) = Z/d1 Z x Z/d2 Z x ...``.  A single factor ``[h]`` means the
    group is cyclic of order h; several equal factors indicate an
    elementary abelian group.  ``[]`` for the trivial group.

    Method: compute the order of every element, then for each prime
    ``p | h`` use ``#{g : g^(p^j) = 1} = prod_i gcd(p^j, d_i)`` to read
    off the p-adic valuations of the invariant factors.
    """
    forms = enumerate_reduced_forms(D)
    h = len(forms)
    if h <= 1:
        return []
    principal = Form.principal_form(D)

    # order of every element
    order_counts: Dict[int, int] = {}
    for f in forms:
        current, k = f, 1
        while not are_properly_equivalent(current, principal)[0]:
            current = compose(current, f)
            k += 1
        order_counts[k] = order_counts.get(k, 0) + 1

    def count_dividing(m: int) -> int:
        """Number of elements g with g^m = 1, i.e. prod_i gcd(m, d_i)."""
        return sum(c for o, c in order_counts.items() if m % o == 0)

    # For each prime p | h:  v_p(count_dividing(p^j)) = sum_i min(j, v_p(d_i))
    # so  #{i : v_p(d_i) >= j} = S(j) - S(j-1)  and the number of invariant
    # factors with v_p(d_i) exactly j is (S(j)-S(j-1)) - (S(j+1)-S(j)).
    per_prime: Dict[int, List[int]] = {}
    for p, e in factor(h).items():
        S = [0]  # S[j] = v_p(count_dividing(p^j)) for j = 0..e
        for j in range(1, e + 1):
            c = count_dividing(p ** j)
            v = 0
            while c % p == 0:
                c //= p
                v += 1
            S.append(v)
        exps: List[int] = []
        for j in range(1, e + 1):
            n_ge_j = S[j] - S[j - 1]          # #{i : v_p(d_i) >= j}
            n_gt_j = S[j + 1] - S[j] if j + 1 <= e else 0
            exps.extend([j] * (n_ge_j - n_gt_j))  # exactly valuation j
        per_prime[p] = sorted(exps)

    # align the valuations: d_1 | d_2 | ... means each prime's exponents
    # appear in ascending order, padded with zeros on the left.
    k = max(len(v) for v in per_prime.values())
    invariant: List[int] = []
    for i in range(k):
        d = 1
        for p, exps in per_prime.items():
            offset = k - len(exps)
            e_i = exps[i - offset] if i >= offset else 0
            d *= p ** e_i
        invariant.append(d)
    return invariant


# ---------------------------------------------------------------------------
# Classification of primes (Cox, Chapter 3, Section 3.4-3.5)
# ---------------------------------------------------------------------------


def classify_prime(p: int, n: int) -> Dict[str, object]:
    """Classify a prime ``p`` with respect to ``x^2 + n y^2``.

    Let ``D = -4n``.  The Kronecker symbol ``(D/p)`` decides whether ``p``
    can be represented by *any* primitive form of discriminant D:

    * ``(D/p) = -1``:  p is inert; no form of discriminant D represents p;
    * ``(D/p) =  0``:  p is ramified (p divides D); representation must be
      checked directly;
    * ``(D/p) =  1``:  p is split; some form of discriminant D represents p
      properly.

    The returned dict reports the symbol, every reduced form of
    discriminant D that represents p (with a witness), whether the
    principal form ``(1, 0, n)`` represents p, and the class number h(D)
    (when h(D) = 1 a split prime is always represented by the principal
    form, i.e. ``p = x^2 + n y^2``).
    """
    from .number_theory import find_representation, is_prime, kronecker

    if not is_prime(p):
        raise ValueError(f"{p} is not prime")
    if n <= 0:
        raise ValueError(f"n must be positive (got {n})")
    D = -4 * n
    sym = kronecker(D, p)
    forms = enumerate_reduced_forms(D)
    principal = Form.principal_form(D)

    representing: List[Tuple[Form, Optional[Tuple[int, int]]]] = []
    for f in forms:
        xy = find_representation((f.a, f.b, f.c), p)
        if xy is not None:
            representing.append((f, xy))
    principal_w = find_representation((principal.a, principal.b, principal.c), p)
    principal_rep = principal_w is not None

    if sym == -1:
        summary = (
            f"({D}/{p}) = -1: p is inert; p is represented by no form of "
            f"discriminant {D}"
        )
    elif sym == 0:
        summary = f"({D}/{p}) = 0: p is ramified (p divides {D})"
    else:
        summary = f"({D}/{p}) = 1: p is split"
    if principal_rep:
        summary += f"; p = {principal.a}x^2 + {principal.b}xy + {principal.c}y^2 via {principal_w}"
    elif sym == 1:
        summary += (
            f"; p is NOT of the form x^2 + {n}y^2 (represented by other "
            f"form(s) of discriminant {D})"
        )
    return {
        "p": p,
        "n": n,
        "discriminant": D,
        "symbol": sym,
        "class_number": class_number(D),
        "representing_forms": representing,
        "principal_form": principal,
        "principal_witness": principal_w,
        "principal_form_represents_p": principal_rep,
        "summary": summary,
    }
