# Maintaining this catalog

Every skill costs context and must earn it. Keep only what makes an agent's work measurably better or gives it something it can't produce reliably itself: version-specific facts, silent traps, tested scripts, unusual procedures.

## When to act

| Trigger | Do |
| --- | --- |
| A new default model | [Run the evals](evals/README.md) for the whole catalog, then apply [Keep, trim or delete](#keep-trim-or-delete). |
| An upstream release | Compare it with `metadata.sourceVersion`. Read the release notes in between, and [update the skill](#change-a-skill) only for differences that change a decision. |
| A skill gave a wrong or missing answer | Fix that fact in the skill. If the evals missed it, have someone who hasn't read the skill replace a case. |
| A request for a new skill | First test the model without it. Add the skill only if it fails at something the skill would fix. |
| An eval or SkillEvaluator version changes | Update the version everywhere it is pinned: this file, `README.md`, `.skillevaluator/update-readme.py` and the workflow. Then refresh all metrics. |

List skills changed since their last eval with `python3 evals/run.py validate`. A skill with no change upstream needs no edit; a newer date alone is not an update.

## Keep, trim or delete

Compare the `with` and `without` scores over both cases.

1. **Clear gain** (two or more criteria, or one that repeats in a second run): keep. Protect the facts that caused it.
2. **No measurable gain, but it has something evals can't see**, such as a tested script, a procedure on real hardware, or facts that are expensive to look up: keep and trim the rest.
3. **No gain and nothing of that kind:** delete.
4. **Worse with the skill:** find the sentence that misled the model and fix it, or the missing fact and restore it. If it still loses after a rerun, delete.

One run is noisy, so never delete on a single one-point difference. Ask the owner before deleting a skill, and check whether they still use it with a smaller model.

## Write skills

- One responsibility per skill. `description` says what it does, when to use it and when not to, in at most about 200 characters, trigger first. Every session pays for it, and agents cut or drop descriptions when too many skills are installed.
- Put what nearly every use needs in `SKILL.md`. Branch detail goes in `references/`, templates in `assets/`, helpers in `scripts/`.
- State each fact once, in the skill that owns it. Link to siblings instead of repeating them. When a fact changes, search the siblings for the old value.
- Give the version where behavior changed, in both directions: what older and newer projects need.
- Leave out generic engineering procedure, textbook definitions, restated descriptions, per-step completion lines and empty report templates.
- Keep the short Finn paragraph above script tables; [Finn users](README.md#run-bundled-helpers-in-finn) need it.
- Never claim a command was run unless it was. Name the version and host for observed behavior.
- No secrets, generated output or machine-specific paths.

## Change a skill

1. Pull `main` and create a branch.
2. Check the facts against primary sources. Edit the skill using its `dev` case only. **Never open the `holdout` case, answers or per-criterion grades of a skill you are editing.** When delegating edits, tell the editor to stay out of `evals/`.
3. Update `updatedBy` and `updatedAt`. Update `sourceVersion` only if you checked against that version. The [frontmatter reference](README.md#repository-layout) lists all fields.
4. Use `agent-skills-standard`: run its strict audit and count affected context (`o200k_base`) against `HEAD`.
5. Set `skill` to each added or changed directory and run pinned, keyless SkillEvaluator after the last edit:
   ```bash
   uvx --python 3.13 --from skillevaluator==1.5.0 skillevaluator \
     validate "$skill" --tiers 1 --no-llm --checks schema,quality,harness \
     -r cli,json -o "$(mktemp -d)"
   ```
   Fix actionable findings; keep the rubric and approval policy intact. Don't add filler to gain points: the score is static and says nothing about usefulness.
6. This command does not scan security. Also require the [scanner-backed Tier 1 check](README.md#check-a-skill-with-skillevaluator), which CI runs on pull requests. Incomplete is not a pass. Edits can invalidate fingerprints in `.skillevaluator/baselines/`; review each new finding against the source before changing an exception.
7. After a large trim, compare the old and new text for lost facts, not just the scores. Then retest the skill as a new arm and record it, as described in [evals/README.md](evals/README.md#run). Evals spend AI credits: agree on a cap with the owner first. Without a rerun, `validate` keeps reporting the skill as changed, so say so in the pull request.
8. Refresh token counts and quality scores with [the catalog refresh command](README.md#refresh-catalog-metrics).

## Add, rename or delete a skill

Besides the steps above:

- Add, rename or remove its `README.md` catalog row (use `—` for unmeasured cells) and `evals/cases/<skill>.json`. Case files are written by someone who hasn't read the skill.
- For a deletion or rename, run `git grep -n '<old-name>'` and fix every mention: routing lines in sibling skills, `README.md` examples, `.skillevaluator/skillspector-baselines.yaml` and its baseline file, and `evals/results.json`. Running `record` drops results for missing skills.
- Before deleting, move any fact that no sibling has into the best sibling.
- Add deletions to [Skills that were removed](README.md#skills-that-were-removed), with the reason.
- Run `npx skills add . --list` and confirm it shows exactly the intended skills.

Deleting a skill here does not uninstall it. Users remove installed copies with `npx skills remove <name>`.

## Commit

Apply the `agent-skills-standard` commit gate and use [Conventional Commits](https://www.conventionalcommits.org/) for commits and pull request titles. In the pull request, report token and quality score deltas, eval results, the checks run, and anything unverified. Static quality is not proof of activation, security or usefulness.
