"""Interactive command-line interface for the forms library.

Usage: ``python -m forms <subcommand> ...``

Subcommands
-----------
reduce       Gauss-reduce a positive definite form (with SL_2 witness)
equiv        Test proper / improper equivalence of two forms
compose      Dirichlet composition of two forms
class-group  Reduced forms, class number, group structure of C(D)
genera       Genus decomposition of C(D)
reciprocity  Legendre / Jacobi / Kronecker symbol with reciprocity trace
prime        Classify a prime with respect to x^2 + n y^2
"""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from .class_group import (class_number, compose, enumerate_reduced_forms,
                          form_order, group_structure, multiplication_table,
                          classify_prime)
from .form import (Form, are_improperly_equivalent, are_properly_equivalent,
                   mat_det, mat_mult, principal_form)
from .genus import genera as compute_genera, genus_congruences, principal_genus
from .number_theory import is_prime, kronecker

_USAGE_EPILOG = """\
examples:
  python -m forms reduce 3 -3 1 --trace
  python -m forms equiv 2 2 3 2 -2 3
  python -m forms compose 1 1 6 2 1 3
  python -m forms class-group -56 --table
  python -m forms genera -84 --congruences
  python -m forms reciprocity -1 13 --trace
  python -m forms prime 43 5
"""


def _parse_form(args: argparse.Namespace, name: str,
                suffix: str = "") -> Form:
    """Build a Form from three integer arguments a, b, c (optionally a2, b2, c2)."""
    try:
        return Form(getattr(args, f"a{suffix}"), getattr(args, f"b{suffix}"),
                    getattr(args, f"c{suffix}"))
    except (ValueError, TypeError) as exc:
        raise SystemExit(f"{name}: {exc}")


def _print_matrix_check(f1: Form, M, f2: Form) -> None:
    """Print the witness matrix and verify f1 . M == f2."""
    print(f"witness M = [[{M[0][0]}, {M[0][1]}], [{M[1][0]}, {M[1][1]}]]  "
          f"(det = {mat_det(M)})")
    got = f1.apply_transform(M)
    status = "OK" if got == f2 else "MISMATCH"
    print(f"verification: f1 . M = {got}  {status}")


# ---------------------------------------------------------------------------
# subcommand: reduce
# ---------------------------------------------------------------------------


def cmd_reduce(args: argparse.Namespace) -> int:
    f = _parse_form(args, "form")
    if not f.is_positive_definite():
        raise SystemExit(
            f"form {f} is not positive definite (need a > 0 and D < 0)")
    reduced, M = f.reduce(trace=args.trace)
    print(f"form:        {f}   (D = {f.discriminant()})")
    print(f"reduced:     {reduced}")
    _print_matrix_check(f, M, reduced)
    if reduced.is_reduced():
        print("reduced form satisfies |b| <= a <= c with the sign convention")
    return 0


# ---------------------------------------------------------------------------
# subcommand: equiv
# ---------------------------------------------------------------------------


def cmd_equiv(args: argparse.Namespace) -> int:
    f1 = _parse_form(args, "form 1")
    f2 = _parse_form(args, "form 2", suffix="2")
    if f1.discriminant() != f2.discriminant():
        print(f"{f1} and {f2} have different discriminants "
              f"({f1.discriminant()} vs {f2.discriminant()}): not equivalent")
        return 1
    if args.improper:
        ok, M = are_improperly_equivalent(f1, f2)
        kind = "improperly"
    else:
        ok, M = are_properly_equivalent(f1, f2)
        kind = "properly"
    if not ok:
        print(f"{f1} and {f2} are NOT {kind} equivalent")
        return 1
    print(f"{f1} and {f2} ARE {kind} equivalent (D = {f1.discriminant()})")
    _print_matrix_check(f1, M, f2)
    return 0


# ---------------------------------------------------------------------------
# subcommand: compose
# ---------------------------------------------------------------------------


def cmd_compose(args: argparse.Namespace) -> int:
    f1 = _parse_form(args, "form 1")
    f2 = _parse_form(args, "form 2", suffix="2")
    if f1.discriminant() != f2.discriminant():
        raise SystemExit(
            f"forms must have the same discriminant "
            f"({f1.discriminant()} vs {f2.discriminant()})")
    if not (f1.is_positive_definite() and f2.is_positive_definite()):
        raise SystemExit("composition is only implemented for positive "
                         "definite forms")
    result = compose(f1, f2)
    print(f"{f1} * {f2} = {result}   (D = {result.discriminant()})")
    D = f1.discriminant()
    principal = principal_form(D)
    if result == principal:
        print("the product is the principal form: the classes are inverse "
              "to each other")
    else:
        print(f"order of {f1}: {form_order(f1)}, order of {f2}: {form_order(f2)}")
    return 0


# ---------------------------------------------------------------------------
# subcommand: class-group
# ---------------------------------------------------------------------------


def cmd_class_group(args: argparse.Namespace) -> int:
    D = args.D
    forms = enumerate_reduced_forms(D)
    if not forms:
        raise SystemExit(f"no primitive reduced forms of discriminant {D}")
    h = class_number(D)
    print(f"discriminant D = {D}")
    print(f"class number h(D) = {h}")
    print(f"principal form: {principal_form(D)}")
    print("reduced forms:")
    principal = principal_form(D)
    for f in forms:
        tag = "  <- principal" if f == principal else ""
        print(f"  {f}{tag}")
    if args.orders:
        print("element orders:")
        for f in forms:
            print(f"  {f}: order {form_order(f)}")
    if args.structure:
        inv = group_structure(D)
        if not inv:
            print("group structure: trivial group")
        else:
            desc = " x ".join(f"Z/{d}Z" for d in inv)
            print(f"group structure: C(D) = {desc}")
    if args.table:
        table = multiplication_table(D)
        print("multiplication table (row * column):")
        header = "        " + "  ".join(f"{str(g):>10}" for g in forms)
        print(header)
        for f1 in forms:
            row = f"{str(f1):>7}  " + "  ".join(
                f"{str(table[(f1, f2)]):>10}" for f2 in forms)
            print(row)
    return 0


# ---------------------------------------------------------------------------
# subcommand: genera
# ---------------------------------------------------------------------------


def cmd_genera(args: argparse.Namespace) -> int:
    D = args.D
    gs = compute_genera(D, limit=args.limit)
    print(f"discriminant D = {D}: {len(gs)} genera of class group of order "
          f"{class_number(D)}")
    pg = principal_genus(D, limit=args.limit)
    for g in gs:
        mark = "  <- principal genus (= C(D)^2)" if g == pg else ""
        print(f"  {g}{mark}")
    if args.congruences:
        print(f"congruence conditions on values (modulus from character "
              f"moduli, limit {args.congruence_limit}):")
        for g in gs:
            mod, residues = genus_congruences(g, limit=args.congruence_limit)
            print(f"  genus {g.signature}: v = {residues} (mod {mod})")
    return 0


# ---------------------------------------------------------------------------
# subcommand: reciprocity
# ---------------------------------------------------------------------------


def cmd_reciprocity(args: argparse.Namespace) -> int:
    n, m = args.n, args.m
    if args.trace:
        value, steps = kronecker(n, m, trace=True)
        print(f"({n}/{m}) computed by Kronecker reciprocity:")
        for s in steps:
            print(f"  {s}")
        print(f"result: ({n}/{m}) = {value}")
    else:
        value = kronecker(n, m)
        print(f"({n}/{m}) = {value}")
    return 0


# ---------------------------------------------------------------------------
# subcommand: prime
# ---------------------------------------------------------------------------


def cmd_prime(args: argparse.Namespace) -> int:
    p, n = args.p, args.n
    try:
        info = classify_prime(p, n)
    except ValueError as exc:
        raise SystemExit(str(exc))
    print(f"prime p = {p}, n = {n}  (D = {info['discriminant']})")
    sym = info["symbol"]
    sym_str = f"{sym:+d}" if sym else "0"
    print(f"Kronecker symbol (D/p) = {sym_str}"
          f"   [h(D) = {info['class_number']}]")
    print(f"principal form x^2 + {n} y^2: "
          + (f"represents p via {info['principal_witness']}"
             if info["principal_form_represents_p"]
             else "does NOT represent p"))
    reps = info["representing_forms"]
    if reps:
        print("forms of discriminant D representing p:")
        for f, xy in reps:
            print(f"  {f} via (x, y) = {xy}")
    print(info["summary"])
    return 0


# ---------------------------------------------------------------------------
# parser
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m forms",
        description="Binary quadratic forms: Gauss reduction, equivalence, "
                    "class group, genera, reciprocity (Cox, Ch. 1-3).",
        epilog=_USAGE_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("reduce", help="Gauss-reduce a positive definite form")
    p.add_argument("a", type=int); p.add_argument("b", type=int)
    p.add_argument("c", type=int)
    p.add_argument("--trace", action="store_true",
                   help="print each reduction step")
    p.set_defaults(func=cmd_reduce)

    p = sub.add_parser("equiv", help="test proper/improper equivalence")
    p.add_argument("a", type=int); p.add_argument("b", type=int)
    p.add_argument("c", type=int)
    p.add_argument("a2", type=int); p.add_argument("b2", type=int)
    p.add_argument("c2", type=int)
    p.add_argument("--improper", action="store_true",
                   help="test improper equivalence (det M = -1)")
    p.set_defaults(func=cmd_equiv)

    p = sub.add_parser("compose", help="Dirichlet composition of two forms")
    p.add_argument("a", type=int); p.add_argument("b", type=int)
    p.add_argument("c", type=int)
    p.add_argument("a2", type=int); p.add_argument("b2", type=int)
    p.add_argument("c2", type=int)
    p.set_defaults(func=cmd_compose)

    p = sub.add_parser("class-group", help="class group of discriminant D")
    p.add_argument("D", type=int)
    p.add_argument("--orders", action="store_true",
                   help="print the order of every class")
    p.add_argument("--structure", action="store_true",
                   help="print the invariant factor decomposition")
    p.add_argument("--table", action="store_true",
                   help="print the multiplication table")
    p.set_defaults(func=cmd_class_group)

    p = sub.add_parser("genera", help="genus decomposition of C(D)")
    p.add_argument("D", type=int)
    p.add_argument("--limit", type=int, default=1000,
                   help="search bound for coprime values of forms")
    p.add_argument("--congruences", action="store_true",
                   help="also print congruence conditions on values")
    p.add_argument("--congruence-limit", type=int, default=10000)
    p.set_defaults(func=cmd_genera)

    p = sub.add_parser("reciprocity", help="Kronecker symbol with trace")
    p.add_argument("n", type=int); p.add_argument("m", type=int)
    p.add_argument("--trace", action="store_true",
                   help="print the reciprocity argument")
    p.set_defaults(func=cmd_reciprocity)

    p = sub.add_parser("prime", help="classify p for x^2 + n y^2")
    p.add_argument("p", type=int); p.add_argument("n", type=int)
    p.set_defaults(func=cmd_prime)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
