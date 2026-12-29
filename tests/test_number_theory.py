"""Tests for forms.number_theory (Legendre/Jacobi/Kronecker symbols etc.)."""
import pytest

from forms.number_theory import (crt, extended_gcd, factor, find_representation,
                                 is_prime, jacobi, kronecker, lcm, legendre,
                                 modinv, prime_divisors, reciprocity_steps,
                                 gcd, solve_neg_n_mod_p, sqrt_mod_prime)


# -- elementary arithmetic ---------------------------------------------------

class TestElementary:
    def test_gcd(self):
        assert gcd(12, 18) == 6
        assert gcd(7, 13) == 1
        assert gcd(0, 5) == 5
        assert gcd(12, 0) == 12

    def test_lcm(self):
        assert lcm(4, 6) == 12
        assert lcm(7, 13) == 91

    def test_extended_gcd(self):
        g, x, y = extended_gcd(12, 18)
        assert g == 6
        assert 12 * x + 18 * y == 6

    def test_modinv(self):
        assert modinv(3, 7) == 5
        assert modinv(5, 13) == 8
        with pytest.raises(ValueError):
            modinv(2, 4)

    def test_crt(self):
        x, m = crt([3, 2, 3], [5, 7, 9])
        assert m == 315
        assert x % 5 == 3
        assert x % 7 == 2
        assert x % 9 == 3
        assert x == 93  # smallest positive solution

    def test_is_prime(self):
        for p in (2, 3, 5, 7, 11, 13, 97, 104729):
            assert is_prime(p), p
        for n in (0, 1, 4, 9, 15, 100, 561, 1000):
            assert not is_prime(n), n

    def test_factor(self):
        assert factor(2024) == {2: 3, 11: 1, 23: 1}
        assert factor(60) == {2: 2, 3: 1, 5: 1}
        assert factor(97) == {97: 1}

    def test_prime_divisors(self):
        assert prime_divisors(60) == [2, 3, 5]
        assert prime_divisors(97) == [97]


# -- Legendre symbol ----------------------------------------------------------

class TestLegendre:
    def test_basic_values(self):
        assert legendre(1, 5) == 1
        assert legendre(4, 5) == 1
        assert legendre(2, 5) == -1
        assert legendre(3, 5) == -1
        assert legendre(2, 7) == 1   # 3^2 = 2 mod 7
        assert legendre(3, 7) == -1  # squares mod 7 are {1, 2, 4}

    def test_zero_and_multiples(self):
        assert legendre(0, 5) == 0
        assert legendre(10, 5) == 0

    def test_negative_numerator(self):
        # (-1/5) = 1 since 5 = 1 mod 4;  (-1/3) = -1
        assert legendre(-1, 5) == 1
        assert legendre(-1, 3) == -1

    def test_invalid_modulus(self):
        with pytest.raises(ValueError):
            legendre(1, 4)   # not prime
        with pytest.raises(ValueError):
            legendre(1, 2)   # not odd


# -- Jacobi symbol -----------------------------------------------------------

class TestJacobi:
    def test_basic_values(self):
        assert jacobi(5, 13) == -1
        assert jacobi(5, 9) == 1    # (5/3)^2 = (2/3)^2 = 1
        assert jacobi(1, 9) == 1
        assert jacobi(0, 13) == 0
        assert jacobi(13, 13) == 0
        assert jacobi(-1, 13) == 1  # 13 = 1 mod 4
        # classic: (2/15) = (2/3)(2/5) = (-1)(-1) = +1 although 2 is not
        # a square modulo 15 (the Jacobi symbol is not the same as a QR test)
        assert jacobi(2, 15) == 1

    def test_even_modulus_rejected(self):
        with pytest.raises(ValueError):
            jacobi(5, 12)

    def test_trace(self):
        val, steps = jacobi(5, 13, trace=True)
        assert val == -1
        assert len(steps) == 4
        assert all(isinstance(s, str) for s in steps)


# -- Kronecker symbol --------------------------------------------------------

class TestKronecker:
    def test_edge_cases(self):
        assert kronecker(1, 0) == 1
        assert kronecker(-1, 0) == 1
        assert kronecker(0, 0) == 0
        assert kronecker(-4, 1) == 1
        assert kronecker(5, 1) == 1

    def test_negative_denominator(self):
        assert kronecker(-3, 7) == 1   # -3 = 4 mod 7, 4 is a square
        assert kronecker(3, -7) == -1  # 3 is not a square mod 7

    def test_matches_legendre_for_odd_prime(self):
        for n in (-20, -4, 3, 7, 13):
            for p in (3, 5, 7, 11, 13):
                if n % p:
                    assert kronecker(n, p) == legendre(n, p), (n, p)

    def test_discriminant_minus_20(self):
        # values confirmed by classify_prime / Cox Chapter 1 examples
        assert kronecker(-20, 29) == 1
        assert kronecker(-20, 43) == 1
        assert kronecker(-20, 23) == 1
        assert kronecker(-20, 2) == 0
        assert kronecker(-20, 5) == 0


# -- reciprocity trace -------------------------------------------------------

class TestReciprocitySteps:
    def test_steps_for_minus_one_mod_13(self):
        steps = reciprocity_steps(-1, 13)
        assert len(steps) == 5
        assert steps[0] == "reduce numerator mod m: n = 12 (mod 13)"
        assert steps[-1] == "result: (-1/13) = 1"

    def test_trace_flag_agrees(self):
        val, steps = legendre(2, 7, trace=True)
        assert val == 1
        assert len(steps) == 2


# -- square roots and representation -----------------------------------------

class TestSquareRoots:
    def test_sqrt_mod_prime(self):
        assert sqrt_mod_prime(10, 41) == 16   # 16^2 = 256 = 10 mod 41
        assert sqrt_mod_prime(3, 7) is None   # 3 is not a square mod 7
        r = sqrt_mod_prime(1, 13)
        assert r is not None and r * r % 13 == 1

    def test_solve_neg_n_mod_p(self):
        assert solve_neg_n_mod_p(5, 29) == 16   # 16^2 = 256 = -5 mod 29
        assert solve_neg_n_mod_p(5, 23) == 8    # 8^2 = 64 = -5 mod 23
        assert solve_neg_n_mod_p(5, 11) is None  # -5 = 6 mod 11 is not a square
        assert solve_neg_n_mod_p(3, 5) is None

    def test_find_representation(self):
        w = find_representation((2, 2, 3), 43, limit=100)
        assert w == (5, -1)
        x, y = w
        assert 2 * x * x + 2 * x * y + 3 * y * y == 43
        assert find_representation((1, 0, 1), 4, limit=10) == (0, -2)
        assert find_representation((1, 1, 6), 43, limit=100) is None