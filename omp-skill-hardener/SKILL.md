---
name: omp-skill-hardener
description: "Mines recurring OMP session failures to attribute, propose and regression-test skill or AGENTS.md guardrails with approval. Do not use for one-off errors or skills without history."
license: MIT
compatibility: "OMP persisted JSONL v3; local POSIX environment with Python 3 and fcntl. Behavioral replay requires OMP CLI and a configured model."
metadata:
  category: "agent-tooling"
  author: "Philipp Grosswiler"
  tags: "skill-governance"
  source: "https://github.com/eristoddle/agent-skills/tree/main/skills/skill-hardener"
  sourceVersion: "eristoddle/agent-skills@0bb8bd82e0db30ac955938914f78685338112c82"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-29T18:07:51+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:07:41+01:00"
---

# OMP skill hardener

## Purpose

Turn a controllable, recurring agent decision failure into one approved guardrail at the effective skill or `AGENTS.md`, with a regression that distinguishes old and desired behavior. This is not general debugging or automatic edits.

## Prerequisites

- Require local OMP JSONL v3 and effective instructions. For unusual records or miner changes read `references/omp-session-format.md`; fixture-check newer formats.
- Python 3/POSIX (`fcntl`); replay needs OMP CLI/model under normal sandbox and approval controls.
- Keep sessions, events, reports, replay artifacts and ledger local, outside the skill, mode `0600`. Manually redact shared excerpts and model replay inputs.

## Limitations

- `--days` uses file mtime. Incomplete branches, heuristics and multiple active skills can misattribute leads; confirm source lines and effective target.
- Gate: **3 matches across 2 sessions**; exclude environmental failures, user indecision, outages and behavior already forbidden. After a fix: one recurrence → inspect; two independent recurrences → review; no automatic edits.

## Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run the listed Python entry points with `--help` for flags. Set `skill_dir` to the absolute path of the activated hardener package and run the examples in the same shell from the affected project.

| Script | Run when | Input → output |
| --- | --- | --- |
| `scripts/mine_friction.py` | Find candidate friction in persisted sessions. | `--project` / `--sessions-dir` or `--session` → private events via `--json`. |
| `scripts/report.py` | Rank candidate clusters and compare against previous fixes. | Events and `--ledger` → private report via `--output`. |
| `scripts/run_regression.py` | Prove a difference before and after the approved edit. | Spec and `--root` → structural checks (`--skip-replay`) or selected OMP replay (`--replay`). |
| `scripts/record_fix.py` | Record a verified, approved fix. | `--target`, `--signature` and `--guardrail` → private `--ledger` entry. |

## 1. Private state

```bash
umask 077
state="${OMP_SKILL_HARDENER_STATE:-$HOME/.local/state/omp-skill-hardener}"
mkdir -p "$state"
```

## 2. Mine

```bash
python3 "$skill_dir/scripts/mine_friction.py" \
  --project "$(basename "$PWD")" --days 30 --min-cluster 3 \
  --json "$state/events.json"
```

Use `--days 0` only for intentional all-history review. Read `references/signatures.md` for signal definitions and false positives before accepting a cluster.

## 3. Rank and confirm

```bash
python3 "$skill_dir/scripts/report.py" "$state/events.json" \
  --ledger "$state/ledger.json" --output "$state/report.md"
```

For each cluster that passes the gate, read the session file around every reported line. Confirm that it is the same failure, in independent sessions and on the active branch. The generated guardrail text is only a starting point.

## 4. Attribute

| Evidence | Confidence and action |
|---|---|
| Explicit `custom_message` (`skill-prompt`) with a skill directory | High |
| `read skill://name` without a directory | Medium. Compare the effective `skill://name` with the authored file and provider precedence |
| No active skill | Low. Inspect the nearest active `AGENTS.md` |
| Duplicate skill names | Stop until the effective one is known |

If a parent rule caused the failure, edit the parent. Do not add a competing child rule.

## 5. Prove the regression fails before editing

Read `references/regression-testing.md`. Copy `assets/regression-test.json` to private state as `regression-test.json`; encode a redacted real scenario and assertions on the required behavior. Set `target_root` to the workspace containing the affected instructions, and `scenario` to the replay name to select.

```bash
python3 "$skill_dir/scripts/run_regression.py" "$state/regression-test.json" --root "$target_root" --skip-replay
python3 "$skill_dir/scripts/run_regression.py" "$state/regression-test.json" --root "$target_root" --replay "$scenario"
```

Require a material failure in the old state. If replaying that state would destroy work, use the cited pre-fix session plus the missing structural rule as described in the regression reference.

## 6. Propose and obtain approval

State `WHEN <condition>, agent does <failure> vs <required>`. Draft an imperative, observable rule at the failed decision. Present counts, 2–3 manually redacted excerpts, root cause and rejected alternatives, the effective target and path, exact before/after text, behavior delta, and the red regression. Obtain explicit approval of the wording **and** target before editing. Tool approval is not behavioral-rule approval.

## 7. Edit and verify green

1. Capture tree status and original affected lines. Preserve pre-existing work; stop if the approved edit cannot be separated from a dirty patch.
2. Read the full affected section and controlling rules. Apply at most three narrow instruction edits, remove direct contradictions, and show the changed lines. Obtain separate approval for a broader restructure.
3. Rerun both regression commands. Require passing assertions and an observed `read skill://name` for the selected skill. Never weaken an assertion to pass. If the edit caused failure, restore only the captured lines, never broad user work.

## 8. Record

Record only an approved fix with passing structural and behavioral evidence.

```bash
python3 "$skill_dir/scripts/record_fix.py" \
  --ledger "$state/ledger.json" \
  --target 'skill:<name>' --signature '<signature>' \
  --guardrail '<approved text/change>' --changed-file '<path>' \
  --source-report '<private report>'
```

## When to stop

- No cluster passes the gate: report the reviewed scope. Do not lower the gate.
- Attribution stays unclear, or the behavior is already forbidden: propose nothing.
- The wording is rejected, or no regression separates old from new behavior: do not edit or record a fix.
- A replay stays unreliable after one rerun for an identified transient: report the gap and do not record a fix. Do not revert approved text while you diagnose.

Provenance: OMP port of Stephan Miller's `skill-hardener` at `eristoddle/agent-skills@0bb8bd82e0db`; MIT in `references/upstream-license.txt`. Upstream now maintains [artifact-tuneup/harden](https://github.com/eristoddle/agent-skills/blob/c423bef8446009e7a2063feca90e01ecbb5da03a/skills/artifact-tuneup/workflows/harden.md) for Claude Code. Compare workflow changes there; keep the OMP transcript parser, private state, and approval/replay gates independent.
