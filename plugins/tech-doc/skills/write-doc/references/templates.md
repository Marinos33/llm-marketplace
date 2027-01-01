# Documentation templates

Default skeletons for `write-doc`. A template supplied by the user or found in the target repository takes precedence.

Keep the headings and their order. Titles are in English; translate them when the document is written in another language. A section that does not apply stays, with "None."

## Common skeleton

```markdown
# <Service name>

## Versioning

| Developer | Version | Production release date |
| --- | --- | --- |

## Introduction

## Technologies

## Database

## Dependencies and interactions

## Authentication and authorization

## External resources

<section(s) specific to the service type, see below>

## Logging

## Deployment

## Manual testing procedure
```

## Type-specific sections

| Type | Sections to insert after "External resources" | Other differences |
| --- | --- | --- |
| API | `## Endpoints`: route, method, parameters, response, error codes | none |
| Background job | `## Flow`: trigger, steps in order, behavior on error | none |
| Web app | `## API interactions`, then `## Features` | no "Database" section |
