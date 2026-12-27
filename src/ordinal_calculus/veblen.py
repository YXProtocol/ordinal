# ordinal/veblen.py
"""Provide transfinite veblen function to build larger ordinals.

The module contains a class `Veblen`
to expand the supremem of encoded ordinals to LVO.
"""

import numbers, operator
from typing import Unpack, Final, Never, Literal, ClassVar
from collections.abc import Mapping, Sequence, Callable
lazy import sys

from tb_hide import tb_hide

from .ordmeta import OrdMeta
from .natural import Natural
from .ordinal import ord_seq, ord_num, Ordinal, omega
from .ordinal import _strictmode, needOrdinal, _latex
from .__json import json_dict_fromer
from .__json import JsonEnMemo, JsonDeMemo, TPEXACT

from .ordinal import pdt_exist
if pdt_exist:
    lazy import pydantic_core as pdt_core  # pyright: ignore[reportMissingImports]
    lazy from .__schemas.VeblenSchema import VeblenSchema

type arg_map = Mapping[ord_num, ord_num]


def _to_str(alpha: Veblen, funcstr: str, handle: Callable) -> str:
    return funcstr+"({0})".format(
        ', '.join(
            f"{handle(alpha.args[pos])}@{handle(pos)}"
            for pos in alpha.args
        )
    )


@Ordinal.register
class Veblen(numbers.Number, metaclass=OrdMeta):
    r"""The transfinite veblen function ordinals.
    
    Parameters
    ----------
    args : tuple[ord_num, ...] | tuple[ord_seq | arg_map]
        The arguments of veblen function
    
    Raises
    ------
    TypeError
        If `args` contains something whose type is not `ord_num`.
    ValueError
        If `args` contains something is negative `int` object(s).
    
    Attributes
    ----------
    strict_mode : bool
        The strict mode. Default value: `False`
        The same object of `Ordinal`.
    latex : str
        The LaTeX format string of the `Veblen`. Read-only.
    
    Methods
    -------
    fundamental_sequence(alpha, n)
        (static method) get `n`-th term of
                        the fundamental sequence of `alpha`
    get_arg(position)
        get the argument at this position
    is_zero()
        check whether the ordinal is zero ordinal
    is_limit()
        check whether the ordinal is a limit ordinal
    is_successor()
        check whether the ordinal is a successor ordinal
    right_sub(value)
        get smallest `diff` making `diff+value=self` true
    
    Examples
    --------
    >>> Veblen(1, 0)
    Veblen({1: 1})
    >>> Veblen(1, 0)[4]
    Ordinal({Ordinal({Ordinal({1: 1}): 1}): 1})
    """
    
    __slots__ = ('args',)
    strict_mode: bool = _strictmode
    
    def __init__(self,
                 *args: Unpack[
                     tuple[ord_num, ...] | tuple[ord_seq | arg_map]
                 ]):
        # the arguments have been formalized in `OrdMeta`.`
        self.args: Final[frozendict[ord_num, ord_num]] = frozendict(args[0])
    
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
        if hasattr(self, name):
            raise AttributeError(
                f"cannot delete {name!r} attribute "
                f"of immutable type {type(self).__name__!r}"
            )
        super().__delattr__(name)
    
    __copy__ = Ordinal.__copy__
    __deepcopy__ = Ordinal.__deepcopy__
    
    def __reduce__(self) -> tuple[type[Ordinal], tuple[arg_map]]:
        return (type(self), (self.args,))
    
    def __dir__(self):
        return sorted([
            x for x in super().__dir__()
            if(
                not x.startswith('_') or x.endswith("_")
            )and type(self).__dict__.get(x, None) is not None
        ])
    
    def __sizeof__(self) -> int:
        return object.__sizeof__(self) + sys.getsizeof(self.args)
    
    @tb_hide(exceptions=(OverflowError,))
    def __int__(self) -> Never:
        raise OverflowError(
            "the ordinal past omega(include) can't translate into an integer."
        )

    __index__ = __int__

    @tb_hide(exceptions=(OverflowError,))
    def __float__(self) -> Never:
        raise OverflowError(
            "the ordinal past omega(include) can't translate into a float."
        )

    __complex__ = __float__
    
    def __str__(self) -> str:
        """Return human-readable representation for end-users.
        
        Returns
        -------
        str
            A formatted string.

        Examples
        --------
        >>> print(Veblen({4: 2, 2: 1, 1: 4, 0: 3}))
        phi(2@4, 1@2, 4@1, 3@0)
        """
        return _to_str(self, 'phi', str)
    
    def __repr__(self) -> str:
        """Return an expression string which can recreate a `Veblen`.

        Returns
        -------
        str
            A formatted string which can be evaluated by `eval`.

        Examples
        --------
        >>> repr(Veblen(5, 2))
        'Veblen({1: 5, 0: 2})'
        >>> repr(Veblen([3, 4]))
        'Veblen({1: 3, 0: 4})'
        >>> repr(Veblen({3: 4}))
        'Veblen({3: 4})'
        """
        rl = list()
        for pos in self.args:
            arg = self.args[pos]
            rl.append(f'{pos!r}: {arg!r}')
        return (
            f"{type(self).__name__}" +
            '({' + ', '.join(rl) + '})'
        )
    
    def __hash__(self) -> int:
        """Return the hash value of a `Veblen`.

        Returns
        -------
        int
            The hash value.
        """
        return Ordinal.__hash__(self)
    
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
        """
        if not isinstance(value, (int, Ordinal)):
            return NotImplemented
        if not isinstance(value, Veblen):
            return False
        return self.args == value.args
    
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
        """
        try:
            value = operator.index(value)
        except Exception:
            pass
        if isinstance(value, int):
            return False
        if not isinstance(value, Ordinal):
            return NotImplemented
        if not isinstance(value, Veblen):
            if self <= value.powers[0]:
                return True
            return False
        positions = list(
            (set(self.args) | set(value.args)) - {0}
        )
        positions.sort()
        for pos in positions:
            s_arg = self.get_arg(pos)
            v_arg = value.get_arg(pos)
            if s_arg == v_arg:
                continue
            new_s_args = dict()
            new_v_args = dict()
            for s_pos in self.args:
                if s_pos < pos:
                    break
                new_s_args[s_pos - pos] = self.args[s_pos]
            for v_pos in value.args:
                if v_pos < pos:
                    break
                new_v_args[v_pos - pos] = value.args[v_pos]
            a = Veblen(new_s_args)
            b = Veblen(new_v_args)
            if a < b:
                return self.get_arg(0) < value
            elif a == b:
                break
            else:
                return self < value.get_arg(0)
        return self.get_arg(0) < value.get_arg(0)
    
    __add__ = Ordinal.__add__
    __radd__ = Ordinal.__radd__
    __sub__ = Ordinal.__sub__
    __rsub__ = Ordinal.__rsub__
    __mul__ = Ordinal.__mul__
    __rmul__ = Ordinal.__rmul__
    __floordiv__ = Ordinal.__floordiv__
    __rfloordiv__ = Ordinal.__rfloordiv__
    __mod__ = Ordinal.__mod__
    __rmod__ = Ordinal.__rmod__
    __pow__ = Ordinal.__pow__
    __rpow__ = Ordinal.__rpow__
    __divmod__ = Ordinal.__divmod__
    __rdivmod__ = Ordinal.__rdivmod__
    __contains__ = Ordinal.__contains__
    
    @staticmethod
    def _pre_check(*args: Unpack[
        tuple[ord_num, ...] | tuple[ord_seq | arg_map]
        ]) -> Ordinal | None:
        if len(args) == 1:
            content = args[0]
            if isinstance(content, (int, Ordinal)):
                return Ordinal({content: 1})
        if len(args) == 0:
            return Ordinal["one"]
        return None
    
    @staticmethod
    def _post_check(*args: Unpack[
        tuple[dict[ord_num, ord_num]]
        ]) -> Ordinal | None:
        args = args[0]
        if len(args) == 0:
            return Ordinal["one"]
        if len(args) == 1 and 0 in args:
            return Ordinal({args[0]: 1})
        return None
    
    @staticmethod
    @tb_hide(exceptions=(TypeError, ValueError))
    def formalize(*args: Unpack[
        tuple[ord_num, ...] | tuple[ord_seq | arg_map]
        ]) -> dict[ord_num, ord_num]:
        """Static method to translate object into formal format.

        Parameters
        ----------
        args : tuple[ord_num, ...] | tuple[ord_seq | arg_map]
            The arguments used to build `Veblen`.

        Returns
        -------
        dict[ord_num, ord_num]
            A formalized dict, storing information of arguments.

        Raises
        ------
        TypeError
            If `args` contains something
                whose type isn't `int` or `ord_num`
            or `args` contains more than one `ord_seq` or `arg_map`
        ValueError
            If `args` contains something less than `0`.

        Notes
        -----
        This method will be called in building automatically,
        so you needn't call this method manually.
        """
        if len(args) > 1:
            if isinstance(args[0], (Sequence, Mapping)):
                raise TypeError(
                    "Veblen.formalize takes 1 positional "
                    "sequence or mapping argument "
                    f"but {len(args)} were given"
                )
        else:
            args = args[0]
        if isinstance(args, Sequence):
            args = {
                idx: value
                for idx, value in enumerate(reversed(args))
            }
        elif isinstance(args, Mapping):
            oriargs = args
            args = dict(args)
            for p in oriargs:
                if type(p) == Ordinal and p.powers[0] == 0:
                    pos = p.power_coefs[0]
                    arg = args[p]
                    del args[p]
                    args[pos] = arg
        else:
            # noinspection PyStringConversionWithoutDunderMethod
            raise TypeError(f"unsupported type: {type(args).__name__}")
        handled: dict[ord_num, ord_num] = dict()
        for p in sorted(args, reverse=True):
            if not isinstance(p, Ordinal):
                try:
                    p = operator.index(p)
                except Exception:
                    pass
                if not isinstance(p, int):
                    raise TypeError(
                        (needOrdinal % 'position') + f" ({p})"
                    )
                if p < 0:
                    raise ValueError(
                        (needOrdinal % 'position') + f" ({p})"
                    )
            v = args[p]
            try:
                v = operator.index(v)
            except Exception:
                pass
            if not isinstance(v, int):
                if not isinstance(v, Ordinal):
                    raise TypeError(
                        "the argument should be an 'int' or `Ordinal` object "
                        f"({v})"
                    )
            else:
                v = int(v)
            if v < 0:
                raise ValueError(
                    "the argument should be an ordinal number "
                    f"({v})"
                )
            if v == 0:
                continue
            handled[p] = v
        # normalize
        if not handled:
            return dict()
        arg_positions = list(handled)
        sigma = arg_positions[-1]
        rho = handled[sigma]
        if not isinstance(rho, Veblen):
            return handled
        beta = 1
        for pos in reversed(rho.args):
            if pos == 0:
                continue
            beta = pos
            break
        if sigma >= beta:
            return handled
        alpha = rho.args[beta]
        delta = handled.get(beta, 0)
        if delta >= alpha:
            return handled
        handled_copy = handled.copy()
        handled_copy[beta] = handled_copy[sigma] = 0
        rho_copy = dict(rho.args)
        rho_copy[beta] = rho_copy[0] = 0
        del handled_copy[beta]
        del handled_copy[sigma]
        del rho_copy[beta]
        del rho_copy[0]
        handled_copy = frozendict(handled_copy)
        rho_copy = frozendict(rho_copy)
        if handled_copy == rho_copy:
            return {0: rho}
        checker = _FakeVeblen(handled)
        value = max(set(handled.keys())|set(handled.values())|{0})
        if not (value < checker):
            return {0:value}
        return handled
    
    @staticmethod
    @tb_hide(exceptions=(TypeError, IndexError, ValueError))
    def fundamental_sequence(lambda_: Veblen, n: Natural, /) -> Ordinal:
        try:
            n = operator.index(n)
        except Exception:
            raise TypeError(
                "the index should be a natural number"
            ) from None
        if n < 0:
            raise IndexError("the index should be a natural number")
        if not isinstance(lambda_, (Ordinal, Natural)):
            raise TypeError(
                (needOrdinal % 'number') + f" ({lambda_})"
            )
        lambda_ = Ordinal(lambda_)
        if type(lambda_) != Veblen:
            return type(lambda_).fundamental_sequence(lambda_, n)
        gamma = Ordinal(lambda_.get_arg(0))
        gz = gamma.is_zero()
        gt = 0 if gz else (1 if gamma.is_limit() else -1)
        newd = dict(lambda_.args)
        if gz:
            beta = lambda_.arg_positions[-1]
        else:
            beta = lambda_.arg_positions[-2]
        alpha = Ordinal(lambda_.get_arg(beta))
        beta = Ordinal(beta)
        abstate = alpha.is_limit() * 2 + beta.is_limit()
        match((abstate, gt)):
            case (_, 1):
                newd[0] = gamma[n]
                return Veblen(newd)
            case (0, x):
                if n == 0:
                    if x == 0:
                        return Ordinal["zero"]
                    newd[0] = gamma.predecessor
                    return Veblen(newd) + 1
                newd[0] = 0
                newd[beta] = alpha.predecessor
                newd[beta.predecessor] = lambda_[n-1]
                return Veblen(newd)
            case (1, 0):
                newd[beta] = alpha.predecessor
                newd[beta[n]] = 1
                return Veblen(newd)
            case (2, 0) | (3, 0):
                newd[beta] = alpha[n]
                return Veblen(newd)
            case (x, -1):
                newd2 = newd.copy()
                newd2[0] = gamma.predecessor
                newd[0] = 0
                newd[beta] = alpha.predecessor if x == 1 else alpha[n]
                newd[
                    beta[n] if x != 2 else beta.predecessor
                ] = Veblen(newd2) + 1
                return Veblen(newd)
    fundamental_sequence.__doc__ = Ordinal.fundamental_sequence.__doc__
    
    _check_in_compare = Ordinal._check_in_compare
    get_coef = Ordinal.get_coef
    
    @tb_hide(exceptions=(TypeError, ValueError))
    def get_arg(self, position: ord_num) -> ord_num:
        """Get the argument at the position.
        
        Parameters
        ----------
        position: ord_num
            The position of argument list.
        
        Returns
        -------
        ord_num
            The argument at the position.
        
        Raises
        ------
        TypeError
            If `position` is not an `ord_num`.
        ValueError
            If `position` is less than `0`.
        """
        try:
            position = operator.index(position)
        except Exception:
            pass
        try:
            return self.args[position]
        except KeyError:
            if not isinstance(position, Ordinal):
                if not isinstance(position, int):
                    raise TypeError(
                        (needOrdinal % 'position') + f" {position}"
                    ) from None
                if position < 0:
                    raise ValueError(
                        (needOrdinal % 'position') + f" {position}"
                    ) from None
            return 0
    
    def is_zero(self) -> Literal[False]:
        return False
    is_zero.__doc__ = Ordinal.is_zero.__doc__
    
    def is_limit(self) -> Literal[True]:
        return True
    is_limit.__doc__ = Ordinal.is_limit.__doc__
    
    def is_successor(self) -> Literal[False]:
        return False
    is_successor.__doc__ = Ordinal.is_successor.__doc__
    
    right_sub = Ordinal.right_sub
    natural_add = Ordinal.natural_add
    natural_mul = Ordinal.natural_mul
    
    def get_latex(self) -> str:
        """Return the LaTeX format string of a `Veblen`.

        Returns
        -------
        str
            The LaTeX format string of this `Veblen`.
        """
        return _to_str(self, r'\varphi', _latex)
    
    @property
    def arg_positions(self) -> tuple[ord_num, ...]:
        return tuple(self.args)
    
    @property
    def powers(self) -> tuple[Veblen]:
        return (self,)
    
    @property
    def power_coefs(self) -> frozendict[Veblen, Literal[1]]:
        return frozendict({self: 1})
    
    # json
    def _to_json_dict(self, memo: JsonEnMemo[Ordinal]) -> dict:
        jsond = {"type": "ordinal", TPEXACT: "Veblen"}
        args = list()
        for p,v in self.args.items():
            if isinstance(p, Ordinal):
                p = p.to_json_dict(memo)
            if v == 1:
                args.append(p)
            else:
                args.append([p, v])
        jsond["args"] = args
        return jsond
    
    @json_dict_fromer("Veblen")
    @staticmethod
    @tb_hide
    def _from_json_dict(jsond: dict, memo: JsonDeMemo) -> Ordinal:
        args: arg_map = dict()
        for pair in jsond["args"]:
            if isinstance(pair, (dict, str)):
                p = Ordinal.from_json_dict(pair, memo)
                a = 1
            elif isinstance(pair, list):
                p, a = pair
                if isinstance(p, (dict, str)):
                    p = Ordinal.from_json_dict(p, memo)
                if isinstance(a, (dict, str)):
                    a = Ordinal.from_json_dict(a, memo)
            else:
                p = pair
                a = 1
            args[p] = a
        return Veblen(args)
    
    to_json_dict = Ordinal.to_json_dict
    from_json_dict = Ordinal.from_json_dict
    to_json = Ordinal.to_json
    from_json = Ordinal.from_json
    
    if pdt_exist:
        # Pydantic
        _KEY_EN = Ordinal._KEY_EN
        _KEY_DE = Ordinal._KEY_DE
        _INNER = VeblenSchema
        _SCHEMA: ClassVar[pdt_core.CoreSchema]
        
        __get_pydantic_core_schema__ = Ordinal.__get_pydantic_core_schema__
        __get_pydantic_json_schema__ = Ordinal.__get_pydantic_json_schema__
        _pdt_validate = Ordinal._pdt_validate
        _pdt_serialize = Ordinal._pdt_serialize
        _memo = Ordinal._memo


@Veblen.register
class _FakeVeblen:
    def __init__(self, args):
        self.args = frozendict(args)
    __eq__ = Veblen.__eq__
    __ne__ = Veblen.__ne__
    ___lt__ = Veblen.__lt__
    ___gt__ = Veblen.__gt__
    ___le__ = Veblen.__le__
    ___ge__ = Veblen.__ge__
    get_arg = Veblen.get_arg


consts = {
    "epsilon_0": Veblen(1, 0),
    "zeta_0": Veblen(2, 0),
    "Gamma_0": Veblen(1, 0, 0),
    "ACO": Veblen(1, 0, 0, 0),
    "SVO": Veblen({omega: 1})
}
consts["FSO"] = consts["Gamma_0"]
Ordinal.collect(consts)
del consts

__all__ = ["Veblen", "arg_map"]
