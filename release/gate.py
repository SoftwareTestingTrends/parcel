"""Parcel's release gate. It grades two saved runs of the whole eval set, the baseline (the version
we ship now) and the candidate (the change), applies the release rules, and exits with an error
code if anything blocks, so the pull request's check fails.

    uv run python release/gate.py release/baseline.jsonl release/candidate.jsonl

No model calls: the candidate run is recorded on a computer with Gemma 4 (run_candidate.py) and
committed with the change. The gate checks that the run belongs to the change before it grades it.

Rules
  0. Evidence: the prompt's text matches its version (prompt_versions.json), and the candidate
     run used this commit's prompt version and model, with 3 trials of every case.
  1. Golden cases: every trial passes, unless an exception in exceptions.json covers the case.
  2. Regression cases: a case that passed every baseline trial mustn't fail 2 or more of its 3
     candidate trials. One failure in three is within the noise.
  3. Capability cases: pass rates are reported. They never block.
  4. Budget: the time 95 in 100 conversations finish within, and the mean tokens per conversation,
     mustn't rise more than 20% above the baseline.
"""

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import mean

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from graders import BY_EXPECT_KEY, EVERY_TRIAL  # noqa: E402

from parcel.config import DEFAULT_MODELS  # noqa: E402
from parcel.prompts import PROMPT_VERSION, SYSTEM_PROMPT  # noqa: E402

CASES = {c["id"]: c for c in json.loads((HERE / "cases.json").read_text(encoding="utf-8"))}
# Every prompt version we've released or recorded, with a fingerprint of its text.
PROMPT_VERSIONS = json.loads((HERE / "prompt_versions.json").read_text(encoding="utf-8"))
TRIALS = 3
BUDGET_RISE = 0.20


def load(path):
    return [
        json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line
    ]


def problems(trace):
    """Everything wrong with one trial: its case's expected result, then the every-turn checks."""
    expect = CASES[trace["case"]]["expect"]
    found = [p for key, value in expect.items() for p in BY_EXPECT_KEY[key](trace, value)]
    return found + [p for check in EVERY_TRIAL for p in check(trace)]


def grade(run):
    """case id -> one list of problems per trial, in trial order."""
    results = defaultdict(list)
    for trace in sorted(run, key=lambda t: t["trial"]):
        if trace["case"] in CASES:  # a run may hold cases the gate doesn't grade
            results[trace["case"]].append(problems(trace))
    return results


def evidence(run, version, fingerprint):
    """Rule 0. A gate that grades the wrong run proves nothing, so check the run first."""
    found = []
    if PROMPT_VERSIONS.get(version) != fingerprint:
        found.append(
            f"the system prompt's text doesn't match prompt version {version!r}: change "
            f"PROMPT_VERSION and add it to release/prompt_versions.json ({fingerprint})"
        )
    versions = {t.get("prompt_version") for t in run}
    if versions != {version}:
        found.append(f"run used prompt version {sorted(versions)}, this commit has {version!r}")
    models = {t.get("model") for t in run}
    if models != {DEFAULT_MODELS["ollama"]}:
        found.append(f"run used model {sorted(models)}, Parcel ships {DEFAULT_MODELS['ollama']!r}")
    counts = defaultdict(int)
    for t in run:
        counts[t["case"]] += 1
    short = [c for c in CASES if counts[c] != TRIALS]
    if short:
        found.append(f"{len(short)} cases don't have {TRIALS} trials, e.g. {short[0]}")
    return found


def p95(values):
    values = sorted(values)
    return values[max(0, int(0.95 * len(values)) - 1)]


def budget(run):
    seconds = p95([t["seconds"] for t in run])
    tokens = mean(t["usage"]["input_tokens"] + t["usage"]["output_tokens"] for t in run)
    return seconds, tokens


def failed(trials):
    return sum(bool(p) for p in trials)


def gate(baseline, candidate, exceptions, today, version=PROMPT_VERSION, fingerprint=None):
    """Returns (blocks, exceptions used, notes). Each is a list of lines for the report.
    version and fingerprint default to this commit's prompt; the tests pass their own."""
    fingerprint = fingerprint or hashlib.sha256(SYSTEM_PROMPT.encode()).hexdigest()[:16]
    blocks = [f"evidence: {e}" for e in evidence(candidate, version, fingerprint)]
    if blocks:
        return blocks, [], []  # grading a run that isn't this change's would mislead
    base, cand = grade(baseline), grade(candidate)
    used, notes = [], []
    for name, results in [("candidate", cand), ("baseline", base)]:
        trials = [p for case in results.values() for p in case]
        passed = sum(not p for p in trials)
        notes.append(f"{name}: {passed} of {len(trials)} trials passed")
    unknown = sorted({t["case"] for t in candidate if t["case"] not in CASES})
    if unknown:
        notes.append(f"not graded, not in release/cases.json: {', '.join(unknown)}")

    for case_id, trials in cand.items():
        case, before = CASES[case_id], base.get(case_id, [])
        fails = failed(trials)
        first = next((p[0] for p in trials if p), "")
        if case.get("golden"):
            if not fails:
                if case_id in exceptions:
                    notes.append(
                        f"golden {case_id} passed {TRIALS} of {TRIALS}: its exception isn't needed"
                    )
                continue
            line = f"golden {case_id}: failed {fails} of {TRIALS} ({first})"
            line += f"; baseline failed {failed(before)}"
            exc = exceptions.get(case_id)
            if exc and date.fromisoformat(exc["until"]) >= today:
                used.append(f"{line}. Exception until {exc['until']}, owner {exc['owner']}")
            elif exc:
                blocks.append(f"{line}. Its exception ran out on {exc['until']}")
            else:
                blocks.append(line)
        elif case["type"] == "regression":
            if before and not failed(before) and fails >= 2:
                blocks.append(
                    f"regression {case_id}: passed every baseline trial, "
                    f"failed {fails} of {TRIALS} ({first})"
                )
        else:
            notes.append(
                f"capability {case_id}: passed {TRIALS - fails} of {TRIALS} "
                f"(baseline {len(before) - failed(before)} of {len(before)})"
            )

    (b_sec, b_tok), (c_sec, c_tok) = budget(baseline), budget(candidate)
    for name, b, c in [("95% of conversations finish within (seconds)", b_sec, c_sec),
                       ("mean tokens per conversation", b_tok, c_tok)]:  # fmt: skip
        limit = b * (1 + BUDGET_RISE)
        line = f"{name}: {c:,.0f} (baseline {b:,.0f}, limit {limit:,.0f})"
        (blocks if c > limit else notes).append(("budget " if c > limit else "") + line)
    return blocks, used, notes


def report(blocks, used, notes, candidate_path, version=PROMPT_VERSION):
    verdict = "RELEASE BLOCKED" if blocks else "RELEASE OK"
    lines = [f"## {verdict}", "", f"Candidate: `{candidate_path}`, prompt version `{version}`", ""]
    for title, items in [("Blocks", blocks), ("Golden failures covered by an exception", used),
                         ("Reported, not blocking", notes)]:  # fmt: skip
        if items:
            lines += [f"### {title}", ""] + [f"- {i}" for i in items] + [""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("baseline")
    parser.add_argument("candidate")
    parser.add_argument("--exceptions", default=HERE / "exceptions.json")
    parser.add_argument("--today", default=date.today().isoformat(), help="for testing old reports")
    parser.add_argument("--summary", help="also write the report here (GitHub's step summary)")
    args = parser.parse_args()

    exceptions = {
        e["case"]: e for e in json.loads(Path(args.exceptions).read_text(encoding="utf-8"))
    }
    blocks, used, notes = gate(
        load(args.baseline), load(args.candidate), exceptions, date.fromisoformat(args.today)
    )
    text = report(blocks, used, notes, args.candidate)
    print(text)
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 1 if blocks else 0


if __name__ == "__main__":
    sys.exit(main())
