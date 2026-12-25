# /factors.py
"""Provide a function to get the prime factors of an ordinal.

This module contains one function `factor`,
which returns a tuple of factors.
"""

import operator

from flint import fmpz
from tb_hide import tb_hide

from .ordinal import Ordinal, ord_num, omega, needOrdinal


@tb_hide(exceptions=(TypeError, ValueError))
def factor(alpha: ord_num) -> tuple[ord_num, ...]:
    """Get the prime factors of an ordinal.
    
    Parameters
    ----------
    alpha : ord_num
        The ordinal you want to get its prime factors.
    
    Returns
    -------
    tuple[ord_num, ...]
        The prime factors.
        When `alpha` is `0` or `1`,
        you will simply get `()`
    
    Raises
    ------
    TypeError
        If `alpha`'s type isn't `int` or `ord_num`.
    ValueError
        If `alpha` is an `int` but less than `0`.
    
    See Also
    --------
    `~Ordinal.is_prime`: check whether an ordinal is a prime.
    
    Notes
    -----
    This function returns
    the canonical factorization created by Sierpinski:
    1. all limit primes are listed in front of other types.
    2. if two consecutive primes are both finite or both limit,
        the second one must be less than or equal to the first one.
    """
    try:
        if not isinstance(alpha, Ordinal):
            alpha = Ordinal(operator.index(alpha))
    except TypeError:
        raise TypeError(
            needOrdinal % 'argument'
        ) from None
    if alpha.is_zero() or alpha == 1:
        return tuple()
    if alpha.is_prime():
        return (alpha,)
    factors = list()
    alphak = Ordinal(alpha.powers[-1])
    nk = alpha.power_coefs[alphak]
    if not alphak.is_zero():
        for (p, v) in alphak.power_coefs.items():
            factors.extend([omega**omega**p]*v)
    if nk != 1:
        nk_factors = reversed(fmpz(nk).factor())
        for (n, t) in nk_factors:
            factors.extend([int(n)]*t)
    alphaj = alphak
    for alphai in alpha.powers[-2::-1]:
        alphai = Ordinal(alphai)
        factors.append(omega**(alphai-alphaj)+1)
        alphaj = alphai
        ni = alpha.power_coefs[alphai]
        if ni != 1:
            ni_factors = reversed(fmpz(ni).factor())
            for (n, t) in ni_factors:
                factors.extend([int(n)]*t)
    return tuple(factors)


__all__ = ["factor"]