# Changelog

## [0.11.0](https://github.com/fayers-ai/core/compare/v0.10.0...v0.11.0) (2026-12-22)


### Features

* remove the fai tool kind, pi's llm-prompts tools and the legacy import shim ([#119](https://github.com/fayers-ai/core/issues/119)) ([70e805b](https://github.com/fayers-ai/core/commit/70e805b830a2148975522ca616c72fc86ec55ab4))

## [0.10.0](https://github.com/fayers-ai/core/compare/v0.9.0...v0.10.0) (2026-12-22)


### Features

#### frontend

* add a held-issue refusal capability ([#113](https://github.com/fayers-ai/core/issues/113)) ([3ae99f2](https://github.com/fayers-ai/core/commit/3ae99f2e2ca23db159b36cdfe3083b11b23aeb40))


### Bug Fixes

#### codex

* parse the Bash hook tool name as shell ([#115](https://github.com/fayers-ai/core/issues/115)) ([fe9dc75](https://github.com/fayers-ai/core/commit/fe9dc753a52f532fb0f0c4c0d329834490fbca2e))


### Reverts

#### frontend

* remove the held-issue refusal capability ([#118](https://github.com/fayers-ai/core/issues/118)) ([6421b3d](https://github.com/fayers-ai/core/commit/6421b3d828d25374ab85f50a88ed11d8adf42798))

## [0.9.0](https://github.com/fayers-ai/core/compare/v0.8.0...v0.9.0) (2026-12-21)


### Features

#### frontend

* add a clear command capability ([#110](https://github.com/fayers-ai/core/issues/110)) ([0aabeb9](https://github.com/fayers-ai/core/commit/0aabeb9b4e98a5594ad0c73f9041d9250169c7bc))
* add a thinking control capability and thinking-off models ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add a tool call guards capability ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add agent, plan-mode, tool-search, code-run and task tool roles ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add CLI facts ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add install kinds for plugin content ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add native runtime facts for hook text and behaviour ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add the agent file dialect ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add the hook install method and agent config path ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add the model providers a frontend reaches ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add the name fork param for claude-code ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add the rule frontmatter dialect ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add the rules layout and role bundle files ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add the rules size limit ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add the settings file, built-in subagents and task list env var ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* add the shell env var each frontend sets ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* deprecate the fai tool kind, Frontend.tools and has_tool ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* derive AGENT_MESSAGING from the send-message tool role ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* export the frontend fact types and list them in the README ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))
* name a server tool the way each frontend calls it ([c022b3a](https://github.com/fayers-ai/core/commit/c022b3ac2c9f5b74ad31fa25735128a7844d7dac))

## [0.8.0](https://github.com/fayers-ai/core/compare/v0.7.0...v0.8.0) (2026-12-19)


### Features

#### frontend

* add frontend tool names, labels and gates ([#105](https://github.com/fayers-ai/core/issues/105)) ([3a3db5f](https://github.com/fayers-ai/core/commit/3a3db5f0710a89e199fc4294effdd1f856999c6a))

## [0.7.0](https://github.com/fayers-ai/core/compare/v0.6.0...v0.7.0) (2026-12-18)


### Features

#### dev

* add typed code host names ([#101](https://github.com/fayers-ai/core/issues/101)) ([696db54](https://github.com/fayers-ai/core/commit/696db548126f2f03d1f575a024ea235fc356b89b))

#### frontend

* add a code mode capability ([#103](https://github.com/fayers-ai/core/issues/103)) ([b1240f5](https://github.com/fayers-ai/core/commit/b1240f5cb18a795bfcaf962d75efe96cabd3e4d4))

## [0.6.0](https://github.com/fayers-ai/core/compare/v0.5.0...v0.6.0) (2026-12-18)


### Features

#### ci

* add the retired commit scopes file ([#99](https://github.com/fayers-ai/core/issues/99)) ([c65d7a6](https://github.com/fayers-ai/core/commit/c65d7a671ffd1af84b008911be7db480d2237bad))

#### dev

* add hostnames, API URL and URL helpers to the code host kind ([#98](https://github.com/fayers-ai/core/issues/98)) ([d3f8ee8](https://github.com/fayers-ai/core/commit/d3f8ee883cd73074de5ced915bef76127d2b3864))

#### frontend

* add a process tool capability ([#94](https://github.com/fayers-ai/core/issues/94)) ([918612c](https://github.com/fayers-ai/core/commit/918612c968f0b3e3826e28ee103efd0c7cf16a27))
* add deferred tool loading, agent messaging and background sessions capabilities ([#100](https://github.com/fayers-ai/core/issues/100)) ([f27ea27](https://github.com/fayers-ai/core/commit/f27ea2705583648af3841266147a0fb3b775359e))
* make the fai tools typed definitions ([#91](https://github.com/fayers-ai/core/issues/91)) ([0cbdfd6](https://github.com/fayers-ai/core/commit/0cbdfd6782661d72e87017919fbb86890421e695))

#### hooks

* add the remaining hook fields and the Kiro session env key ([#97](https://github.com/fayers-ai/core/issues/97)) ([4a15e1d](https://github.com/fayers-ai/core/commit/4a15e1d9a2365494397da1bad93cc4de4957af7f))


### Bug Fixes

* restore the old import paths of the moved definitions ([#96](https://github.com/fayers-ai/core/issues/96)) ([133a245](https://github.com/fayers-ai/core/commit/133a245f91747c146c35262ffe7d91032c9a46a1))

## [0.5.0](https://github.com/fayers-ai/core/compare/v0.4.0...v0.5.0) (2026-12-17)


### Features

* keep the raw payload and more fields in parsed hook events ([#85](https://github.com/fayers-ai/core/issues/85)) ([c25d0d7](https://github.com/fayers-ai/core/commit/c25d0d7419e87cf1c536f502e0161a971ea31654))

#### frontend

* add the fai tools and Frontend.has_tool ([#88](https://github.com/fayers-ai/core/issues/88)) ([29f8ff8](https://github.com/fayers-ai/core/commit/29f8ff82cff5ab799bdd00f13d51ac5bfca14fb9))
* add WORK_TOOL capability ([#86](https://github.com/fayers-ai/core/issues/86)) ([473a8f8](https://github.com/fayers-ai/core/commit/473a8f8759de0e7750c7a2c91c03e0ef041d9c41))

## [0.4.0](https://github.com/fayers-ai/core/compare/v0.3.0...v0.4.0) (2026-12-16)


### Features

#### frontend

* add MCP_SERVERS capability and mcp_config ([#77](https://github.com/fayers-ai/core/issues/77)) ([d9f72b6](https://github.com/fayers-ai/core/commit/d9f72b66f2c5fcab3735531396d53d2f8ebb63d6))

## [0.3.0](https://github.com/fayers-ai/core/compare/v0.2.0...v0.3.0) (2026-12-16)


### Features

* add antigravity parse_event ([#68](https://github.com/fayers-ai/core/issues/68)) ([850245f](https://github.com/fayers-ai/core/commit/850245f48d4f12dcc8f93c1eabca30077df5a986))
* add kiro parse_event ([#65](https://github.com/fayers-ai/core/issues/65)) ([a0ced60](https://github.com/fayers-ai/core/commit/a0ced60765b2eae029f1209efe051e21bd5b2043))
* add opencode parse_event ([#66](https://github.com/fayers-ai/core/issues/66)) ([e12378d](https://github.com/fayers-ai/core/commit/e12378d388f391306c2c064a1ff4d654968fcb64))
* add pi parse_event ([#67](https://github.com/fayers-ai/core/issues/67)) ([3804833](https://github.com/fayers-ai/core/commit/380483331efc95d113ad744b82576a9a5a9ada2b))
* add the canonical hook event type ([#60](https://github.com/fayers-ai/core/issues/60)) ([6277443](https://github.com/fayers-ai/core/commit/627744343d2933cdeaabcc462fce7516aa9d3501))
* parse claude-code hook payloads into events ([#63](https://github.com/fayers-ai/core/issues/63)) ([e57a064](https://github.com/fayers-ai/core/commit/e57a0649f6068ec0d968d513107fd88a207b5163))
* parse codex hook payloads into events ([#64](https://github.com/fayers-ai/core/issues/64)) ([0e99b60](https://github.com/fayers-ai/core/commit/0e99b60d8db1a1249df47afa48ea9ccc1f59d9fc))

## [0.2.0](https://github.com/fayers-ai/core/compare/v0.1.0...v0.2.0) (2026-12-15)


### ⚠ BREAKING CHANGES

* let a model list its providers and name its author ([#36](https://github.com/fayers-ai/core/issues/36))

### Features

* add a generic frontend feature query ([#41](https://github.com/fayers-ai/core/issues/41)) ([f06f30a](https://github.com/fayers-ai/core/commit/f06f30a62ec9da34eb8e2d048a181e6052c5250e))
* add model traits and the opus 4.8 and astra 6.2 models ([#51](https://github.com/fayers-ai/core/issues/51)) ([c8307ea](https://github.com/fayers-ai/core/commit/c8307eafb9152999c1a69ab246de50fbe896d633))
* add the CI definitions ([#46](https://github.com/fayers-ai/core/issues/46)) ([3b8f5df](https://github.com/fayers-ai/core/commit/3b8f5df6b7480ea4a17e9a4d136d0115ae0b964b))
* add the claude model definitions ([#11](https://github.com/fayers-ai/core/issues/11)) ([255ed22](https://github.com/fayers-ai/core/commit/255ed225aa9a418f600093358b54ae6d8ba6d083))
* add the code host definitions ([#48](https://github.com/fayers-ai/core/issues/48)) ([dbe601c](https://github.com/fayers-ai/core/commit/dbe601c1145f7b3d2e94653c3ef8553c19c97076))
* add the code review definitions ([#47](https://github.com/fayers-ai/core/issues/47)) ([3f47125](https://github.com/fayers-ai/core/commit/3f471258cc578a9edded4080b4e63750ad9abe2d))
* add the issue tracker definitions ([#45](https://github.com/fayers-ai/core/issues/45)) ([0db83b4](https://github.com/fayers-ai/core/commit/0db83b495a78742357002eee00075e3b89e30c51))
* add the multiplexer kind ([#38](https://github.com/fayers-ai/core/issues/38)) ([4c04582](https://github.com/fayers-ai/core/commit/4c0458225989e902aa35a9318b358c3a0b2cba21))
* add the terminal definitions ([#18](https://github.com/fayers-ai/core/issues/18)) ([5b91a77](https://github.com/fayers-ai/core/commit/5b91a7738e00a46d2f3e06d3c374d1cedfd5ac73))
* let a model list its providers and name its author ([#36](https://github.com/fayers-ai/core/issues/36)) ([1815cef](https://github.com/fayers-ai/core/commit/1815cefef7dbeab6f162a453c919b011cfd93421))


### Bug Fixes

* derive definition names with KebabName so name-check passes ([#49](https://github.com/fayers-ai/core/issues/49)) ([3b1471d](https://github.com/fayers-ai/core/commit/3b1471d98e11464fc290dceb6e3717f9e1bf764e))
* drop role bundles from claude-code ([#34](https://github.com/fayers-ai/core/issues/34)) ([e6815d8](https://github.com/fayers-ai/core/commit/e6815d8755930fb4a61be322e0103aa7d405ead3))

## 0.1.0 (2026-12-13)


### Features

* add env var install dir overrides for pi and opencode ([#10](https://github.com/fayers-ai/core/issues/10)) ([abfac9b](https://github.com/fayers-ai/core/commit/abfac9bac4783dc92a6129fbeb9cd0b929dece62))
* add telemetry backend data and PostHog ([#7](https://github.com/fayers-ai/core/issues/7)) ([b2abcd8](https://github.com/fayers-ai/core/commit/b2abcd8d9c5300a465720bf6ee3f32f14167d76e))
* add the fai-core package with its base classes ([#1](https://github.com/fayers-ai/core/issues/1)) ([8f1fb42](https://github.com/fayers-ai/core/commit/8f1fb422810028d826394e90b27b781a3957be91))
* add the notifier definitions ([#30](https://github.com/fayers-ai/core/issues/30)) ([5ed1e85](https://github.com/fayers-ai/core/commit/5ed1e85bf9063d8e66196804da7311db37e2090d))
* add the operating system definitions ([#17](https://github.com/fayers-ai/core/issues/17)) ([a57c4a0](https://github.com/fayers-ai/core/commit/a57c4a04da8b733289f7c2a5a2eb9187a3977d5b))
* add the provider definitions ([#5](https://github.com/fayers-ai/core/issues/5)) ([020dc06](https://github.com/fayers-ai/core/commit/020dc0665e45ee1a9acc7908df266a55b6e55dfc))
* add the shipped frontend definitions ([#4](https://github.com/fayers-ai/core/issues/4)) ([59fed9c](https://github.com/fayers-ai/core/commit/59fed9c4878e4eb7fce8a5c1db858f33f08f8a62))
* add typed conditions ([#31](https://github.com/fayers-ai/core/issues/31)) ([740b345](https://github.com/fayers-ai/core/commit/740b345948a128a3863b890b424a07c9b028b7aa))
* **capability:** add ROLE_BUNDLES for per-role rule bundles ([#16](https://github.com/fayers-ai/core/issues/16)) ([42e50fc](https://github.com/fayers-ai/core/commit/42e50fc6b9cfa417bce92eebcb6aec16269ea46e))
* discover definitions through an entry point group ([#3](https://github.com/fayers-ai/core/issues/3)) ([42a2365](https://github.com/fayers-ai/core/commit/42a23651637d798ad98fdd5bca6c69c64ac9cb82))
