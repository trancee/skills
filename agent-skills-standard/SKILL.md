---
name: agent-skills-standard
description: "Audits Agent Skills packages and commits. Use for GPT-5.6 token deltas, catalog migration, or client discovery, activation and resources. Not for third-party skill installation."
compatibility: "Python 3.11+; PyYAML for audit-package.py; tiktoken>=0.14 for count-context.py."
metadata:
  category: "agent-tooling"
  author: "Philipp Grosswiler"
  tags: "skill-governance"
  source: "https://agentskills.io/home"
  sourceVersion: "agentskills/agentskills@217be548739f21d6008915c29aefe320ea1a90af"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T11:28:53+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:07:41+01:00"
---

# Agent Skills standard

## Purpose

Audit skill packages, gate commits that change them, migrate catalogs, or add skill support to a client.

## Prerequisites

Python 3.11+, PyYAML for the audit, tiktoken 0.14+ for token counts, and Git for comparisons. `<skill-directory>` below is the directory of this activated skill, not the repository you are checking.

## Limitations

A valid package and a low token count do not prove that the skill activates or helps. Counts cover plain text only, without provider framing or tool schemas. This skill does not install third-party skills; use `npx skills` for that.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Use | Invocation |
| --- | --- | --- |
| [audit-package.py](scripts/audit-package.py) | Check package, metadata and local resources | `python3 <skill-directory>/scripts/audit-package.py path/to/skill --strict` |
| [count-context.py](scripts/count-context.py) | Measure core, resource and total tokens against a revision | `python3 <skill-directory>/scripts/count-context.py --root . --baseline HEAD path/to/skill` |

## Choose the sections

| Task | Sections |
|---|---|
| Create or revise a skill | 1, 2, 4, 5 |
| Audit one package | 1, 2 |
| Migrate a catalog | 1, 2 for every package, 3 |
| Add skill support to a client | 1, 4 and [references/client-lifecycle.md](references/client-lifecycle.md) |
| Commit skill changes | 5 |

## 1. Pin the specification

Read the current [specification](https://agentskills.io/specification) and note the revision of [agentskills/agentskills](https://github.com/agentskills/agentskills). `metadata.sourceVersion` above is only the last reviewed baseline. If the specification is newer, read the changes first.

Limits that often matter: `name` has at most 64 characters, lowercase letters, digits and single hyphens, and equals the directory name. `description` has at most 1,024 characters and `compatibility` 500. `metadata` maps strings to strings, so quote numbers and dates. Under 500 lines and about 5,000 tokens for `SKILL.md` is a recommendation, not a validity rule.

Fields such as `context`, hooks or invocation controls are client extensions. They are not portable, and the audit warns about them. `allowed-tools` is in the specification but experimental, and clients differ.

## 2. Audit and count a package

1. Run the audit. Run `skills-ref` as well if it is installed:
   ```bash
   python3 <skill-directory>/scripts/audit-package.py path/to/skill --strict
   skills-ref validate path/to/skill
   ```
   `--strict` also fails on warnings, and `--json` gives structured output. If the two tools disagree, report both results.
2. After any change to `SKILL.md`, `references/*` or `assets/*`, count tokens from the root of the skill repository:
   ```bash
   python3 <skill-directory>/scripts/count-context.py --root . --baseline HEAD path/to/skill
   ```
   It uses the `o200k_base` encoding. A new package has baseline 0. Only files directly in `references/` and `assets/` count; license files and nested files do not.
3. Read the package as well. The scripts cannot see whether the scope is coherent, whether `SKILL.md` names every resource with a reason to open it, or whether a sentence is wrong.
4. Report the package, specification revision, encoding, core, resource and total tokens with the difference, every error and warning, and what was not checked.

Report these separately, because passing one says nothing about the next: specification, package integrity, quality of instructions, behavior, client compatibility.

If PyYAML is missing, install it in a disposable environment. Do not parse YAML by hand.

## 3. Migrate a catalog

1. List name, path, scope and source of every `SKILL.md`.
2. Resolve duplicate names with a fixed order, project before user. Report the winner and every shadowed path.
3. Move whole directories, so that relative resources still work.
4. Keep client settings out of the shared frontmatter unless the client documents them as an extension.
5. Audit every package, then test discovery and activation in each client.

## 4. Prove behavior

Use a fresh session, with the skill installed beside others. Show that:

- a matching request loads the skill, and a similar request outside its scope does not;
- referenced files load from the package directory;
- the result is better than without the skill, or than the previous version.

Take activation from a trace or tool call, not from the wording of the answer. If the client shows neither, report activation as unverified. For trigger and output evaluations read [references/evaluation.md](references/evaluation.md).

## 5. Commit gate

1. Inspect `git status` and the full diff. List every package that was added, changed, renamed or deleted, and its effect on the catalog.
2. Run both scripts for each changed package:
   ```bash
   python3 <skill-directory>/scripts/audit-package.py path/to/skill --strict
   python3 <skill-directory>/scripts/count-context.py --root . --baseline HEAD path/to/skill
   ```
3. Record encoding, total tokens, baseline and difference. Repeat after every later edit to skill text.
4. Run the repository's own metadata and link checks.
5. If the catalog changed, update it and confirm discovery:
   ```bash
   npx skills add . --list
   ```
6. Require proof of behavior (section 4) for the final files. A run from before the last edit does not count.
7. Check metadata: `category` first, then `source`, `sourceVersion`, `createdBy`, `createdAt`, `updatedBy`, `updatedAt`.
8. Check the staged diff for secrets, generated or cache files, broken or untracked resources, and unrelated edits. Other people or agents may have staged files in the same tree.
9. Commit only after these checks pass, in the repository's commit style.

## Example

A skill's reference file was shortened and renamed. Run the audit with `--strict`, which finds links to the old name. Count tokens against `HEAD`, stage both the deleted and the new path, and confirm that the staged diff contains only this skill and its catalog row.
