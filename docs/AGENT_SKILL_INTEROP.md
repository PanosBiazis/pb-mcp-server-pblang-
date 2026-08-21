# Agent skill interoperability

The PBLang server supports bounded, effect-free inspection and generation of
`SKILL.md` documents through:

- `app_skill_document_parse`
- `app_skill_compatibility_matrix`
- `app_skill_security_review`
- `app_skill_bundle_generate`
- `app_agent_extension_catalog`
- `app_skill_pack_catalog`
- `app_skill_pack_generate`

The shared implementation is `stdlib:agent_skills.sapp`, so other PBLang
products can use the same parser and policy without depending on this MCP
server.

## Portable contract

A portable skill is a directory containing `SKILL.md`. Its document starts
with bounded YAML frontmatter and has a non-empty Markdown body. The PBLang
validator requires:

- `name`: 1-64 lowercase ASCII letters/digits with single hyphen separators
- `description`: 1-1024 characters
- optional `license`, `compatibility`, string-to-string `metadata`, and
  `allowed-tools`
- at most 128 KiB per document, 16 KiB/128 lines of frontmatter, 4,096 lines,
  32 metadata entries, and 128 tool entries

`app_skill_bundle_generate` returns in-memory content and target paths for
Codex, Claude Code, OpenCode, and portable Agent Skills. It never writes files.
The Codex path remains symbolic as `$CODEX_HOME/skills/<name>/SKILL.md`; the
caller resolves it only when an operator explicitly chooses to install it.

## Compatibility behavior

Codex uses the skill name/description to select instructions and loads bundled
resources only when needed. Claude Code supports additional local fields such
as invocation controls, tool grants, subagent routing, hooks, and path rules.
OpenCode recognizes the portable frontmatter fields and discovers compatible
skills from `.opencode/skills`, `.claude/skills`, and `.agents/skills`.

The compatibility tool reports ignored fields as lossy instead of treating a
skill as fully portable. Generate portable bundles from the common fields;
keep client-specific behavior in reviewed variants when it is genuinely
required.

## Security boundary

No skill tool reads a skill directory, follows references, installs a plugin,
starts an MCP server, expands placeholders, invokes a model, or executes shell
content. The security review flags dynamic command injection, session hooks,
pre-approved tool grants, destructive/network command indicators, sensitive
data language, and execution-routing overrides.

This review is bounded pattern analysis, not semantic taint analysis or proof
that a skill is safe. Any executable script, hook, local MCP command, plugin,
or broad tool grant still requires explicit user approval, least-privilege
capabilities, sandboxing, output/time limits, and independent review.

## Curated PBLang packs

The server includes eight original, deterministic workflow packs for focused
code review, defensive security, MCP interoperability, release readiness, data
quality, CI failure triage, UI/accessibility review, and complete PBLang product
slices. These are not copies of bundled Codex, Claude Code, OpenCode, or plugin
prompts. Each generated pack publishes the MCP tool names it expects but embeds
no `allowed-tools` grant, performs no call, and writes no file.

Run the no-I/O example:

```bash
../pblang/target/release/pblang run examples/agent_skill_interop/main.sapp --allow-all
```

Sources used for the compatibility contract:

- OpenAI Codex local skill authoring contract (`SKILL.md` plus optional bundled resources)
- Claude Code skills: <https://code.claude.com/docs/en/slash-commands>
- OpenCode Agent Skills: <https://opencode.ai/docs/skills/>
- OpenCode agents/permissions: <https://opencode.ai/docs/agents/>
- OpenCode MCP configuration: <https://opencode.ai/v2/docs/mcp-servers>
