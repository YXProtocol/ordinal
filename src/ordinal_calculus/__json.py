# /__json.py

from typing import Final
from collections.abc import Callable, Iterable

type json_dict_fromer_func[T] = Callable[
    [dict | str, JsonDeMemo[T] | None], T
]
type json_dict_fromer_deco[T] = Callable[
    [json_dict_fromer_func[T]], json_dict_fromer_func[T]
]

OID: Final[str] = "oid="
TPEXACT: Final[str] = "tp_exact"
from_json_dicts: dict[str, json_dict_fromer_func] = dict()


def json_dict_fromer(label: str) -> json_dict_fromer_deco:
    def deco[T](func: json_dict_fromer_func[T]) -> json_dict_fromer_func[T]:
        from_json_dicts[label] = func
        return func
    return deco


class JsonEnMemo[T](dict[T, int]):
    def __init__(
        self,
        iterable: Iterable[tuple[T, int]] | None = None
    ):
        if iterable is None:
            iterable = ()
        super().__init__(iterable)
        self.__ip = 0
    def add(self, key: T):
        self[key] = self.__ip
        self.__ip+=1


class JsonDeMemo[T](dict[int, T]):
    def __init__(
        self,
        iterable: Iterable[tuple[int, T]] | None = None
    ):
        if iterable is None:
            iterable = ()
        super().__init__(iterable)
        self.__ip = 0
    def add(self, value: T):
        self[self.__ip] = value
        self.__ip+=1
