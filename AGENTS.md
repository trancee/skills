# Skill changes

- Add or change any skill file → use `agent-skills-standard`; run its strict package audit and count affected context (`o200k_base`) against `HEAD`.
- Set `skill` to each added or changed skill directory. Run pinned, keyless SkillEvaluator after the last edit:
  ```bash
  uvx --python 3.13 --from skillevaluator==1.5.0 skillevaluator \
    validate "$skill" --tiers 1 --no-llm --checks schema,quality,harness \
    -r cli,json -o "$(mktemp -d)"
  ```
  This command does not scan security; also require the [scanner-backed Tier 1 check](README.md#check-a-skill-with-skillevaluator). Incomplete is not a pass. Fix actionable findings; keep the rubric and approval policy intact.
- Regenerate the README's quality scores from a full-catalog quality report using [the catalog refresh command](README.md#refresh-catalog-metrics). Update token counts for changed skills. Report the score deltas, checks run, and unverified behavior; static quality is not live activation or security proof.
- Before committing skill changes → apply the `agent-skills-standard` commit gate and use a Conventional Commit.
