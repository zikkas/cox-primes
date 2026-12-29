"""Tests for forms.form: reduction, equivalence, transformations."""
import random

import pytest

from forms.form import (Form, are_improperly_equivalent,
                        are_properly_equivalent, mat_det, mat_inv, mat_mult,
                        principal_form)


# -- matrices -----------------------------------------------------------------

class TestMatrices:
    def test_mat_mult(self):
        assert mat_mult(((1, 1), (0, 1)), ((1, -1), (0, 1))) == ((1, 0), (0, 1))
        assert mat_mult(((0, -1), (1, 0)), ((0, -1), (1, 0))) == ((-1, 0), (0, -1))

    def test_mat_det(self):
        assert mat_det(((1, -1), (0, 1))) == 1
        assert mat_det(((1, 0), (0, -1))) == -1

    def test_mat_inv(self):
        assert mat_inv(((1, 1), (0, 1))) == ((1, -1), (0, 1))
        assert mat_inv(((0, -1), (1, 0))) == ((0, 1), (-1, 0))
        M = ((2, 1), (1, 1))  # det 1
        assert mat_det(mat_inv(M)) == 1
        assert mat_mult(M, mat_inv(M)) == ((1, 0), (0, 1))


# -- construction and basic predicates -----------------------------------------

class TestFormBasics:
    def test_discriminant(self):
        assert Form(1, 1, 1).discriminant() == -3
        assert Form(2, 2, 3).discriminant() == -20
        assert Form(1, 0, -1).discriminant() == 4

    def test_non_integer_coefficients_rejected(self):
        with pytest.raises(TypeError):
            Form(1.5, 0, 1)

    def test_is_primitive(self):
        assert Form(2, 2, 3).is_primitive()
        assert not Form(2, 2, 2).is_primitive()
        assert not Form(2, 4, 6).is_primitive()

    def test_is_positive_definite(self):
        assert Form(1, 1, 1).is_positive_definite()
        assert not Form(1, 0, -1).is_positive_definite()  # D > 0
        assert not Form(1, 0, 0).is_positive_definite()   # D = 0
        assert not Form(-1, 0, 1).is_positive_definite()  # a < 0

    def test_is_reduced(self):
        assert Form(1, 1, 1).is_reduced()
        assert Form(2, 2, 3).is_reduced()    # |b| = a, b >= 0
        assert not Form(2, -2, 3).is_reduced()  # |b| = a but b < 0
        assert Form(1, -1, 1).is_reduced() is False  # a = c, b < 0
        assert Form(3, 0, 7).is_reduced()    # D = -84
        assert not Form(3, 4, 3).is_reduced()  # |b| > a
        assert not Form(5, 0, 3).is_reduced()  # a > c

    def test_evaluate(self):
        f = Form(2, 3, 5)
        assert f.evaluate(1, 1) == 10
        assert f.evaluate(0, 2) == 20
        assert f.evaluate(-2, 3) == 2 * 4 + 3 * (-2) * 3 + 5 * 9

    def test_apply_transform(self):
        f = Form(2, 2, 3)
        # M = [[1,-1],[0,1]]:  f(x - y, y)
        assert f.apply_transform(((1, -1), (0, 1))) == Form(2, -2, 3)
        assert f.apply_transform(((1, 0), (0, 1))) == f
        # swap (x, y) -> (-y, x):  (a, b, c) -> (c, -b, a)
        assert f.apply_transform(((0, -1), (1, 0))) == Form(3, -2, 2)

    def test_opposite(self):
        f = Form(2, 3, 5)
        assert f.opposite() == Form(2, -3, 5)
        assert f.opposite().discriminant() == f.discriminant()
        assert f.opposite().opposite() == f

    def test_principal_form(self):
        # D = 0 or 3 mod 4 -> (1, 0, -D/4) or (1, 1, (1-D)/4)
        assert principal_form(-4) == Form(1, 0, 1)
        assert principal_form(-20) == Form(1, 0, 5)
        assert principal_form(-84) == Form(1, 0, 21)
        assert principal_form(-3) == Form(1, 1, 1)
        assert principal_form(-7) == Form(1, 1, 2)
        assert principal_form(-23) == Form(1, 1, 6)
        for D in (-4, -3, -7, -8, -20, -23, -24, -40, -56, -84):
            pf = principal_form(D)
            assert pf.discriminant() == D
            if D % 4 == 0:
                assert pf == Form(1, 0, -D // 4)
            else:
                assert pf == Form(1, 1, (1 - D) // 4)


# -- representation -----------------------------------------------------------

class TestRepresents:
    def test_represents(self):
        f = Form(2, 2, 3)
        assert f.represents(43)      # 2*25 + 2*5*(-1) + 3 = 43
        assert f.represents(2)       # (1, 0)
        # 2x^2 + 2xy + 3y^2 = x^2 + (x+y)^2 + 2y^2, so 1 is never a value
        assert not f.represents(1)
        g = Form(1, 1, 6)
        assert not g.represents(43)
        assert not g.represents(2)
        assert g.represents(1)

    def test_represented_primes_of_x2_plus_5y2(self):
        # Cox: p = x^2 + 5y^2 exactly for p = 5 or p = 1, 9 (mod 20)
        f = Form(1, 0, 5)
        expected = {5, 29, 41, 61, 89}
        for p in range(2, 101):
            if any(p % d == 0 for d in range(2, int(p ** 0.5) + 1)):
                continue  # primes only
            assert f.represents(p) == (p in expected), p
        # composites may also be represented: 9 = 2^2 + 5, 49 = 2^2 + 5*3^2
        assert f.represents(9)
        assert f.represents(49)
        assert not f.represents(2)
        assert not f.represents(3)

    def test_primitive_flag(self):
        f = Form(1, 0, 1)
        assert f.represents(4)             # (0, -2)
        assert not f.represents(4, primitive=True)  # gcd(0, 2) = 2
        assert f.represents(1, primitive=True)


# -- Gauss reduction ------------------------------------------------------------

class TestReduction:
    def test_reduce_known_forms(self):
        cases = [
            ((3, -3, 1), (1, 1, 1)),   # D = -3
            ((2, -2, 3), (2, 2, 3)),   # D = -20
            ((2, -1, 2), (2, 1, 2)),   # D = -7
            ((9, 8, 2), (1, 0, 2)),    # D = -8
            ((5, 4, 5), (5, 4, 5)),    # already reduced, D = -84
        ]
        for (a, b, c), expected in cases:
            f = Form(a, b, c)
            r, M = f.reduce()
            assert r == Form(*expected)
            assert r.is_reduced()
            assert mat_det(M) == 1
            assert f.apply_transform(M) == r

    def test_reduce_trace_prints(self, capsys):
        Form(3, -3, 1).reduce(trace=True)
        out = capsys.readouterr().out
        assert "swap" in out
        assert "shift" in out

    def test_reduce_non_positive_definite_raises(self):
        with pytest.raises(ValueError):
            Form(1, 0, -1).reduce()
        with pytest.raises(ValueError):
            Form(1, 0, 0).reduce()

    def test_reduce_random_forms_witness_valid(self):
        """Random positive definite forms reduce with a valid SL_2 witness."""
        random.seed(20261228)
        checked = 0
        for _ in range(200):
            a = random.randint(1, 120)
            b = random.randint(-200, 200)
            c = random.randint(a, 300)
            f = Form(a, b, c)
            if not f.is_positive_definite():
                continue
            r, M = f.reduce()
            assert r.is_reduced(), f
            assert mat_det(M) == 1
            assert f.apply_transform(M) == r, (f, M, r)
            checked += 1
        assert checked >= 100

    def test_reduce_idempotent(self):
        f = Form(11, 19, 13)  # D = 361 - 572 = -211
        if not f.is_positive_definite():
            pytest.skip("not positive definite")
        r1, M1 = f.reduce()
        r2, M2 = r1.reduce()
        assert r1 == r2  # reduced forms reduce to themselves
        assert mat_det(M2) == 1


# -- equivalence ---------------------------------------------------------------

class TestEquivalence:
    def test_proper_equivalent_witness(self):
        f1, f2 = Form(2, 2, 3), Form(2, -2, 3)
        ok, M = are_properly_equivalent(f1, f2)
        assert ok
        assert mat_det(M) == 1
        assert f1.apply_transform(M) == f2

    def test_proper_equivalence_is_an_equivalence_relation(self):
        f = Form(3, -3, 1)
        r, _ = f.reduce()
        ok, M = are_properly_equivalent(f, r)
        assert ok and mat_det(M) == 1
        # transitivity: reduce of the reduce is the same class
        ok2, M2 = are_properly_equivalent(r, Form(1, 1, 1))
        assert ok2
        ok3, M3 = are_properly_equivalent(f, Form(1, 1, 1))
        assert ok3
        assert mat_det(mat_mult(M, M2)) == 1

    def test_not_properly_equivalent(self):
        # both reduced, distinct classes of D = -23
        ok, M = are_properly_equivalent(Form(1, 1, 6), Form(2, 1, 3))
        assert not ok
        assert M is None

    def test_different_discriminant_not_equivalent(self):
        ok, _ = are_properly_equivalent(Form(1, 1, 6), Form(1, 0, 5))
        assert not ok
        ok, _ = are_properly_equivalent(Form(1, 1, 1), Form(1, 0, 2))
        assert not ok

    def test_improper_equivalence(self):
        f1, f2 = Form(2, 2, 3), Form(2, -2, 3)
        ok, M = are_improperly_equivalent(f1, f2)
        assert ok
        assert mat_det(M) == -1
        assert f1.apply_transform(M) == f2

    def test_principal_form_improperly_equivalent_to_itself(self):
        f = Form(1, 0, 5)
        ok, M = are_improperly_equivalent(f, f)
        assert ok and mat_det(M) == -1

    def test_proper_equivalence_of_swapped_principal(self):
        f1, f2 = Form(1, 0, 5), Form(5, 0, 1)
        ok, M = are_properly_equivalent(f1, f2)
        assert ok
        assert mat_det(M) == 1
        assert f1.apply_transform(M) == f2