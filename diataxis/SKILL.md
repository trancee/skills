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
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T15:59:03+01:00"
---

# Diátaxis

## Purpose

Decide which form a documentation page should take, split pages that serve two needs, and check local links.

## Prerequisites

Access to the real product, so facts and commands can be checked. Python 3 for the link checker.

## Limitations

The right form does not make a page correct or useful. The checker uses its own anchor rules, skips external and site-root links, and does not replace the site generator's own link check.

## Classify by the reader's need

| The reader wants | while learning | while working |
|---|---|---|
| to do something | tutorial | how-to guide |
| to know something | explanation | reference |

Judge the need the page serves now, not its title, length, difficulty, or whether it has numbered steps. If one page serves two lasting needs, split it and link the parts. A sentence or two of supporting material can stay.

## Rules that are easy to get wrong

- A tutorial is not an easy how-to guide. Its author is responsible for the reader's success, so give one path, no options, and a visible result after every step. Run it from start to finish before publishing.
- A how-to guide starts from the user's goal, not from a product feature ("Settings panel"). It assumes competence and includes the branches and recovery steps that real work needs. It does not have to be complete.
- Reference follows the structure of the product and uses the same pattern for every item. Generated reference still needs a check for missing defaults, errors and constraints.
- An explanation answers one bounded "why" question. It may hold opinions and alternatives, but no procedure.
- Do not create four empty sections and sort pages into them. Improve one real page at a time and add a navigation category once it has content.
- Readers should not need to know the word "Diátaxis". Keep the repository's own headings and navigation terms.
- In an audit, report wrong facts and broken steps separately from form problems, and put the wrong facts first. For each finding give the location, the need, the harm and the exact change.

## Example

A page titled "Configuration" walks a newcomer through a first setup, then lists every setting. Keep the walk-through as a tutorial that ends in a visible check. Move the settings to reference, and link to them from the step that first edits the config.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Command from the skill root | Result |
| --- | --- | --- |
| `scripts/check-links.py` | `python3 scripts/check-links.py /path/to/repository/docs` | Checks local targets and Markdown heading fragments in `.md`/`.mdx` files; pass files instead of a directory to narrow the check. Reports the source and broken target and exits nonzero on errors. |
