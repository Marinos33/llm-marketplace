# C# 12 (.NET 8) and C# 13 (.NET 9)

On `net8.0`, use section 1 only. On `net9.0`, use both. Everything in
[csharp-8-to-11.md](csharp-8-to-11.md) also applies.

---

## 1. C# 12

### Primary constructors on classes and structs

```csharp
public class OrderService(IOrderRepository orders, ILogger<OrderService> logger)
{
    public Task<Order?> GetAsync(int id) => orders.FindAsync(id);
}
```

- Parameters are **captured variables, not properties**, and they are **mutable**: any method can
  reassign them. When the original field was `readonly` and that matters, keep the field:
  `private readonly IOrderRepository _orders = orders;`
- Do not use a parameter both to initialize a member and inside a method: the value is stored twice
  (**CS9124**). Use one or the other.
- Every other constructor must call `this(...)`.
- Good fit: classes that only receive dependencies. Poor fit: constructors with validation or logic.
- Records are different: their parameters become public properties.

### Collection expressions

```csharp
int[] a = [1, 2, 3];
List<string> all = [.. first, .. second, "last"];
IReadOnlyList<int> none = [];
```

- They need a target type: `var x = [1, 2];` does not compile.
- `[]` replaces `Array.Empty<T>()`, `new List<T>()` and `new T[0]`.
- With an interface target, the compiler picks the concrete type. Do not cast the result to
  `List<T>` or `T[]`.
- Replacing `.ToList()` or `.ToArray()` with `[.. query]` is a style choice. Never do it in an EF Core
  query: `ToListAsync` must stay.
- A comparer or a capacity needs C# 15. Keep the constructor.

### Others

| Feature | Use |
| --- | --- |
| `using Point = (int X, int Y);` | Name a tuple used in several places of a file. |
| `(int x = 1) => x` | Default value of a lambda parameter. |
| `ref readonly` parameter | An API that needs a variable passed by reference and does not modify it. |
| `[InlineArray(n)]` | Fixed-size buffer in a struct. Performance code only. |
| `[Experimental("ID")]` | Warn the callers of an unstable API. |

---

## 2. C# 13

### `System.Threading.Lock`

```csharp
private readonly Lock _gate = new();

void Add(Item item) { lock (_gate) { _items.Add(item); } }
```

- Replace a private `object` that is used **only** in `lock` statements.
- Do not replace it when the code also calls `Monitor.Wait`, `Pulse` or `TryEnter` on it.
- Never convert a `Lock` to `object`: the code silently goes back to `Monitor` (**CS9216**).

### `params` collections

```csharp
public static int Sum(params ReadOnlySpan<int> values) { ... }
```

- `params` accepts spans, `List<T>`, `IEnumerable<T>` and other collections.
- `params ReadOnlySpan<T>` avoids the array allocation. Add it **next to** an existing public
  `params T[]` method: replacing it breaks compiled callers.

### Partial properties and indexers

- One declaration without a body, and one with a body. The implementing part cannot be an
  auto-property.
- Mostly for source generators (`[GeneratedRegex]`, MVVM toolkits).

### Others

| Feature | Use |
| --- | --- |
| `\e` | Replace `\u001b` and `\x1b`. |
| `[^1] = x` in an object initializer | Set elements from the end of an array. |
| `ref` locals and spans in `async` and iterator methods | Allowed when they do not live across `await` or `yield return`. |
| `where T : allows ref struct` | Accept `Span<T>` as a type argument. |
| `ref struct` that implements an interface | Usable through a generic constraint only, never boxed. |
| `[OverloadResolutionPriority(1)]` | Library authors: prefer a new overload. |

`field` is only a preview feature in C# 13. On `net9.0`, keep the backing field.

---

## 3. Checklist

- [ ] Primary constructors only where the constructor just stores its parameters.
- [ ] No parameter stored twice (CS9124), and `readonly` kept where it matters.
- [ ] `[]` and spreads used where the target type is clear.
- [ ] On `net8.0`: no `Lock`, no `params` span, no partial property.
- [ ] On `net9.0`: `Lock` used for `lock`-only objects.
- [ ] No C# 14 feature: no `field`, `extension` block or `a?.B = c`.

## Sources

- C# version history: https://learn.microsoft.com/dotnet/csharp/whats-new/csharp-version-history
- What's new in C# 13: https://learn.microsoft.com/dotnet/csharp/whats-new/csharp-13
- Primary constructors: https://learn.microsoft.com/dotnet/csharp/whats-new/tutorials/primary-constructors
- Collection expressions: https://learn.microsoft.com/dotnet/csharp/language-reference/operators/collection-expressions
