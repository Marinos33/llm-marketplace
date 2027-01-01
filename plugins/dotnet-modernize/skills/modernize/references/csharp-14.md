# C# 14 (.NET 10)

Default language version for `net10.0`. Needs the .NET 10 SDK or later, or Visual Studio 2026.

| Feature | Keyword / syntax |
| --- | --- |
| Extension members | `extension(T x) { ... }` |
| `field`-backed properties | `field` inside an accessor |
| Null-conditional assignment | `a?.b = c`, `a?[i] += c` |
| Implicit span conversions | `T[]` / `Span<T>` / `ReadOnlySpan<T>` / `string` |
| Simple lambda parameters with modifiers | `(text, out result) => ...` |
| Partial constructors and events | `partial` instance constructor, `partial event` |
| User-defined compound assignment | `public void operator +=(T x)`, `public void operator ++()` |
| `nameof` with unbound generics | `nameof(List<>)` |
| File-based app directives | `#:property`, `#:package`, `#:sdk` |

---

## 0. New contextual keywords

`@` escapes them:

- `field` as a primary expression inside a property accessor: use `@field` or `this.field` for a
  member named `field`.
- `extension` at the start of a member in a static class: use `@extension` for a type or method
  named `extension`. A type, alias or type parameter named `extension` is an error in VS 2026.
- `partial` as a method return type: use `@partial`.
- `scoped` inside a lambda parameter list is always a modifier: use `@scoped` for a type named
  `scoped`.

---

## 1. Extension members

An `extension` block declares extension **methods, properties and operators**, instance or static.
It lives in a **non-nested, non-generic `static class`**.

```csharp
public static class EnumerableExtensions
{
    extension<TSource>(IEnumerable<TSource> source)   // instance members: named receiver
    {
        public bool IsEmpty => !source.Any();                       // extension property
        public IEnumerable<TSource> WhereNotNull() => source.Where(x => x is not null);
    }

    extension<TSource>(IEnumerable<TSource>)          // static members: receiver type only
    {
        public static IEnumerable<TSource> Identity => Enumerable.Empty<TSource>();
        public static IEnumerable<TSource> operator +(IEnumerable<TSource> l, IEnumerable<TSource> r)
            => l.Concat(r);
    }
}

var e = list.IsEmpty;                       // instance extension property
var i = IEnumerable<int>.Identity;          // static extension, called on the type
var c = a + b;                              // user-defined operator on a type you don't own
```

### Rules

- **Receiver name.** Instance members need a named receiver (`extension(string s)`). A block with
  only static members can omit the name (`extension(string)`).
- **Type parameters.** Put a type parameter on the `extension` when the receiver uses it. Put it on
  the member when it is independent of the receiver. Never in both places.
- **`ref` receivers.** `extension(ref int n)` is the equivalent of `this ref int n`. By-value and
  by-ref receivers need **separate blocks**. Only value types, or generics constrained to `struct`,
  are allowed as a `ref` receiver.
- **No new scope.** Members of all blocks in the same class share one namespace of signatures. Two
  blocks cannot declare the same signature.
- **Binding.** An extension member never beats a real member of the type with the same name and
  signature. The instance or static member always wins.
- **Compatibility.** An `extension` block and a `this`-style extension method generate the same
  IL. Converting one into the other is binary and source compatible.
- **Only the listed member kinds.** No fields, events or instance state. No `virtual`/`override`/
  `abstract`/`sealed`/`new`/`partial`/`protected` modifiers.
- **XML docs.** Put `<param name="receiver">` and `<typeparam>` on the `extension` block. The
  compiler copies them to every generated member.
- **Expression trees.** An extension property access cannot appear in an expression tree. Do not
  use extension properties inside `IQueryable` lambdas (EF Core, other LINQ providers).
- **Name lookup.** `using` the namespace brings all extensions of that namespace into scope, as before.

### When to convert

- Use an `extension` block when you need a **property**, a **static** member on someone else's
  type, or an **operator**. These are impossible with `this` methods.
- Leave existing `this` extension methods alone unless the user asks. They compile to the same IL,
  so converting buys nothing.

### Mistakes to avoid

- Don't declare the same signature in two blocks of one class.
- Don't expect `string.MyHelper()` to work with an unnamed-receiver block that declares an
  *instance* member. Static-only blocks have no receiver.
- Don't use an extension block for a member the type already has: the real member wins silently.
- Don't expect extension **indexers**: they are C# 15 (see [csharp-15.md](csharp-15.md)).

---

## 2. The `field` keyword

`field` is the compiler-synthesized backing field of a property. It removes the hand-written field
and keeps it private to the accessors.

```csharp
public string Message
{
    get;
    set => field = value ?? throw new ArgumentNullException(nameof(value));
}

public SqlConnection Connection => field ??= new SqlConnection(_connectionString);   // lazy

public string DisplayName
{
    get;
    set
    {
        if (field == value) return;
        field = value;
        OnPropertyChanged();
    }
}

[field: NonSerialized]                      // field-targeted attributes work
public string Email { get; set => field = value?.Trim().ToLowerInvariant() ?? ""; }
```

### Rules

- **Mixing accessors.** One accessor can be auto (`get;` or `set;`) while the other has a body.
  A property that uses `field` can be get-only, set-only, or expression-bodied.
- **Initializers** write the backing field directly. They do **not** call the setter. Assigning in
  the constructor does call the (possibly virtual) setter, or writes the field if there is no setter.
- **Not allowed or not a keyword:**
  - indexers and event accessors (`field` is a normal identifier there)
  - ref-returning properties
  - `nameof(field)`
  - a lone `set;` with no `get` (still an error)
- **Overrides.** An overriding property that uses `field` has its own backing field and must
  override all accessors. It cannot see the base property's backing field.
- **Partial properties.** The implementing part needs at least one manual accessor. An initializer
  is allowed on one part only.
- **Structs.** The backing field is `readonly` when the struct or the property is `readonly`, so
  `readonly P { get => field ??= x; }` is an error.
- **Nullability.** Lazy `get => field ??= Compute()` on a non-nullable property does not warn in
  constructors. A getter that returns `field` unchecked makes the compiler require initialization.
- **Closures.** `field` can be captured by lambdas and local functions inside the accessor.
- **Compiler warnings.** CS0414 (assigned, never read) and CS0649 (never assigned) apply to the
  backing field.

### Refactoring guidance

- Replace a private field that **only one property** reads and writes. Keep the field when other
  members touch it.
- `set => Set(ref field, value)` is the idiomatic `INotifyPropertyChanged` shape.
- `field` is allowed in a `partial` property implementation. Source generators are expected to use
  it so `[field: ...]` attributes on the declaring part apply.

### Breaking-change traps

- A member named `field` used unqualified inside an accessor now binds to the synthesized field:
  **CS9258** (warning). Write `this.field` or `@field`, or rename the member.
- Declaring a local or lambda parameter named `field` inside an accessor is **CS9273** (error).
  Rename it or write `@field`.

---

## 3. Null-conditional assignment

`?.` and `?[]` are valid on the **left** of `=` and of every compound assignment.

```csharp
customer?.Order = GetCurrentOrder();   // GetCurrentOrder() runs only when customer is not null
settings?["theme"] = "dark";
handler?.Changed += OnChanged;         // events too
counters?.Total += 5;
node?.Next?.Value ??= 0;
```

`P?.A = B` is `if (P is not null) P.A = B;` with `P` evaluated once.

### Rules

- The right-hand side is evaluated **only** when the receiver is non-null.
- All compound operators work (`+=`, `-=`, `??=`, ...). **`++` and `--` do not**: `a?.b++` is an error.
- Not allowed:
  - `ref` to a conditional access and ref assignment: `M(ref a?.b)`, `a?.b = ref x`
  - deconstruction targets: `(a?.b, c?.d) = (x, y)`
  - a value-type receiver (`MyStruct a; a?.b = c`)
- If the **result** of the assignment is used, its type must be a known value type or reference
  type, as for any `?.`. `(c?.field = t).ToString()` on an unconstrained `T` fails.
- Expression-bodied members and statements can use it. Replace
  `if (x is not null) x.P = v;` only when that is the whole body of the `if`.

### Mistakes to avoid

- Don't rely on the right side's side effects: they are skipped for a null receiver. That is the
  point, and a trap when the right side must always run.
- Don't use it to hide a null that should be a bug. Prefer `ArgumentNullException.ThrowIfNull`
  at API boundaries.

---

## 4. Implicit span conversions

`T[]`, `Span<T>`, `ReadOnlySpan<T>` and `string` convert implicitly between each other where it is
safe. The language treats them as first-class.

| From | To |
| --- | --- |
| `T[]` | `Span<T>` |
| `T[]`, `Span<T>`, `ReadOnlySpan<T>` | `ReadOnlySpan<U>` when `T` converts to `U` by reference (covariance) |
| `string` | `ReadOnlySpan<char>` |

- They also work as **extension method receivers** (`arr.StartsWith(1)` binds the
  `ReadOnlySpan<T>` extension), compose with generic type inference, and are used by overload
  resolution.
- **Overload preference.** A span overload beats an interface overload such as `IEnumerable<T>`,
  and `ReadOnlySpan<T>` beats `Span<T>`.
- **API authors:** one `ReadOnlySpan<T>` overload now serves arrays, spans and strings. A new span
  overload next to an `IEnumerable<T>` one is safe from ambiguity **for C# 14 callers only**.
  Callers on LangVersion 13 or lower can get ambiguities. `[OverloadResolutionPriority]` helps.
- Span conversions are **not** considered for extension receivers in method-group conversions
  (`Action<int> a = arr.M;` still binds the `IEnumerable<T>` method).
- Patterns cannot test span types (`t is ReadOnlySpan<object>` is an error).

### Behavior changes after upgrading to C# 14

- **`array.Reverse()`** binds `MemoryExtensions.Reverse` (in place, returns `void`) instead of
  LINQ on TFMs older than net10.0. On net10.0, `Enumerable.Reverse(this T[])` exists and the break
  is avoided. On older TFMs write `Enumerable.Reverse(array)`.
- **New ambiguities** (CS0121), for example `Assert.Equal([2], longArray)`. Fix with `.AsSpan()`
  or by pinning the type.
- **Covariant arrays.** A `Span<T>` overload now beats `IEnumerable<T>` and can throw
  `ArrayTypeMismatchException` for `object[] o = stringArray;`. Prefer `ReadOnlySpan<T>` overloads,
  or call `o.AsEnumerable()`.
- **Return-type mismatches.** `Span<ulong> y = MemoryMarshal.Cast<double,ulong>(array)` now picks the
  `ReadOnlySpan` overload and fails to compile. Use `array.AsSpan()`.
- **Expression trees (EF Core, LINQ providers).** `array.Contains(x)` inside
  `Expression<Func<...>>` now binds `MemoryExtensions.Contains`. Interpreted compilation fails at
  run time, and query translators that look for `Enumerable.Contains` see something else. Write
  `Enumerable.Contains(array, x)` explicitly inside expression trees.
- **Extension lookup** can pick a different extension method after the upgrade. Re-run tests.

---

## 5. Lambda parameter modifiers without types

```csharp
delegate bool TryParse<T>(string text, out T result);

TryParse<int> parse = (text, out result) => int.TryParse(text, out result);   // C# 14
// before: (string text, out int result) => ...
```

- Allowed modifiers: `ref`, `in`, `out`, `ref readonly`, `scoped`.
- **`params` still needs explicit types** for the whole parameter list.
- `scoped` in a lambda parameter list is always a modifier (breaking, see section 0).

---

## 6. Partial constructors and events

Instance constructors and events can now be `partial`, completing the C# 13 partial properties.

- Exactly **one defining** and **one implementing** declaration.
- Only the **implementing** constructor can have `: this(...)` or `: base(...)`. Only one part of a
  partial type can use primary-constructor syntax.
- The implementing event declares `add` and `remove`. The defining declaration is a field-like event.
- Partial interface properties and events are now implicitly `virtual` and `public` (VS 2026
  18.0). To keep the old behavior, mark them `private` and `sealed`.
- Typical use: source generators (logging, MVVM, interop).

---

## 7. User-defined compound assignment and `++` / `--`

Types can define **instance** operators that mutate the target in place, avoiding the allocation of
`x = x + y`.

```csharp
public struct Tensor
{
    public void operator +=(Tensor other) { /* add into this */ }   // void, instance, one parameter
    public void operator ++() { /* increment this */ }              // void, instance, no parameter
    public static Tensor operator +(Tensor a, Tensor b) { /* still allowed and independent */ }
}
```

### Rules

- Compound-assignment operators: **instance**, `void`, one parameter, `public`. Supported tokens
  are `+= -= *= /= %= &= |= ^= <<= >>= >>>=`, plus `checked` variants of `+= -= *= /=`.
- Instance `++`/`--`: `void`, no parameters. The static `T operator ++(T)` form still works.
- A `checked` operator needs the matching regular operator in the same type.
- The in-place form is preferred only when the target is a **variable**. Otherwise (property
  without setter, non-variable, old language version) the static binary operator is used.
- For `x++` / `x--` whose **result is used**, the compiler falls back to the static operator,
  because the old value cannot be produced after in-place mutation.
- `override` and `new` are allowed. `readonly` is allowed on struct members, but the target is
  still mutated.
- **The compiler does not check that `+=` and `+` agree.** Keep them consistent yourself.
- `null` reference-type target: `NullReferenceException` from the operator call.
- Reference types: `a += b` now mutates the object that other references point to. That is a
  semantic change from `a = a + b`, which created a new object. Use this only for types that are
  documented as mutable accumulators.

### Mistakes to avoid

- Don't add in-place operators to an immutable type or to a shared reference type by habit.
- Don't expect `a?.b++` to work: null-conditional `++`/`--` is not supported (section 3).

---

## 8. `nameof` with unbound generics, and file-based apps

```csharp
string name = nameof(List<>);          // "List"  (C# 13: needed nameof(List<int>))
```

File-based apps (`dotnet run app.cs`) use `#:` directives at the top of the file:

```csharp
#:sdk Microsoft.NET.Sdk.Web
#:package Serilog@4.0.0
#:property LangVersion=14
```

The .NET 10 SDK adds publish and Native AOT for file-based apps. See the C# preprocessor-directives
reference for the full directive list.

---

## 9. Other compiler breaking changes in the .NET 10 SDK

- `scoped` in a lambda parameter list is always a modifier. Use `@scoped` for a type with that name.
- `field` in a property accessor binds to the synthesized backing field (CS9258), and a local named
  `field` is an error (CS9273).
- `extension` is contextual. `@extension` for an identifier. As a type, alias or type-parameter name
  it is an error in VS 2026.
- `partial` cannot be a method return type without `@partial`.
- Partial interface properties and events are implicitly `virtual` and `public`.
- Span overloads apply in more places (section 4).
- `is not null or 42` and `is not int or string` now warn that the second pattern is redundant.
  You probably meant `is not (null or 42)`.
- `foreach` reports obsolete pattern-based `Dispose` / `DisposeAsync`. A disposed iterator's
  `MoveNext()` now returns `false` and runs no more user code.
- `record` and `record struct` cannot declare pointer-typed members even with a custom `Equals` (CS8908).
- `[UnscopedRef]` has no effect, and warns (CS9269), under the old ref-safety rules (C# 10 / net6.0 or older).
- A user-declared `Microsoft.CodeAnalysis.EmbeddedAttribute` must be an internal sealed class (CS9271).
- A `params` collection in a lambda or local function needs `ParamCollectionAttribute` when compiling
  a `.netmodule`.

---

## 10. Checklist

- [ ] Use `field` for a private backing field that only one property touches. Keep the field when
      other members use it.
- [ ] Use an `extension` block only for properties, static members or operators. Leave working
      `this` extension methods alone.
- [ ] Replace `if (x is not null) x.P = v;` with `x?.P = v;`. Never with `++`/`--`.
- [ ] Prefer `ReadOnlySpan<T>` parameters for read-only array/span/string input. Inside expression
      trees, call `Enumerable.Contains` explicitly.
- [ ] Add instance `+=` / `++` operators only to mutable accumulator types, and keep them consistent
      with the binary operator.
- [ ] Escape new contextual words in old code: `@field`, `@extension`, `@partial`, `@scoped`.

## Diagnostic quick reference

| Diagnostic | Meaning in C# 14 context |
| --- | --- |
| CS9260 | A C# 14 feature used in a C# 13 project (CS9202 on C# 12). Write the older form, see [fallbacks.md](fallbacks.md). |
| CS9258 | `field` now binds to the synthesized backing field instead of a member named `field`. |
| CS9273 | A local or lambda parameter named `field` inside a property accessor. |
| CS0121 | A new span overload makes a call ambiguous after the upgrade. Use `.AsSpan()` or `[OverloadResolutionPriority]`. |
| CS1113 | An extension method on a value type such as `Span<T>` used to create a delegate. |
| CS0122 | An extension member tried to use a private member of the extended type. |
| CS0414 / CS0649 | The `field` backing field is assigned but never read, or read but never assigned. |
| CS9020 | A struct constructor reads `this` before all fields (including `field`) are assigned. Off by default. |
| CS8908 | A pointer-typed member in a `record` or `record struct`. |
| CS9269 | `[UnscopedRef]` used under old ref-safety rules. |
| `ArrayTypeMismatchException` | Run time: a `Span<T>` overload was chosen for a covariant array. |

## Sources

- What's new in C# 14: https://learn.microsoft.com/dotnet/csharp/whats-new/csharp-14
- What's new in .NET 10: https://learn.microsoft.com/dotnet/core/whats-new/dotnet-10/overview
- Extension members (language reference): https://learn.microsoft.com/dotnet/csharp/language-reference/keywords/extension
- Extension members (programming guide): https://learn.microsoft.com/dotnet/csharp/programming-guide/classes-and-structs/extension-methods
- Spec, `field` keyword: https://learn.microsoft.com/dotnet/csharp/language-reference/proposals/csharp-14.0/field-keyword
- Spec, null-conditional assignment: https://learn.microsoft.com/dotnet/csharp/language-reference/proposals/csharp-14.0/null-conditional-assignment
- Spec, first-class span types: https://learn.microsoft.com/dotnet/csharp/language-reference/proposals/csharp-14.0/first-class-span-types
- Spec, user-defined compound assignment: https://learn.microsoft.com/dotnet/csharp/language-reference/proposals/csharp-14.0/user-defined-compound-assignment
- Compiler breaking changes in .NET 10: https://learn.microsoft.com/dotnet/csharp/whats-new/breaking-changes/compiler%20breaking%20changes%20-%20dotnet%2010
