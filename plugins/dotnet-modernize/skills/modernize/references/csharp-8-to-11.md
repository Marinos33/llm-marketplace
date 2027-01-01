# C# 8 to C# 11

The base for every project on .NET Core 3.x or later. Use a section only when the project's C# version
is equal or higher.

## C# 8 (.NET Core 3.x, .NET Standard 2.1)

| Old | New |
| --- | --- |
| `switch` that only returns or assigns | `switch` expression |
| `using (var s = ...) { ... }` up to the end of the method | `using var s = ...;` |
| `if (x == null) x = y;` | `x ??= y;` |
| `a[a.Length - 1]`, `s.Substring(1)` | `a[^1]`, `s[1..]` |
| `Task<List<T>>` consumed item by item | `IAsyncEnumerable<T>` and `await foreach` |

- `using var` disposes at the **end of the block**. Keep the braces when the resource must be closed
  earlier, such as a file that is read again.
- A range on an array **copies** it. Use `AsSpan()` on hot paths.
- **Nullable reference types** are a separate task: enable them only when the user asks, file by file
  with `#nullable enable`. Do not silence warnings with `!`.

## C# 9 (.NET 5)

| Old | New |
| --- | --- |
| Immutable data class with hand-written equality | `record` |
| `{ get; set; }` that is only set at creation | `{ get; init; }` |
| `List<int> x = new List<int>();` | `List<int> x = new();` |
| `!(x is null)`, `x != null` | `x is not null` |
| `x >= 1 && x <= 9` | `x is >= 1 and <= 9` |

- A `record` changes `Equals`, `GetHashCode` and `ToString`. Do not convert **EF Core entities** or
  classes that are compared by reference.
- `x is not null` ignores an overloaded `!=`. This matters for types that overload it, such as Unity
  objects.
- In an expression tree (EF Core), keep `x != null`: `is not` does not compile there.
- Use a target-typed `new()` when the type is visible on the same line.

## C# 10 (.NET 6)

| Old | New |
| --- | --- |
| `namespace N { ... }` | `namespace N;` |
| The same `using` in many files | `global using`, or `ImplicitUsings` if the project enables it |
| Small immutable struct with equality | `readonly record struct` |
| `{ A: { B: 1 } }` | `{ A.B: 1 }` |
| `if (x == null) throw new ArgumentNullException(nameof(x));` | `ArgumentNullException.ThrowIfNull(x);` |

- A file-scoped namespace re-indents the whole file. Do it in a separate commit, or only in files you
  already change a lot.
- The properties of a `record struct` are mutable unless it is `readonly`.

## C# 11 (.NET 7)

| Old | New |
| --- | --- |
| `@"..."` with doubled quotes, inline JSON or SQL | `"""..."""` |
| A property that must be set by the caller | `required` |
| `a.Length == 2 && a[0] == 1` | `a is [1, _]` |
| `Encoding.UTF8.GetBytes("x")` on a constant | `"x"u8` |
| `[Attr(typeof(T))]` that you own | `[Attr<T>]` |
| Private helper type for one file | `file class` |

- `required` breaks callers that do not set the property, and makes System.Text.Json reject JSON
  without it. Ask before adding it to a public type or a DTO.
- Raw strings use the line endings of the source file. Check the code that compares or hashes them.
- `"x"u8` is a `ReadOnlySpan<byte>`. It cannot be stored in a field of a class.

## Sources

- C# version history: https://learn.microsoft.com/dotnet/csharp/whats-new/csharp-version-history
- Language version defaults: https://learn.microsoft.com/dotnet/csharp/language-reference/language-versioning
