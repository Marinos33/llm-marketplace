# dotnet-modernize

Writes, reviews and modernizes C# for the .NET version your project targets, up to C# 14 / .NET 10 and C# 15 / .NET 11.

## Install

```
/plugin marketplace add Marinos33/llm-marketplace
/plugin install dotnet-modernize@marinos33
```

## Use

```
/dotnet-modernize:modernize [file, folder or question]
```

The skill detects the target framework and the C# version first, then only uses the features available there. For a newer feature, it gives the fallback that works on your version.

## License

[MIT](../../LICENSE)
