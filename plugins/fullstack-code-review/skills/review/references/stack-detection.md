# Stack Detection

Find the stack from the files on disk. Never guess it from the repo name, and do not ask the user which stack it is.

Detection (sections 1-3) covers any stack. Dedicated agents (section 4) exist only for some of them. Always name the real stack, even when it has no agent.

## 1. Find the repos

- The current directory is in a git repo (`git rev-parse --show-toplevel` succeeds): that repo is the only candidate.
- It is not: treat it as a multi-repo workspace. Every immediate subdirectory with a `.git` is a candidate, and each one is handled independently.
- No repo at all: stop with "Not a git repository, and no repos found under this directory — point me at the correct working directory".

## 2. Find the projects in each repo

List the files from the repo root with `git ls-files -co --exclude-standard` (this skips ignored folders such as `node_modules/` and `bin/`), and look for project markers. In a large repo, filter with pathspecs such as `':(glob)**/package.json'`.

A folder with a marker is a project. Read the marker to find the framework:

| Marker | Language | Framework, from the marker's content |
| --- | --- | --- |
| `*.sln`, `*.slnx`, `*.csproj` | .NET (C#) | ASP.NET Core, Blazor, MAUI, WPF, worker |
| `angular.json` | TypeScript | Angular |
| `package.json` | JavaScript / TypeScript | see below |
| `pyproject.toml`, `requirements*.txt`, `setup.py`, `Pipfile` | Python | Django, FastAPI, Flask |
| `pom.xml`, `build.gradle`, `build.gradle.kts` | Java / Kotlin | Spring Boot, Quarkus; Android when it applies a `com.android.*` plugin |
| `go.mod` | Go | Gin, Echo, Fiber |
| `Cargo.toml` | Rust | Axum, Actix, Tauri |
| `composer.json` | PHP | Laravel, Symfony |
| `Gemfile` | Ruby | Rails |
| `pubspec.yaml` | Dart | Flutter |
| `Package.swift`, `*.xcodeproj` | Swift | SwiftUI, UIKit |
| `CMakeLists.txt` | C / C++ | |
| `*.tf` | Terraform | |

- **`package.json`**: use the first match in its dependencies (`dependencies`, `devDependencies`, `peerDependencies`): `@angular/core` → Angular, `next` → Next.js, `nuxt` → Nuxt, `react-native` → React Native, `@sveltejs/kit` or `svelte` → Svelte, `vue` → Vue, `react` → React, `@nestjs/core` → NestJS, `express` or `fastify` → Node. None of them: Node, or plain JavaScript/TypeScript for browser code.
- **Monorepos (Nx, Turborepo, workspaces)**: one root `package.json` can list several frameworks, and `nx.json` alone proves none. Decide per app or library, from its own `package.json`, its `project.json` executors (e.g. `@nx/angular`, `@nx/react`) or the imports in its files.
- The table is not a limit. For any other marker or language, name the stack from the marker, the file extensions and the imports. If the evidence is not clear, report "unknown" with what you saw.
- A repo can contain several stacks.

## 3. Route each file in scope

A file belongs to the nearest parent project whose language uses that file type:

- `.cs`, `.razor`, `.cshtml`, `.props`, `.targets`, `appsettings*.json` → .NET.
- `.ts`, `.js`, `.html`, `.css`, `.scss`, `.json` (including locale files) → the nearest front-end or Node project. A `.ts` file in `ClientApp/` belongs to the front end even when a `.csproj` sits above it; a `.html`, `.css` or `.js` file in a .NET project's `wwwroot/` is .NET.
- Other source files (`.py`, `.go`, `.java`, `.rs`, `.php`...) → the nearest project of that language, or the language alone when there is no marker (e.g. a lone script in `scripts/`).
- Shared files (Dockerfile, Kubernetes manifests, CI pipelines) → the stack they build or deploy. If they serve several stacks, choose one supported stack and say which.
- Root config shared by several stacks (`package.json`, `nx.json`, `tsconfig.base.json`...) → a supported stack that uses it, if there is one.

## 4. Use the matching agents and commands

| Stack | Agent | Build | Test | Final build |
| --- | --- | --- | --- | --- |
| .NET | `dotnet-engineer` | `dotnet build` | `dotnet test` on each affected test project | `dotnet build --no-incremental`, with no new warning compared with the baseline. Add `-p:TreatWarningsAsErrors=true` only if the project already enables it |
| Angular | `angular-engineer` | `build` script, else `npx ng build` (Nx: `npx nx build <project>`) | `test` script, else `npx ng test` (Nx: `npx nx test <project>`), with `--watch=false` | production configuration |
| React, Next.js | `react-engineer` | `build` script, else `npx next build`, or type check + `npx vite build` | `test` script, else `npx vitest run` or `npx jest` | same as build, plus the `lint` script |
| Vue, Nuxt | `vue-engineer` | `build` script, else `npx nuxt build` or `npx vite build`, plus the type check (`type-check` script, `vue-tsc` or `npx nuxt typecheck`) | `test:unit` or `test` script, else `npx vitest run` or `npx jest` | same as build, plus the `lint` script |
| Node, NestJS | `node-engineer` | `build` script, else `npx --no -- tsc --noEmit` | `test` script, else `npx vitest run`, `npx jest --watchAll=false` or `node --test` | same as build, plus the `lint` script without autofix |
| Python | `python-engineer` | configured type checker, else `python -m compileall -q <packages>` | documented command, else `python -m pytest`, `python manage.py test` or `python -m unittest` | static check and linter without autofix |
| PHP | `php-engineer` | `vendor/bin/phpstan analyse` or `vendor/bin/psalm`, else `php -l` on each changed file | `composer.json` `test` script, else `php artisan test`, `php bin/phpunit` or `vendor/bin/phpunit` | static check, `composer validate --no-check-publish` |
| Java / Kotlin back end | `java-engineer` | `./mvnw -DskipTests package` or `./gradlew assemble` | `./mvnw test` or `./gradlew test` | `./mvnw clean verify` or `./gradlew clean build` |
| Android | `android-engineer` | `./gradlew assembleDebug` | `./gradlew testDebugUnitTest` | `./gradlew assembleDebug testDebugUnitTest lintDebug` |
| Go | `go-engineer` | `go build ./...` | `go test -race ./...` (without `-race` if cgo is not available) | `go vet ./...` and `gofmt -l .` |
| Rust, Tauri back end | `rust-engineer` | `cargo build --workspace` | `cargo test --workspace` | `cargo clippy --workspace --all-targets -- -D warnings` and `cargo fmt --all --check` |

Start each agent by its full name, e.g. `fullstack-code-review:react-engineer`. The project's own scripts, package manager and wrappers always come before these commands, and test commands never run in watch mode. Each agent file has the details for its stack.

A stack is **supported** when it has a row here. The others (React Native, Svelte, Ruby, Flutter, Swift, C/C++, Terraform...) are detected but have no agent. To support a new one, add its agent to this plugin and a row to this table.

Each agent has two modes. Start every prompt with the one you need: "Review mode, read-only" or "Implement mode".

- Start an agent only for a supported stack that has files in scope. When several do, start their agents in parallel, each with its own file list.
- Give each agent the repo path, branch, base branch or diff command, its file list and what to look for. Agents start with no context.
- Never send a file to another stack's agent, even a close one (React Native code does not go to `react-engineer`), and never run one stack's commands on another's project.
- When a back end and a front end are both in scope, compare the changed API contracts yourself (routes, DTO fields, enum serialization) with the client's models and calls: no agent sees both sides.

## 5. Report before continuing

State the result per repo in one line, with every stack found, for example: "`shop`: .NET / ASP.NET Core (12 files) → dotnet-engineer, Angular (5 files) → angular-engineer, Ruby (3 files) → no dedicated agent, skipped".

- **Skip, don't abort**: files of an unsupported stack are detected and reported, but not reviewed, built or tested. Repeat them in the final report, so that nobody takes them for reviewed.
- **Hard stop** only when nothing in scope belongs to a supported stack: say so and list the stacks found.
