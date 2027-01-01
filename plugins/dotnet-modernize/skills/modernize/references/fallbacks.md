# Fallbacks: what to write when a feature is too recent

Find the project's C# version, then never use a feature from a higher section. Write the fallback.

## Needs C# 15 (.NET 11)

| Feature | Write instead |
| --- | --- |
| Collection arguments `[with(cap), ..xs]` | The constructor: `new HashSet<T>(comparer) { a, b }`, or `new List<T>(cap)` then `AddRange(xs)`. |
| `union Pet(Cat, Dog)` | An abstract base with sealed leaves (next row), or a result/union library the team already uses. Don't hand-write `[Union]` types: the compiler gives them no union semantics before C# 15. |
| `closed` class | `abstract` base with a `private protected` constructor and `sealed` leaves in the same assembly. Prefer a class to a record for the base: an abstract record has a `protected` copy constructor that other assemblies can still use to derive. The compiler does **not** check exhaustiveness: end the `switch` with `_ => throw new UnreachableException()` (.NET 7+, otherwise `InvalidOperationException`) and add a test that lists the leaves by reflection. |
| Extension indexer | An extension method such as `At(int)`, or `ElementAt`. |
| `break outer;` / `continue outer;` | Move the loops to a local function and `return`, or use a flag, or `goto`. |
| Static helper on an interface (.NET Framework, .NET Standard 2.0) | A static class. |

.NET 11 libraries that do not exist on .NET 10: `UnionAttribute` / `IUnion`, `FullJoin` and the
tuple-returning `Join` / `GroupJoin`, `EqualityComparer<T>.Create(keySelector)`, `Decimal32` /
`Decimal64` / `Decimal128`, generic `Complex<T>`, Zstandard in `System.IO.Compression`,
`Random.NextInteger<T>`, `Process.TryGetProcessById` / `Signal`, `ReadOnlyMemoryStream` and the other
new `Stream` wrappers, `AsyncValidationAttribute`.

## Needs C# 14 (.NET 10)

| Feature | Write instead |
| --- | --- |
| `extension` block | A `this` extension method. Extension properties, static extensions and operators have no equivalent: use a method or a static helper. |
| `field` keyword | A private backing field. |
| `a?.B = c` | `if (a is not null) a.B = c;` |
| Array as a span receiver, `arr.StartsWith(1)` | `arr.AsSpan().StartsWith(1)` |
| `(s, out r) => ...` | Explicit types: `(string s, out int r) => ...` |
| Partial constructor or event | A partial method called from the constructor. |
| Instance `operator +=` | The static binary operator, or an `Add` method. |
| `nameof(List<>)` | `nameof(List<int>)` |

## Needs C# 13 (.NET 9)

| Feature | Write instead |
| --- | --- |
| `params ReadOnlySpan<T>` and other collections | `params T[]` |
| `System.Threading.Lock` | `private readonly object _gate = new();` |
| `\e` | `\u001b` (not `\x1b`: it can absorb the next characters) |
| Partial property | A partial method, or a hand-written property. |
| `allows ref struct` | Separate overloads for span types. |
| Span local in an `async` or iterator method | Move the span work to a non-async helper. |
| `[^1] = x` in an object initializer | Assign after construction. |
| `[OverloadResolutionPriority]` | Rename one overload, or make the call explicit. |

## Needs C# 12 (.NET 8)

| Feature | Write instead |
| --- | --- |
| Primary constructor on a class or struct | A constructor and fields. Records have them since C# 9. |
| Collection expression `[1, 2, ..xs]` | `new[] { 1, 2 }`, `new List<T> { ... }`, `Concat`, `Array.Empty<T>()` |
| Alias of any type, `using P = (int X, int Y);` | A record or a struct. |
| Default lambda parameter | An overload or a local function. |
| `ref readonly` parameter | `in` |
| Inline array | A `fixed` buffer, or `stackalloc`. |

## Needs C# 11 (.NET 7)

| Feature | Write instead |
| --- | --- |
| Raw string `"""` | A verbatim string `@"..."` |
| `required` | A constructor parameter. |
| List pattern `[1, .., 2]` | `Length` / `Count` and index checks. |
| `"x"u8` | `Encoding.UTF8.GetBytes("x")` in a `static readonly` field. |
| `file` type | A private nested type or `internal`. |
| Generic attribute | An attribute that takes a `Type`. |

## Needs C# 10 (.NET 6)

| Feature | Write instead |
| --- | --- |
| File-scoped namespace | A block namespace. |
| `global using` | `using` in each file. |
| `record struct` | A `readonly struct` that implements `IEquatable<T>`. |
| `{ A.B: 1 }` | `{ A: { B: 1 } }` |

## Needs C# 9 (.NET 5)

| Feature | Write instead |
| --- | --- |
| `record` | A class with a constructor and get-only properties, plus equality if it is used. |
| `init` | A get-only property set in the constructor. |
| `new()` with a target type | `new List<int>()` |
| `is not null`, `and`, `or`, `> 0` patterns | `!(x is null)`, `&&`, `\|\|`, comparisons. |

## Needs C# 8 (.NET Core 3.x, .NET Standard 2.1)

On C# 7.3 (.NET Framework, .NET Standard 2.0):

| Feature | Write instead |
| --- | --- |
| Nullable reference types | `[CanBeNull]`-style attributes if the project has them, and null checks. |
| `switch` expression | A `switch` statement. |
| `using var x = ...;` | A `using (...) { }` block. |
| `x ??= y` | `x = x ?? y` |
| `a[1..^1]`, `a[^1]` | `Skip` / `Take`, `Substring`, `a[a.Length - 1]` |
