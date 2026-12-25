# /ordmeta.py

from abc import ABCMeta
from functools import wraps
from collections.abc import Callable, MutableMapping
import inspect

from tb_hide import tb_hide, HideMode

from .__hash import stable_hash_ordinal

ORD_SIGN = sentinel("ORD_SIGN")
ORD_MISSING = sentinel("ORD_MISSING")


def sig_free_self(func: Callable) -> inspect.Signature:
    sig = inspect.signature(func)
    new_params = list()
    for p in sig.parameters.values():
        if p.name == 'self':
            continue
        new_params.append(p)
    return sig.replace(parameters=new_params)


class OrdMeta(ABCMeta):
    _OrdMeta__interface: inspect.Signature
    _OrdMeta__hashv: int
    __metas: dict[tuple[str, str], type[OrdMeta]] = dict()
    
    def __new__(
        mcls,
        name: str,
        bases: tuple[type],
        namespace: MutableMapping
    ) -> OrdMeta:
        sign: tuple[str, str] = (
            namespace['__module__'], namespace['__qualname__']
        )
        for method in {'__init__', 'formalize'}:
            if not callable(namespace.get(method, None)):
                raise TypeError(f"{name!r} missing method: '{method}'")
        try:
            meta = OrdMeta[sign]
        except KeyError:
            pass
        else:
            if mcls is OrdMeta:
                return meta(name, bases, namespace)
            if meta is mcls:
                return super(OrdMeta, mcls).__new__(mcls, name, bases, namespace)
        
        init = namespace['__init__']
        namespace['_OrdMeta__interface'] = sig_free_self(init)
        namespace['_OrdMeta__hashv'] = stable_hash_ordinal(
            sign,
            OrdMeta
        )
        
        metabases = list()
        for C in bases:
            if isinstance(C, OrdMeta):
                metabases.append(OrdMeta[C])
        metabases = tuple(metabases) or (OrdMeta,)
        
        meta = type(
            f"OrdMeta[{sign}]",
            metabases,
            {
                '__call__': tb_hide(
                    wraps(init)(OrdMeta._OrdMeta__actual_call),
                    mode=HideMode.RECURSIVE
                ),
                '__class_getitem__': None
            }
        )
        OrdMeta.__metas[sign] = meta
        cls = meta(name, bases, namespace)
        return cls
    
    def __hash__(cls) -> int:
        return cls._OrdMeta__hashv

    @tb_hide(exceptions=(KeyError,))
    def __class_getitem__(
        mcls,
        sign: type | tuple[str, str]
    ) -> type[OrdMeta]:
        if isinstance(sign, type):
            sign = (sign.__module__, sign.__qualname__)
        try:
            return mcls.__metas[sign]
        except KeyError:
            raise KeyError(f"no metaclass named 'OrdMeta[{sign}]'") from None

    # noinspection PyPep8Naming
    def _OrdMeta__actual_call(cls, *args, **kwargs):
        try:
            cls._OrdMeta__interface.bind(*args, **kwargs)
        except TypeError as exc:
            exc.__context__ = None
            ex_args = list(exc.args)
            msg = ex_args[0]
            if msg.startswith('too'):
                msg = 'receiving ' + msg
            ex_args[0] = f"{cls.__init__.__qualname__}() " + msg
            exc.args = tuple(ex_args)
            raise
        try:
            f = cls._pre_check
        except AttributeError:
            pass
        else:
            check = f(*args, **kwargs)
            if check is not None:
                return check
        content = cls.formalize(*args, **kwargs)
        if isinstance(content, tuple) and content[0] == ORD_SIGN:
            args = content[1]
            kwargs = content[2]
        else:
            args = (content,)
            kwargs = dict()
        try:
            f = cls._post_check
        except AttributeError:
            pass
        else:
            check = f(*args, **kwargs)
            if check is not None:
                return check
        return super().__call__(*args, **kwargs)


__all__ = ["OrdMeta", "ORD_SIGN", "ORD_MISSING"]
