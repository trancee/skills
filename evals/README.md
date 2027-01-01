# Skill evals

These evals answer one question: does a skill make a model's answer better than no skill at all? A skill that doesn't is a candidate for trimming or deletion. See [the latest results](RESULTS.md).

## How it works

Each skill has two cases in `cases/<skill>.json`. A case is a realistic question plus four or five pass/fail criteria, each backed by a primary source.

1. The model answers each question twice in fresh Copilot CLI sessions: once with no skills (`without`) and once with only the skill under test (`with`). Both arms can read web pages.
2. A separate session grades the answers together. They are shuffled and unlabeled, so the grader can't tell which one had the skill.

The two cases have different jobs:

- `dev` shows what to fix. Read its prompt, answers and grades freely while editing.
- `holdout` checks that an edit didn't just teach the skill the test. **Whoever edits a skill must not open its holdout case, answers or per-criterion grades.** Aggregate scores are fine. If a skill loses on its holdout in two separate runs, you may open the case to find the cause. It is then used up: have an independent author replace it, and rerun both arms.

## Limits

- One run per cell is noisy. Treat a one-point difference as no difference, and repeat the run in a new work directory before acting on it.
- Answers come without a shell or a project, so bundled scripts, multi-step work and automatic skill selection in a busy session are not tested.
- Results apply only to the model that was tested. Smaller models may benefit where a stronger one doesn't.
- Copilot CLI redacts bearer-token placeholders in answers. The grader is told not to penalize this.

## Run

`validate` is free and also runs in CI. It checks the case files and lists skills that changed since their last eval:

```bash
python3 evals/run.py validate
```

`run` needs a logged-in Copilot CLI and **spends AI credits**: about 60 per skill for both cases, both arms and grading. `--cap` is the total that the work directory may spend. Keep the work directory outside the repository.

```bash
python3 evals/run.py run --work ~/skill-evals/first --cap 400 kotlin-gradle ksp
```

Omit the skill names to test the whole catalog. Rerunning the command resumes where it stopped. Use `--model` to test another model, with a new work directory for each one.

After editing a skill, test it as a new arm, graded alongside the earlier answers. Then record it:

```bash
python3 evals/run.py run --work ~/skill-evals/first --cap 600 \
  --arms edited --grade without with edited -- kotlin-gradle
python3 evals/run.py record --work ~/skill-evals/first --arm edited kotlin-gradle
```

`record` updates `results.json` and `RESULTS.md`. It skips answers produced by skill content that differs from what is in the repository now. Arm names are yours to choose; use a new one for each round of edits. Sessions appear in your Copilot history as `skill-eval …`.

## Write cases

Give this section to someone, or an agent, who has **not** read the skill. They may see only its `description`.

- Write one `dev` and one `holdout` case covering different parts of the described scope.
- Ask what a working developer would ask, in 40–150 words, with the versions, errors and code needed to answer it. Don't name the skill or hint at the criteria. It must be answerable without a project or shell.
- Aim where a strong model could go wrong: recent version changes, non-obvious defaults, limits, ordering and safety traps. Avoid trivia and generic best practice.
- Write four or five independent criteria. Each must be decidable from the answer alone, name a specific fact or action, and matter to the user.
- Open a primary source for every criterion and put its URL in `source`. Drop criteria you can't verify.

If upstream changes make a criterion wrong, have it rewritten under the same rules and rerun both arms.
