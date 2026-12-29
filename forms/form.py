"""Binary quadratic forms f(x, y) = a x^2 + b x y + c y^2 with a, b, c in Z.

This module provides the ``Form`` class, Gauss reduction for positive
definite forms (with a witnessing matrix in SL_2(Z)), proper and improper
equivalence tests, and the principal form of a discriminant.

Matrix convention
-----------------
A 2x2 integer matrix ``M = ((p, q), (r, s))`` acts on forms by substitution::

    (f . M)(x, y) = f(p x + q y, r x + s y)

so that ``(f . M1) . M2 = f . (M1 M2)`` (matrix product on the right).
Two forms are *properly equivalent* if f2 = f . M for some M in SL_2(Z)
(det M = 1), and *improperly equivalent* if det M = -1.

References
----------
D. A. Cox, *Primes of the Form x^2 + n y^2*, Chapter 1.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional, Tuple

from .number_theory import gcd

__all__ = [
    "Form",
    "principal_form",
    "mat_mult",
    "mat_det",
    "mat_inv",
    "are_properly_equivalent",
    "are_improperly_equivalent",
]

Matrix = Tuple[Tuple[int, int], Tuple[int, int]]


# ---------------------------------------------------------------------------
# 2x2 integer matrix helpers
# ---------------------------------------------------------------------------


def mat_mult(M: Matrix, N: Matrix) -> Matrix:
    """Product ``M @ N`` of two 2x2 integer matrices."""
    (p, q), (r, s) = M
    (u, v), (w, z) = N
    return ((p * u + q * w, p * v + q * z), (r * u + s * w, r * v + s * z))


def mat_det(M: Matrix) -> int:
    """Determinant of a 2x2 matrix."""
    (p, q), (r, s) = M
    return p * s - q * r


def mat_inv(M: Matrix) -> Matrix:
    """Inverse of ``M`` in GL_2(Q); for SL_2(Z) this is integral.

    ``M^{-1} = (1/det) * ((s, -q), (-r, p))``.
    """
    d = mat_det(M)
    if d not in (1, -1):
        raise ValueError(f"matrix has determinant {d}, not +-1")
    (p, q), (r, s) = M
    return ((s // d, -q // d), (-r // d, p // d))


# ---------------------------------------------------------------------------
# The Form class
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Form:
    """A binary quadratic form ``a x^2 + b x y + c y^2``.

    Instances are frozen dataclasses; the discriminant ``D = b^2 - 4ac``
    is validated on construction to be ``0`` or ``1`` modulo 4 (it always
    is for integer a, b, c, but the check documents the constraint used
    throughout the library).
    """

    a: int
    b: int
    c: int

    def __post_init__(self) -> None:
        if not all(isinstance(v, int) for v in (self.a, self.b, self.c)):
            raise TypeError("Form coefficients must be integers")
        D = self.discriminant()
        if D % 4 not in (0, 1):
            raise ValueError(f"invalid discriminant {D}: must be 0 or 1 mod 4")

    def discriminant(self) -> int:
        """The discriminant ``b^2 - 4ac``."""
        return self.b * self.b - 4 * self.a * self.c

    def __str__(self) -> str:
        return f"({self.a}, {self.b}, {self.c})"

    def __repr__(self) -> str:
        return f"Form({self.a}, {self.b}, {self.c})"

    # -- basic predicates -------------------------------------------------

    def is_primitive(self) -> bool:
        """True iff gcd(a, b, c) = 1."""
        return gcd(gcd(self.a, self.b), self.c) == 1

    def is_positive_definite(self) -> bool:
        """True iff a > 0 and D < 0."""
        return self.a > 0 and self.discriminant() < 0

    def is_reduced(self) -> bool:
        """True iff the form satisfies the reduction inequalities.

        A positive definite form ``(a, b, c)`` is *reduced* when
        ``|b| <= a <= c`` and ``b >= 0`` whenever ``|b| = a`` or ``a = c``.
        """
        a, b, c = self.a, self.b, self.c
        if a <= 0:
            return False
        if not (abs(b) <= a <= c):
            return False
        if (abs(b) == a or a == c) and b < 0:
            return False
        return True

    # -- evaluation and representation -------------------------------------

    def evaluate(self, x: int, y: int) -> int:
        """Value ``f(x, y) = a x^2 + b x y + c y^2``."""
        return self.a * x * x + self.b * x * y + self.c * y * y

    def represents(self, m: int, primitive: bool = False) -> bool:
        """Does f represent the integer m?

        If ``primitive`` is true, only representations with
        gcd(x, y) = 1 are considered.  For positive definite forms the
        search is exhaustive (|y| is bounded by ``4 a m / |D|``);
        otherwise a general search is used.
        """
        if self.is_positive_definite():
            D = self.discriminant()
            # f(x,y) = m with a > 0, D < 0  =>  |D| y^2 <= 4 a m
            if m < 0:
                return False
            limit = int(math.isqrt(4 * self.a * m // abs(D))) + 1
            for y in range(-limit, limit + 1):
                # solve a x^2 + (b y) x + (c y^2 - m) = 0 for x
                A, B = self.a, self.b * y
                C = self.c * y * y - m
                disc = B * B - 4 * A * C
                if disc < 0:
                    continue
                sq = math.isqrt(disc)
                if sq * sq != disc:
                    continue
                for x in ((-B + sq) // (2 * A), (-B - sq) // (2 * A)):
                    if self.evaluate(x, y) == m:
                        if not primitive or gcd(x, y) == 1:
                            return True
            return False
        # general (indefinite / degenerate) forms: bounded direct search
        for y in range(-100000, 100001):
            A, B, C = self.a, self.b * y, self.c * y * y - m
            if A == 0:
                # linear in x:  (b y) x + (c y^2 - m) = 0
                if B != 0:
                    if C % B == 0 and (x := C // -B) is not None:
                        if not primitive or gcd(x, y) == 1:
                            return True
                elif C == 0 and (not primitive or gcd(0, y) == 1):
                    return True
                continue
            disc = B * B - 4 * A * C
            if disc < 0:
                continue
            sq = math.isqrt(disc)
            if sq * sq != disc:
                continue
            for x in ((-B + sq) // (2 * A), (-B - sq) // (2 * A)):
                if self.evaluate(x, y) == m:
                    if not primitive or gcd(x, y) == 1:
                        return True
        return False

    # -- transformations ----------------------------------------------------

    def apply_transform(self, M: Matrix) -> "Form":
        """Substitute ``(x, y) -> (p x + q y, r x + s y)`` for M = ((p,q),(r,s)).

        Returns ``f(p x + q y, r x + s y)``.  Note that
        ``(f.apply_transform(M1)).apply_transform(M2) == f.apply_transform(M1 @ M2)``.
        """
        if len(M) != 2 or any(len(row) != 2 for row in M):
            raise ValueError("M must be a 2x2 matrix")
        (p, q), (r, s) = M
        a, b, c = self.a, self.b, self.c
        return Form(
            a * p * p + b * p * r + c * r * r,
            2 * a * p * q + b * (p * s + q * r) + 2 * c * r * s,
            a * q * q + b * q * s + c * s * s,
        )

    def opposite(self) -> "Form":
        """The opposite form ``(a, -b, c)`` (same discriminant)."""
        return Form(self.a, -self.b, self.c)

    # -- Gauss reduction ----------------------------------------------------

    def reduce(self, trace: bool = False):
        """Gauss reduction of a positive definite form.

        Returns ``(reduced_form, M)`` where ``M`` in SL_2(Z) witnesses
        ``self.apply_transform(M) == reduced_form``.  Raises ``ValueError``
        if the form is not positive definite.

        With ``trace=True`` a human-readable log of the shifts
        (x -> x + m y) and swaps ((x, y) -> (-y, x)) is printed.
        """
        if not self.is_positive_definite():
            raise ValueError(
                "reduction is only implemented for positive definite forms "
                f"(got a={self.a}, D={self.discriminant()})"
            )
        a, b, c = self.a, self.b, self.c
        M: Matrix = ((1, 0), (0, 1))
        steps: List[str] = []
        while True:
            if a > c:
                # swap (x, y) -> (-y, x):  (a, b, c) -> (c, -b, a)
                T: Matrix = ((0, -1), (1, 0))
                a, b, c = c, -b, a
                M = mat_mult(M, T)
                steps.append("swap (x, y) -> (-y, x):  (a, b, c) -> (c, -b, a)")
                continue
            # now a <= c; bring b into the interval (-a, a]
            if b > a or b <= -a:
                m = (a - b) // (2 * a)
                b_new = b + 2 * a * m
                c_new = a * m * m + b * m + c
                T = ((1, m), (0, 1))
                steps.append(
                    f"shift (x, y) -> (x + {m} y, y):  b: {b} -> {b_new}, c: {c} -> {c_new}"
                )
                b, c = b_new, c_new
                M = mat_mult(M, T)
                continue
            # now -a < b <= a <= c; fix the sign convention if a == c, b < 0
            if a == c and b < 0:
                T = ((0, -1), (1, 0))
                a, b, c = c, -b, a
                M = mat_mult(M, T)
                steps.append("swap (x, y) -> (-y, x) to fix b < 0 when a == c")
                continue
            break
        reduced = Form(a, b, c)
        if trace:
            print(f"reducing {self} (D = {self.discriminant()}):")
            for i, s in enumerate(steps, 1):
                print(f"  step {i}: {s}")
            print(f"  result: {reduced}, witness M = {M}")
        return reduced, M

    # -- equivalence ---------------------------------------------------------

    def _reduce_with_matrix(self) -> Tuple["Form", Matrix]:
        return self.reduce()

    @classmethod
    def principal_form(cls, D: int) -> "Form":
        """The principal form of discriminant D: (1, 0, -D/4) or (1, 1, (1-D)/4)."""
        return principal_form(D)


def principal_form(D: int) -> Form:
    """The principal form of discriminant D.

    ``D = 0 (mod 4)``:  ``x^2 + (D/4) y^2`` ... more precisely ``(1, 0, -D/4)``.
    ``D = 1 (mod 4)``:  ``(1, 1, (1 - D)/4)``.
    """
    if D % 4 == 0:
        return Form(1, 0, -D // 4)
    if D % 4 == 1:
        return Form(1, 1, (1 - D) // 4)
    raise ValueError(f"invalid discriminant {D}: must be 0 or 1 mod 4")


def are_properly_equivalent(f1: Form, f2: Form) -> Tuple[bool, Optional[Matrix]]:
    """Are f1 and f2 properly equivalent (related by M in SL_2(Z))?

    Both forms must have the same discriminant.  Returns ``(True, M)``
    with ``f1.apply_transform(M) == f2``, or ``(False, None)``.
    Only positive definite forms are supported.
    """
    if f1.discriminant() != f2.discriminant():
        return False, None
    if not f1.is_positive_definite() or not f2.is_positive_definite():
        raise NotImplementedError(
            "equivalence testing is only implemented for positive definite forms"
        )
    r1, M1 = f1.reduce()
    r2, M2 = f2.reduce()
    if r1 != r2:
        return False, None
    # f1 . M1 = r1 = r2 = f2 . M2  =>  f1 . (M1 M2^-1) = f2
    M = mat_mult(M1, mat_inv(M2))
    return True, M


def are_improperly_equivalent(f1: Form, f2: Form) -> Tuple[bool, Optional[Matrix]]:
    """Are f1 and f2 improperly equivalent (det M = -1)?

    Tests proper equivalence of f1 and the opposite of f2, and returns
    a witness M with determinant -1.
    """
    if f1.discriminant() != f2.discriminant():
        return False, None
    ok, M = are_properly_equivalent(f1, f2.opposite())
    if not ok:
        return False, None
    J: Matrix = ((1, 0), (0, -1))
    M = mat_mult(M, J)
    return True, M