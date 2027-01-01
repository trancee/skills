# Language rules

Based on the [2.0.40 guide](https://github.com/bendlang/bend/blob/624dd9f4607cd29b0871a9b96d413bfb11e92f52/guide/GUIDE.md). Check `bend guide` and `bend base TypeName` under the actual pin.

## Types and operators

```python
import Base

type Shape is Data:
  Square{s: U32}
  Circle{r: U32}

def area(shape: Shape) -> U32:
  match shape:
    case Square{+s}:
      (s * s : U32)
    case Circle{+r}:
      (3 * r * r : U32)
```

- Inference is sparse. Annotate values as `{value : T}` and operators as `(a + b : T)`.
- `42` is `U32`, `42n` is `Nat`, `1.5` is `F32`. They do not convert.
- Operators need spaces. `3n+e`, without spaces, is Nat successor syntax and extends to the end of the expression.
- `(a < b : U32)` is a Bool comparison and `U32.is_eq(a, b)` is value equality. `{a == b : T}` is a proposition, not a Bool.
- Branch on a Bool parameter with `match` and `case True{}` / `case False{}`.

## Ownership

- A plain binder can be used at most once; unused is fine. `+x` allows several uses and needs a Data kind. `-x` is erased: usable in types and proofs only.
- `is Data` allows copying; `is Type` stays affine. `Type = Kind(&1)`, `Data = Kind(&2)`, `&0` is erased. Generic quantities use `Kind(a)`, and `a <&> b` selects the smaller.
- `List<U32>` means `List<&1, U32>`, and `+List<U32>` uses `&2`. Fields matched from a reusable value are reusable. In an affine match, `Con{+h, t}` allows copies of a Data field.
- Closures, arrays and IO handles are Type values. A closure can be called once even if it captures only Data, and partial application creates a closure. Use a top-level `def` for reusable behavior.
- `~` marks compile-time template parameters and arguments. Each argument must be closed: top-level defs are allowed, caller locals are not. A template can call only templates defined above it.

## Recursion and matches

```python
import Base

def sum(xs: List<U32>, acc: U32) -> U32:
  match xs:
    case Nil{}:
      acc
    case Con{h, t}:
      sum(t, (acc + h : U32))
```

- Recursive arguments are read left to right. Earlier ones must stay unchanged until one shrinks to a subterm from the pattern; later ones may change. So put the shrinking parameter first.
- Define before use. Turn mutual recursion into one definition with a tag argument. Use a Nat fuel argument for externally bounded repetition.
- Match only parameters or pattern-bound variables, in binder order. `match f(x):` and a `let` before matching a parameter are rejected. Pass the computed value to a helper and match its parameter.
- `@unsafe` or `def f?(...)` skips the termination check and contaminates every proof that depends on it.

## Arrays and effects

- `a = [0 : U32*8n]` makes eight slots; the count must be a power of two. `[0 : U32^3n]` gives the depth instead.
- `a[5] <- 42` followed by a statement rebinds the updated array. `a[5]` returns `(array, element)`, not the element alone.
- **Indexes wrap around** instead of failing. Validate external indexes or prove the bound.
- Index syntax assumes `Array<U32>`. Otherwise use Base's `Array.get`/`set`, `swap` for non-Data elements, and an explicit `clone`.
- Effects use `IO(T)` and `do IO<T>:`. Annotate binds as `x : T <- effect`, and lift with `return value`. `IO.try(T, effect)` unwraps a Result or exits.
- File, socket and window operations return the handle beside the result. Use the returned handle next, and close it explicitly.

## Modules

```python
import Base
import ./math.bend as Math

def main() -> Nat:
  Math.add(40n, 2n)
```

Aliases are local to the importing file. Dots inside a definition name (`Nat.add`) are plain characters, not module lookup. File basenames allow letters, digits, `_` and `-`, with no leading digit: `math.bend` works, `math.extra.bend` does not.
