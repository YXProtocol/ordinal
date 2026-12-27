# Changelog

All notation changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/v1.1.0),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0).

## [Unreleased]

## [1.1.1] - 2026-12-27

### Fixed

- Fixed the bug introduced by stable `Ordinal.collect`.

## [1.1.0] - 2026-12-27

### Added

- Transfinite veblen function in submodule `veblen`.

### Fixed

- Fixed more typo in docstring.
- Fixed the type annotation of `Ordinal.to_json_dict`.
- Fixed a bug in `Ordinal.natural_mul`.
- Fixed the bug that no periods in `CHANGELOG.md v1.0.0`.

## [1.0.1] - 2026-12-26

### Fixed

- Fixed the typo and inconsistencies
in docstring of `Parameters` and `Attributes` of `Ordinal`.

## [1.0.0] - 2026-12-26

### Added

- Initial release.
- Complete ordinal arithmetic under $\epsilon_{0}$:
  - Addition.
  - Multiplication.
  - Power.
  - Left and right subtraction.
  - Euclidean division.
  - **Fundamental sequence**.
  - Hessenberg addition and multiplication.
- Support growing hierarchies.
- Support $\LaTeX$ output and rendering in IPython/Jupyter.
- Support JSON serialization and deserialization.
- Support `Pydantic` partially.

[Unreleased]: https://github.com/YXProtocol/ordinal/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/YXProtocol/ordinal/releases/tag/v1.0.0
