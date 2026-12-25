# /__hash.py

import hashlib
from sys import hash_info

hash_bytes = hash_info.width // 8


def stable_hash_ordinal(obj, owner: type | None = None) -> int:
    if owner is None:
        owner = type(obj)
    if not isinstance(obj, str):
        obj = repr(obj)
    h = hashlib.blake2b(
        digest_size=hash_bytes, person=b'<{Ordinal-Hash}>'
    )
    obj_bytes = obj.encode("utf-8")
    h.update(owner.__qualname__.encode('utf-8'))
    h.update(b'\xff\x00')
    h.update(obj_bytes)
    hashv = int.from_bytes(
        h.digest(), "big", signed=True
    )
    if hashv == -1:
        return -2
    return hashv
