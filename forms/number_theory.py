"""Number-theoretic primitives used by the binary quadratic forms library.

Implements gcd/extended gcd, least common multiples, the Chinese remainder
theorem, Legendre/Jacobi/Kronecker symbols (from scratch, via the laws of
quadratic reciprocity), integer factorization, and small helpers for prime
representation problems.

Only the Python standard library is used.

References
----------
D. A. Cox, *Primes of the Form x^2 + n y^2*, Chapter 1.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Tuple

__all__ = [
    "gcd",
    "lcm",
    "extended_gcd",
    "modinv",
    "crt",
    "is_prime",
    "prime_divisors",
    "factor",
    "legendre",
    "jacobi",
    "kronecker",
    "reciprocity_steps",
    "sqrt_mod_prime",
    "solve_neg_n_mod_p",
    "find_representation",
]

# ---------------------------------------------------------------------------
# Basic arithmetic
# ---------------------------------------------------------------------------


def gcd(a: int, b: int) -> int:
    """Greatest common divisor (always non-negative)."""
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def lcm(a: int, b: int) -> int:
    """Least common multiple (``lcm(0, x) = 0``)."""
    if a == 0 or b == 0:
        return 0
    return abs(a // gcd(a, b) * b)


def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """Extended Euclidean algorithm.

    Returns ``(g, s, t)`` with ``g = gcd(a, b) = a*s + b*t`` and ``g >= 0``.
    """
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    if old_r < 0:
        old_r, old_s, old_t = -old_r, -old_s, -old_t
    return old_r, old_s, old_t


def modinv(a: int, m: int) -> int:
    """Inverse of ``a`` modulo ``m`` (requires ``gcd(a, m) = 1``, ``m >= 1``)."""
    if m < 1:
        raise ValueError("modulus must be >= 1")
    g, s, _ = extended_gcd(a % m, m)
    if g != 1:
        raise ValueError(f"{a} is not invertible modulo {m}")
    return s % m


def crt(residues: List[int], moduli: List[int]) -> Tuple[int, int]:
    """Chinese remainder theorem for pairwise coprime moduli.

    Returns ``(x, M)`` where ``M = prod(moduli)`` and ``x == residues[i]``
    modulo ``moduli[i]`` for every ``i``, with ``0 <= x < M``.
    Raises ``ValueError`` if the congruences are incompatible.
    """
    if len(residues) != len(moduli):
        raise ValueError("residues and moduli must have equal length")
    if not moduli:
        raise ValueError("at least one congruence is required")
    for m in moduli:
        if m < 1:
            raise ValueError("moduli must be positive")
    x, m = residues[0] % moduli[0], moduli[0]
    for r, mod in zip(residues[1:], moduli[1:]):
        g, s, _ = extended_gcd(m, mod)
        if (r - x) % g != 0:
            raise ValueError(f"no solution: x = {x} (mod {m}) and x = {r} (mod {mod})")
        lcm_m = lcm(m, mod)
        # x + m*t = r (mod mod)  =>  m*t = r - x (mod mod)
        t = ((r - x) // g * s) % (mod // g)
        x = (x + m * t) % lcm_m
        m = lcm_m
    return x, m


# ---------------------------------------------------------------------------
# Primality and factorization
# ---------------------------------------------------------------------------

_SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]


def is_prime(n: int) -> bool:
    """Deterministic primality test.

    Trial division by small primes, then Miller-Rabin with the known
    witness set {2, 3, 5, 7, 11, ..., 37} (deterministic for
    n < 3.3 * 10^24).
    """
    if n < 2:
        return False
    for p in _SMALL_PRIMES:
        if n == p:
            return True
        if n % p == 0:
            return False
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in _SMALL_PRIMES:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def factor(n: int) -> Dict[int, int]:
    """Prime factorization of ``n != 0`` as ``{prime: exponent}``.

    Trial division by small primes followed by Pollard rho (Brent's
    improvement).  ``factor(1)`` returns the empty dict.
    """
    if n == 0:
        raise ValueError("factor(0) is undefined")
    if n == 1:
        return {}
    n = abs(n)
    result: Dict[int, int] = {}
    for p in _SMALL_PRIMES:
        while n % p == 0:
            result[p] = result.get(p, 0) + 1
            n //= p
    if n == 1:
        return result
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            result[m] = result.get(m, 0) + 1
            continue
        d = _pollard_brent(m)
        stack.append(d)
        stack.append(m // d)
    return dict(sorted(result.items()))


def prime_divisors(n: int) -> List[int]:
    """Sorted list of the distinct prime divisors of ``n``."""
    return sorted(factor(n).keys())


def _pollard_brent(n: int) -> int:
    """Find a non-trivial factor of a composite ``n`` (Pollard rho, Brent)."""
    if n % 2 == 0:
        return 2
    rng = random.Random(12345)
    while True:
        y = rng.randrange(1, n)
        c = rng.randrange(1, n)
        m = 128
        g = q = 1
        r = 1
        x = ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = gcd(q, n)
                k += m
            r *= 2
        if g == n:  # backtrack one level
            g = 1
            y = ys
            while g == 1:
                y = (y * y + c) % n
                g = gcd(abs(x - y), n)
        if g != n:
            return g


# ---------------------------------------------------------------------------
# Quadratic residues: Legendre, Jacobi and Kronecker symbols
# ---------------------------------------------------------------------------


def _legendre_core(n: int, p: int, trace: Optional[List[str]]) -> int:
    """Legendre symbol (n/p) for an odd prime ``p >= 3``, from scratch.

    Strategy: strip powers of two using the supplementary law
    ``(2/p) = (-1)^((p^2-1)/8)``, then apply quadratic reciprocity
    ``(n/p) = (p/n) * (-1)^(((p-1)/2)((n-1)/2))`` repeatedly, exactly as in
    the Euclidean algorithm (the descent never needs Euler's criterion).
    """
    assert p >= 3 and p % 2 == 1 and is_prime(p), "p must be an odd prime"
    n %= p
    if trace is not None:
        trace.append(f"reduce numerator mod p: n = {n} (mod {p})")
    if n == 0:
        if trace is not None:
            trace.append(f"{p} divides the numerator, so the symbol is 0")
        return 0
    if n == 1:
        if trace is not None:
            trace.append("(1/p) = 1")
        return 1
    result = 1
    # Each round: strip powers of 2 from the numerator with the supplementary
    # law (2/p) = 1 if p = +-1 (mod 8), else -1; then swap via reciprocity
    # (n/p) = (p/n) up to the sign (-1)^(((p-1)/2)((n-1)/2)).  The swap may
    # produce an even numerator, so the stripping happens inside the loop.
    while True:
        if n == 0:  # can only happen when the inputs share a factor
            if trace is not None:
                trace.append("numerator reduces to 0, so the symbol is 0")
            return 0
        while n % 2 == 0:
            n //= 2
            if p % 8 in (3, 5):
                result = -result
                if trace is not None:
                    trace.append(f"(2/{p}) = -1 since p = {p % 8} (mod 8); strip a factor 2")
        if n == 1:
            break
        if n % 4 == 3 and p % 4 == 3:
            result = -result
            if trace is not None:
                trace.append(
                    f"quadratic reciprocity: n = p = 3 (mod 4), so ({n}/{p}) = -({p}/{n})"
                )
        else:
            side = "n" if n % 4 == 1 else "p"
            if trace is not None:
                trace.append(f"quadratic reciprocity: {side} = 1 (mod 4), so ({n}/{p}) = ({p}/{n})")
        n, p = p % n, n
    if trace is not None:
        trace.append(f"descent reaches numerator 1, so the accumulated value is {result}")
    return result


def legendre(n: int, p: int, trace: bool = False):
    """Legendre symbol (n/p): the quadratic character modulo an odd prime.

    Returns -1, 0 or 1.  With ``trace=True`` returns ``(value, steps)``
    where ``steps`` records the reciprocity argument line by line.
    """
    if p < 3 or not is_prime(p):
        raise ValueError("p must be an odd prime (use kronecker() for 2 and composites)")
    n %= p
    if trace:
        steps: List[str] = []
        val = _legendre_core(n, p, steps)
        return val, steps
    return _legendre_core(n, p, None)


def _jacobi_core(n: int, m: int, trace: Optional[List[str]]) -> int:
    """Jacobi symbol (n/m) for odd ``m > 0``, via reciprocity descent.

    Standard algorithm: in each round strip powers of two from the numerator
    using the supplementary law ``(2/m)``, then swap numerator and modulus
    with the reciprocity sign ``(-1)^(((n-1)/2)((m-1)/2))``.  The loop ends
    when the numerator is 1 (symbol = accumulated sign) or 0 (gcd != 1, so
    the symbol is 0).
    """
    assert m > 0 and m % 2 == 1
    if m == 1:
        if trace is not None:
            trace.append("modulus 1: every integer is congruent to 0, symbol = 1")
        return 1
    n %= m
    if n < 0:
        n += m
    if trace is not None:
        trace.append(f"reduce numerator mod m: n = {n} (mod {m})")
    result = 1
    while n != 0:
        # strip powers of two from the numerator: (2/m) = -1 iff m = 3,5 (mod 8)
        while n % 2 == 0:
            n //= 2
            if m % 8 in (3, 5):
                result = -result
                if trace is not None:
                    trace.append(f"(2/{m}) = -1 since m = {m % 8} (mod 8); strip a factor 2")
        if n == 1:
            break
        # reciprocity swap: (n/m) = +- (m/n)
        if n % 4 == 3 and m % 4 == 3:
            result = -result
            if trace is not None:
                trace.append(f"reciprocity: n = m = 3 (mod 4), so ({n}/{m}) = -({m}/{n})")
        else:
            if trace is not None:
                trace.append(f"reciprocity: ({n}/{m}) = ({m}/{n})")
        n, m = m % n, n
    if n == 0 and trace is not None:
        trace.append("numerator reduces to 0 (common factor), so the symbol is 0")
    return 0 if n == 0 else result


def jacobi(n: int, m: int, trace: bool = False):
    """Jacobi symbol (n/m) for odd positive modulus ``m``.

    Computed from scratch via multiplicativity in the numerator, the
    supplementary law for 2, and quadratic reciprocity.
    """
    if m <= 0 or m % 2 == 0:
        raise ValueError("Jacobi symbol requires an odd positive modulus")
    if trace:
        steps: List[str] = []
        val = _jacobi_core(n, m, steps)
        return val, steps
    return _jacobi_core(n, m, None)


def _kronecker_core(n: int, m: int, trace: Optional[List[str]]) -> int:
    """Kronecker symbol (n/m) for arbitrary integer ``m``."""
    if m == 0:
        val = 1 if n in (1, -1) else 0
        if trace is not None:
            trace.append(f"(n/0) is 1 iff n = +-1; here n = {n}, so value = {val}")
        return val
    if m == 1:
        return 1
    if m < 0:
        val = _kronecker_core(n, -m, trace)
        if n < 0:
            val = -val
        if trace is not None:
            trace.append(f"(n/{m}) = sign(n) * (n/{-m}) = {val}")
        return val
    if m == 2:
        if n % 2 == 0:
            val = 0
        else:
            val = {1: 1, 3: -1, 5: -1, 7: 1}[n % 8]
        if trace is not None:
            trace.append(f"(n/2): n = {n % 8} (mod 8), so the symbol is {val}")
        return val
    v2, odd = 0, m
    while odd % 2 == 0:
        odd //= 2
        v2 += 1
    result = 1
    if v2:
        two = _kronecker_core(n % 8, 2, None)
        if trace is not None:
            trace.append(f"factor out 2^{v2}: (n/2)^{v2} = {two}^{v2}")
        if two == 0:
            return 0
        if two == -1 and v2 % 2 == 1:
            result = -1
    if odd > 1:
        result *= _jacobi_core(n % odd, odd, trace)
    elif trace is not None:
        trace.append("odd part is 1, so nothing further contributes")
    return result


def kronecker(n: int, m: int, trace: bool = False):
    """Kronecker symbol (n/m) for any integer ``m``.

    Extends the Jacobi symbol to even and arbitrary modulus:

    * ``(n/0) = 1`` if ``n = +-1``, else ``0``;
    * ``(n/2) = 0`` if ``n`` even, ``1`` if ``n = 1 (mod 8)``,
      ``-1`` if ``n = -1 (mod 8)``;
    * ``(n/m)`` for ``m < 0`` uses ``(n/-1) = sign(n)``;
    * otherwise multiplicativity in ``m`` plus the Jacobi symbol on the
      odd part.

    With ``trace=True`` returns ``(value, steps)``.
    """
    if trace:
        steps: List[str] = []
        val = _kronecker_core(n, m, steps)
        return val, steps
    return _kronecker_core(n, m, None)


def reciprocity_steps(n: int, m: int) -> List[str]:
    """Step-by-step Jacobi reciprocity proof for ``(n/m)``, ``m`` odd positive."""
    value, steps = jacobi(n, m, trace=True)
    steps.append(f"result: ({n}/{m}) = {value}")
    return steps


# ---------------------------------------------------------------------------
# Prime representation helpers
# ---------------------------------------------------------------------------


def sqrt_mod_prime(a: int, p: int) -> Optional[int]:
    """A square root of ``a`` modulo the prime ``p`` (Tonelli-Shanks).

    Returns ``x`` with ``x^2 = a (mod p)``, or ``None`` if ``a`` is not a
    quadratic residue modulo ``p``.
    """
    if p == 2:
        return a % 2
    a %= p
    if a == 0:
        return 0
    if legendre(a, p) != 1:
        return None
    if p % 4 == 3:
        return pow(a, (p + 1) // 4, p)
    # Tonelli-Shanks
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while legendre(z, p) != -1:
        z += 1
    m, c = s, pow(z, q, p)
    t, r = pow(a, q, p), pow(a, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = t2 * t2 % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c = i, b * b % p
        t, r = t * c % p, r * b % p
    return r % p


def solve_neg_n_mod_p(n: int, p: int) -> Optional[int]:
    """Solve ``x^2 = -n (mod p)`` for a prime ``p``; ``None`` if unsolvable.

    Solvability means ``p`` splits in ``Q(sqrt(-n))``, i.e. ``p`` is
    represented by *some* form of discriminant ``-4n``.
    """
    return sqrt_mod_prime((-n) % p, p)


def find_representation(f_coeffs: Tuple[int, int, int], m: int, limit: int = 100000):
    """Search for ``(x, y)`` with ``f(x, y) = m``, where ``f = (a, b, c)``.

    For every ``y`` with ``|y| <= limit`` solves the resulting quadratic in
    ``x``; for positive definite forms this is exhaustive whenever ``m`` is
    within the search box.  Returns ``(x, y)`` or ``None``.
    """
    a, b, c = f_coeffs
    for y in range(-limit, limit + 1):
        if a == 0:
            # linear in x: (b*y) x + c*y^2 = m
            if b * y != 0:
                num = m - c * y * y
                if num % (b * y) == 0:
                    x = num // (b * y)
                    if abs(x) <= limit:
                        return (x, y)
            elif c * y * y == m:
                return (0, y)
            continue
        A, B, C = a, b * y, c * y * y - m
        disc = B * B - 4 * A * C
        if disc < 0:
            continue
        root = math.isqrt(disc)
        if root * root != disc:
            continue
        for x in ((-B + root) // (2 * A), (-B - root) // (2 * A)):
            if abs(x) <= limit and A * x * x + B * x + C == 0:
                return (x, y)
    return None