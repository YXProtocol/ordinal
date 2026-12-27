# ordinal-calculus

**[API Reference](https://yxprotocol.github.io/ordinal/)**

A Python package for ordinal arithmetic.

## Installation

```bash
pip install ordinal-calculus
```

Python 3.15+ needed.

## Usage

```python
from ordinal_calculus import Ordinal, omega

a = Ordinal({2: 7, 7: 1})
b = a + omega
print(b)  # omega^{7}+omega^{2}*7+omega
print(a[10])  # omega^{7}+omega^{2}*6+omega*10
print(a.latex)  # \omega^{7}+\omega^{2} \cdot 7
```

If you also installed Pydantic, you can do this:

```python
from pydantic import BaseModel
from ordinal_calculus import Ordinal

class M(BaseModel):
    no: Ordinal
    ...
```

## Features

- Complete ordinal arithmetic under Large Veblen Ordinal:
  - Addition.
  - Multiplication.
  - Power.
  - Left and right subtraction.
  - Euclidean division with remainder.
  - **Fundamental sequence**.
  - **Transfinite veblen** function.
  - Hessenberg addition and multiplication.
- Support growing hierarchies.
- Support $\LaTeX$ output and rendering in IPython/Jupyter.
- Support JSON serialization and deserialization.
- Support `Pydantic` partially.

## License

MIT
