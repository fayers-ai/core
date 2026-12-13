# Agent instructions

Rules for changing this repo. The README is for users.

## Build and test

- `uv sync` installs the dev environment.
- `just` runs lint, type checks and tests. Run it before every push. CI runs the same checks.

## Rules

- Core holds data and declarations only. Methods MUST be pure: no I/O and no side effects.
- Importing `fai_core` MUST NOT run install, render or hook dispatch code.
- Core MUST NOT depend on hooks, memory or prompts. It has no runtime dependencies.
- Capabilities MUST use the `Capability` enum, never free-text names.
