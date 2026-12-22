# core
Shared base classes and definitions for the fai tools

## Frontend facts

A frontend definition (`fai_core.Frontend`) declares what a frontend is and does. Each fact below is a class variable.

### Class variables

- `condition_kinds`: the `ConditionKind` values the frontend can load a definition under.
- `display_name`: the name a reader sees, such as "Claude Code".
- `rules_label`: what the frontend calls its rule files.
- `base_path`: the root install directory, relative to the home directory.
- `base_dir_env`: the environment variable that replaces the base directory.
- `shell_env`: the environment variable the frontend sets in every shell it starts.
- `install_subdirs`: the install directory per `InstallKind`, relative to the base directory.
- `install_paths`: the install directory per `InstallKind`, relative to the home directory. Derived from `base_path`.
- `formats`: the `FileFormat` values the frontend reads.
- `rules_size_limit`: the byte size at which the frontend truncates its rules file.
- `rule_frontmatter`: a `RuleFrontmatter` that writes the frontmatter of a rule file.
- `mcp_config`: an `McpConfig` that says where and how MCP servers are registered.
- `agent_dialect`: an `AgentDialect` that says how the frontend reads agent files.
- `mcp_tool_naming`: an `McpToolNaming` that says how the frontend names an MCP server tool.
- `native_tools`: the frontend's own tool name per `ToolRole`.
- `workflow_script_arg`: the argument name that passes a script path to the workflow tool.
- `code_mode_env`: the environment variable that turns code mode on.
- `fork_params`: the `ForkParam` values the frontend accepts when it starts a delegate.
- `settings_file`: the user settings file, relative to the base directory.
- `builtin_subagents`: the subagent type names the frontend ships.
- `task_list_env`: the environment variable that turns the task list on.
- `session_env_keys`: the environment variables that hold the session id, in priority order.
- `hook_install`: the `HookInstall` method for the hooks bridge.
- `agent_config_path`: the folder of per-agent config files, relative to the home directory.
- `model_providers`: the providers whose models the frontend reaches.
- `hook_context_prefix`: the heading the frontend puts on hook context text.
- `headless_env`: the environment variable and the values that mark a headless session.
- `rules_layout`: a `RulesLayout` that says how the rule files are laid out.
- `role_bundle_files`: the rule bundle file per role.

`tools` is deprecated and goes in fai-core 0.10.0.

### Types

- `AgentDialect`: how the frontend reads agent files, and the spawn tool name inside them.
- `CliFacts`: the binary, npm package, headless flags and model list command of the frontend CLI.
- `HookInstall`: how the hooks bridge is installed.
- `McpToolNaming`: the prefix and separator of an MCP server tool name.
- `RuleFrontmatter`: how a rule file's frontmatter is written.
- `RulesLayout`: how the rule files are laid out on disk.

### FrontendCapability

- `HOOKS`: the frontend runs hooks.
- `SUBAGENTS`: the frontend can start subagents.
- `CONDITIONAL_LOADING`: the frontend loads a definition only under a condition.
- `ROLE_BUNDLES`: the frontend loads a separate rule bundle per agent role.
- `MCP_SERVERS`: the frontend registers MCP servers in a config file.
- `BACKGROUND_PROCESSES`: the frontend can run and watch long-running commands in the background.
- `PROCESS_TOOL`: the frontend has a `process` tool for background commands.
- `DEFERRED_TOOL_LOADING`: the frontend defers some tool schemas and loads them on demand.
- `AGENT_MESSAGING`: the frontend can send a message to another named agent session.
- `BACKGROUND_SESSIONS`: the frontend runs unattended background sessions that get a job directory.
- `CODE_MODE`: tools run from a script the model writes.
- `TASK_LIST`: the frontend has a shared task list that teammates claim from.
- `PLAN_MODE`: the frontend has a read-only planning mode that the user leaves by approving a plan.
- `CROSS_PROVIDER_DELEGATES`: a delegate can run on another provider's model. Deprecated.
- `CLEAR_COMMAND`: the frontend resets its context when `/clear` is sent to it as typed input.
- `WORK_REFUSES_HELD_ISSUE`: the frontend's work tool refuses to link an issue another live session holds.
- `THINKING_CONTROL`: the frontend can turn a delegate's thinking off per agent definition.
- `COMPLETION_WAKES`: a background completion notification wakes the session.
- `USER_SEES_HOOK_OUTPUT`: the user sees the text a hook adds to the session.
- `SHELL_NO_DEFAULT_TIMEOUT`: the frontend's shell tool runs with no default timeout.
- `TOOL_CALL_GUARDS`: the frontend can stop a tool call before it runs.

### ToolRole

- `SHELL`: runs a shell command.
- `READ`: reads a file.
- `EDIT`: edits a file.
- `WRITE`: writes a file.
- `SEARCH`: searches file contents.
- `FIND`: finds files by name.
- `SPAWN_AGENT`: starts a delegate.
- `ASK_QUESTION`: asks the user a question.
- `WORKFLOW`: runs a workflow script.
- `STOP_AGENT`: stops a running delegate.
- `NOTEBOOK_EDIT`: edits a notebook cell.
- `SEND_MESSAGE`: sends a message to another named agent session.
- `LIST_AGENTS`: lists the named agent sessions a message can reach.
- `ENTER_PLAN_MODE`: enters the read-only planning mode.
- `EXIT_PLAN_MODE`: leaves the planning mode by presenting a plan for approval.
- `TOOL_SEARCH`: loads the schemas of deferred tools.
- `CODE_RUN`: runs a script the model writes that calls tools.
- `TASK_CREATE`: creates a task in the shared task list.
- `TASK_LIST`: lists the tasks in the shared task list.
- `TASK_UPDATE`: updates a task in the shared task list.
- `TASK_GET`: reads one task from the shared task list.

### InstallKind

- `RULES`: rule files.
- `SKILLS`: skills.
- `AGENTS`: agent definitions.
- `WORKFLOWS`: deprecated, use `SKILLS`.
- `EXTENSIONS`: frontend extensions.
- `PLUGINS`: frontend plugins.
- `SEED_SETTINGS`: settings seeded on install.
- `PACKAGES`: packages the frontend loads.
- `STATUSLINE`: the status line.
- `PERMISSIONS`: the permissions config.

### ForkParam

- `AGENT`: the agent definition the delegate runs.
- `MODEL`: the model the delegate runs on.
- `BRANCH`: the branch the delegate works on.
- `BASE`: the base the branch starts from.
- `TARGET`: the target the delegate works against.
- `FROM`: the session the delegate starts from.
- `NAME`: the name the native spawn tool gives the new delegate.
