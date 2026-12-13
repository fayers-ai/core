# Agent instructions

Rules for changing this repo. The README is for users.

## Build and test

- `uv sync` installs the dev environment.
- `just` runs lint, type checks and tests. Run it before every push. CI runs the same checks.

## Rules

- Core holds data and declarations only. Definition methods MUST be pure: no I/O and no side effects. The discovery module is the only place that may read installed metadata and import modules. Importing `fai_core` never calls it.
- Importing `fai_core` MUST NOT run install, render or hook dispatch code.
- Core MUST NOT depend on hooks, memory or prompts. It has no runtime dependencies.
- Capabilities MUST use the `Capability` enum, never free-text names.
