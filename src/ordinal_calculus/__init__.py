# /__init__.py
"""Provide a class to encode ordinals in Python(3.15+).

This module contains a class `Ordinal`
to encode ordinals under epsilon_{0},
including complete ordinal algorithms.

Classes
-------
Ordinal
    The main class.
Natural
    Subclass of `int`, cannot be instantiated or inherited.
    Only used for isinstance check.
    Meaning `int` which `>=0`.
SubtractionDomainError
    Subclass of `ArithmeticError`.
    Raised when subtraction failed.

Attributes
----------
omega : Ordinal
    The first transfinite ordinal.
ord_num : TypeAlias
    A kind of number that can be seen as ordinals,
    only including `Natural and `Ordinal`.
ord_map : TypeAlias
    A kind of mapping which uses
    each omega item's power as key and its coefficient as value.
    Actually, it's a storage of items of
    CNF(Cantor's Normal Format) ordinal.
ord_seq : TypeAlias
    A kind of sequence which only contains `Natural`.
ord_init : TypeAlias
    The union type of three types above,
    meaning something that can be used
    to build up an `Ordinal` object.
int_slice : TypeAlias
    The slice you can use in `Ordinal[...]`.

Submodules
----------
veblen
    Provide transfinite veblen function
    which push the supreme to Large Veblen Ordinal.
factors
    Provide a factorization function
    to get the prime factors of an ordinal.
growing
    Four common growing-hierarchy functions
    provided for googologists.
countdown
    An iterator allows you to count down
    by using ordinal arguments.
"""

from .natural import Natural
from .ordinal import Ordinal, omega
from .ordinal import ord_num, ord_map, ord_seq, ord_init, int_slice
from .errors import SubtractionDomainError

__version__ = '1.1.0-alpha.1'
__author__ = 'YXProtocol'

__all__ = [
    "Ordinal", "Natural", 'omega',
    "SubtractionDomainError",
    'ord_num', 'ord_map', 'ord_seq', 'ord_init', 'int_slice'
]
