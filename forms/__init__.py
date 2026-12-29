"""Binary quadratic forms over the integers.

A library following Cox, *Primes of the Form x^2 + n y^2*, Chapters 1-3:
forms, Gauss reduction with SL_2(Z) witnesses, proper and improper
equivalence, Dirichlet composition and the class group, genus theory,
Legendre/Jacobi/Kronecker symbols, and representation of primes by
x^2 + n y^2.

Standard library only.  Command line interface: ``python -m forms``.
"""

from .form import (Form, are_improperly_equivalent, are_properly_equivalent,
                   mat_det, mat_inv, mat_mult, principal_form)
from .number_theory import (crt, extended_gcd, factor, find_representation,
                            is_prime, jacobi, kronecker, lcm, legendre,
                            modinv, prime_divisors, reciprocity_steps, gcd,
                            solve_neg_n_mod_p, sqrt_mod_prime)
from .class_group import (classify_prime, class_number, compose,
                          enumerate_reduced_forms, form_order,
                          group_structure, multiplication_table)
from .genus import (Genus, GenusCharacter, genus_characters,
                     genus_congruences, genus_signature, genera,
                     is_fundamental, principal_genus,
                     principal_genus_is_squares, values_coprime_to_D)

__version__ = "1.0.0"

__all__ = [
    # form.py
    "Form", "principal_form", "are_properly_equivalent",
    "are_improperly_equivalent", "mat_mult", "mat_det", "mat_inv",
    # number_theory.py
    "gcd", "lcm", "extended_gcd", "modinv", "crt", "is_prime", "factor",
    "prime_divisors", "legendre", "jacobi", "kronecker",
    "reciprocity_steps", "sqrt_mod_prime", "solve_neg_n_mod_p",
    "find_representation",
    # class_group.py
    "enumerate_reduced_forms", "class_number", "compose", "form_order",
    "multiplication_table", "group_structure", "classify_prime",
    # genus.py
    "GenusCharacter", "Genus", "genus_characters", "is_fundamental",
    "values_coprime_to_D", "genus_signature", "genera", "principal_genus",
    "principal_genus_is_squares", "genus_congruences",
]
