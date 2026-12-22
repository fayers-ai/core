# Agent instructions

Rules for changing this repo. The README is for users.

Rules shared by every repo, such as commits, PRs and Copilot review, are in [.github/AGENTS.shared.md](.github/AGENTS.shared.md).

MUST read the [fai design principles](https://github.com/fayers-ai/prompts/blob/main/docs/design/fai/README.md) and the [ADRs](https://github.com/fayers-ai/prompts/tree/main/docs/design/fai/adr) that apply before changing code.

## Build and test

- `uv sync` installs the dev environment.
- `just` runs lint, type checks and tests. Run it before every push. CI runs the same checks.

## Rules

- Core holds data and declarations only. Definition methods MUST be pure: no I/O and no side effects. The discovery module is the only place that may read installed metadata and import modules. Importing `fai_core` never calls it.
- Importing `fai_core` MUST NOT run install, render or hook dispatch code.
- Core MUST NOT depend on hooks, memory or prompts. It has no runtime dependencies.
- Capabilities MUST use an enum, never free-text names. A kind sets `capability_type` to its own `StrEnum`, such as `FrontendCapability`. A kind without its own enum declares no capabilities.
- Tools MUST get their storage and config folders from `fai_core.tool_paths`. `tool_dir(tool, kind)` follows the XDG defaults and the `$LLM_PROMPTS_HOME` override. `old_tool_dir(tool, kind)` gives the legacy location, where tools list leftovers once and never read or remove them.
