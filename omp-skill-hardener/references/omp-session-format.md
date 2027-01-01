# OMP session format

The miner supports persisted JSONL v3. For a newer schema, add fixtures and check them first.

## Active branch

The file is an append-only tree. The active branch is the ancestry of the latest record that has a parent, in file order. Keep the unparented `title` and `session` records and ignore abandoned descendants. A `reset_boundary` clears skill attribution, verifier state, plan-exit state, and the edit and error counters.

## Records

| Type | Fields | Use |
|---|---|---|
| `session` | `version`, `id`, `cwd` | Identity and project |
| `message:user` | `content`, `attribution` | Human input |
| `message:assistant` | `content`, `stopReason` | Text, tool calls, claims, aborts |
| `message:toolResult` | `toolCallId`, `toolName`, `isError`, `content` | Repeated errors of one tool |
| `custom_message:skill-prompt` | content, skill directory | Explicit skill and its path |
| `mode_change` | `mode` | Entering and leaving plan mode |
| `reset_boundary` | id, parent | Context reset |
| `custom:tool_execution_start` | tool, arguments | Redundant; the assistant's call is canonical |

Text counts as human only if `attribution` is absent or `user`, and it does not start with a known injected reminder.

## Skill attribution

An explicit skill prompt with a directory is the strongest evidence. `read skill://name` shows that the skill was loaded, but perhaps not from where. Without either, `AGENTS.md` is a lead and not proof. With several active skills, the miner names the most recently loaded one and keeps all for review.

## What counts as verification

Only observed actions count: `bash` commands for test, build, lint, compile, check, diagnostics or smoke runs; a verifying `eval`; an `xd://browser` run; debugger launch, continue, evaluate or stack; LSP diagnostics. An unknown domain-specific verifier causes a false `claimed_done_no_verify`, so read the context.

## Limits

- Sessions can contain secrets, code and personal data. The miner shortens text and redacts common forms, but it is not a data-loss-prevention tool. Redact by hand before you share or commit anything.
- Events keep private file locations. Keep JSON, report and ledger at mode `0600`.
- `--days` uses the file modification time. A partial or copied file can give the wrong active branch.
- Signature and verifier patterns are incomplete.
