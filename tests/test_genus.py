"""Tests for genus theory of C(D) (Cox, Chapter 3, sections 6-7)."""

import pytest

from forms.class_group import enumerate_reduced_forms
from forms.form import Form
from forms.genus import (Genus, GenusCharacter, genera, genus_characters,
                         genus_congruences, genus_signature, is_fundamental,
                         principal_genus, principal_genus_is_squares,
                         values_coprime_to_D)


def tup(f: Form):
    return (f.a, f.b, f.c)


def sigs(D: int):
    return [g.signature for g in genera(D)]


def sizes(D: int):
    return [len(g.forms) for g in genera(D)]


# --------------------------------------------------------------------------
# is_fundamental
# --------------------------------------------------------------------------

@pytest.mark.parametrize("D", [-4, -3, -7, -8, 5, 8, -20, -23, -24, -40,
                               -56, -84, -104, -120, -132, -136, -168, 88])
def test_fundamental_discriminants(D):
    assert is_fundamental(D) is True


@pytest.mark.parametrize("D", [-12, -16, -28, -32, -44, -48, -60, -80])
def test_non_fundamental_discriminants(D):
    assert is_fundamental(D) is False


# --------------------------------------------------------------------------
# genus characters
# --------------------------------------------------------------------------

def test_characters_minus20():
    # D = -20 = (-4) * 5: characters delta = (-1/.) and (5/.)
    chars = genus_characters(-20)
    assert [(c.name, c.modulus) for c in chars] == [("delta", 4), ("(5)", 5)]
    assert chars[0].plus == frozenset({1})
    assert chars[1].plus == frozenset({1, 4})


def test_characters_minus24():
    # D = -24, |D| = 2^3 * 3: v2 = 3, r = #{3 mod 4 primes} = 1, so
    # s2 = sign(D) * (-1)^r = +1: 2-part is +8 -> character epsilon = (2/.).
    chars = genus_characters(-24)
    assert [(c.name, c.modulus) for c in chars] == [("epsilon", 8), ("(3)", 3)]
    assert chars[0].plus == frozenset({1, 7})
    assert chars[1].plus == frozenset({1})


def test_characters_minus40():
    # D = -40 = (-8) * 5: r = 0 (5 == 1 mod 4), s2 = -1 -> 2-part = -8,
    # character delta*epsilon = (-2/.), +1 on {1, 3} mod 8.
    chars = genus_characters(-40)
    assert [(c.name, c.modulus) for c in chars] == \
        [("delta*epsilon", 8), ("(5)", 5)]
    assert chars[0].plus == frozenset({1, 3})


def test_characters_minus8():
    # 2-part only: no odd primes, one character delta*epsilon.
    chars = genus_characters(-8)
    assert [c.name for c in chars] == ["delta*epsilon"]
    assert chars[0].plus == frozenset({1, 3})


def test_characters_minus56():
    chars = genus_characters(-56)
    assert [(c.name, c.modulus) for c in chars] == [("epsilon", 8), ("(7)", 7)]
    assert chars[0].plus == frozenset({1, 7})
    assert chars[1].plus == frozenset({1, 2, 4})


def test_characters_minus104():
    chars = genus_characters(-104)
    assert [(c.name, c.modulus) for c in chars] == \
        [("delta*epsilon", 8), ("(13)", 13)]
    assert chars[1].plus == frozenset({1, 3, 4, 9, 10, 12})


def test_characters_minus132():
    # D = -132 = (-4) * 3 * 11: three characters.
    chars = genus_characters(-132)
    assert [(c.name, c.modulus) for c in chars] == \
        [("delta", 4), ("(3)", 3), ("(11)", 11)]
    assert chars[2].plus == frozenset({1, 3, 4, 5, 9})


def test_characters_minus136():
    chars = genus_characters(-136)
    assert [(c.name, c.modulus) for c in chars] == \
        [("delta*epsilon", 8), ("(17)", 17)]
    assert chars[1].plus == frozenset({1, 2, 4, 8, 9, 13, 15, 16})


def test_characters_non_fundamental():
    # D = -12 = -4 * 3 is not fundamental: no 2-character, only (3).
    assert [c.name for c in genus_characters(-12)] == ["(3)"]
    # D = -16: no odd primes and no valid 2-character: no characters at all.
    assert genus_characters(-16) == []


def test_characters_invalid_discriminant():
    with pytest.raises(ValueError):
        genus_characters(2)


def test_genus_character_value():
    ch = GenusCharacter("(5)", 5, frozenset({1, 4}))
    assert ch.value(1) == 1
    assert ch.value(2) == -1
    assert ch.value(3) == -1
    assert ch.value(4) == 1
    with pytest.raises(ValueError):
        ch.value(5)
    with pytest.raises(ValueError):
        ch.value(10)


# --------------------------------------------------------------------------
# values and signatures
# --------------------------------------------------------------------------

def test_values_coprime_to_D():
    assert values_coprime_to_D(Form(1, 1, 6), 50) == \
        [1, 4, 6, 8, 9, 12, 16, 18, 24, 26, 27, 32, 39, 48]


def test_values_require_positive_definite():
    with pytest.raises(ValueError):
        values_coprime_to_D(Form(-1, 0, -5), 50)


def test_genus_signature_minus20():
    # x^2 + 5y^2 represents 1, 9 mod 20; 2x^2 + 2xy + 3y^2 represents 3, 7.
    assert genus_signature(Form(1, 0, 5)) == (1, 1)
    assert genus_signature(Form(2, 2, 3)) == (-1, -1)


def test_genus_signature_minus23():
    # only one character (23/.), one genus, everything coprime is +1
    # because (v/23) is constant on values of the single class... it is (1,)
    assert genus_signature(Form(1, 1, 6)) == (1,)


def test_genus_signature_minus56():
    assert genus_signature(Form(2, 0, 7)) == (1, 1)
    assert genus_signature(Form(3, -2, 5)) == (-1, -1)
    assert genus_signature(Form(3, 2, 5)) == (-1, -1)


def test_genus_signature_no_characters():
    # D = -16 has no genus characters: empty signature.
    assert genus_signature(Form(1, 0, 4)) == ()


def test_signature_constant_on_equivalent_forms():
    # properly equivalent forms share their genus signature, reduced or not
    f = Form(2, 2, 3)
    g = f.apply_transform(((1, 1), (0, 1)))  # f(x+y, y) = (2, 6, 7)
    assert g.discriminant() == -20
    assert genus_signature(g) == genus_signature(f) == (-1, -1)


# --------------------------------------------------------------------------
# genera
# --------------------------------------------------------------------------

@pytest.mark.parametrize("D", [-4, -7, -8, -12, -16, -28])
def test_single_genus(D):
    gs = genera(D)
    assert len(gs) == 1
    assert len(gs[0].forms) == 1


def test_genera_minus15():
    assert sizes(-15) == [1, 1]
    assert sigs(-15) == [(-1, -1), (1, 1)]


def test_genera_minus20():
    # Cox's classic: two genera of size one
    assert sizes(-20) == [1, 1]
    assert sigs(-20) == [(-1, -1), (1, 1)]


def test_genera_minus24():
    assert sizes(-24) == [1, 1]
    assert sigs(-24) == [(-1, -1), (1, 1)]


def test_genera_minus40():
    assert sizes(-40) == [1, 1]
    assert sigs(-40) == [(-1, -1), (1, 1)]


def test_genera_minus56():
    # 2 genera of size 2 (Cox's Z/4Z example)
    assert sizes(-56) == [2, 2]
    assert sigs(-56) == [(-1, -1), (1, 1)]


def test_genera_minus84():
    # 4 genera of size 1, three independent characters
    assert sizes(-84) == [1, 1, 1, 1]
    assert sigs(-84) == [(-1, -1, 1), (-1, 1, -1), (1, -1, -1), (1, 1, 1)]


@pytest.mark.parametrize("D", [-120, -132, -168])
def test_genera_four_klein(D):
    assert sizes(D) == [1, 1, 1, 1]
    assert len(sigs(D)) == 4


def test_genera_minus104():
    # C(D) = Z/6Z: 2 genera of size 3
    assert sizes(-104) == [3, 3]
    assert sigs(-104) == [(-1, -1), (1, 1)]


def test_genera_minus136():
    assert sizes(-136) == [2, 2]
    assert sigs(-136) == [(-1, -1), (1, 1)]


def test_genera_non_fundamental():
    # D = -60 is not fundamental: two odd-prime characters, 2 genera of size 1
    assert sizes(-60) == [1, 1]
    assert len(sigs(-60)) == 2


def test_genera_partition_forms():
    for D in (-20, -56, -84, -104):
        all_forms = set(enumerate_reduced_forms(D))
        seen = []
        for g in genera(D):
            for f in g.forms:
                assert f not in seen  # disjoint
                seen.append(f)
                assert g.contains(f)
        assert set(seen) == all_forms  # complete


def test_genera_positive_discriminant_empty():
    with pytest.raises(ValueError):
        genera(5)


def test_genus_str():
    g = genera(-56)[0]
    assert str(g) == "genus [epsilon=-1, (7)=-1] of D=-56: " \
                     "(3, -2, 5), (3, 2, 5)"


def test_genus_is_frozen():
    g = genera(-20)[0]
    with pytest.raises(Exception):
        g.signature = ()  # type: ignore[misc]


# --------------------------------------------------------------------------
# principal genus = C(D)^2
# --------------------------------------------------------------------------

@pytest.mark.parametrize("D,expected", [
    (-20, [(1, 0, 5)]),
    (-56, [(1, 0, 14), (2, 0, 7)]),
    (-84, [(1, 0, 21)]),
    (-104, [(1, 0, 26), (3, -2, 9), (3, 2, 9)]),
    (-136, [(1, 0, 34), (2, 0, 17)]),
])
def test_principal_genus(D, expected):
    g = principal_genus(D)
    assert [tup(f) for f in g.forms] == expected
    principal = Form.principal_form(D)
    assert g.contains(principal)


@pytest.mark.parametrize("D", [-4, -7, -8, -20, -23, -24, -40, -56, -84,
                               -104, -120, -132, -136, -168])
def test_principal_genus_is_squares(D):
    # genus theory: the principal genus is exactly C(D)^2
    assert principal_genus_is_squares(D) is True


def test_principal_genus_cosets():
    # every genus is a coset of C(D)^2: multiplying a form by an element of
    # the principal genus keeps it inside its genus.
    from forms.class_group import compose
    D = -56
    pg = principal_genus(D)
    for g in genera(D):
        if g.contains(Form.principal_form(D)):
            continue
        for f in g.forms:
            for p in pg.forms:
                assert compose(f, p) in g.forms


# --------------------------------------------------------------------------
# genus_congruences: the classical congruence description
# --------------------------------------------------------------------------

def test_congruences_minus20():
    # p = x^2 + 5y^2  <=>  p == 1, 9 (mod 20);  p = 2x^2 + 2xy + 3y^2
    # <=>  p == 3, 7 (mod 20) (Cox, section 7).
    by_sig = {g.signature: genus_congruences(g) for g in genera(-20)}
    assert by_sig[(1, 1)] == (20, [1, 9])
    assert by_sig[(-1, -1)] == (20, [3, 7])


def test_congruences_disjoint():
    residues = []
    for g in genera(-84):
        modulus, res = genus_congruences(g)
        assert modulus == 84
        residues.extend(res)
    assert len(residues) == len(set(residues))


def test_congruences_catch_all_values():
    D = -56
    for g in genera(D):
        modulus, residues = genus_congruences(g)
        assert modulus == 56
        for f in g.forms:
            for v in values_coprime_to_D(f, 5000):
                assert v % modulus in residues