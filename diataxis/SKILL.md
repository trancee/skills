---
name: diataxis
description: "Shapes technical docs with Diátaxis. Use for tutorials, how-to, reference, explanation, classification, audits, or doc architecture. Don't use for copyediting alone, API work, or product design."
metadata:
  category: "documentation"
  author: "Philipp Grosswiler"
  tags: "technical-documentation"
  source: "https://diataxis.fr/"
  sourceVersion: "evildmp/diataxis-documentation-framework@957c09ca40b4a1edc23874f713e01937d50d54d5"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-28T19:26:56+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Diátaxis

## Purpose

Choose the documentation form that serves an immediate practitioner need. Create, revise, audit, or restructure pages by that need, then verify the result against the real product and the reader's journey.

## Prerequisites

Inspect the product, commands, APIs, config, examples, and repository doc conventions. Product behavior wins. Use the repository's documentation toolchain and Python 3 for the local link checker; keep bundled resources in the activated package.

## 1. Scope

CLASSIFY create | revise | audit | restructure. RECORD product/craft, practitioner+competence, immediate situation, outcome, bounded pages/dir/journey.

## 2. Compass

| need | context | form |
|---|---|---|
| action | acquisition | tutorial |
| action | application | how-to |
| cognition | application | reference |
| cognition | acquisition | explanation |

Classify by served need, not title/difficulty/length/steps. One dominant need per coherent page/section; brief support allowed only if flow remains. Distinct sustained need => split+link.

## 3. JIT rules

- tutorial -> READ `references/tutorials.md`
- how-to -> READ `references/how-to-guides.md`
- reference -> READ `references/reference.md`
- explanation -> READ `references/explanation.md`
- multi-form -> read selected refs only; one need/output; define cross-links

## 4. Branch

- create -> smallest complete doc for need
- revise -> smallest add/remove/move/split/merge/rename/rewrite
- audit -> copy `assets/audit-report.md`; evidence-backed, impact-ranked findings
- restructure -> improve real pages first; no empty four-part shell

## 5. Produce

- tutorial: safe controlled repeatable path; tutor owns success; visible result each step; expected output+observation; minimal choice/explanation
- how-to: competent practitioner + specific real goal; executable sequence; required judgment/branches/risk/recovery; usability > completeness
- reference: neutral machinery mirror; consistent pattern; facts/params/defaults/constraints/errors/warnings/examples; no persuasion
- explanation: one bounded why; context/reasons/history/implications/connections/perspectives/alternatives; no procedure
- match repo terms/headings/nav/code/link style
- audience=human => proper natural English; audience=agent => compact directive syntax

## 6. Architecture

Organize by practitioner need. Title/intro/placement/form make purpose predictable. Link neighboring forms without duplicate content. Reference may mirror product structure. Add navigation category only after real content exists. Publish each complete increment.

## 7. Quality

READ `references/quality-checklist.md`; evaluate every applicable item.
GATE functional: accuracy, bounded completeness, consistency, usefulness, precision. Exercise tutorial/how-to journey; compare reference to machinery; ground explanation facts.
Then judge fit, flow, anticipation, coherence, usability. Classification alone != quality.

## 8. Validate

1. RUN repo doc formatter/linter/build.
2. CHECK relative links with the script below; open required external links and use the doc toolchain for rendered routes or anchors the script cannot resolve.
3. RERUN affected examples/journeys; record exact evidence.
4. CONFIRM titles/nav/cross-links expose need without Diátaxis terminology.
5. OUT complete docs or audit + evidence + unresolved facts.

## Examples

A page titled “Configuration” walks a newcomer through their first working setup, then lists every setting and default. Keep the guided setup as a tutorial with a visible success check. Move the settings and defaults to reference and link to it where the tutorial first edits the config.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Command from the skill root | Result |
| --- | --- | --- |
| `scripts/check-links.py` | `python3 scripts/check-links.py /path/to/repository/docs` | Checks local targets and Markdown heading fragments in `.md`/`.mdx` files; pass files instead of a directory to narrow the check. Reports the source and broken target and exits nonzero on errors. |

## Limitations

The compass classifies needs; it does not prove accuracy, usability, or completeness. The script checks source-relative links using its own anchor rules, skips external and site-root links, and does not replace the site's rendered-link or navigation checks.

## Troubleshooting

- ambiguous compass -> choose form for immediate situation; split only sustained competing needs
- unverifiable fact -> mark unresolved; finish reachable work
- tutorial not reliably executable -> repair environment/expected-result gaps
- how-to branches explode -> narrow goal or split goals
- reference unbounded -> define machinery+version
- explanation expands -> restate why; delete unrelated material
- link target/fragment missing -> fix path/anchor; checker limitation -> verify with doc toolchain, record limitation
