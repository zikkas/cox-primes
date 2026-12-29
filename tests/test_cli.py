"""Tests for the command-line interface (python -m forms ...)."""

import subprocess
import sys
from pathlib import Path

import pytest

from forms.cli import main

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run(argv, capsys):
    rc = main(argv)
    return rc, capsys.readouterr().out


# ---------------------------------------------------------------------------
# reduce
# ---------------------------------------------------------------------------

def test_reduce_basic(capsys):
    rc, out = run(["reduce", "3", "-3", "1"], capsys)
    assert rc == 0
    assert out == (
        "form:        (3, -3, 1)   (D = -3)\n"
        "reduced:     (1, 1, 1)\n"
        "witness M = [[0, -1], [1, -1]]  (det = 1)\n"
        "verification: f1 . M = (1, 1, 1)  OK\n"
        "reduced form satisfies |b| <= a <= c with the sign convention\n"
    )


def test_reduce_trace(capsys):
    rc, out = run(["reduce", "3", "-3", "1", "--trace"], capsys)
    assert rc == 0
    assert out.startswith(
        "reducing (3, -3, 1) (D = -3):\n"
        "  step 1: swap (x, y) -> (-y, x):  (a, b, c) -> (c, -b, a)\n"
        "  step 2: shift (x, y) -> (x + -1 y, y):  b: 3 -> 1, c: 3 -> 1\n"
        "  result: (1, 1, 1), witness M = ((0, -1), (1, -1))\n"
    )
    assert "reduced:     (1, 1, 1)" in out


def test_reduce_multiple_steps(capsys):
    rc, out = run(["reduce", "9", "8", "2", "--trace"], capsys)
    assert rc == 0
    assert "reducing (9, 8, 2) (D = -8):" in out
    assert out.count("step ") == 3
    assert "reduced:     (1, 0, 2)" in out
    assert "OK" in out


def test_reduce_rejects_indefinite(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["reduce", "-1", "0", "-5"])
    assert "not positive definite" in str(excinfo.value)


# ---------------------------------------------------------------------------
# equiv
# ---------------------------------------------------------------------------

def test_equiv_proper(capsys):
    rc, out = run(["equiv", "2", "2", "3", "2", "-2", "3"], capsys)
    assert rc == 0
    assert out == (
        "(2, 2, 3) and (2, -2, 3) ARE properly equivalent (D = -20)\n"
        "witness M = [[1, -1], [0, 1]]  (det = 1)\n"
        "verification: f1 . M = (2, -2, 3)  OK\n"
    )


def test_equiv_improper(capsys):
    rc, out = run(["equiv", "2", "2", "3", "2", "-2", "3", "--improper"],
                  capsys)
    assert rc == 0
    assert out == (
        "(2, 2, 3) and (2, -2, 3) ARE improperly equivalent (D = -20)\n"
        "witness M = [[1, 0], [0, -1]]  (det = -1)\n"
        "verification: f1 . M = (2, -2, 3)  OK\n"
    )


def test_equiv_different_classes(capsys):
    rc, out = run(["equiv", "1", "1", "6", "2", "1", "3"], capsys)
    assert rc == 1
    assert out == "(1, 1, 6) and (2, 1, 3) are NOT properly equivalent\n"


def test_equiv_different_discriminants(capsys):
    rc, out = run(["equiv", "1", "1", "6", "1", "0", "5"], capsys)
    assert rc == 1
    assert out == ("(1, 1, 6) and (1, 0, 5) have different discriminants "
                   "(-23 vs -20): not equivalent\n")


# ---------------------------------------------------------------------------
# compose
# ---------------------------------------------------------------------------

def test_compose_inverse(capsys):
    rc, out = run(["compose", "2", "-1", "3", "2", "1", "3"], capsys)
    assert rc == 0
    assert out == (
        "(2, -1, 3) * (2, 1, 3) = (1, 1, 6)   (D = -23)\n"
        "the product is the principal form: the classes are inverse to "
        "each other\n"
    )


def test_compose_ambiguous(capsys):
    rc, out = run(["compose", "2", "2", "3", "2", "2", "3"], capsys)
    assert rc == 0
    assert "(2, 2, 3) * (2, 2, 3) = (1, 0, 5)   (D = -20)" in out


def test_compose_mismatched_D_exits(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["compose", "2", "2", "3", "1", "1", "6"])
    assert "same discriminant" in str(excinfo.value)


# ---------------------------------------------------------------------------
# class-group
# ---------------------------------------------------------------------------

def test_class_group_structure(capsys):
    rc, out = run(["class-group", "-56", "--structure"], capsys)
    assert rc == 0
    assert out == (
        "discriminant D = -56\n"
        "class number h(D) = 4\n"
        "principal form: (1, 0, 14)\n"
        "reduced forms:\n"
        "  (1, 0, 14)  <- principal\n"
        "  (2, 0, 7)\n"
        "  (3, -2, 5)\n"
        "  (3, 2, 5)\n"
        "group structure: C(D) = Z/4Z\n"
    )


def test_class_group_trivial(capsys):
    rc, out = run(["class-group", "-4", "--structure"], capsys)
    assert rc == 0
    assert "class number h(D) = 1" in out
    assert "group structure: trivial group" in out


def test_class_group_plain(capsys):
    rc, out = run(["class-group", "-84"], capsys)
    assert rc == 0
    assert "class number h(D) = 4" in out
    assert "(2, 2, 11)" in out
    assert "group structure" not in out  # only with --structure


def test_class_group_orders(capsys):
    rc, out = run(["class-group", "-56", "--orders"], capsys)
    assert rc == 0
    assert "element orders:" in out
    assert "(1, 0, 14): order 1" in out
    assert "(2, 0, 7): order 2" in out
    assert "(3, -2, 5): order 4" in out
    assert "(3, 2, 5): order 4" in out


def test_class_group_table(capsys):
    rc, out = run(["class-group", "-20", "--table"], capsys)
    assert rc == 0
    assert "multiplication table (row * column):" in out
    assert "(2, 2, 3)   (2, 2, 3)   (1, 0, 5)" in out


def test_class_group_positive_D_exits(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["class-group", "5"])
    assert "no primitive reduced forms" in str(excinfo.value)


# ---------------------------------------------------------------------------
# reciprocity
# ---------------------------------------------------------------------------

def test_reciprocity(capsys):
    rc, out = run(["reciprocity", "-1", "13"], capsys)
    assert rc == 0
    assert out == "(-1/13) = 1\n"


def test_reciprocity_jacobi(capsys):
    rc, out = run(["reciprocity", "3", "1007"], capsys)
    assert rc == 0
    assert out == "(3/1007) = 1\n"


def test_reciprocity_trace(capsys):
    rc, out = run(["reciprocity", "-1", "13", "--trace"], capsys)
    assert rc == 0
    assert out.startswith("(-1/13) computed by Kronecker reciprocity:\n")
    assert out.endswith("result: (-1/13) = 1\n")
    assert "reduce numerator mod m: n = 12 (mod 13)" in out


def test_reciprocity_even_modulus(capsys):
    # Kronecker extends Jacobi to even moduli: (5/12) = (5/4)(5/3) = -1,
    # whereas jacobi(5, 12) would raise ValueError.
    rc, out = run(["reciprocity", "5", "12"], capsys)
    assert rc == 0
    assert out == "(5/12) = -1\n"


# ---------------------------------------------------------------------------
# prime
# ---------------------------------------------------------------------------

def test_prime_split_not_principal(capsys):
    rc, out = run(["prime", "43", "5"], capsys)
    assert rc == 0
    assert "(2, 2, 3) via (x, y) = (5, -1)" in out
    assert out.endswith("(-20/43) = 1: p is split; p is NOT of the form "
                        "x^2 + 5y^2 (represented by other form(s) of "
                        "discriminant -20)\n")


def test_prime_split_principal(capsys):
    rc, out = run(["prime", "29", "5"], capsys)
    assert rc == 0
    assert "principal form x^2 + 5 y^2: represents p via (3, -2)" in out
    assert out.endswith("(-20/29) = 1: p is split; p = 1x^2 + 0xy + 5y^2 "
                        "via (3, -2)\n")


def test_prime_ramified(capsys):
    rc, out = run(["prime", "2", "5"], capsys)
    assert rc == 0
    assert out.endswith("(-20/2) = 0: p is ramified (p divides -20)\n")


def test_prime_inert(capsys):
    rc, out = run(["prime", "3", "1"], capsys)
    assert rc == 0
    assert out.endswith("(-4/3) = -1: p is inert; p is represented by no "
                        "form of discriminant -4\n")


def test_prime_split_sum_of_squares(capsys):
    rc, out = run(["prime", "17", "1"], capsys)
    assert rc == 0
    assert "(1, 0, 1) via (x, y) = (1, -4)" in out


def test_prime_non_prime_exits(capsys):
    with pytest.raises(SystemExit):
        main(["prime", "9", "5"])


# ---------------------------------------------------------------------------
# genera
# ---------------------------------------------------------------------------

def test_genera_minus56(capsys):
    rc, out = run(["genera", "-56"], capsys)
    assert rc == 0
    assert out == (
        "discriminant D = -56: 2 genera of class group of order 4\n"
        "  genus [epsilon=-1, (7)=-1] of D=-56: (3, -2, 5), (3, 2, 5)\n"
        "  genus [epsilon=+1, (7)=+1] of D=-56: (1, 0, 14), (2, 0, 7)  "
        "<- principal genus (= C(D)^2)\n"
    )


def test_genera_congruences(capsys):
    rc, out = run(["genera", "-20", "--congruences"], capsys)
    assert rc == 0
    assert "  genus (-1, -1): v = [3, 7] (mod 20)" in out
    assert "  genus (1, 1): v = [1, 9] (mod 20)" in out
    assert "<- principal genus (= C(D)^2)" in out


def test_genera_congruences_minus84(capsys):
    rc, out = run(["genera", "-84", "--congruences"], capsys)
    assert rc == 0
    assert "  genus (1, 1, 1): v = [1, 25, 37] (mod 84)" in out


# ---------------------------------------------------------------------------
# module invocation
# ---------------------------------------------------------------------------

def test_python_dash_m_forms():
    result = subprocess.run(
        [sys.executable, "-m", "forms", "reduce", "3", "-3", "1"],
        cwd=str(PROJECT_ROOT), capture_output=True, text=True)
    assert result.returncode == 0
    assert "reduced:     (1, 1, 1)" in result.stdout


def test_help(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["--help"])
    assert excinfo.value.code == 0
    out = capsys.readouterr().out
    for sub in ("reduce", "equiv", "compose", "class-group", "genera",
                "reciprocity", "prime"):
        assert sub in out