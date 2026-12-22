#!/usr/bin/env python3
"""Render the README skill catalog metrics from SkillEvaluator and tokenizer reports."""

import argparse
import json
import re
import sys
from pathlib import Path


ROW = re.compile(
    r"^(\| \[`([a-z0-9-]+)`\]\(\2/\)) \| (?:[\d,]+|—) \|"
    r" (?:\d+\.\d \([A-F][+-]?\)|—) \| ((?:\\\||[^|\n])+ \|)$",
    re.M,
)


def quality_scores(path: Path) -> dict[str, str]:
    report = json.loads(path.read_text(encoding="utf-8"))
    if report["version"] != "1.5.0" or report["quality_config"]["source"] != "packaged":
        raise ValueError("expected SkillEvaluator 1.5.0 with its packaged rubric")
    if report["incomplete_scans"]:
        raise ValueError("quality report is incomplete")
    result, = (result for result in report["results"] if result["validator"] == "QUALITY")
    scores = {}
    for row in result["quality_all"]:
        name, score, grade = row["skill_name"], row["overall_score"], row["grade"]
        if (name in scores or type(score) not in (int, float) or not 0 <= score <= 100
                or not re.fullmatch(r"[A-F][+-]?", grade)):
            raise ValueError(f"duplicate or invalid quality score for {name}")
        scores[name] = f"{score:.1f} ({grade})"
    return scores


def token_counts(path: Path) -> dict[str, int]:
    report = json.loads(path.read_text(encoding="utf-8"))
    if report["encoding"] != "o200k_base" or not report["ordinaryTextOnly"]:
        raise ValueError("expected the repository's ordinary-text o200k_base counts")
    counts = {}
    for row in report["packages"]:
        name, count = row["package"], row["totalTokens"]
        if name in counts or type(count) is not int or count < 0:
            raise ValueError(f"duplicate or invalid token count for {name}")
        counts[name] = count
    return counts


def render(readme: str, scores: dict[str, str], counts: dict[str, int]) -> str:
    names = [match[2] for match in ROW.finditer(readme)]
    if not names or len(set(names)) != len(names):
        raise ValueError("README catalog has no rows or has duplicate skills")
    for label, metrics in (("quality", scores), ("tokens", counts)):
        missing, extra = set(names) - metrics.keys(), metrics.keys() - set(names)
        if missing or extra:
            raise ValueError(f"{label} catalog mismatch: missing={sorted(missing)}, extra={sorted(extra)}")
    return ROW.sub(lambda row: f"{row[1]} | {counts[row[2]]:,} | {scores[row[2]]} | {row[3]}", readme)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("quality_report", type=Path, help="skillevaluator-quality.json for the full catalog")
    parser.add_argument("token_report", type=Path, help="count-context.py --json for the full catalog")
    parser.add_argument("--readme", type=Path, default=Path("README.md"))
    parser.add_argument("--check", action="store_true", help="fail if the README does not match the reports")
    args = parser.parse_args()
    try:
        readme = args.readme.read_text(encoding="utf-8")
        updated = render(readme, quality_scores(args.quality_report), token_counts(args.token_report))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(1, f"error: {error}\n")
    if args.check:
        if readme != updated:
            parser.exit(1, f"error: {args.readme} catalog metrics are stale\n")
    else:
        sys.stdout.write(updated)


if __name__ == "__main__":
    main()
