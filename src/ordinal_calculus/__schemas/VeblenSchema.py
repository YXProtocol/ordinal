# /_schemas/VeblenSchema.py

from typing import Literal

from .OrdSchema import OrdSchema, OrdAtom


class VeblenSchema(OrdSchema):
    tp_exact: Literal["Veblen"]
    args: list[tuple[OrdAtom, OrdAtom] | OrdAtom]
