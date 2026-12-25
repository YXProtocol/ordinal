# /natural.py

import operator
from typing import overload, final, Any, Never, SupportsInt, SupportsIndex

from tb_hide import tb_hide

type ConvertibleToInt = SupportsInt | SupportsIndex | str | bytes | bytearray


class __NaturalMeta(type):
    def __instancecheck__(cls, obj: Any, /) -> bool:
        try:
            obj = operator.index(obj)
            return obj >= 0
        except Exception:
            return False


@final
class Natural(int, metaclass=__NaturalMeta):
    "Integer which >= 0"
    
    @overload
    def __new__(cls, x: ConvertibleToInt, /) -> int:
        ...
    
    @overload
    def __new__(cls, x: str | bytes | bytearray, /,
                base: SupportsIndex) -> int:
        ...
    
    @tb_hide
    def __new__(cls, x: ConvertibleToInt, /,
                base: SupportsIndex | None = None) -> int:
        x = int(x, base) if base is not None else int(x)
        if x < 0:
            raise ValueError("negative integer")
        return x
    
    @tb_hide
    def __init_subclass__(cls, **_kwargs: Any) -> Never:
        raise TypeError(f"can't inherit class '{Natural.__qualname__}'")
    
    @tb_hide
    def __init__(self, *_args: Any, **_kwargs: Any) -> Never:
        raise TypeError(f"can't instantiate class '{Natural.__qualname__}'")


del __NaturalMeta

__all__ = ["Natural"]
