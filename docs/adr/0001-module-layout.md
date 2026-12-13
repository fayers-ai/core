# 0001 Module layout

## Status

Proposed

## Context

[fai ADR 0004](https://github.com/fayers-ai/prompts/blob/main/docs/design/fai/adr/0004-core-and-definition-kinds.md) makes core hold base classes and one file per concrete definition. Today the layout makes base definitions hard to find:

- `kinds.py` holds the base class of every kind. Open PRs #7, #10 and #11 each grow it.
- `capability.py` holds the cross-kind `Capability` enum next to `ConditionKind`, `InstallKind` and `FileFormat`, which only frontends use. PRs #6 and #7 add more such enums.
- `definitions/` mixes frontends and providers in one flat folder. PR #11 adds `definitions/models/` and makes discovery walk subfolders.

Concrete definitions and tests import bases from `fai_core`, not from `fai_core.kinds`. Moving a base therefore changes only core's own modules.

Three layouts were compared:

| Layout | Find a base | Import cycles | Discovery | Churn for open PRs |
| --- | --- | --- | --- | --- |
| A. One package per kind, such as `frontends/base.py` next to `frontends/claude_code.py` | One folder per kind | `fai_core` imports each kind package for its base. A kind package that imports its definitions loops back to `fai_core` | Scans one package per kind, or all of `fai_core` | Every definition and base moves |
| B. A `kinds/` package with one module per base, and `definitions/<kind>/` folders | One file per kind | Bases and definitions stay in separate trees. Neither `fai_core`'s package initialization nor the kind modules import a definition. Only `discover()` imports them, at call time | One root, `fai_core.definitions`, walked as in PR #11 | Bases move. Definitions move one folder down |
| C. Keep `kinds.py`. Move only the frontend enums next to `Frontend` | One long file | As today | As today | Least |

## Decision

Use layout B:

```text
src/fai_core/
  capability.py      Capability only
  definition.py      Definition
  discovery.py
  kinds/
    __init__.py      re-exports every base
    frontend/        frontend.py (Frontend), enums.py (ConditionKind, InstallKind, FileFormat)
    llm/             model_provider.py, model.py
    dev/             code_host.py, ci.py, code_review.py, issue_tracker.py, release_target.py
    host/            terminal.py, operating_system.py
    signal/          telemetry_backend.py, notifier.py
  definitions/
    frontends/       claude_code.py, pi.py, ...
    providers/       anthropic.py, openai.py, ...
    models/          from PR #11
```

The convention is fewer than 8 files per folder. It is soft and `__init__.py` counts. The author's repo guard enforces it, but nothing in this repository does. One module per kind in a flat `kinds/` would hold 13, so the modules sit in area folders. `frontend/` is a package because it also holds the frontend-only enums.

- Each kind has one module in `kinds/`, named after its base class in snake case, in the folder for its area, such as `kinds/dev/code_host.py`. A new kind joins the area folder that fits. A folder that reaches 8 files splits again.
- A type that only one kind uses lives in that kind's module. `Condition` from PR #6 goes in `kinds/frontend/frontend.py`, and `TelemetryAuth` from PR #7 goes in `kinds/signal/telemetry_backend.py`.
- A type that more than one kind uses stays at the top level, as `Capability` and `Definition` do.
- Concrete definitions go in `definitions/`, in a folder named after the kind's module in plural, such as `definitions/frontends/`. A kind with no definitions has no folder.
- `fai_core` keeps exporting the same names. `from fai_core.kinds import Frontend` keeps working through the re-export in `kinds/__init__.py`. `ConditionKind`, `InstallKind` and `FileFormat` no longer live in `fai_core.capability`. This breaks imports from that module and there is no compatibility re-export. Nothing in core imports them from there, and callers use `fai_core`.

## Consequences

Each base is one file whose name says the kind. A reader finds a kind's base in `kinds/` and its definitions in `definitions/` under the same name.

Discovery keeps one root. It walks `fai_core.definitions` with `pkgutil.walk_packages`, as PR #11 does. Overlay entry points name classes, so the layout does not change them.

The move lands as one refactor PR, [#19](https://github.com/fayers-ai/core/pull/19), before the open kind PRs. Each of them rebases onto it and adds its files in the new folders.
