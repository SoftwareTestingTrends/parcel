"""Finding and reading saved conversations, and the labels a person gives them.

A run file is a .jsonl file with one conversation per line: Parcel's own traces
(traces/<date>.jsonl) or the course's recorded runs (course/<lesson>/.../*.jsonl).
Every path the pages accept is checked to be inside the folder you started the
server from, so a link can't read or write files anywhere else.
"""

import csv
import json
from collections import Counter
from pathlib import Path

LABEL_COLUMNS = ["conversation", "verdict", "note", "categories"]


class NotAllowed(Exception):
    """A path outside the workbench folder, or a file of the wrong kind."""


def safe_path(root: Path, relative: str, suffix: str) -> Path:
    """Turn a path from a link into a real path, refusing anything outside root."""
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise NotAllowed(f"{relative} is outside {root}")
    if path.suffix != suffix:
        raise NotAllowed(f"{relative} isn't a {suffix} file")
    return path


def find_run_files(root: Path) -> list[Path]:
    """Every .jsonl file under traces/ and course/, newest folder names first."""
    found = []
    for folder in ("traces", "course"):
        base = root / folder
        if base.is_dir():
            found += sorted(base.rglob("*.jsonl"))
    return found


def load_run(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def conversation_name(conversation: dict, index: int) -> str:
    """The name a conversation is known by: c001 in error analysis, case + trial in eval runs."""
    if "conversation" in conversation:
        # Recordings that repeat one conversation (spain, cracked-chair…) need the run number,
        # or five trials of the same case would all share one name.
        if "repeat" in conversation:
            return f"{conversation['conversation']} trial {conversation['repeat']}"
        # Prompt comparisons run each conversation several times on each prompt version,
        # so the name needs both, or "c062" would appear nine times.
        if "trial" in conversation:
            name = f"{conversation['conversation']} trial {conversation['trial']}"
            version = conversation.get("prompt_version")
            return f"{name}, prompt {version}" if version else name
        return str(conversation["conversation"])
    if "case" in conversation:
        return f"{conversation['case']} trial {conversation.get('trial', '?')}"
    return f"conversation {index + 1}"


def first_message(conversation: dict) -> str:
    for event in conversation.get("events", []):
        if event["type"] == "customer":
            return event["text"]
    return ""


def what_changed(conversation: dict) -> str:
    """A short summary of the end state, for lists."""
    end = conversation.get("end_state") or {}
    parts = [f"refund £{r['amount_gbp']:.2f}" for r in end.get("refunds", [])]
    parts += [f"hand-off ({h['reason']})" for h in end.get("hand_offs", [])]
    return ", ".join(parts) or "no change"


# -- labels ---------------------------------------------------------------------


def default_labels_path(run_path: Path) -> Path:
    return run_path.with_suffix(".labels.csv")


def read_labels(path: Path) -> dict[str, dict]:
    """conversation name -> {verdict, note, categories (a list)}."""
    if not path.exists():
        return {}
    labels = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            labels[row["conversation"]] = {
                "verdict": row.get("verdict", ""),
                "note": row.get("note", ""),
                "categories": [c for c in (row.get("categories") or "").split(";") if c],
            }
    return labels


def write_labels(path: Path, labels: dict[str, dict], order: list[str]) -> None:
    """Write every label, in the order the conversations appear in the run."""
    names = [n for n in order if n in labels] + [n for n in labels if n not in order]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=LABEL_COLUMNS)
        writer.writeheader()
        for name in names:
            label = labels[name]
            writer.writerow(
                {
                    "conversation": name,
                    "verdict": label["verdict"],
                    "note": label["note"],
                    "categories": ";".join(label["categories"]),
                }
            )


def category_counts(labels: dict[str, dict]) -> Counter:
    return Counter(c for label in labels.values() for c in label["categories"])
