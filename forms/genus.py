"""Genus theory for binary quadratic forms (Cox, *Primes of the Form
x^2 + n y^2*, Ch. 3, §6).

A *genus character* is a simple multiplicative symbol attached to a prime
discriminant dividing D:

  - the prime discriminant -4   gives delta(v) = (-1/v),  v mod 4;
  - the prime discriminant  8   gives epsilon(v) = (2/v), v mod 8;
  - the prime discriminant -8   gives delta(v)*epsilon(v), v mod 8;
  - an odd prime discriminant +/-p gives the Legendre symbol (v/p).

For a *fundamental* discriminant D the prime-discriminant factorization
D = (-4 or 8 or -8) * (+/-p_1) * ... * (+/-p_k) is unique, and the genus
characters are exactly the symbols attached to its prime-discriminant
factors.  For non-fundamental D (e.g. v_2(|D|) >= 4, or a repeated odd
factor) we fall back to the odd-prime characters (v/p) only, which are
still constant on proper equivalence classes.

The product of all genus characters evaluated at v (coprime to D) equals
the Kronecker symbol (D/v), so the number of genera is 2^(t-1), where t
is the number of distinct primes dividing D (fundamental D only).

Two forms are in the same genus iff all their genus characters agree;
the genera partition C(D) into equal-size cosets, and the principal
genus is the subgroup C(D)^2 of squares.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .class_group import compose, enumerate_reduced_forms
from .form import Form
from .number_theory import gcd, prime_divisors


@dataclass(frozen=True)
class GenusCharacter:
    """A genus character: +1 on residues in ``plus`` (mod ``modulus``), -1 elsewhere.

    ``plus`` contains only residues coprime to ``modulus``; values of a
    form coprime to D never hit the excluded residues.
    """

    name: str
    modulus: int
    plus: frozenset

    def value(self, v: int) -> int:
        """Evaluate the character at v (gcd(v, modulus) must be 1)."""
        if v % self.modulus == 0:
            raise ValueError(f"{self.name}: v={v} not coprime to modulus "
                             f"{self.modulus}")
        return 1 if v % self.modulus in self.plus else -1


def _two_part_character(D: int, v2: int, odd_primes: List[int]) -> Optional[GenusCharacter]:
    """Character attached to the 2-part of a *fundamental* discriminant.

    Returns None when D is not fundamental in its 2-part (v2 not in {2, 3},
    or the odd part is not squarefree), in which case no 2-character exists.
    """
    if v2 == 2:
        # 2-part = -4, char delta(v) = (-1/v): +1 iff v == 1 mod 4.
        return GenusCharacter("delta", 4, frozenset({1}))
    if v2 == 3:
        # 2-part is 8 or -8; which one is forced by the odd part:
        # sign(D) = sign(2-part) * (-1)^r, r = #{p == 3 mod 4, p odd}.
        r = sum(1 for p in odd_primes if p % 4 == 3)
        s2 = (1 if D > 0 else -1) * (-1) ** r
        if s2 > 0:
            # 2-part = 8, char epsilon(v) = (2/v): +1 iff v == +/-1 mod 8.
            return GenusCharacter("epsilon", 8, frozenset({1, 7}))
        # 2-part = -8, char delta(v)*epsilon(v) = (-2/v): +1 iff
        # v == 1 or 3 mod 8.
        return GenusCharacter("delta*epsilon", 8, frozenset({1, 3}))
    return None


def _odd_part_squarefree(odd_m: int) -> bool:
    m = odd_m
    for p in prime_divisors(m):
        if m % (p * p) == 0:
            return False
    return True


def is_fundamental(D: int) -> bool:
    """True iff D is a fundamental discriminant.

    D is fundamental iff it equals the product of its prime-discriminant
    factors: D = 4k with k odd and squarefree, k = 2,3 mod 4 ... equivalently
    the 2-part is -4, 8 or -8 and the odd part is squarefree with the
    matching sign.
    """
    if D % 4 != 0 and D % 4 != 1:
        return False
    m = abs(D)
    v2 = 0
    while m % 2 == 0:
        m //= 2
        v2 += 1
    odd_primes = prime_divisors(m)
    if v2 == 1 or v2 >= 4:
        return False
    if not _odd_part_squarefree(m):
        return False
    if v2 == 0:
        return True  # D odd, squarefree: always fundamental
    if v2 == 2:
        # D = 4 * (odd squarefree m); fundamental iff m = -1 mod 4 ... i.e.
        # the prime-disc product (-4)*prod(+/-p) equals D.
        prod = -4
        for p in odd_primes:
            prod *= p if p % 4 == 1 else -p
        return prod == D
    # v2 == 3: D = 8 * m or -8 * m with m odd squarefree; the sign of the
    # 2-part is forced, so this is always fundamental.
    return True


def genus_characters(D: int) -> List[GenusCharacter]:
    """The genus characters of discriminant D.

    Fundamental D: one character per prime-discriminant factor
    (-4, 8, -8, +/-p).  Non-fundamental D: only the odd-prime characters
    (v/p) for odd p | D (no 2-character).
    """
    if D == 0 or D % 4 not in (0, 1):
        raise ValueError(f"D={D} is not a discriminant (need D = 0,1 mod 4)")
    m = abs(D)
    v2 = 0
    while m % 2 == 0:
        m //= 2
        v2 += 1
    odd_primes = sorted(prime_divisors(m))

    chars: List[GenusCharacter] = []
    if is_fundamental(D):
        two = _two_part_character(D, v2, odd_primes)
        if two is not None:
            chars.append(two)
    for p in odd_primes:
        plus = frozenset(pow(r, 2, p) for r in range(1, (p + 1) // 2))
        chars.append(GenusCharacter(f"({p})", p, plus))
    return chars


def values_coprime_to_D(f: Form, limit: int) -> List[int]:
    """All values 0 < v <= limit of f with gcd(v, D) = 1, sorted.

    Only positive definite forms are supported (genus theory here).
    """
    if not f.is_positive_definite():
        raise ValueError("genus theory in this library requires positive "
                         "definite forms")
    D = f.discriminant()
    out = set()
    # f(x,y) >= min(a,c) * (x^2+y^2) up to constants; a safe bound:
    lim = int((limit / max(f.a, f.c)) ** 0.5) + 2
    for x in range(-lim, lim + 1):
        for y in range(-lim, lim + 1):
            v = f.evaluate(x, y)
            if 0 < v <= limit and gcd(v, D) == 1:
                out.add(v)
    return sorted(out)


def genus_signature(f: Form, limit: int = 1000) -> Tuple[int, ...]:
    """Tuple of genus-character values (+/-1) on the values of f.

    The characters are constant on proper equivalence classes, so any
    single coprime value per character would do; ``limit`` only needs to
    be large enough to find coprime values of f.
    """
    D = f.discriminant()
    chars = genus_characters(D)
    if not chars:
        return ()
    vals = values_coprime_to_D(f, limit)
    if not vals:
        raise ValueError(f"no values of {f} coprime to D={D} up to {limit}; "
                         f"raise limit")
    sig = []
    for ch in chars:
        s = {ch.value(v) for v in vals}
        if len(s) != 1:
            raise ValueError(f"character {ch.name} is not constant on the "
                             f"values of {f} (D={D}); got {sorted(s)}")
        sig.append(s.pop())
    return tuple(sig)


@dataclass(frozen=True)
class Genus:
    """A genus of discriminant D: a signature plus the forms realizing it."""

    D: int
    signature: Tuple[int, ...]
    forms: Tuple[Form, ...]

    def __str__(self) -> str:
        chars = ", ".join(f"{c.name}={s:+d}"
                          for c, s in zip(genus_characters(self.D), self.signature))
        forms = ", ".join(str(f) for f in self.forms)
        return f"genus [{chars}] of D={self.D}: {forms}"

    def contains(self, f: Form) -> bool:
        return f in self.forms


def genera(D: int, limit: int = 1000) -> List[Genus]:
    """All genera of discriminant D, sorted by signature.

    Each genus is the set of reduced (primitive) forms sharing a genus
    signature.  Genera are equal-size cosets of the principal genus.
    """
    forms = enumerate_reduced_forms(D)
    if not forms:
        raise ValueError(f"no primitive reduced forms of discriminant {D}")
    by_sig: Dict[Tuple[int, ...], List[Form]] = {}
    for f in forms:
        by_sig.setdefault(genus_signature(f, limit), []).append(f)
    return [Genus(D, sig, tuple(sorted(fs, key=lambda g: (g.a, g.b))))
            for sig, fs in sorted(by_sig.items())]


def principal_genus(D: int, limit: int = 1000) -> Genus:
    """The genus containing the principal form of discriminant D.

    This is the subgroup C(D)^2 of squares in the class group.
    """
    principal = Form.principal_form(D)
    sig = genus_signature(principal, limit)
    for g in genera(D, limit):
        if g.signature == sig:
            return g
    raise RuntimeError(f"principal form {principal} not found among genera "
                       f"of D={D}")  # pragma: no cover


def principal_genus_is_squares(D: int, limit: int = 1000) -> bool:
    """Check that the principal genus equals the set of squares C(D)^2."""
    g = principal_genus(D, limit)
    squares = set()
    for f in enumerate_reduced_forms(D):
        squares.add(compose(f, f))
    return squares == set(g.forms)


def genus_congruences(genus: Genus, limit: int = 10000) -> Tuple[int, List[int]]:
    """Congruence conditions satisfied by the values of a genus.

    Returns ``(modulus, residues)``: every value v of any form in the genus
    with gcd(v, D) = 1 satisfies v = r (mod modulus) for some r in
    ``residues``.  The modulus is the product of the character moduli
    (= |D| for fundamental D, the odd part of |D| otherwise); distinct
    genera give disjoint residue sets.
    """
    D = genus.D
    chars = genus_characters(D)
    modulus = 1
    for ch in chars:
        modulus *= ch.modulus
    residues = set()
    for f in genus.forms:
        for v in values_coprime_to_D(f, limit):
            residues.add(v % modulus)
    return modulus, sorted(residues)