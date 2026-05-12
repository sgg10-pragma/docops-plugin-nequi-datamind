# Skill Registry — wikiops-plugin-nequi-datamind

Generated: 2026-05-11
Project: wikiops-plugin-nequi-datamind

## Trigger Table

| Trigger | Skill Name | Path |
|---------|-----------|------|
| creating GitHub issues, bug reports, or feature requests | issue-creation | ~/.claude/skills/issue-creation/SKILL.md |
| creating, opening, or preparing PRs for review | branch-pr | ~/.claude/skills/branch-pr/SKILL.md |
| PRs over 400 lines, stacked PRs, review slices | chained-pr | ~/.claude/skills/chained-pr/SKILL.md |
| writing guides, READMEs, RFCs, onboarding, architecture, or review-facing docs | cognitive-doc-design | ~/.claude/skills/cognitive-doc-design/SKILL.md |
| PR feedback, issue replies, reviews, Slack messages, or GitHub comments | comment-writer | ~/.claude/skills/comment-writer/SKILL.md |
| Go tests, go test coverage, Bubbletea teatest, golden files | go-testing | ~/.claude/skills/go-testing/SKILL.md |
| judgment day, dual review, adversarial review, juzgar | judgment-day | ~/.claude/skills/judgment-day/SKILL.md |
| new skills, agent instructions, documenting AI usage patterns | skill-creator | ~/.claude/skills/skill-creator/SKILL.md |
| implementation, commit splitting, chained PRs, or keeping tests and docs with code | work-unit-commits | ~/.claude/skills/work-unit-commits/SKILL.md |
| working on nequi.datamind WikiOps plugin — configure plugin, build YAML, scan project, inspect pages | wikiops-plugin-nequi-datamind | skills/wikiops-plugin-nequi-datamind/SKILL.md |

## Compact Rules

### issue-creation
- Every issue MUST use a template (bug report or feature request) — blank issues are disabled.
- Every issue gets `status:needs-review` automatically on creation.
- A maintainer MUST add `status:approved` before any PR can be opened.
- Questions go to Discussions, not issues.

### branch-pr
- Every PR MUST link an approved issue — no exceptions.
- Every PR MUST have exactly one `type:*` label.
- Automated checks must pass before merge is possible.
- Branch naming: `type/short-description` matching the issue type label.

### chained-pr
- Split PRs over 400 changed lines unless maintainer accepts `size:exception`.
- Keep each PR reviewable in ≤60 minutes.
- One deliverable work unit per PR; tests/docs go with the unit they verify.
- Every child PR must include a dependency diagram marking the current PR with `📍`.
- Do not mix chain strategies after the user chooses one.

### cognitive-doc-design
- Lead with the answer — put the decision, action, or outcome first.
- Progressive disclosure: happy path first, then details, edge cases, references.
- Chunk related info into small sections; keep flat lists short.
- Use tables, checklists, examples over prose that must be remembered.
- Design docs so reviewers can verify intent without reconstructing the whole story.

### comment-writer
- Start with the actionable point — do not recap the whole PR first.
- Sound like a thoughtful teammate, not a corporate bot.
- Prefer 1–3 short paragraphs or a tight bullet list.
- Give the technical reason when asking for a change.
- Match thread language: Spanish → use Rioplatense voseo (`podés`, `tenés`, `fijate`).

### go-testing
- Use table-driven tests for multiple cases with `t.Run(tt.name, ...)`.
- Test behavior and state transitions, not implementation trivia.
- Use `t.TempDir()` for filesystem tests; never rely on a real home directory.
- Keep integration tests skippable with `testing.Short()`.
- For Bubbletea, test `Model.Update()` directly; use `teatest` only for interactive flows.
- Golden files must be deterministic; update only through the repo's `-update` path.

### judgment-day
- Resolve project skills BEFORE launching judge agents.
- Launch two blind judges in parallel with identical target and criteria.
- Classify warnings as `WARNING (real)` only if normal use can trigger them; otherwise downgrade to INFO.
- After any fix agent runs, immediately re-launch both judges before commit/done.
- Terminal states are only `JUDGMENT: APPROVED` or `JUDGMENT: ESCALATED`.
- After 2 fix iterations with remaining issues, ask the user whether to continue.

### skill-creator
- A skill is a runtime instruction contract for an LLM, not human documentation.
- Required structure: frontmatter, Activation Contract, Hard Rules, Decision Gates, Execution Steps, Output Contract, References.
- Keep `description` quoted, one physical line, trigger-first, ≤250 characters.
- Target 180–450 body tokens; move examples and edge cases to local `references/`.
- Do not add a `Keywords` section; preserve trigger words in `description`.
- References must point to local files.

### work-unit-commits
- Commit by work unit (deliverable behavior, fix, migration, or docs unit) — not by file type.
- Tests belong in the same commit as the behavior they verify.
- Docs belong with the feature or workflow they explain.
- A reviewer should understand why each commit exists from its diff and message.
- For chained PRs: one work unit per PR, target ≤400 changed lines per PR.

### wikiops-plugin-nequi-datamind
- Use exactly one of: `create_tribe`, `create_dp`, `update_dp` — no invented command types.
- Do not add undeclared YAML fields; inputs are strict (Pydantic rejects unknown fields).
- Use `schema` for outputs, not `schema_name` — this is an alias, not a bug.
- `arch_diagram` is required for `create_dp` unless plugin config provides a default.
- `update_dp` is alias-driven — requires `dp_page_alias`, not a raw page path.
- Do not declare `arch_diagram` inside `additional_info.assets`; it is a reserved key.
- Only image references using `asset://key` in `additional_info` trigger uploads.
- `patch.outputs` and `patch.dags` accept only: `replace_all`, `append`, `update`, `delete`.
- Do NOT use `replace`; use `replace_all` for full table replacement.
- For `update_dp`: read the current page first via `inspect_current_page.py`; never patch blind.
- Use `scripts/scan_project_context.py --repo /path` to infer `create_dp` payload from a repo.
- `dp-info`, `dp-outputs`, and `dp-dags-docs` are NOT auto-created during `update_dp`.
- `create_dp` can partially succeed if the tribe inventory update fails — check plan warnings.
- If YAML draft keeps failing validation, rebuild from canonical example rather than patching broken draft.

## Project Convention Files

- `CLAUDE.md` — project context, commands, architecture, test strategy
