# 0001 Module layout

## Status

Proposed

## Context

[fai ADR 0004](https://github.com/fayers-ai/prompts/blob/main/docs/design/fai/adr/0004-core-and-definition-kinds.md) makes core hold base classes and one file per concrete definition. Today the layout makes base definitions hard to find:

- `kinds.py` holds the base class of every kind. Open PRs #7, #10 and #11 each grow it.
- `capability.py` holds the `Capability` base enum next to `ConditionKind`, `InstallKind` and `FileFormat`, which only frontends use. PRs #6 and #7 add more such enums.
- `definitions/` mixes frontends and providers in one flat folder. PR #11 adds `definitions/models/` and makes discovery walk subfolders.

Concrete definitions and tests import bases from `fai_core`, not from `fai_core.kinds`. Moving a base therefore changes only core's own modules.

Three layouts were compared:

| Layout | Find a base | Import cycles | Discovery | Churn for open PRs |
| --- | --- | --- | --- | --- |
| A. One package per kind, such as `frontends/base.py` next to `frontends/claude_code.py` | One folder per kind | `fai_core` imports each kind package for its base. A kind package that imports its definitions loops back to `fai_core` | Scans one package per kind, or all of `fai_core` | Every definition and base moves |
| B. A `kinds/` package with one module per base, and `definitions/<kind>/` folders | One file per kind | Bases and definitions stay in separate trees. Neither `fai_core`'s package initialization nor the kind modules import a definition. Only `discover()` imports them, at call time | One root, `fai_core.definitions`, walked as in PR #11 | Bases move. Definitions move one folder down |
| C. Keep `kinds.py`. Move only the frontend enums next to `Frontend` | One long file | As today | As today | Least |

## Decision

Use layout B. These principles are the decision. The tree below only shows the layout when this ADR was written, and it will change as kinds are added.

- Bases and definitions live in separate trees: `kinds/` for bases and `definitions/` for concrete definitions.
- Each kind has one module in `kinds/`, named after its base class in snake case. Modules sit in a folder for their area, such as `kinds/dev/code_host.py`. A new kind joins the area folder that fits.
- Keep folders small. The convention is fewer than 8 files per folder, and `__init__.py` counts. It is soft. The author's repo guard enforces it, but nothing in this repository does. A folder that reaches the limit splits again.
- A type that only one kind uses lives in that kind's module, or in a package for that kind when it has several such types.
- A type that more than one kind uses stays at the top level, as `Capability`, `Definition` and the shared condition types do.
- Concrete definitions go in `definitions/<area>/<kind>/`, where `<area>` is `ai`, `dev`, `host` or `signal` and `<kind>` is the kind's module name in plural. Frontends stay at `definitions/frontends/`. A kind with no definitions has no folder.
- `fai_core` keeps exporting the same names. `kinds/__init__.py` re-exports every base. Moving a type out of a module such as `fai_core.capability` breaks imports from that module. Callers use `fai_core`, so there is no compatibility re-export.

```text
src/fai_core/
  capability.py      Capability only
  conditions.py      shared condition types
  definition.py      Definition
  discovery.py
  kinds/
    __init__.py      re-exports every base
    frontend/        frontend.py, enums.py
    llm/             model_provider.py, model.py
    dev/             code_host.py, ci.py, code_review.py, issue_tracker.py, release_target.py
    host/            terminal.py, operating_system.py
    signal/          telemetry_backend.py, notifier.py
  definitions/
    frontends/       claude_code.py, pi.py, ...
    ai/              model_providers/, models/
    dev/             ci/, code_hosts/, code_reviews/, issue_trackers/
    host/            multiplexers/, operating_systems/, terminals/
    signal/          notifiers/, telemetry_backends/
```

## Consequences

Each base is one file whose name says the kind. A reader finds a kind's base in `kinds/` and its definitions in `definitions/` under the same name.

Discovery keeps one root. It walks `fai_core.definitions` with `pkgutil.walk_packages`, as PR #11 does. Overlay entry points name classes, so the layout does not change them.

The move lands as one refactor PR, [#19](https://github.com/fayers-ai/core/pull/19), before the open kind PRs. Each of them rebases onto it and adds its files in the new folders.
