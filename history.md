# history

The history of `ordinal` project development will be documented in this file.

NOT `CHANGELOG.md`.

## developing

### notes

The recursive structure isn't supported by `Pydantic 2.14.4`,
which blocks my development of `OrdSchema`.

### vnext : ---

## v1.1.1 : 2026-12-27

Fix the bug introduced by stable `Ordinal.collect`.

Am I too impetuous?

## v1.1.0 : 2026-12-27

Fix docstring of `Ordinal` and bugs.

Unseal `veblen`.

Now `Ordinal.collect` functions more stable.

## v1.0.1 : 2026-12-26

Fix docstring of `Ordinal`.

Add API Reference.

## v1.0.0 : 2026-12-26

`Ordinal.register` will given default implementation of properties
in `Ordinal.NEEDATTR` now.

More docstring.

Rename all `LaTeX` as `latex`.

Implement `Ordinal.is_xxx` family:

- `is_finite` and `is_transfinite`
- `is_gamma`, `is_delta` and `is_prime`

Optimize the implementation of `Ordinal.__divmod__`.

Implement prime factorization in module `factors`
and introduce new dependence `python-flint`.

Uploaded to PyPi and GitHub.

## v0.17.0 :2026-12-24

`Ordinal` supports `Pydantic` now.

Fixed a bug of `Ordinal.__repr__`, now transfinite ordinal's
hash value keeps the same on platforms with the same `sys.hash_info.width`.

`history.md` records date now.

## v0.16.0

Add a new property `Ordinal.successor`.

The two subtraction methods now raise `SubtractionDomainError` when no solution
instead of `ValueError`.

`Ordinal._FundamentalSequence` is `FundamentalSequence` now
because it's too big as a nested class.

`Ordinal.register` now issues warnings at the right level.

The necessary methods are extracted as `Ordinal.MUST`.

The methods with default implementation are extracted as `Ordinal.NEED`.

Implement `Ordinal._repr_latex_` for better output-rendering in IPython/Jupyter.

`Ordinal.__index__` now raises `TypeError` instead of `OverflowError`.

Implement methods below to support `json` in a sense:

- `Ordinal.to_json`
- `Ordinal.from_json`
- `Ordinal.to_json_dict`
- `Ordinal.from_json_dict`

## v0.15.2

Extract the common part of
`Ordinal.__str__` and `Ordinal.getLaTeX`
into a function.

Implement `Ordinal.__reduce__` to support `pickle`.

Implement `Ordinal.__floor__`, `Ordinal.__ceil__` and `Ordinal.__trunc__`
to support relevant method of `math`.

## v0.15.1

Now transfinite `Ordinal` objects will have a stable hash value
across python versions.

`OrdMeta` introduces a new metadata to protect its class from
resetting attributes or methods.

## v0.15.0

Introduce `Ordinal._FundamentalSequence`, now `Ordinal.__getitem__` accepts
`slice` as its argument.

Now methods of `Ordinal` accepts any objects
which supply `__index__` as `int` argument.

Because of bugs in `Veblen`, it is not showed in docstring and
will be sealed, stopping developing until
the bugs find their ways to disappear.

## v0.14.3

Rewrite `Ordinal` and `Veblen` a little:

- Rewrite `Ordinal.powers` and `Veblen.arg_positions` as properties.
- Simplize code by using the property that
`frozendict` keeps the order its keys inserted.

## v0.14.2

`Ordinal.collect` will issue `RuntimeWarning` if the name is not str.

## v0.14.1

Fixed the infinite recursion of `Veblen.__lt__` on transfinite position.

## v0.14.0

Implement transfinite veblen function in module `veblen`.

## v0.13.0

Introduce descriptor `Ordinal.strict_mode`.

Visit `alpha.predecessor` will raise a `ValueError` in strict mode
if alpha is not a successor ordinal.

`Ordinal.fundamental_sequence` will raise a `ValueError` in strict mode
if `alpha` is a successor ordinal.

## v0.12.0

Implement `Ordinal.__dir__`.

Rewrite `Ordinal.predecessor` as a property.

## v0.11.1

Fix bugs of `Ordinal.__lt__` and `ordinal.countdown.countdown` about `nan`.

Fix a bug of `Ordinal.__pow__` about finite ordinals and negative integers.

Fix an error of `Ordinal.__rpow__`.

Optimize the implementation of `Ordinal.register` a little.

## v0.11.0

Implement `countdown` in module `countdown`.

## v0.10.0

Introduce class `Natural` to strict the type hints.

Move `Ordinal` to module `ordinal`.

## v0.9.0

Rename `Ordinal._powerCoefs` as `Ordinal.power_coefs`, `Ordinal._powers` as `Ordinal.powers`.

Change the type of `Ordinal.power_coefs` to `frozendict` in `Python 3.15`.

Implement `Ordinal.__setattr__` and `Ordinal.__delattr__`
to protect attributes from being changed or deleted.

Replace all evil functions by using module `tb_hide`.

## v0.8.2

Move the `OrdMeta` to module `ordmeta`.

Implement an evil function to hide traceback in metaclass.

Implement `OrdMeta.__new__` evilly to make sure
the signature information of `Ordinal.__init__` won't be covered by `OrdMeta.__call__`.

Change the signatures of `Ordinal.__init__`, `Ordinal.formalize`
and so on a number of methods to positional-only.

## v0.8.1

Introduce new keyword-only argument `ignore` for `Ordinal.register`
to skip some checks and redirections.

## v0.8.0

Restructure `Ordinal`:

- Introduce `OrdMeta` to formalize argument before passed to `cls.__init__`
- Move zero-coefficient-remove logic from `Ordinal.__init__` into `Ordinal.formalize`
- Delete `Ordinal.__new__` and move its logic to `OrdMeta.__call__`
- Replace `ord_dict` with `ord_map`

## v0.7.2

Now `register` will issue `RuntimeWarning`
if some unnecessary methods are covered by attributes.

## v0.7.1

Fixed a hidden bug in `register`.

## v0.7.0

Implement `__class_getitem__` and `collect` for `Ordinal`
so that the virtual subclasses can store their important ordinals uniformly.

## v0.6.0

Implement right subtraction method `right_sub` for `Ordinal`.

## v0.5.1

Optimize the implementation of `FGH` and `MGH`.

## v0.5.0

Implement `FGH`, `MGH`, `HH`, `SGH` in module `growing`.

## v0.4.1

Fix a bug of `something in Ordinal(...)`.

## v0.4.0

Move `_sub_out_of_domain` from `Ordinal` to module level.

## v0.3.0

Implement `divmod()`, division operator(`//`) and modulo operator(`%`) for `Ordinal`.

Implement `pow()` 3-argument form for `Ordinal`.

## v0.2.0

Implement (left) subtraction operator(`-`) for `Ordinal`.

## v0.1.0

Implement basic `Ordinal` class.
