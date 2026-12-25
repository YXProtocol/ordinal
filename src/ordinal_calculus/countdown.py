# /countdown.py
"""Provide an iterator to count down in Ordinal.

This module contains an iterator function `countdown`,
which can count down in ordinal argument.
"""

import random
from collections.abc import Iterator

from . import Ordinal, ord_num

ord_countdown_rng: random.Random = random.Random()
ord_num_type = ord_num.evaluate_value()


def breakdown(alpha: Ordinal, p: float) -> Ordinal:
    n = 0
    while ord_countdown_rng.random() < p:
        n += 1
    return alpha[n]


def __countdown(alpha: Ordinal, p: float) -> Iterator[Ordinal]:
    while True:
        yield alpha
        if alpha.is_zero():
            break
        if alpha.is_limit():
            alpha = breakdown(alpha, p)
        else:
            alpha = alpha.predecessor


def countdown(alpha: ord_num, p: float = 10/11) -> Iterator[Ordinal]:
    """A generator which counts down by using ordinal argument.

    Parameters
    ----------
    alpha : ord_num
        The beginning of countdown.
    p : float
        A probability which decides
        how the limit ordinal jumps down.
        default: 10/11

    Returns
    -------
    Iterator[Ordinal]
        An iterator which iterate
        the ordinals passed in process of counting down,
        including the beginning(`alpha`) and the ending(`0`).

    Raises
    ------
    TypeError
        If `alpha` is not an ordinal
        or `p` cannot be compared with `float` objects.
    ValueError
        If not 0 <= `p` < 1
    """
    if not isinstance(alpha, ord_num_type):
        raise TypeError("alpha should be an ordinal")
    if not (0 <= p < 1):
        raise ValueError("the probability should be in [0, 1)")
    alpha = Ordinal(alpha)
    return __countdown(alpha, p)


__all__ = ["countdown"]
