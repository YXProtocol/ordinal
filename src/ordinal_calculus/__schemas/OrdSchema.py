# /_schemas/OrdSchema.py

import re
from typing import Literal, ClassVar, Annotated, Any
from typing import get_origin, get_args

from pydantic import (
    BaseModel, ConfigDict, Field,
    GetCoreSchemaHandler, GetJsonSchemaHandler,
    AfterValidator
)
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import CoreSchema, core_schema
from pydantic_core import PydanticCustomError

from tb_hide import tb_hide

lazy from ..ordinal import Ordinal
from ..__json import OID, TPEXACT


class OrdSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")
    __registries: ClassVar[dict[str, type[OrdSchema]]] = dict()
    __ord_schema_root__: ClassVar[bool] = True
    __busy: ClassVar[bool] = False
    
    type: Literal["ordinal"]
    tp_exact: str
    
    @tb_hide
    def __new__(cls, *args: Any, **kwargs: Any) -> OrdSchema:
        if cls is OrdSchema:
            raise TypeError(
                f"Can't instantiate abstract class {cls.__name__}"
            )
        return super().__new__(cls)
    
    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        # prevent infinite recursion
        cls.__get_pydantic_core_schema__ = None
        cls.__get_pydantic_json_schema__ = None
    
    @classmethod
    @tb_hide
    def __pydantic_init_subclass__(cls, **kwargs: Any) -> None:
        super().__pydantic_init_subclass__(**kwargs)
        field = cls.model_fields.get(TPEXACT)
        if field is None:
            return
        ann = field.annotation
        if get_origin(ann) is not Literal:
            return
        label = get_args(ann)[0]
        if not isinstance(label, str):
            raise TypeError(
                "'tp_exact' should be a str"
            )
        registries = OrdSchema.__registries
        exisiting = registries.get(label, None)
        if exisiting is not None and exisiting is not cls:
            raise ValueError(
                f"label({label!r}) conflicts with {exisiting!r}"
            )
        registries[label] = cls
    
    @classmethod
    @tb_hide
    def __get_pydantic_core_schema__(
        cls,
        source: type[OrdSchema],
        handler: GetCoreSchemaHandler
    ) -> CoreSchema:
        if not cls.__dict__.get("__ord_schema_root__", False):
            return handler.generate_schema(source)
        common_input = core_schema.typed_dict_schema({
            "type": core_schema.typed_dict_field(
                core_schema.literal_schema(["ordinal"])
            ),
            "tp_exact": core_schema.typed_dict_field(
                core_schema.str_schema()
            ),
        })
        return core_schema.no_info_plain_validator_function(
            cls._validate,
            json_schema_input_schema=common_input,
            serialization=core_schema.plain_serializer_function_ser_schema(
                cls._serialize,
                info_arg=True,
                when_used="unless-none"
            )
        )
    
    @classmethod
    @tb_hide
    def __get_pydantic_json_schema__(
        cls,
        core_schema_: CoreSchema,
        handler: GetJsonSchemaHandler
    ) -> JsonSchemaValue:
        if not cls.__dict__.get("__ord_schema_root__", False):
            return handler(core_schema_)
        if cls.__busy:
            # return {"$ref": "#OrdSchema"}
            return handler(core_schema_)
        cls.__busy = True
        pool = cls.__registries
        if not pool:
            return{
                "type": "object",
                "properties": {
                    "type": {"const": "ordinal"},
                    TPEXACT: {
                        "type": "string",
                        "description": "the discriminator field label"
                    },
                },
                "required": ["type", TPEXACT],
            }
        try:
            return{
                # "$anchor": "OrdSchema",
                "anyOf": [
                    handler(subcls.__pydantic_core_schema__)
                    for (_, subcls) in sorted(cls.__registries.items())
                ]
            }
        finally:
            cls.__busy = False
    
    @classmethod
    @tb_hide
    def _validate(cls, value: Any) -> OrdSchema:
        if isinstance(value, OrdSchema):
            return value
        if not isinstance(value, dict):
            raise PydanticCustomError(
                "ordinal_object_type",
                "expected an object, got {type}",
                {"type": type(value).__qualname__},
            )
        label = value.get(TPEXACT, None)
        if label is None:
            raise PydanticCustomError(
                "ordinal_missing_label",
                f"missing required discriminator field {TPEXACT!r}",
            )
        if not isinstance(label, str):
            raise PydanticCustomError(
                "ordinal_invalid_label",
                "'tp_exact' must be a string, not {type}",
                {"type": type(label).__qualname__},
            )
        variant = cls.__registries.get(label, None)
        if variant is None:
            raise PydanticCustomError(
                "ordinal_unknown_label",
                "unknown tp-exact label: {label}, known: {known}",
                {
                    "label": label,
                    "known": tuple(
                        OrdSchema.__registries
                    )
                }
            )
        return variant.model_validate(value)
    
    @staticmethod
    @tb_hide
    def _serialize(
        value: OrdSchema,
        info: core_schema.SerializationInfo
    ) -> Any:
        return value.model_dump(
            mode=("json" if info.mode_is_json() else "python")
        )


@tb_hide
def const_check(name: str):
    try:
        Ordinal[name]
        return name
    except KeyError as e:
        raise ValueError(*e.args) from None


UInt = Annotated[int, Field(ge=0)]
OIDStr = Annotated[str, Field(pattern=rf"^{re.escape(OID)}[0-9A-F]+$")]
CONSTStr = Annotated[str, AfterValidator(const_check)]
OrdAtom = UInt | OIDStr | CONSTStr | OrdSchema


class CNFSchema(OrdSchema):
    tp_exact: Literal["CNFs"]
    cnf: list[tuple[OrdAtom, UInt] | OrdAtom]
