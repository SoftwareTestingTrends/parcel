"""Grading a recorded run for the Results page.

An eval folder holds cases.json (what each case expects) and graders.py (the
checks), like course/capstone-model-swap/evals/. Grading a trial works exactly
as the course's gate.py does: every expected-result check for its case, plus
every check that applies to all trials. A trial passes when no check finds a problem.
"""

import importlib.util
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .runs import load_run

TYPE_ORDER = {"golden": 0, "regression": 1, "capability": 2}


def find_eval_folders(root: Path) -> list[Path]:
    return sorted(
        p.parent
        for p in (root / "course").rglob("graders.py")
        if (p.parent / "cases.json").exists()
    )


def load_graders(folder: Path):
    """Import graders.py from an eval folder.

    Each lesson has its own copy, so each gets its own module name.
    """
    name = "graders_" + "_".join(folder.parts[-2:]).replace("-", "_")
    spec = importlib.util.spec_from_file_location(name, folder / "graders.py")
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(folder))  # some graders import files next to them
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(folder))
    return module


@dataclass
class Trial:
    index: int  # line number in the run file, for linking to the conversation
    number: int
    problems: list[str]

    @property
    def passed(self) -> bool:
        return not self.problems


@dataclass
class CaseResult:
    case_id: str
    case_type: str
    golden: bool
    trials: list[Trial] = field(default_factory=list)

    @property
    def passed(self) -> int:
        return sum(t.passed for t in self.trials)

    @property
    def rate(self) -> float:
        return self.passed / len(self.trials) if self.trials else 0.0


def grade_run(folder: Path, run_path: Path) -> dict[str, CaseResult]:
    cases = {c["id"]: c for c in json.loads((folder / "cases.json").read_text(encoding="utf-8"))}
    graders = load_graders(folder)
    by_key = getattr(graders, "BY_EXPECT_KEY", {})
    every_trial = getattr(graders, "EVERY_TRIAL", [])
    results: dict[str, CaseResult] = {}
    for index, trial in enumerate(load_run(run_path)):
        case = cases.get(trial.get("case"))
        if case is None:
            continue  # a run recorded against a different case list
        problems = [
            p for k, v in case["expect"].items() if k in by_key for p in by_key[k](trial, v)
        ]
        problems += [p for check in every_trial for p in check(trial)]
        result = results.setdefault(
            case["id"],
            CaseResult(case["id"], case.get("type", ""), bool(case.get("golden"))),
        )
        result.trials.append(Trial(index, trial.get("trial", len(result.trials) + 1), problems))
    return dict(sorted(results.items(), key=lambda kv: sort_key(kv[1])))


def sort_key(result: CaseResult):
    """Golden cases first, then regression, then capability; worst pass rate first within each."""
    group = 0 if result.golden else 1 + TYPE_ORDER.get(result.case_type, 3)
    return (group, result.rate, result.case_id)


def totals(results: dict[str, CaseResult]) -> dict:
    trials = [t for r in results.values() for t in r.trials]
    return {
        "trials": len(trials),
        "passed": sum(t.passed for t in trials),
        "cases": len(results),
        "every_trial": sum(r.passed == len(r.trials) for r in results.values()),
        "no_trial": sum(r.passed == 0 for r in results.values()),
    }
