# /ordinal.py

import os
import operator, numbers, json
from math import ceil, inf, isinf
from typing import overload, Never, Final, TypeGuard
from typing import Self, Any, ClassVar
from collections import Counter
from collections.abc import Sequence, Mapping, MutableMapping
from collections.abc import Generator, Container, Callable
lazy import sys, warnings

from tb_hide import tb_hide, HideMode
import tb_hide as hide

from .ordmeta import OrdMeta, ORD_MISSING
from .natural import Natural
from .errors import SubtractionDomainError
from .__hash import stable_hash_ordinal
from .__json import from_json_dicts, json_dict_fromer
from .__json import JsonEnMemo, JsonDeMemo, OID, TPEXACT

from importlib.util import find_spec
pdt_exist: bool
if find_spec("pydantic") is not None:
    lazy import pydantic as pdt  # pyright: ignore[reportMissingImports]
    lazy import pydantic.json_schema as pdt_json_schema  # pyright: ignore[reportMissingImports]
    lazy import pydantic_core as pdt_core  # pyright: ignore[reportMissingImports]
    lazy from .__schemas.OrdSchema import CNFSchema
    pdt_exist = True
else:
    pdt_exist = False

_PKG_DIRS: Final[tuple[str, ...]] = (
    os.path.dirname(os.path.abspath(__file__)) + os.sep,
    os.path.dirname(os.path.abspath(hide.__file__)) + os.sep
)

type ord_num = Natural | Ordinal
type ord_map = Mapping[ord_num, Natural]
type ord_seq = Sequence[Natural]
type ord_init = ord_num | ord_map | ord_seq
type int_slice = slice[
    int | None, int | None, int | None
]

ZERO_DICT: Final[frozendict[ord_num, Natural]] = frozendict({0: 0})
needOrdinal: Final[str] = \
    "the %s should be an ordinal['Ordinal' or 'int'(>=0)] object"


def _latex(value: ord_num) -> str:
    if isinstance(value, int):
        return str(value)
    else:
        return value.latex


def _sub_out_of_domain() -> Never:
    raise SubtractionDomainError(
        "can't subtract a larger ordinal from a smaller one"
    ) from None


def _right_out_of_domain(a: Ordinal, b: Ordinal) -> Never:
    raise SubtractionDomainError(
        f"doesn't exist alpha making alpha+({b})=({a}) true"
    ) from None


def _to_str(
    alpha: Ordinal,
    omegastr: str,
    mul: str,
    handle: Callable[[ord_num], str]
) -> str:
    s = list()
    for power in alpha.power_coefs:
        value = alpha.power_coefs[power]
        if power == 0:
            s.append(f"{value}")
        elif power == 1:
            if value == 1:
                s.append(omegastr)
            else:
                s.append(omegastr+mul+f"{value}")
        elif type(power) not in (int, Ordinal):
            # power is an instance of Ordinal's subclass
            # which means power should be
            # a fixed point of omega^{alpha}
            if value == 1:
                s.append(f"{handle(power)}")
            else:
                s.append(f"{handle(power)}"+mul+f"{value}")
        elif value == 1:
            s.append(r"{0}^{1}".format(
                omegastr,
                '{' + handle(power) + '}'
            ))
        else:
            s.append(r"{0}^{1}{2}{3}".format(
                omegastr,
                '{' + handle(power) + '}',
                mul, value
            ))
    return "+".join(s)


class _StrictMode:
    def __init__(self, value: bool):
        self.value: bool = value
    
    def __get__(self, _obj: Ordinal | None, _owner: type[Ordinal]) -> bool:
        return self.value
    
    @tb_hide(exceptions=(TypeError,))
    def __set__(self, _obj: Ordinal | None, value: bool) -> None:
        if not isinstance(value, bool):
            raise TypeError(
                "the strict mode can only be set as `True` or `False`"
            )
        self.value = value
    
    @tb_hide(exceptions=(AttributeError,))
    def __delete__(self, _obj: Ordinal | None) -> Never:
        raise AttributeError("cannot delete strict mode")


_strictmode = _StrictMode(False)


class FundamentalSequence:
    "(Slice of) the fundamental sequence of an ordinal."
    
    __slots__ = ('__alpha', '__slice')
    
    @tb_hide
    def __init__(self, alpha: Ordinal, r: int_slice, /):
        if not isinstance(alpha, Ordinal):
            raise TypeError(
                (needOrdinal % 'number') + f' ({alpha!r})'
            )
        alpha[0]
        self.__alpha = alpha
        start, stop, step = r.start, r.stop, r.step
        if start is not None:
            start = operator.index(start)
        if stop is not None:
            stop = operator.index(stop)
        if step is not None:
            step = operator.index(step)
        if(
            (start is not None and start < 0) or
            (stop is not None and stop < 0)
        ):
            raise IndexError(
                "an infinite sequence has no ending"
            )
        if step is None:
            step = 1
        if step == 0:
            raise ValueError("slice step cannot be zero")
        if step < 0:
            if start is None:
                raise IndexError(
                    "an infinite sequence has no ending"
                )
        if start is None:
            start = 0
        self.__slice = slice(start, stop, step)
        # raise RuntimeError("sorry, class in developing!")
    
    def __repr__(self) -> str:
        slice_ = list()
        s = (
            self.__slice.start,
            self.__slice.stop,
            self.__slice.step
        )
        for i in s:
            if i is None:
                slice_.append('')
            else:
                slice_.append(f'{i}')
        return f'{self.__alpha!r}[{':'.join(slice_)}]'
    
    def __bool__(self) -> bool:
        return self.__length != 0
    
    @tb_hide(exceptions=(TypeError,))
    def __len__(self) -> int:
        l = self.__length
        if isinf(l):
            raise TypeError(
                "an infinite sequence has no len()"
            )
        return l
    
    @overload
    def __getitem__(self, n: int, /) -> Ordinal:
        ...
    @overload
    def __getitem__(self, n: int_slice, /) -> Self:
        ...
    @tb_hide
    def __getitem__(self, n: int | int_slice, /) -> Ordinal | Self:
        if isinstance(n, slice):
            l = self.__length
            if not isinf(l):
                start, stop, step = n.indices(l)
                new_len = len(range(start, stop, step))
            else:
                step = n.step
                if step is None:
                    step = 1
                else:
                    step = operator.index(step)
                if step == 0:
                    raise ValueError(
                        "slice step cannot be zero"
                    )
                start = n.start
                if start is None:
                    if step < 0:
                        raise ValueError(
                            "an infinite sequence has no ending"
                        )
                    start = 0
                else:
                    start = operator.index(start)
                if start < 0:
                    raise ValueError(
                        "an infinite sequence has no ending"
                    )
                stop = n.stop
                if stop is None:
                    return type(self)(
                        self.__alpha, slice(
                            self.__slice.start +
                            start * self.__slice.step,
                            None,
                            self.__slice.step * step
                        )
                    )
                stop = operator.index(stop)
                if stop < 0:
                    raise ValueError(
                        "an infinite sequence has no ending"
                    )
                if step > 0:
                    new_len = (stop - start + step - 1) // step
                else:
                    new_len = (start - stop - 1) // (-step) + 1
            return self.__make(
                self.__slice.start + start * self.__slice.step,
                new_len,
                self.__slice.step * step
            )
        n = operator.index(n)
        if n<0 and isinf(self.__length):
            raise IndexError(
                "an infinite sequence has no ending"
            )
        try:
            return self.__alpha[self.__idx(n)]
        except IndexError:
            raise IndexError(
                f"{type(self).__qualname__} object index out of range"
            ) from None
    
    def __contains__(self, n: ord_num, /) -> bool:
        try:
            # check whether n is comparable with `Ordinal`
            n < Ordinal['omega']
        except TypeError:
            return False
        if self.__alpha.is_zero():
            return n == 0
        if self.__alpha.is_successor():
            return n == self.__alpha.predecessor
        if n >= self.__alpha:
            return False
        if self.__slice.step > 0:
            judge = lambda a, b: a < b
        else:
            judge = lambda a, b: a > b
        for i in self:
            if n == i:
                return True
            if not judge(i, n):
                break
        return False
    
    def __iter__(self) -> Generator[Ordinal, None, None]:
        try:
            i = 0
            while True:
                idx = self.__idx(i)
                yield self.__alpha[idx]
                i += 1
        except IndexError:
            pass
    
    def __make(self, new_start: int, new_len: int, new_step: int) -> Self:
        if new_len <= 0:
            return type(self)(self.__alpha, slice(0,0,1))
        new_stop = new_start + new_len * new_step
        if new_step < 0 and new_stop < 0:
            new_stop = None
        return type(self)(self.__alpha, slice(
            new_start, new_stop, new_step
        ))
    
    def __idx(self, i: int) -> int:
        start = self.__slice.start
        stop = self.__slice.stop
        step = self.__slice.step
        if stop is None:
            if step<0:
                return range(start, -1, step)[i]
            if i<0:
                raise IndexError
            return start + step * i
        return range(start, stop, step)[i]
    
    @property
    def __length(self) -> int | float:
        start = self.__slice.start
        step = self.__slice.step
        stop = self.__slice.stop
        if step > 0:
            return inf if stop is None else(
                0 if start >= stop else(
                    (stop - start + step - 1) // step
                )
            )
        n = inf if stop is None else(
            0 if start <= stop else(
                (start - stop - 1) // (-step) + 1
            )
        )
        return min(n, start // (-step) + 1)


class Ordinal(numbers.Number, metaclass=OrdMeta):
    r"""The ordinal numbers.

    Parameters
    ----------
    content : ord_init
        The object which will be used to build up an `Ordinal`.
        If the `content` is an `Ordinal`, it will be directly returned.

    Raises
    ------
    TypeError
        If `content`'s type is not `ord_init`.
    ValueError
        If `content` contains or is negative `int` object(s).

    Attributes
    ----------
    strict_mode : ClassVar[bool]
        The strict mode. Default value: `False`.
        Influence behaviors of some functions of `Ordinal`.
    power_coefs : frozendict[ord_num, Natural]
        The CNF dict. Read-only.
    predecessor : Ordinal | None
        The predecessor of the `Ordinal`. Read-only.
        If the `Ordinal` doesn't have a predecessor,
        you will get `None`(unstrict mode)
        or `ValueError`(strict mode).
    successor : Ordinal
        The successor of the `Ordinal`. Read-only.
    latex : str
        The LaTeX format string of the `Ordinal`. Read-only.

    Methods
    -------
    register(subclass)
        (class method) register a virtual subclass for `Ordinal`
    collect(const_dict, replace)
        (class method) collect ordinal constants
    fundamental_sequence(alpha, n)
        (static method) get `n`-th term of
                        the fundamental sequence of `alpha`
    get_coef(power)
        get the coefficient of relevant omega item
    right_sub(value)
        get smallest `diff` making `diff+value=self` true

    Notes
    -----
    The docstring doesn't list all methods here.
    If you want to implement `Ordinal`'s subclass,
    please make sure the subclass's instances
    are the fixed points of f(alpha) = omega^{alpha}.
    We strongly recommend you to implement a virtual one.

    Examples
    --------
    >>> a = Ordinal(6)
    >>> a.latex
    '6'
    >>> b = Ordinal([3, 5, 2])
    >>> b.latex
    '\\omega^{2} \\cdot 3+\\omega \\cdot 5+2'
    >>> print(a+b)
    omega^{2}*3+omega*5+2
    >>> print(b+7)
    omega^{2}*3+omega*5+9
    >>> c = Ordinal({4: 1, 7: 2})
    >>> print(c)
    omega^{7}*2+omega^{4}
    >>> print(omega[4])
    4
    >>> print((omega**omega)[3])
    omega^{3}
    """
    
    __slots__ = ('power_coefs',)
    __match_args__ = __slots__
    __consts: ClassVar[dict[str, Ordinal]] = dict()
    __memory: ClassVar[dict[Ordinal, str]] = dict()
    strict_mode: ClassVar[bool] = _strictmode
    
    MUST = frozenset({
        '__add__', '__radd__',
        '__mul__', '__rmul__',
        '__pow__', '__rpow__',
        '__eq__', '__lt__',
        '__str__', '__repr__', '__hash__',
        'get_latex', 'fundamental_sequence',
        'is_zero', 'is_limit', 'is_successor',
    })
    NEED = frozenset({
        '__ne__', '__le__', '__gt__', '__ge__',
        '__bool__', '__getitem__',
        '__copy__', '__deepcopy__',
        '__pos__', '__abs__',
        '__trunc__', '__ceil__', '__floor__',
        'is_finite', 'is_transfinite',
        'is_gamma', 'is_delta', 'is_prime',
        '_repr_latex_',
    })
    NEEDATTR = frozenset({
        'latex', 'predecessor', 'successor',
    })
    
    def __init__(self, content: ord_init | ORD_MISSING = ORD_MISSING, /):
        # the argument has been formalized in `OrdMeta`.
        content = frozendict(content) or ZERO_DICT  # type: ignore
        self.power_coefs: Final[frozendict[ord_num, Natural]] = content

    @tb_hide(exceptions=(AttributeError, TypeError))
    def __setattr__(self, name: str, value: object) -> None:
        if hasattr(self, name) and name != "strict_mode":
            raise AttributeError(
                f"cannot set {name!r} attribute "
                f"of immutable type {type(self).__name__!r}"
            )
        super().__setattr__(name, value)

    @tb_hide(exceptions=(AttributeError,))
    def __delattr__(self, name: str) -> Never:
        if hasattr(self, name) and name != "strict_mode":
            raise AttributeError(
                f"cannot delete {name!r} attribute "
                f"of immutable type {type(self).__name__!r}"
            )
        super().__delattr__(name)
    
    def __copy__(self) -> Self:
        return self

    def __deepcopy__(self, memo) -> Self:
        return self
    
    def __reduce__(self) -> tuple[type[Ordinal], tuple[ord_map]]:
        return (type(self), (self.power_coefs,))
    
    def __dir__(self):
        return sorted([
            x for x in super().__dir__()
            if(
                not x.startswith('_') or x.endswith("_")
            )and type(self).__dict__.get(x, None) is not None
        ])
    
    def __sizeof__(self) -> int:
        return object.__sizeof__(self) + sys.getsizeof(self.power_coefs)
    
    @tb_hide(exceptions=(OverflowError,))
    def __int__(self) -> int:
        """Try translating an `Ordinal` into an `int`.

        Returns
        -------
        int
            An `int` equals to original `Ordinal`.

        Raises
        ------
        OverflowError
            If the `Ordinal` object is past omega(include),
            it can't translate into an `int`
            because it's transfinite.
        """
        if self.powers[0] == 0:
            return self.power_coefs[0]
        raise OverflowError(
            "the ordinal past omega(include) can't translate into an integer"
        )

    @tb_hide(exceptions=(OverflowError,))
    def __float__(self) -> float:
        """Try translating an `Ordinal` into a `float`.

        Returns
        -------
        float
            A `float` nearly equals to original `Ordinal`.

        Raises
        ------
        OverflowError
            If the `Ordinal` object is finite
            but larger than the max value of `float`
            or the `Ordinal` object is transfinite.
        """
        if self.powers[0] == 0:
            return float(self.power_coefs[0])
        raise OverflowError(
            "the ordinal past omega(include) can't translate into a float"
        )

    @tb_hide(exceptions=(OverflowError,))
    def __complex__(self) -> complex:
        """Try translating an `Ordinal` into a `complex`.

        Returns
        -------
        complex
            A `complex` nearly equals to original `Ordinal`.

        Raises
        ------
        OverflowError
            If the `Ordinal` object is finite
            but larger than the max value of `float`
            or the `Ordinal` object is transfinite.
        """
        return complex(float(self))

    def __bool__(self) -> bool:
        """Translate an `Ordinal` into a `bool`.

        Returns
        -------
        bool
            `True` if the `Ordinal` object doesn't equal to `0`
            else `False`.
        """
        return not self.is_zero()

    def __str__(self) -> str:
        """Return human-readable representation for end-users.

        Returns
        -------
        str
            A formatted string.

        Examples
        --------
        >>> print(Ordinal({4: 2, 2: 1, 1: 4, 0: 3}))
        omega^{4}*2+omega^{2}+omega*4+3
        """
        # NOTICE:
        # We use '{}' to package the power
        # in case the power is another ordinal number.
        return _to_str(self, 'omega', '*', str)

    def __repr__(self) -> str:
        """Return an expression string which can recreate an `Ordinal`.

        Returns
        -------
        str
            A formatted string which can be evaluated by `eval`.

        Examples
        --------
        >>> repr(Ordinal(5))
        'Ordinal({0: 5})'
        >>> repr(Ordinal([3, 4]))
        'Ordinal({1: 3, 0: 4})'
        >>> repr(Ordinal({3: 4}))
        'Ordinal({3: 4})'
        """
        rl = list()
        for power in self.power_coefs:
            coef = self.power_coefs[power]
            rl.append(f'{power!r}: {coef!r}')
        return (
            f"{type(self).__name__}" +
            '({' + ', '.join(rl) + '})'
        )

    def __hash__(self) -> int:
        """Return the hash value of an `Ordinal`.

        Returns
        -------
        int
            The hash value.
        
        Notes
        -----
        The hash value of transfinite ordinal
        is stable across python versions.
        """
        try:
            # a==b => hash(a)==hash(b)
            return hash(int(self))
        except OverflowError:
            return stable_hash_ordinal(self)

    def __eq__(self, value: object) -> bool:
        """Implement equality operator (`==`).

        Parameters
        ----------
        value : object
            Another operand to compare with.

        Returns
        -------
        bool or NotImplemented
            `bool`
                if `value` is an `Ordinal`
                or can translate into an `int`
            `NotImplemented`
                if `value`'s type is not `ord_num`
                    and can't translate into an `int`
                or `value` is an instance of subclass of `Ordinal`
        """
        if not self._check_in_compare(value):
            if isinstance(value, int):
                return False
            if isinstance(value, complex):
                return value.imag == 0 and self == value.real
            try:
                int_value = int(value)
                return (int_value == value) and (self == int_value)
            except (TypeError, ValueError, OverflowError):
                return NotImplemented
        value = Ordinal(value)
        try:
            vp = value.power_coefs
        except AttributeError:
            return NotImplemented
        return self.power_coefs == vp

    @tb_hide
    def __ne__(self, value: object) -> bool:
        """Implement inequality operator (`!=`).

        Parameters
        ----------
        value : object
            Another operand to compare with.

        Returns
        -------
        bool or NotImplemented
            `bool`
                if `value` is an `Ordinal`
                or can translate into an `int`
            `NotImplemented`
                if `value`'s type is not `ord_num`
                    and can't translate into an `int`
                or `value` is an instance of subclass of `Ordinal`
        """
        return not (self == value)

    def __lt__(self, value: object) -> bool:
        """Implement less-than operator (`<`).

        Parameters
        ----------
        value : object
            Another operand to compare with.

        Returns
        -------
        bool or NotImplemented
            `bool`
                if `value` is an `Ordinal`
                or can translate into an `int`
            `NotImplemented`
                if `value`'s type is not `ord_num`
                    and can't translate into an `int`
                or `value` is an instance of subclass of `Ordinal`
        """
        if not self._check_in_compare(value):
            if isinstance(value, int):
                return False
            if isinstance(value, complex) and value.imag == 0:
                return self < value.real
            try:
                _int_value = ceil(value)
                int_value = operator.index(_int_value)
                return self < int_value
            except (TypeError, ValueError, OverflowError):
                return NotImplemented
        value = Ordinal(value)
        try:
            vd = value.power_coefs
        except AttributeError:
            return NotImplemented
        sd = self.power_coefs
        for p1, p2 in zip(self.power_coefs, value.power_coefs):
            if p1 < p2: return True
            if p1 > p2: return False
            if sd[p1] < vd[p2]: return True
            if sd[p1] > vd[p2]: return False
        return len(self.power_coefs) < len(value.power_coefs)

    @tb_hide
    def __le__(self, value: object) -> bool:
        """Implement less-than-or-equal-to operator (`<=`).

        Parameters
        ----------
        value : object
            Another operand to compare with.

        Returns
        -------
        bool or NotImplemented
            `bool`
                if `value` is an `Ordinal`
                or can translate into an `int`
            `NotImplemented`
                if `value`'s type is not `ord_num`
                    and can't translate into an `int`
                or `value` is an instance of subclass of `Ordinal`
        """
        return (self < value) or (self == value)

    @tb_hide
    def __gt__(self, value: object) -> bool:
        """Implement greater-than operator (`>`).

        Parameters
        ----------
        value : object
            Another operand to compare with.

        Returns
        -------
        bool or NotImplemented
            `bool`
                if `value` is an `Ordinal`
                or can translate into an `int`
            `NotImplemented`
                if `value`'s type is not `ord_num`
                    and can't translate into an `int`
                or `value` is an instance of subclass of `Ordinal`
        """
        return not ((self < value) or (self == value))

    @tb_hide
    def __ge__(self, value: object) -> bool:
        """Implement greater-than-or-equal-to operator (`>=`).

        Parameters
        ----------
        value : object
            Another operand to compare with.

        Returns
        -------
        bool or NotImplemented
            `bool` if `value` is an `Ordinal`
            or can translate into an `int`
            `NotImplemented`
                if `value`'s type is not `ord_num`
                    and can't translate into an `int`
                or `value` is an instance of subclass of `Ordinal`
        """
        return not (self < value)

    @tb_hide(exceptions=(ValueError,))
    def __add__(self, value: ord_num) -> Ordinal:
        """Implement addition operator (`+`).

        Parameters
        ----------
        value : ord_num
            The right addend, which means `b` in `a+b`.
        
        Returns
        -------
        Ordinal or NotImplemented
            `Ordinal`
                if `value`'s type is `Ordinal` or `int`.
            'NotImplemented'
                if `value`'s type is not `ord_num`
                or `value` is an instance of subclass of `Ordinal`

        Raises
        ------
        ValueError
            If `value` is less than `0`.

        Notes
        -----
        In ordinal theory,
        the sum depends on the order of addends,
        which means alpha+beta may not equal to beta+alpha.
        """
        try:
            value = operator.index(value)
        except Exception:
            pass
        if isinstance(value, int):
            if value < 0:
                raise ValueError(needOrdinal % 'number')
            newd = {0: value}
            vpm = 0
        elif isinstance(value, Ordinal):
            if type(value) != Ordinal:
                try:
                    value.power_coefs
                except AttributeError:
                    return NotImplemented
            newd = dict(value.power_coefs)
            vpm = value.powers[0]
        else:
            return NotImplemented
        sd = self.power_coefs
        for p in sd:
            if p == vpm:
                newd[p] += sd[p]  # type: ignore
                break
            elif p < vpm:
                break
            newd[p] = sd[p]  # type: ignore
        return Ordinal(newd)

    @tb_hide(exceptions=(ValueError,))
    def __radd__(self, value: int) -> Ordinal:
        """Implement reflected addition operator (`+`).

        Parameters
        ----------
        value : int
            The left append, which means `a` in `a+b`.

        Returns
        -------
        Ordinal or NotImplemented
            `Ordinal`
                if `value` is an `int`.
            `NotImplemented`
                if `value` isn't an `int`.

        Raises
        ------
        ValueError
            If `value` is less than `0`.
        """
        # The value isn't an Ordinal,
        # or Python will call __add__ not __radd__.
        try:
            value = operator.index(value)
        except Exception:
            return NotImplemented
        if value < 0:
            raise ValueError(needOrdinal % 'number')
        if self.powers[0] > 0:
            return self
        return Ordinal(value + self.power_coefs[0])

    @tb_hide(
        exceptions=(ValueError, SubtractionDomainError),
        mode=HideMode.RECURSIVE
    )
    def __sub__(self, value: ord_num) -> Ordinal:
        """Implement subtraction operator (`-`).

        Parameters
        ----------
        value : ord_num
            The subtrahend, which means `b` in `a-b`.

        Returns
        -------
        Ordinal or NotImplemented
            `Ordinal`
                if `value`'s type is `Ordinal` or `int`.
            `NotImplemented`
                if `value`'s type is not `ord_num`
                or `value` is an instance of subclass of `Ordinal`

        Raises
        ------
        ValueError
            If `value` is less than `0`.
        SubtractionDomainError
            If `self` is less than `value`.

        See Also
        --------
        `~Ordinal.right_sub`: The implementation of right subtraction.

        Notes
        -----
        In ordinal theory, there are two subtractions: left and right.
        The `__sub__` implements the left one.
        The left subtraction is a partial operation,
        which means alpha-beta doesn't always make sense.
        It makes sense only when
        alpha is greater than or equals to beta.
        alpha-beta=gamma means beta+gamma=alpha.

        Examples
        --------
        >>> omega-1
        Ordinal({1: 1})
        >>> omega-omega
        Ordinal({0: 0})
        """
        try:
            value = operator.index(value)
        except Exception:
            pass
        if isinstance(value, int):
            if value < 0:
                raise ValueError(needOrdinal % 'number')
            value = Ordinal(value)
        elif isinstance(value, Ordinal):
            try:
                value.power_coefs
            except AttributeError:
                return NotImplemented
        else:
            return NotImplemented
        newd = dict(self.power_coefs)
        sd = self.power_coefs
        vd = value.power_coefs
        for (pa, pb) in zip(sd, vd):
            if pa < pb:
                _sub_out_of_domain()
            if pa > pb:
                return Ordinal(newd)
            # pa == pb
            va = sd[pa]
            vb = vd[pb]
            if va < vb:
                _sub_out_of_domain()
            if va > vb:
                newd[pa] = va - vb
                return Ordinal(newd)
            # va == vb
            del newd[pa]
        if len(sd) < len(vd):
            _sub_out_of_domain()
        return Ordinal(newd)

    @tb_hide(exceptions=(ValueError, SubtractionDomainError))
    def __rsub__(self, value: int) -> Ordinal:
        """Implement reflected subtraction operator (`-`).

        Parameters
        ----------
        value : int
            The minuend, which means `a` in `a-b`.

        Returns
        -------
        Ordinal or NotImplemented
            'Ordinal'
                if `value` is an `int`.
            'NotImplemented'
                if `value` isn't an `int`.

        Raises
        ------
        ValueError
            If `value` is less than `0`.
        SubtractionDomainError
            If `value` is less than `self`.
        """
        # The value isn't an Ordinal,
        # or Python will call __sub__ not __rsub__.
        try:
            value = operator.index(value)
        except Exception:
            return NotImplemented
        if value < 0:
            raise ValueError(needOrdinal % 'number')
        return Ordinal(value) - self

    @tb_hide(exceptions=(ValueError,))
    def __mul__(self, value: ord_num) -> Ordinal:
        """Implement multiplication operator (`*`).

        Parameters
        ----------
        value : ord_num
            The right multiplier, which means `b` in `a*b`.

        Returns
        -------
        Ordinal or NotImplemented
            `Ordinal`
                if `value`'s type is `Ordinal` or `int`.
            `NotImplemented`
                if `value`'s type is not `ord_num`
                or `value` is an instance of subclass of `Ordinal`

        Raises
        ------
        ValueError
            If `value` is less than `0`.

        Notes
        -----
        In ordinal theory,
        the product depends on the order of multipliers,
        which means alpha*beta may not equal to beta*alpha.
        """
        try:
            value = operator.index(value)
        except Exception:
            pass
        if isinstance(value, int):
            if value < 0:
                raise ValueError(needOrdinal % 'number')
            if value == 0:
                return Ordinal['zero']
            elif value == 1:
                return self
            newd = dict(self.power_coefs)
            newd[self.powers[0]] *= value
            return Ordinal(newd)
        if not isinstance(value, Ordinal):
            return NotImplemented
        try:
            value.power_coefs
        except AttributeError:
            return NotImplemented
        if self.is_zero() or value.is_zero():
            return Ordinal['zero']
        newd = dict()
        smp = self.powers[0]
        for p in value.power_coefs:
            coef = value.power_coefs[p]
            if p == 0:
                for p2 in self.power_coefs:
                    newd[p2] = self.power_coefs[p2]
                newd[smp] *= coef
                break
            newd[smp + p] = coef
        return Ordinal(newd)

    @tb_hide(exceptions=(ValueError,))
    def __rmul__(self, value: int) -> Ordinal:
        """Implement reflected multiplication operator (`*`).

        Parameters
        ----------
        value : int
            The left multiplier, which means `a` in `a*b`.

        Returns
        -------
        Ordinal or NotImplemented
            'Ordinal'
                if `value` is an `int`.
            'NotImplemented'
                if `value` isn't an `int`.

        Raises
        ------
        ValueError
            If `value` is less than `0`.
        """
        # The value isn't an Ordinal,
        # or Python will call __mul__ not __rmul__.
        try:
            value = operator.index(value)
        except Exception:
            return NotImplemented
        if value < 0:
            raise ValueError(needOrdinal % 'number')
        if value == 0:
            return Ordinal['zero']
        elif value == 1:
            return self
        newd = dict(self.power_coefs)
        try:
            newd[0] *= value
        except KeyError:
            return self
        return Ordinal(newd)

    @tb_hide
    def __floordiv__(self, value: ord_num) -> Ordinal:
        """Implement floor division operator (`//`).

        Parameters
        ----------
        value : ord_num
            The divisor, which means `b` in `a//b`.

        Returns
        -------
        Ordinal or NotImplemented
            `Ordinal`
                if `value`'s type is `Ordinal` or `int`.
            `NotImplemented`
                if `value`'s type is not `ord_num`
                or `value` is an instance of subclass of `Ordinal`

        Raises
        ------
        ValueError
            If `value` is less than `0`.
        ZeroDivisionError
            If `value` equals to `0`

        See Also
        --------
        `~Ordinal.__mod__`: Return the remainder
        `~Ordinal.__divmod__`: The internally delegated method
            More efficient to get both quotient and remainder.

        Examples
        --------
        >>> omega//2
        Ordinal({1: 1})
        >>> omega//omega
        Ordinal({0: 1})
        """
        return divmod(self, value)[0]

    @tb_hide
    def __rfloordiv__(self, value: int) -> Ordinal:
        """Implement reflected floor division operator (`//`).

        Parameters
        ----------
        value : int
            The dividend, which means `a` in `a//b`.

        Returns
        -------
        Ordinal or NotImplemented
            'Ordinal'
                if `value` is an `int`.
            'NotImplemented'
                if `value` isn't an `int`.

        Raises
        ------
        ValueError
            If `value` is less than `0`.
        ZeroDivisionError
            If `self` equals to `0`
        """
        # The value isn't an Ordinal,
        # or Python will call __floordiv__ not __rfloordiv__.
        try:
            value = operator.index(value)
        except Exception:
            return NotImplemented
        if value < 0:
            raise ValueError(needOrdinal % 'number')
        return Ordinal(value) // self

    @tb_hide
    def __mod__(self, value: ord_num) -> Ordinal:
        """Implement modulo operator (`%`).

        Parameters
        ----------
        value : ord_num
            The divisor, which means `b` in `a%b`.

        Returns
        -------
        Ordinal or NotImplemented
            `Ordinal`
                if `value`'s type is `Ordinal` or `int`.
            `NotImplemented`
                if `value`'s type is not `ord_num`
                or `value` is an instance of subclass of `Ordinal`

        Raises
        ------
        ValueError
            If `value` is less than `0`.
        ZeroDivisionError
            If `value` equals to `0`

        See Also
        --------
        `~Ordinal.__floordiv__`: Return the quotient
        `~Ordinal.__divmod__`: The internally delegated method
            More efficient to get both quotient and remainder.

        Examples
        --------
        >>> omega%2
        Ordinal({0: 0})
        >>> (omega+1)%omega
        Ordinal({0: 1})
        """
        return divmod(self, value)[1]

    @tb_hide
    def __rmod__(self, value: int) -> Ordinal:
        """Implement reflected modulo operator (`%`).

        Parameters
        ----------
        value : int
            The dividend, which means `a` in `a%b`.

        Returns
        -------
        Ordinal or NotImplemented
            'Ordinal'
                if `value` is an `int`.
            'NotImplemented'
                if `value` isn't an `int`.

        Raises
        ------
        ValueError
            If `value` is less than `0`.
        ZeroDivisionError
            If `self` equals to `0`
        """
        # The value isn't an Ordinal,
        # or Python will call __mod__ not __rmod__.
        try:
            value = operator.index(value)
        except Exception:
            return NotImplemented
        if value < 0:
            raise ValueError(needOrdinal % 'number')
        return Ordinal(value) % self

    @tb_hide(exceptions=(TypeError, ValueError,))
    def __pow__(self, value: ord_num,
                modulo: ord_num | None = None) -> Ordinal:
        """Implement power operator (`**`) and `pow()`.

        Parameters
        ----------
        value : ord_num
            The exponent, which means `b` in `a**b` or `pow(a, b, c)`.
        modulo : ord_num or None
            The divisor, which means `c` in `pow(a, b, c)`.

        Returns
        -------
        Ordinal or NotImplemented
            `Ordinal`
                if `value`'s type is `Ordinal` or `int`.
            `NotImplemented`
                if `value`'s type is not `ord_num`
                or `value` is an instance of subclass of `Ordinal`

        Raises
        ------
        ValueError
            If `value` is less than `0`
            or `modulo` is less than or equals to `0`.
        """
        if modulo == 0:
            raise ValueError("pow() 3rd argument cannot be 0")
        if modulo is not None:
            return (self ** value) % modulo
        if not isinstance(value, Ordinal):
            try:
                value = operator.index(value)
            except Exception:
                return NotImplemented
        if value < 0:
            raise ValueError(needOrdinal % 'number')
        if self == 1 or value == 0:
            return Ordinal['one']
        if self == 0 or value == 1:
            return self
        if self.powers[0] == 0:
            return Ordinal(self.power_coefs[0] ** value)
        if isinstance(value, int):
            a = value >> 1  # a = value // 2
            temp = self ** a
            temp *= temp
            if value & 1 == 0:  # if value % 2 == 0:
                return temp
            return temp * self
        try:
            value.power_coefs
        except AttributeError:
            return NotImplemented
        tempd = dict(value.power_coefs)
        tempd[0] = 0
        temp = Ordinal({self.powers[0] * Ordinal(tempd): 1})
        coef = value.get_coef(0)
        if coef == 0:
            return temp
        return temp * (self ** coef)

    @tb_hide(exceptions=(TypeError, ValueError,))
    def __rpow__(self, value: int,
                 modulo: ord_num | None = None) -> Ordinal:
        """Implement reflected power operator (`**`) and `pow()`.

        Parameters
        ----------
        value : int
            The base number, which means `a` in `a**b`.
        modulo : ord_num
            The divisor, which means `c` in `pow(a, b, c)`.

        Returns
        -------
        Ordinal or NotImplemented
            `Ordinal`
                if `value` is an `int`.
            `NotImplemented`
                if `value` isn't an `int`.

        Raises
        ------
        ValueError
            If `value` is less than `0`
            or `modulo` is less than or equals to `0`.
        """
        # The value isn't an Ordinal,
        # or Python will call __pow__ not __rpow__.
        try:
            value = operator.index(value)
        except Exception:
            return NotImplemented
        if value < 0:
            raise ValueError(needOrdinal % 'number')
        if modulo is not None:
            return pow(Ordinal(value), self, modulo)
        if self == 0 or value == 1:
            return Ordinal['one']
        if value == 0:
            return Ordinal['zero']
        coef = 1
        newd = dict()
        for p in self.power_coefs:
            if p == 0:
                coef = value ** self.power_coefs[0]
                break
            newd[p - 1] = self.power_coefs[p]  # type: ignore
        return Ordinal({Ordinal(newd): coef})

    @tb_hide(exceptions=(ValueError, ZeroDivisionError))
    def __divmod__(self, value: ord_num) -> tuple[Ordinal, Ordinal]:
        """Implement `divmod()`.

        Return quotient and remainder as a tuple.

        Parameters
        ----------
        value : ord_num
            The divisor, which means `b` in `divmod(a, b)`.

        Returns
        -------
        tuple[Ordinal, Ordinal] or NotImplemented
            `tuple[Ordinal, Ordinal]`
                if `value`'s type is `Ordinal` or `int`.
            `NotImplemented`
                if `value`'s type is not `ord_num`
                or `value` is an instance of subclass of `Ordinal`

        Raises
        ------
        ValueError
            If `value` is less than `0`.
        ZeroDivisionError
            If `value` equals to `0`

        See Also
        --------
        `~Ordinal.__floordiv__`: Return the quotient
        `~Ordinal.__mod__`: Return the remainder

        Notes
        -----
        In ordinal theory,
        if alpha = beta * gamma + delta (delta < beta),
        divmod(alpha, beta) = (gamma, delta)

        Examples
        --------
        >>> divmod(omega+1, omega)
        (Ordinal({0: 1}), Ordinal({0: 1}))
        """
        try:
            value = operator.index(value)
        except Exception:
            pass
        if isinstance(value, int):
            if value < 0:
                raise ValueError(needOrdinal % 'number')
        elif isinstance(value, Ordinal):
            try:
                value.power_coefs
            except AttributeError:
                return NotImplemented
        else:
            return NotImplemented
        try:
            q, r = divmod(int(self), int(value))
            return Ordinal(q), Ordinal(r)
        except OverflowError:
            pass
        value = Ordinal(value)
        if value.is_zero():
            raise ZeroDivisionError("division by zero")
        q: Ordinal = Ordinal['zero']
        r: Ordinal = self
        pv = value.powers[0]
        while True:
            pr = r.powers[0]
            if pr < pv:
                break
            cr = r.power_coefs[pr]
            if pr == pv:
                k = cr // value.power_coefs[pv]
                try:
                    r -= value*k
                except SubtractionDomainError:
                    k -= 1
                    r -= value*k
                q += k
                break
            g = pr - pv
            q += Ordinal({g: cr})
            r -= Ordinal({pr: cr})
        return q, r

    @tb_hide(exceptions=(ValueError, ZeroDivisionError))
    def __rdivmod__(self, value: int) -> tuple[Ordinal, Ordinal]:
        """Implement reflected `divmod()`.

        Return quotient and remainder as a tuple.

        Parameters
        ----------
        value : ord_num
            The dividend, which means `a` in `divmod(a, b)`.

        Returns
        -------
        tuple[Ordinal, Ordinal] or NotImplemented
            `tuple[Ordinal, Ordinal]`
                if `value`'s type is `Ordinal` or `int`.
            `NotImplemented`
                if `value`'s type is not `ord_num`
                or `value` is an instance of subclass of `Ordinal`

        Raises
        ------
        ValueError
            If `value` is less than `0`.
        ZeroDivisionError
            If `value` equals to `0`
        """
        # The value isn't an Ordinal,
        # or Python will call __divmod__ not __rdivmod__.
        return divmod(Ordinal(value), self)
    
    @tb_hide(exceptions=(TypeError,))
    def __index__(self) -> int:
        try:
            return int(self)
        except OverflowError as e:
            raise TypeError(*e.args) from None
    
    def __ceil__(self) -> Self:
        return self
    
    def __floor__(self) -> Self:
        return self
    
    def __trunc__(self) -> Self:
        return self
    
    def __pos__(self) -> Self:
        return self
    
    def __abs__(self) -> Self:
        return self

    @overload
    def __getitem__(self, n: Natural, /) -> Ordinal:
        ...
    @overload
    def __getitem__(self, n: int_slice,
        /) -> FundamentalSequence:
        ...
    @tb_hide(exceptions=(TypeError, IndexError, ValueError))
    def __getitem__(self, n: Natural | int_slice,
        /) -> Ordinal | FundamentalSequence:
        """Return the `n`-th term of the fundamental sequence.

        Parameters
        ----------
        n : int | slice
            `int`:
                The index.
            `slice`:
                The range of index.

        Returns
        -------
        Ordinal
            The `n`-th term of the fundamental sequence.
        FundamentalSequence
            (Part of) the fundamental sequence.

        Raises
        ------
        TypeError
            If `n` is not an `int` or `slice`.
            The finite `Ordinal` can be seen as `int`.
        IndexError
            If `n` is less than `0`.
        ValueError
            If `n` is an invalid `slice`.
            (strict mode) If `self` is a successor ordinal.

        See Also
        --------
        `~Ordinal.fundamental_sequence`: The internally delegated method
        """
        if isinstance(n, slice):
            return FundamentalSequence(self, n)
        return type(self).fundamental_sequence(self, n)

    def __contains__(self, value: object) -> bool:
        try:
            value = operator.index(value)
        except Exception:
            pass
        if not self._check_in_compare(value):
            return False
        return value < self

    __iter__ = None
    
    @tb_hide(exceptions=(KeyError,))
    def __class_getitem__(cls, name: str) -> Ordinal:
        """Class method to visit important ordinals.

        Parameters
        ----------
        name : str
            The name of the ordinal

        Returns
        -------
        Ordinal
            The corresponding ordinal.

        Raises
        ------
        KeyError
            If no ordinals are named `name`.
        """
        try:
            return cls.__consts[name]
        except KeyError:
            raise KeyError(
                name, "no such constant stored"
            ) from None

    @overload
    @classmethod
    def register[T: type](cls, subclass: T,
                    *, ignore: bool | Container[str] = False
                    ) -> T:
        ...
    @overload
    @classmethod
    def register[T: type](cls, *, ignore: bool | Container[str]
                    ) -> Callable[[T], T]:
        ...
    @classmethod
    @tb_hide
    def register[T: type](cls,
                    subclass: T | ORD_MISSING = ORD_MISSING,
                    *, ignore: bool | Container[str] = False
                    ) -> T | Callable[[T], T]:
        """Class method to register a virtual subclass for `Ordinal`.

        Register `subclass` as a virtual subclass for `Ordinal`,
        which means `issubclass(subclass, Ordinal)` will return `True`.
        There are two ways to use it as a decorator:
            @Ordinal.register
            class xxx:
                ...
        or
            @Ordinal.register(ignore=...)
            class xxx:
                ...
        
        Parameters
        ----------
        subclass : T, optional
            A class who will be registered.
        ignore : bool | Container[str]
            `Container[str]`:
                The methods and attributes
                which you don't want to check or redirect.
            `True`:
                skip all checks and redirections.
            `False` (default):
                accept all checks and redirections.

        Returns
        -------
        T
            `subclass` itself.
        Callable[[T], T]
            `Ordinal.register` with fixed `ignore` argument.

        Raises
        ------
        TypeError
            If the `subclass` isn't a class.
        ExceptionGroup[TypeError]
            Failed in registration, which means:
            1. the `subclass` doesn't implement all necessary methods
            2. one or more necessary methods are covered by attributes
            3. both 1. and 2.

        Warns
        -----
        RuntimeWarning
            If one or more methods
            which have default implementation as an ordinal
            are covered by attributes.

        Notes
        -----
        The necessary methods are listed in `Ordinal.MUST`
        The methods in `Ordinal.NEED` will be given
        the implementation of `Ordinal`
        if `subclass` doesn't implement them.
        The attributes in `Ordinal.NEEDATTR`
        will be given the implementation of `Ordinal`
        if `subclass` doesn't implement it.
        """
        if ignore:
            if ignore is not True:
                ignore = set(ignore)
        else:
            ignore = set()
        @tb_hide
        def actual_register(subclass: T) -> T:
            if not isinstance(subclass, type):
                raise TypeError(f"{subclass!r} is not a class")
            if ignore is True:
                return super(OrdMeta, Ordinal).register(subclass)
            subname: str = subclass.__name__
            errors: list[TypeError] = list()
            needed_methods: set[str] = set(Ordinal.MUST - ignore)
            needed2_methods: set[str] = set(Ordinal.NEED - ignore)
            needed_attrs: set[str] = set(Ordinal.NEEDATTR - ignore)
            blocked: set[str] = set()
            for C in subclass.__mro__:
                if C is object:
                    # the jump here is used to avoid a hidden bug
                    # that methods like __eq__
                    # already have implementation
                    # in class `object`
                    continue
                for attr_or_method in C.__dict__:
                    called = callable(C.__dict__[attr_or_method])
                    if attr_or_method in needed_methods:
                        if called:
                            needed_methods.remove(attr_or_method)
                        else:
                            errors.append(TypeError(
                                "method covered by attribute in "
                                f"class '{subname}'s MRO: "
                                f"{(attr_or_method, C)}"
                            ))
                    elif attr_or_method in needed2_methods:
                        needed2_methods.remove(attr_or_method)
                        if not called:
                            blocked.add(attr_or_method)
                    elif attr_or_method in needed_attrs:
                        needed_attrs.remove(attr_or_method)
            for method in needed_methods:
                errors.append(TypeError(
                    "missing method expected for ordinal "
                    f"in class '{subname}': {method}"
                ))
            if errors:
                raise ExceptionGroup(
                    "failed in registering virtual subclass of 'Ordinal'",
                    errors
                )
            for method in blocked:
                warnings.warn(
                    f"the method '{method}' of "
                    f"'{subname}' is covered by attribute, "
                    "already auto redirected it to default implementation",
                    RuntimeWarning,
                    skip_file_prefixes=_PKG_DIRS
                )
                setattr(subclass, method, Ordinal.__dict__[method])
            for method in needed2_methods:
                setattr(subclass, method, Ordinal.__dict__[method])
            for attr in needed_attrs:
                setattr(subclass, attr, Ordinal.__dict__[attr])
            return super(OrdMeta, Ordinal).register(subclass)
        if subclass is ORD_MISSING:
            return actual_register
        return actual_register(subclass)
    
    @staticmethod
    @tb_hide
    def collect(const_dict: dict[str, Ordinal],
                replace: bool = False) -> None:
        """Collect important ordinals.

        This method allows you to collect important ordinals uniformly,
        when you want to visit them, simply using `Ordinal[name]`.
        
        Parameters
        ----------
        const_dict : dict[str, Ordinal]
            A `dict` containsthe ordinals (as value)
            and their names (as key).
        replace : bool, optional
            Whether you need to replace old values
            if new values have the same names.
            Default value: `False`
        
        Raises
        ------
        ExceptionGroup[TypeError]
            If one or more values of `const_dict`'
            are not `Ordinal` objects.
        
        Warns
        -----
        RuntimeWarning
            If the name is not `str` object.
        """
        errors: list[TypeError] = list()
        consts = Ordinal.__consts
        mem = Ordinal.__memory
        for name, value in const_dict.items():
            if not isinstance(name, str):
                warnings.warn(
                    "It seems like you are registering something "
                    f"with non-str name({name}) into constants dictionary",
                    RuntimeWarning,
                    stacklevel=3
                )
            if not isinstance(value, Ordinal):
                errors.append(TypeError(f"{value} is not an ordinal"))
                continue
            if name not in consts or replace:
                consts[name] = value
                exist = mem.get(value, '')
                exlen = len(exist) or inf
                if(
                    value.is_transfinite() and
                    isinstance(name, str) and not name.startswith(OID) and
                    len(name) < exlen
                ) or replace:
                    mem[value] = name
        if errors:
            raise ExceptionGroup("something is not ordinal", errors)

    @staticmethod
    def _pre_check(content: ord_init | ORD_MISSING = ORD_MISSING,
        /) -> Ordinal | None:
        if content is ORD_MISSING:
            return Ordinal['zero']
        if isinstance(content, Ordinal):
            return content
        return None

    @staticmethod
    def _post_check(content: dict[ord_num, Natural], /) -> Ordinal | None:
        if len(content) == 1:
            power, value = next(iter(content.items()))
            if value == 1 and type(power) not in (int, Ordinal):
                # `power` is an instance of Ordinal's subclass
                # which means `power` should be
                # a fixed point of omega^{alpha}
                # so we shouldn't package it again
                # because it won't make more sense
                return power  # type: ignore
        return None

    @staticmethod
    @tb_hide(exceptions=(TypeError, ValueError))
    def formalize(
        content: Natural | ord_map | ord_seq,
        /) -> dict[ord_num, Natural]:
        """Static method to translate object into formal format.

        Parameters
        ----------
        content : Natural | ord_map | ord_seq
            The object used to build `Ordinal`.

        Returns
        -------
        dict[ord_num, Natural]
            A formalized dict, storing CNF ordinal information.

        Raises
        ------
        TypeError
            If `content`'s type isn't `int`, `ord_num` or `ord_seq`.
        ValueError
            If `content` is an `int` but less than `0`.

        Notes
        -----
        This method will be called in building automatically,
        so you needn't call this method manually.
        """
        try:
            content = operator.index(content)
        except Exception:
            pass
        if isinstance(content, int):
            if content < 0:
                raise ValueError(
                    (needOrdinal % 'number') + f' ({content!r})'
                )
            content = {0: content}
        elif isinstance(content, Sequence):
            try:
                content+''
            except TypeError:
                pass
            else:
                raise TypeError(f"unsupported type: {type(content)!r}")
            content = {
                idx: value
                for idx, value in enumerate(reversed(content))
            }
        elif isinstance(content, Mapping):
            oricontent = content
            content = dict(content)
            for p in oricontent:
                if type(p) == Ordinal and p.powers[0] == 0:
                    power = p.power_coefs[0]
                    coef = content[p]
                    del content[p]
                    content[power] = coef
        else:
            raise TypeError(f"unsupported type: {type(content)!r}")
        powers: dict[ord_num, int] = dict()
        for p in sorted(content, reverse=True):
            if not isinstance(p, Ordinal):
                try:
                    p = operator.index(p)
                except Exception:
                    raise TypeError(
                        (needOrdinal % 'power') + f' ({p!r})'
                    ) from None
                if p < 0:
                    raise ValueError(
                       (needOrdinal % 'power') + f' ({p!r})'
                    )
            v = content[p]
            try:
                v = operator.index(v)
            except Exception:
                raise TypeError(
                    f"the coefficient should be an 'int' object ({v!r})"
                ) from None
            if v < 0:
                raise ValueError(
                    f"the coefficient should be a natural number ({v!r})"
                )
            if v == 0:
                continue
            powers[p] = int(v)
        return powers

    @staticmethod
    @tb_hide(exceptions=(TypeError, IndexError, ValueError))
    def fundamental_sequence(alpha: ord_num, n: Natural, /) -> Ordinal:
        """Static method to get a term of the fundamental sequence.

        Parameters
        ----------
        alpha : ord_num
            The ordinal
            whose `n`-th term of fundamental sequence you want to get.
        n : Natural
            The index.

        Returns
        -------
        Ordinal
            The `n`-th term of the fundamental sequence of `alpha`.

        Raises
        ------
        TypeError
            If `alpha`'s type is not `ord_num`.
            If `n` is not an `int`.
            The finite `Ordinal` can be seen as `int`.
        IndexError
            `n` is less than `0`.
        ValueError
            (strict mode) If `alpha` is a successor ordinal.
        
        See Also
        --------
        `~Ordinal.__getitem__`: The convenience wrapper of this method.

        Notes
        -----
        The fundamental sequence of a limit ordinal
        is a sequence containing smaller ordinals,
        whose supremum is the limit ordinal.
        Successor ordinals don't have a fundamental sequence,
        if you try to get it in the code,
        you will simply get
        its predecessor(unstrict mode)
        or `ValueError`(strict mode).
        """
        if not isinstance(alpha, (Ordinal, Natural)):
            raise TypeError(
                (needOrdinal % 'number') + f' ({alpha!r})'
            )
        alpha = Ordinal(alpha)
        if type(alpha) != Ordinal:
            return type(alpha).fundamental_sequence(alpha, n)
        try:
            n = operator.index(n)
        except Exception:
            raise TypeError("the index should be a natural number") from None
        if n < 0:
            raise IndexError("the index should be a natural number")
        if alpha.is_zero():
            return alpha
        if alpha.is_successor():
            if Ordinal.strict_mode:
                raise ValueError(
                    "successor ordinal doesn't have "
                    "fundamental sequence"
                )
            return alpha.predecessor
        if len(alpha.power_coefs) == 1:
            mp = alpha.powers[0]
            coef = alpha.power_coefs[mp]
            if coef >= 2:
                return Ordinal({mp: coef - 1}) + (Ordinal({mp: 1})[n])
            if isinstance(mp, int):
                mp -= 1
            else:
                if mp.is_limit():
                    return Ordinal({mp[n]: 1})
                newd = dict(mp.power_coefs)
                newd[0] -= 1
                mp = Ordinal(newd)
            return Ordinal({mp: n})
        newd = dict(alpha.power_coefs)
        mp = alpha.powers[-1]
        coef = newd[mp]
        del newd[mp]
        gamma = Ordinal(newd)
        beta = Ordinal({mp: coef})
        return gamma + beta[n]

    def _check_in_compare(self, value: object) -> TypeGuard[ord_num]:
        return isinstance(value, (Ordinal, Natural))

    @tb_hide(exceptions=(TypeError, ValueError))
    def get_coef(self, power: ord_num) -> Natural:
        """Return the coefficient of the corresponding `power`.

        Parameters
        ----------
        power : ord_num
            The power of omega item.

        Returns
        -------
        Natural
            The coefficient of corresponding omega item.

        Raises
        ------
        TypeError
            If `power` is not an `ord_num`.
        ValueError
            If `power` is less than `0`.
        """
        try:
            if not isinstance(power, Ordinal):
                power = operator.index(power)
            return self.power_coefs[power]
        except KeyError:
            if not isinstance(power, Ordinal):
                if not isinstance(power, int):
                    raise TypeError(
                        (needOrdinal % 'power') + f' ({power})'
                    ) from None
                if power < 0:
                    raise ValueError(
                        (needOrdinal % 'power') + f' ({power})'
                    ) from None
            return 0

    def is_zero(self) -> bool:
        """Check whether an `Ordinal` is zero ordinal.

        Returns
        -------
        bool
            `True` if this `Ordinal` is zero ordinal.
            `False` if not.
        """
        return self == Ordinal['zero']

    def is_limit(self) -> bool:
        """Check whether an `Ordinal` is a limit ordinal.

        Returns
        -------
        bool
            `True` if this `Ordinal` is a limit ordinal.
            `False` if not.

        Notes
        -----
        Zero ordinal is deemed as a limit ordinal sometimes,
        but in this method,
        zero ordinal isn't deemed as a limit ordinal.
        """
        return self.get_coef(0) == 0 and self != Ordinal['zero']

    def is_successor(self) -> bool:
        """Check whether an `Ordinal` is a successor ordinal.

        Returns
        -------
        bool
            `True` if this `Ordinal` is a successor ordinal.
            `False` if not.
        """
        return self.get_coef(0) != 0
    
    def is_finite(self) -> bool:
        """Check whether an `Ordinal` is finite.
        
        Returns
        -------
        bool
            `True` if this `Ordinal` is finite.
            `False` if not.
        """
        return self.powers[0] == 0
    
    def is_transfinite(self) -> bool:
        """Check whether an `Ordinal` is transfinite.
        
        Returns
        -------
        bool
            `True` if this `Ordinal` is transfinite.
            `False` if not.
        """
        return not self.is_finite()
    
    def is_gamma(self) -> bool:
        """Check whether an `Ordinal` is a gamma ordinal.
        
        Returns
        -------
        bool
            `True` if this `Ordinal` is a gamma ordinal.
            `False` if not.
        
        Notes
        -----
        An ordinal is a gamma ordinal means that
        it's greater than zero and
        for any alpha and beta which are smaller than it,
        their sum is still smaller than it.
        """
        if self.is_zero():
            return False
        pd = self.power_coefs
        return len(pd) == 1 and pd[self.powers[0]] == 1
    
    def is_delta(self) -> bool:
        """Check whether an `Ordinal` is a delta ordinal.
        
        Returns
        -------
        bool
            `True` if this `Ordinal` is a delta ordinal.
            `False` if not.
        
        Notes
        -----
        An ordinal is a delta ordinal means that
        it's greater than one and
        for any alpha and beta which are smaller than it,
        their product is still smaller than it.
        """
        if self == 2:
            return True
        return self.is_gamma() and Ordinal(self.powers[0]).is_gamma()
    
    def is_prime(self) -> bool:
        """Check whether an `Ordinal` is a prime ordinal.
        
        Returns
        -------
        bool
            `True` if this `Ordinal` is a prime ordinal.
            `False` if not.
        
        Notes
        -----
        An ordinal is a prime ordinal means that
        it's greater than one and
        for any alpha and beta which are smaller than it,
        their product doesn't equal to it.
        """
        if self.is_transfinite():
            if self.is_delta():
                return True
            return self.is_successor() and self.predecessor.is_gamma()
        n = int(self)
        if n < 2:
            return False
        if n%2==0:
            return n==2
        i = 3
        while i <= n//i:
            if n%i==0:
                return False
            i += 2
        return True

    @tb_hide(
        exceptions=(TypeError, ValueError, SubtractionDomainError),
        mode=HideMode.RECURSIVE
    )
    def right_sub(self, value: ord_num, /) -> Ordinal:
        """Implement the right subtraction.

        Parameters
        ----------
        value : ord_num
            The subtrahend.

        Returns
        -------
        Ordinal
            The difference.
        
        Raises
        ------
        TypeError
            If `value`'type isn't `int` or `Ordinal`.
        ValueError
            If `value` is less than `0`.
        SubtractionDomainError
            If doesn't exist `diff` making `diff+value=self` true.

        See Also
        --------
        `~Ordinal.__sub__`: The implementation of left subtraction.

        Notes
        -----
        In ordinal theory, there are two subtractions: left and right.
        The `right_sub` implements the right one.
        The right subtraction is a partial operation,
        which means alpha-beta doesn't always make sense.
        It makes sense only when exists gamma making gamma+beta=alpha.
        alpha-beta=gamma means gamma+beta=alpha
        and doesn't exist smaller gamma making it true.

        Examples
        --------
        >>> (omega+4).right_sub(2)
        Ordinal({1: 1, 0: 2})
        """
        try:
            value = operator.index(value)
        except Exception:
            if isinstance(value, Ordinal):
                try:
                    value.power_coefs
                except AttributeError:
                    _right_out_of_domain(self, value)
            else:
                raise TypeError(needOrdinal % 'number') from None
        else:
            if value < 0:
                raise ValueError(needOrdinal % 'number')
            value = Ordinal(value)
        if value.is_zero():
            return self
        newd = dict(self.power_coefs)
        sp = self.powers
        vp = value.powers
        length = len(vp)
        try:
            for i in range(1, length):
                p = vp[-i]
                coef = value.get_coef(p)
                if sp[-i] != p or newd[p] != coef:
                    _right_out_of_domain(self, value)
                del newd[p]
            p = vp[0]
            coef = value.get_coef(p)
            if sp[-length] != p or newd[p] < coef:
                _right_out_of_domain(self, value)
            newd[p] -= coef
            return Ordinal(newd)
        except IndexError:
            _right_out_of_domain(self, value)
    
    @tb_hide(exceptions=(TypeError, ValueError))
    def natural_add(self, value: ord_num):
        """Implement Hessenberg addition.

        Parameters
        ----------
        value : ord_num
            The second addend.
        
        Returns
        -------
        Ordinal
            The Hessenberg sum.

        Raises
        ------
        TypeError
            If `value`'s type is not `int` or `ord_num`.
        ValueError
            If `value` is less than `0`.

        Notes
        -----
        In ordinal theory,
        the Hessenberg sum
        doesn't depends on the order of addends.
        It just functions like
        normal polynomial addition.
        """
        try:
            if not isinstance(value, Ordinal):
                value = Ordinal(operator.index(value))
        except TypeError:
            raise TypeError(
                needOrdinal % 'number'
            ) from None
        return Ordinal(
            Counter(self.power_coefs)+Counter(value.power_coefs)
        )
    
    @tb_hide(exceptions=(TypeError, ValueError))
    def natural_mul(self, value: ord_num):
        """Implement Hessenberg multiplication.

        Parameters
        ----------
        value : ord_num
            The second multiplier.
        
        Returns
        -------
        Ordinal
            The Hessenberg product.

        Raises
        ------
        TypeError
            If `value`'s type is not `int` or `ord_num`.
        ValueError
            If `value` is less than `0`.

        Notes
        -----
        In ordinal theory,
        the Hessenberg product
        doesn't depends on the order of multipliers.
        It just functions like
        normal polynomial multiplication.
        """
        try:
            if not isinstance(value, Ordinal):
                value = Ordinal(operator.index(value))
        except TypeError:
            raise TypeError(
                needOrdinal % 'number'
            ) from None
        result = Counter()
        for (sp, sc) in self.power_coefs.items():
            for (vp, vc) in value.power_coefs.items():
                result[Ordinal(sp).natural_add(vp)] += sc*vc
        return Ordinal(result)

    def get_latex(self) -> str:
        """Return the LaTeX format string of an `Ordinal`.

        Returns
        -------
        str
            The LaTeX format string of this `Ordinal`.
        """
        return _to_str(self, r'\omega', r' \cdot ', _latex)
    
    @property
    def powers(self) -> tuple[ord_num, ...]:
        "The powers. Read-only."
        return tuple(self.power_coefs)
    
    @property
    @tb_hide(exceptions=(ValueError,))
    def predecessor(self) -> Ordinal | None:
        "The predecessor of an `Ordinal`. Read-only."
        if not self.is_successor():
            if Ordinal.strict_mode:
                raise ValueError(
                    "limit or zero ordinal doesn't have a predecessor"
                )
            return None
        newd = dict(self.power_coefs)
        newd[0] -= 1
        return Ordinal(newd)
    
    @property
    def successor(self) -> Ordinal:
        "The successor of an `Ordinal`. Read-only."
        return self + 1

    latex = property(
        lambda self: self.get_latex(),
        doc="The LaTeX format string of an `Ordinal`. Read-only."
    )
    
    # IPython/Jupyter
    def _repr_latex_(self) -> str:
        "Get the LaTeX format string for rendering in IPython/Jupyter"
        return '$%s$' % self.latex
    
    # json
    def _to_json_dict(self, memo: JsonEnMemo[Ordinal]) -> dict:
        jsond = {"type": "ordinal", TPEXACT: "CNFs"}
        cnf = list()
        if self.is_zero():
            jsond['cnf'] = cnf
            return jsond
        for p,v in self.power_coefs.items():
            if isinstance(p, Ordinal):
                p = p.to_json_dict(memo)
            if v == 1:
                cnf.append(p)
            else:
                cnf.append([p, v])
        jsond["cnf"] = cnf
        return jsond
    
    @json_dict_fromer("CNFs")
    @staticmethod
    @tb_hide
    def _from_json_dict(jsond: dict, memo: JsonDeMemo) -> Ordinal:
        cnfs: ord_map = dict()
        for pair in jsond["cnf"]:
            if isinstance(pair, (dict, str)):
                p = Ordinal.from_json_dict(pair, memo)
                v = 1
            elif isinstance(pair, list):
                p, v = pair
                if isinstance(p, (dict, str)):
                    p = Ordinal.from_json_dict(p, memo)
            else:
                p = pair
                v = 1
            cnfs[p] = v
        return Ordinal(cnfs)
    
    def to_json_dict(
        self,
        memo: JsonEnMemo[Ordinal] | None = None
    ) -> dict | str:
        "Translate an `Ordinal` into a JSON object or its constant name."
        if memo is None:
            memo = JsonEnMemo()
        if self in Ordinal.__memory:
            return Ordinal.__memory[self]
        if self in memo:
            return OID+f"{memo[self]:X}"
        jsond = self._to_json_dict(memo)
        memo.add(self)
        return jsond
    
    @classmethod
    @tb_hide
    def from_json_dict(
        cls,
        jsond: dict | str,
        memo: JsonDeMemo[Ordinal] | None = None
    ) -> Ordinal:
        "Reconstruct an `Ordinal` via a JSON object."
        if memo is None:
            memo = JsonDeMemo()
        if isinstance(jsond, (int, list)):
            raise ValueError(
                "not a json of an 'Ordinal'"
            )
        if isinstance(jsond, str):
            if jsond.startswith(OID):
                try:
                    oid = int(jsond.removeprefix(OID), base=16)
                    return memo[oid]
                except KeyError:
                    raise KeyError(f"missing oid: {oid}") from None
                except ValueError:
                    raise ValueError(f"{jsond} is not an oid") from None
            return Ordinal[jsond]
        if not isinstance(jsond, dict):
            raise TypeError(
                "not a json of an 'Ordinal'"
            )
        if jsond.get("type", None) != "ordinal":
            raise ValueError(
                "not a json dict of an 'Ordinal'"
            )
        type_ = jsond[TPEXACT]
        result = from_json_dicts[type_](jsond, memo)
        memo.add(result)
        return result
    
    def to_json(self) -> str:
        "Translate an `Ordinal` into a JSON object string."
        return json.dumps(self.to_json_dict())
    
    @classmethod
    @tb_hide
    def from_json(cls, jsons: str) -> Ordinal:
        "Reconstruct an `Ordinal` via a JSON object string."
        return cls.from_json_dict(json.loads(jsons))
    
    if pdt_exist:
        # Pydantic
        _KEY_EN = "ordinal_memo_en"
        _KEY_DE = "ordinal_memo_de"
        _INNER = CNFSchema
        _SCHEMA: ClassVar[pdt_core.CoreSchema]
        
        @classmethod
        @tb_hide
        def __get_pydantic_core_schema__(
            cls,
            source_type: Any,
            handler: pdt.GetCoreSchemaHandler
        ) -> pdt_core.CoreSchema:
            schema = handler(cls._INNER)
            cls._SCHEMA = schema
            return pdt_core.core_schema.with_info_plain_validator_function(
                cls._pdt_validate,
                json_schema_input_schema=schema,
                serialization=
                pdt_core.core_schema.plain_serializer_function_ser_schema(
                    cls._pdt_serialize,
                    info_arg=True,
                    when_used="unless-none"
                )
            )
        
        @classmethod
        @tb_hide
        def __get_pydantic_json_schema__(
            cls,
            core_schema: pdt_core.CoreSchema,
            handler: pdt.GetJsonSchemaHandler
        ) -> pdt_json_schema.JsonSchemaValue:
            return handler(cls._SCHEMA)
        
        @classmethod
        @tb_hide(exceptions=(ValueError,))
        def _pdt_validate(
            cls, value: Any,
            info: pdt.ValidationInfo
        ) -> Ordinal:
            memo = cls._memo(info, cls._KEY_DE, JsonDeMemo)
            try:
                if(
                    (
                        isinstance(value, dict) and
                        value.get("type", None) == "ordinal"
                    )
                    or
                    (
                        isinstance(value, str) and
                        value.startswith(OID)
                    )
                ):
                    return cls.from_json_dict(value, memo)
                return cls(value)
            except (TypeError, KeyError) as e:
                raise ValueError(*e.args) from None
        
        @classmethod
        def _pdt_serialize[T: Ordinal](
            cls: type[T], value: T,
            info: pdt.SerializationInfo
        ) -> dict:
            if not info.mode_is_json():
                return value
            memo = cls._memo(info, cls._KEY_EN, JsonEnMemo)
            return value.to_json_dict(memo)
        
        @staticmethod
        def _memo[T: JsonEnMemo | JsonDeMemo](
            info: pdt.ValidationInfo | pdt.SerializationInfo,
            key: str, factory: type[T]
        ):
            context: MutableMapping = info.context
            if context is None:
                return factory()
            memo = context.get(key)
            if memo is None:
                memo = factory()
                context[key] = memo
            return memo


consts = dict()
consts['zero'] = Ordinal(0)
consts['one'] = Ordinal(1)
omega: Final[Ordinal] = Ordinal({1: 1})
consts['omega'] = omega
Ordinal.collect(consts)
dir(Ordinal["one"])
del consts

__all__ = [
    "Ordinal", 'omega',
    'ord_num', 'ord_map', 'ord_seq', 'ord_init', 'int_slice'
]
