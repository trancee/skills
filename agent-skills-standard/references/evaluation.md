# Evaluate a skill

## Triggering

- Write 8–10 requests that should activate the skill and 8–10 similar ones that should not. Vary wording, detail and length, and include requests that never name the skill.
- Hold some back. Edit the description with one set and choose the final version with the other.
- Run each request at least three times, and fix the pass threshold before you look at results.
- Count an activation only if `SKILL.md` was loaded.
- After a miss, add the missing intent in general words. Never copy a test request into the description.

Method: [optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions).

## Output

- Compare with and without the skill, or old and new version. Keep the prompt, files, model, client and tools the same, and start each run with fresh context.
- Test observable facts: a file, a decision, a number, a refused action. Do not test exact wording.
- Require a quotation from the output for every pass.
- Record tokens and time, and read traces for ignored instructions and files that were never opened.
- For matters of taste, compare blind.

One run is noisy. Repeat before acting on a small difference.

Method: [evaluating skills](https://agentskills.io/skill-creation/evaluating-skills).
