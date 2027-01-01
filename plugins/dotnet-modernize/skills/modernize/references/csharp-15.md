# C# 15 (.NET 11)

Default language version for `net11.0`. Needs the .NET 11 SDK, or a Visual Studio 2026 version that
includes it. .NET 11 is an STS release: it shipped on 2026-11-10 and is supported until 2028-11-14.

| Feature | Syntax |
| --- | --- |
| Union types | `union Pet(Cat, Dog);` |
| Closed hierarchies | `closed record State;` |
| Collection expression arguments | `[with(comparer), ..xs]` |
| Extension indexers | `this[int i]` in an `extension` block |
| Labeled `break` / `continue` | `break outer;` |
| Non-virtual static interface members on older runtimes | `static` helper in an interface |

Everything in [csharp-14.md](csharp-14.md) also applies.

---

## 1. Union types

A value that is exactly one of a fixed list of types. The cases do not need a common base class.

```csharp
public record NotFound(int Id);
public record Invalid(string Reason);

public union OrderResult(Order, NotFound, Invalid);

OrderResult Find(int id) => id <= 0 ? new Invalid("id") : new NotFound(id);   // implicit conversion

string text = Find(3) switch
{
    Order o => o.Number,
    NotFound n => $"No order {n.Id}",
    Invalid i => i.Reason,
    null => "No result",            // see "Default value" below
};
```

### Rules

- A `union` declaration compiles to a **struct** that stores its content as `object?`. Value-type
  cases such as `int` are **boxed**.
- **Default value.** `default(OrderResult)`, an uninitialized field or an array element contains
  `null`. The compiler does not always warn about it, and a `switch` without a `null` arm throws
  `SwitchExpressionException`. Add a `null` arm when a default value can reach the switch.
- **No `_` arm.** Prefer a `null` arm to `_` or `var`: with a discard, the compiler can no longer
  warn (CS8509) when a case is added.
- **Patterns test the content.** `x is Dog` and `x is not null` look at the value inside. `var x`,
  `_` and `{ Prop: ... }` without a type look at the union itself. `{ }` always matches.
- **Body.** Methods and computed properties are allowed. Instance fields, auto-properties and
  field-like events are not (CS9373).
- A union adds no equality, cloning or deconstruction. It is not a record.
- To avoid boxing on a hot path, write a custom `[Union]` type with `HasValue` and `TryGetValue`.
  Do that only after measuring.

### When to use it

- Result-or-error returns, message types, and marker interfaces that only group types.
- Not when the cases share behavior or state: use a `closed` hierarchy.
- Changing a public return type to a union breaks callers. Ask first.
- Check serialization before exposing a union in an API or storing it. System.Text.Json supports
  unions in .NET 11. Other serializers and EF Core may not.

---

## 2. Closed hierarchies

`closed` on a class limits direct subclasses to the same assembly, so the compiler can check that a
`switch` handles all of them.

```csharp
public closed record JobStatus;
public sealed record Queued : JobStatus;
public sealed record Running(int Percent) : JobStatus;
public sealed record Failed(string Error) : JobStatus;

string Describe(JobStatus s) => s switch
{
    Queued => "queued",
    Running r => $"{r.Percent}%",
    Failed f => f.Error,
};                                  // no default arm needed
```

### Rules

- `closed` works on classes and record classes only. It implies `abstract`, and cannot be combined
  with `abstract`, `sealed` or `static` (CS9381 for `sealed` and `static`).
- It is **not transitive**. Another assembly can derive from a leaf that is not `sealed` or `closed`.
- A generic subclass must use all its type parameters in the base type:
  `class Constant<U> : Tree<int>` is an error.
- A nullable value (`JobStatus?`) still needs a `null` arm.

### Modernizing

- Replace `abstract` base + `private protected` constructor + `_ => throw` with `closed`, then
  **remove the `_` arm** so the compiler warns about a missing case.
- Do this only when all direct subclasses are in the same assembly. On a public type, it breaks
  other assemblies that derive from it.

---

## 3. Collection expression arguments

`with(...)` passes arguments to the constructor or factory of the collection.

```csharp
HashSet<string> names = [with(StringComparer.OrdinalIgnoreCase), .. input];
List<int> list = [with(capacity: 100), .. first, .. second];
```

- It must be the **first** element.
- Not supported for arrays and spans.
- `IList<T>` and `ICollection<T>` accept only a capacity. `IEnumerable<T>`, `IReadOnlyList<T>` and
  `IReadOnlyCollection<T>` accept only an empty `with()`.
- The arguments do not help choose an overload or infer a type. `Print([with(comparer), "a"])` with
  a `List` and a `HashSet` overload is ambiguous (CS0121). Assign it to a typed variable first.
- **Modernizing:** replace `new HashSet<T>(comparer) { a, b }`, or a constructor followed by `Add` /
  `AddRange` calls. Do not add a capacity that the code did not have.

---

## 4. Extension indexers

```csharp
public static class SequenceExtensions
{
    extension<T>(IReadOnlyCollection<T> source)          // a named receiver is required
    {
        public T this[int index] => source.ElementAt(index);
    }
}
```

- An indexer looks cheap. Do not add one over an operation that enumerates a lazy sequence: keep a
  method there.
- Leave existing extension methods such as `GetItem(int)` alone unless the user asks.

---

## 5. Labeled `break` and `continue`

```csharp
outer: foreach (var row in rows)
{
    foreach (var cell in row.Cells)
    {
        if (cell.IsBlocked) continue outer;
        if (cell.IsGoal) break outer;
    }
}
```

- Put the label directly on the loop or `switch`. `continue` can only target a loop.
- With two labels, `a: b: while (...)`, only `b` names the loop.
- **Modernizing:** replace a `bool` flag or a `goto` that only leaves nested loops. The IDE0410 rule
  finds these. Keep a local function that has a meaningful name.

---

## 6. Static interface members on older runtimes

Non-virtual `static` members in an interface now compile for .NET Framework and .NET Standard 2.0.
The rule against raising `LangVersion` still applies, so this rarely matters: those targets default
to C# 7.3.

---

## 7. Memory safety (preview): do not use

`unsafe(expr)`, the `safe` keyword and the relaxed pointer rules need `LangVersion=preview` and give
CS8652 on C# 15. Use the classic `unsafe` rules unless the project already opted in.

---

## 8. Breaking changes when moving to .NET 11

**New contextual keywords in C# 15.** Escape old names with `@`:

- `closed`: a type with that name is an error (CS9380).
- `union`: a field of a type named `union` is read as a union declaration (CS9370).
- `with(...)` as an element of a collection expression: use `@with(...)` to call a method named `with`.

**Compiler changes in the .NET 11 SDK:**

- A collection expression of type `Span<T>` or `ReadOnlySpan<T>` is now limited to the block that
  declares it. If it must outlive the block, use an array or declare it in the outer block.
- `nameof(this.P)` in an attribute is an error. Write `nameof(P)`. Also in the 10.0.200 SDK.
- `&&` and `||` with an interface on the left and `dynamic` on the right is an error (CS7083). Cast
  the left side to a class or to `dynamic`.
- Lambdas and local functions that return `ref readonly` need `InAttribute` (CS0518 if it is missing).

**Runtime.** .NET 11 raises the minimum x86/x64 and Arm64 hardware. Check old servers before
deploying.

## 9. Library changes worth using

Only when the code already does the same work by hand:

| Instead of | Use |
| --- | --- |
| A hand-written `IEqualityComparer<T>` on one key | `EqualityComparer<T>.Create(x => x.Id)` |
| `GroupJoin` + `SelectMany` + `Except` for a full outer join | `FullJoin` |
| `try { Process.GetProcessById(id) } catch` | `Process.TryGetProcessById` |
| `new MemoryStream(Encoding.UTF8.GetBytes(text))` | `StringStream` |

Check that the EF Core provider translates the new LINQ operators before using them in a query.

---

## 10. Checklist

- [ ] The project targets `net11.0` in **every** target framework that compiles this code.
- [ ] `switch` on a union or a `closed` type has no `_` arm, and a `null` arm where it can be null.
- [ ] Leaves of a `closed` hierarchy are `sealed` unless they must be extended.
- [ ] No public type became a union or `closed` without the user's agreement.
- [ ] `with(...)` is first, and not on an array or a span.
- [ ] No preview feature, and no `LangVersion` added.

## Diagnostic quick reference

| Diagnostic | Meaning |
| --- | --- |
| CS8509 | A `switch` misses a case of a union or `closed` type. Add the arm, not `_`. |
| CS8655 | A `switch` does not handle `null`. |
| CS9370 | `union` used as a type name. Write `@union`. |
| CS9373 | Instance field, auto-property or field-like event in a `union`. |
| CS9380 | A type or alias named `closed`. Write `@closed`. |
| CS9381 | `closed` combined with `sealed` or `static`. |
| CS8652 | Preview feature, such as `unsafe(expr)`. |
| `SwitchExpressionException` | Run time: often a default union with no `null` arm. |

## Sources

- What's new in C# 15: https://learn.microsoft.com/dotnet/csharp/whats-new/csharp-15
- What's new in .NET 11: https://learn.microsoft.com/dotnet/core/whats-new/dotnet-11/overview
- Union types: https://learn.microsoft.com/dotnet/csharp/language-reference/builtin-types/union
- `closed` modifier: https://learn.microsoft.com/dotnet/csharp/language-reference/keywords/closed
- Collection expressions: https://learn.microsoft.com/dotnet/csharp/language-reference/operators/collection-expressions
- Jump statements: https://learn.microsoft.com/dotnet/csharp/language-reference/statements/jump-statements
- Compiler breaking changes in .NET 11: https://github.com/dotnet/roslyn/blob/main/docs/compilers/CSharp/Compiler%20Breaking%20Changes%20-%20DotNet%2011.md
