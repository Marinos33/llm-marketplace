# Verifying the source's claims against the real code

Requirements are written before or alongside the work, often by someone reading the code at a distance, sometimes quoting an earlier version of it. Their technical claims are **leads, not facts**. Treating them as facts is the single largest source of wrong estimates and wrong tickets.

Verify before writing any task that depends on the claim. The cost asymmetry is brutal: a grep costs seconds, a wrong ticket costs days and lands on someone else's calendar.

## The failure modes

These are common failure modes, illustrated with generic examples. They are ordered roughly by how expensive they tend to be.

### 1. The name says new, the wiring says legacy

The source says "use the existing client for service X". A client class exists with exactly that name. It is wired to the **previous** service — the one being migrated away from. The naming is the trap: the class is called `OrderServiceClient` and its own comments reveal it points at the legacy `orders-service`, not the new `order-service`.

**How to catch it:** never accept a class name as evidence of what it talks to. Read the configuration it resolves, the base URL, the injected options — and read the comments, which is where the contradiction usually surfaces first because someone hit it before you.

**Why it is the most expensive one:** the task looks like "reuse the existing client" (S) and is actually "build a new client, with its auth, its DTOs, its error handling" (L).

### 2. The source describes auth the service does not implement

The source says a shared token is used. The service actually requires OAuth2 client-credentials against an identity provider. Or the reverse. Both happen, and both invalidate the estimate.

**How to catch it:** read the target service's own startup and auth configuration, not the consumer's assumptions about it. If the service is in another repo, go and read that repo.

**And when the user has already told you otherwise:** report the contradiction plainly. If the user answered "yes, shared token" and the code says otherwise, say both and let them decide. Overriding them silently makes you the source of an undiscoverable error; overriding the code silently ships the error.

### 3. `file:line` references that moved

Specs cite `page.component.html:10-40`. Line numbers age within days.

**How to catch it:** locate the construct by content — grep for the element, the selector, the string — never by line number. If the file is not where the source says, say so rather than assuming a rename.

### 4. Config that looks like runtime config but is compile-time

An app appears to read `API_URL` from configuration. It is a build-time `define` injected by the bundler, or a `fileReplacements` swap. "Just point it at the new URL" is then not a config change but a rebuild plus a CI change — with different owners and a different lead time.

Same shape: a base path that looks like an ingress concern but is a build flag (`--base-href`), so a reverse-proxy rewrite alone cannot deliver it.

**How to catch it:** find where the value is *defined*, not where it is read. Look in the build config (`project.json`, `angular.json`, webpack/esbuild `define`, environment files) before concluding anything is runtime-adjustable.

### 5. A referenced dependency that is not installed

A build config lists assets from a package that appears in neither `dependencies` nor `devDependencies` nor `node_modules`. Dead config that survives because nothing fails loudly.

**How to catch it:** when you cite a dependency in a task, check it exists. Cheap, and it prevents copying dead config forward into the new structure.

### 6. Two things with confusingly similar names

`order-service` (new) and `orders-service` (legacy). `app-ui` (the package) and `app-web` (the consumer). A one-character difference decides whether a ticket is right.

**How to catch it:** when two names are near-identical, state explicitly which one you mean and why, every time. And ask the user — they know which is which, and the distinction is invisible from the outside.

### 7. Duplicated code that looks like a shared library

A shared package and a local library have components with matching APIs, because the package was **extracted from** the local one. This changes the work fundamentally: migration is a rename guided by the compiler, not a rewrite.

**How to catch it:** compare the actual type shapes and input lists, not just the names. If the fields match one-for-one and in the same order, you are looking at a fork. Then check divergence **in both directions** — each side has usually gained something the other lacks, and the side you drop silently loses a feature.

### 8. Infrastructure claims

Namespaces, hosts, TLS secrets, ingress classes, CI templates. All verifiable in the manifests, and frequently different from what people believe.

**How to catch it:** read the manifests per environment (dev/preprod/prod differ), and read the CI templates the repo includes — a shared remote template that assumes one project per repo is a hard constraint on any monorepo plan, and it will not be in the source.

Also worth a look while you are there: `replicas`, `readinessProbe`, deployment strategy. Availability requirements stated in the source are often already violated by the current setup, and that is a finding in its own right — independent of the source, and usually cheap to fix.

## Practical method

**Grep by content, not by path.** Names lie, contents do not.

**Read the comments.** They are where a previous developer recorded the contradiction you are about to rediscover.

**Check both sides of an integration.** Consumer expectations and provider reality diverge, and only one of them is in the source.

**Find the callers outside the visible repos.** Ask the user which legacy consumers call the service (a job, a generator, an old app), then grep the **whole workspace**, legacy directories included. A caller you learn about at implementation time is a broken contract nobody planned for.

**Prefer the repo over the assumption.** If the target service has its own repo, read it. Second-hand descriptions of an API are how phantom endpoints reach tickets.

**Count things.** Number of files importing a symbol, number of tests, number of components to migrate. Counts convert "this looks big" into a size, and they are the difference between a defensible estimate and a guess.

**Say how you verified.** Write the evidence, not the verdict: "the deployment script creates each namespace itself, so the CI account is cluster-scoped" is reviewable. "Verified: CI has rights" is not.

## Reporting findings

Put the finding where the decision gets made — in the task section for the affected requirement — not in a separate appendix nobody reads at decision time.

State the consequence, not just the fact. "The client is wired to the legacy API" is a fact; "so this task is building a new client, not reusing one — L rather than S" is the consequence, and it is what changes the plan.

When a finding contradicts the user, lead with the contradiction, give the evidence, and stop. Do not resolve it for them: they may know something about the roadmap that the code cannot tell you.
