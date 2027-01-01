---
name: modernize
description: 'Write, review and modernize C# code for the .NET version the project actually targets. Detects the TargetFramework and LangVersion first (.NET Framework, .NET Standard, .NET 5 to 11, multi-targeting), then applies only the features available there, up to C# 14 (.NET 10) and C# 15 (.NET 11): records, primary constructors, collection expressions, Lock, extension members, `field`, null-conditional assignment, span conversions, unions, `closed`, `with(...)` arguments, extension indexers, labeled break/continue. Gives the fallback for features that are too recent. Use when the user asks to modernize or refactor C# to newer syntax, asks which C# features a project can use, mentions one of these features, upgrades to a newer .NET, or when the build reports "feature is not available in C# N" (CS8400, CS8773, CS8936, CS9058, CS9202, CS9260, CS9327), CS8652, CS9258, CS9273, CS9380, or CS0121 on a span overload.'
---

# Modernize C#

Use every language feature the project supports, and none that it does not.

## 1. Detect the version

Never assume the version. Ask MSBuild, which also resolves `Directory.Build.props` and imports:

```
dotnet msbuild <project.csproj> -getProperty:TargetFramework -getProperty:TargetFrameworks -getProperty:LangVersion
```

- **One target:** `LangVersion` is the effective C# version, even when the project does not set it.
- **Multi-targeting** (`TargetFrameworks` is filled, `LangVersion` is empty): run it once per target
  with `-p:TargetFramework=<tfm> -getProperty:LangVersion`. Shared code must compile on the
  **lowest** version. Use newer syntax only in files or existing `#if` blocks that the older targets
  do not compile. Do not add an `#if` just to use newer syntax: it duplicates code for no gain.
- **Solution:** detect per project. Projects in one solution can differ.
- **`-getProperty` not supported** (SDK older than 8) or no SDK: read `TargetFramework(s)` and
  `LangVersion` in the `.csproj` and in every `Directory.Build.props` above it, then use the table.
- **File-based app** (`dotnet run app.cs`): read the `#:property` lines. Without a `TargetFramework`,
  the target is the version of the SDK that runs it (`dotnet --version`, `global.json`).

| Target | Default C# | Reference to load |
| --- | --- | --- |
| `net11.0` | 15 | [csharp-15.md](references/csharp-15.md) |
| `net10.0` | 14 | [csharp-14.md](references/csharp-14.md) |
| `net9.0` | 13 | [csharp-12-13.md](references/csharp-12-13.md) |
| `net8.0` | 12 | [csharp-12-13.md](references/csharp-12-13.md) |
| `net7.0` / `net6.0` / `net5.0` | 11 / 10 / 9 | [csharp-8-to-11.md](references/csharp-8-to-11.md) |
| `netcoreapp3.x`, `netstandard2.1` | 8 | [csharp-8-to-11.md](references/csharp-8-to-11.md) |
| `net4x`, `netstandard2.0` and lower, `netcoreapp2.x` | 7.3 | none: see the fallbacks |

State the result in one line before changing code, for example:
"`Api.csproj` targets `net8.0`, so C# 12."

### When `LangVersion` is set explicitly

- **Lower than the default:** it is the limit. Mention that it blocks newer features.
- **Higher than the default:** Microsoft does not support this. Report it, keep the setting, and do
  not add features above the target's default version.
- **`latest`, `default` or `preview`:** the version depends on the installed SDK, so builds differ
  between machines. Report it and work with the target's default version.

## 2. Load the references

1. Load the reference of the detected version.
2. To **modernize existing code**, also load the older references: a `net11.0` project can still
   contain code to update to C# 9 or C# 12 syntax.
3. To know what to write **instead** of a feature above the detected version, load
   [fallbacks.md](references/fallbacks.md).

## 3. Rules

1. **Never use a feature above the detected version.** Write its fallback.
2. **Never change `TargetFramework`, `LangVersion` or `global.json` to get a feature** unless the
   user asks for the upgrade. Do not add polyfill packages on your own either.
3. **Keep the behavior.** Modernizing is a refactoring. If a rewrite changes behavior, a public API
   or serialized output, leave the code alone and mention it.
4. **Follow the project's style.** `.editorconfig` and the surrounding code win over this skill.
5. **Stay in scope.** Change only the files the user named. For a whole project, list the planned
   changes first.
6. **Skip generated code** (`*.g.cs`, `*.Designer.cs`, EF migrations).
7. **Mind expression trees.** Lambdas in `IQueryable` queries (EF Core) accept few recent features.
   Leave them alone unless the reference says it is safe.

## 4. Workflow

1. Detect the version of each project (section 1) and load the references (section 2).
2. Build and run the tests before changing anything, to have a baseline.
3. Apply one kind of change at a time, the safest first: syntax only, then types, then API changes.
4. Build and run the tests again. For a multi-target project, build **every** target.
5. Report the detected version, the changes, what was left alone and why, and the build and test
   results.

For a **review**, do not edit: report features above the detected version first (they break the
build), then the modernization opportunities.

## 5. Upgrading to a newer .NET

Only when the user asks for it:

1. Change the target, then build and test **before** using any new syntax.
2. Read the breaking changes in the reference of the new version. Some come from the SDK's compiler
   and apply even when the target stays the same.
3. Then modernize with the workflow above. Search for the fallbacks that are no longer needed.

Support dates, checked in December 2026: .NET 8 and .NET 9 ended on 2026-11-10. .NET 10 (LTS) and
.NET 11 (STS) both end on 2028-11-14. When a project targets an unsupported version, say so once.
Check the current dates in the [support policy](https://dotnet.microsoft.com/platform/support/policy/dotnet-core).

## "Feature is not available" errors

The code depends on the project's C# version. The fix is the same: write the fallback.

| Project's C# version | Error |
| --- | --- |
| 8 | CS8400 |
| 9 | CS8773 |
| 10 | CS8936 |
| 11 | CS9058 |
| 12 | CS9202 |
| 13 | CS9260 |
| 14 | CS9327 |
| any, for a preview feature | CS8652 |

Some features give plain syntax errors instead: an `extension` block before C# 14, or a `union`
before C# 15.

To see the version the compiler uses, temporarily add `#error version` to a file (CS8304).
