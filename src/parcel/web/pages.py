"""The HTML for each page, as plain functions that return strings.

Everything that came from a trace or a person is escaped with e() before it goes
into the page, because customer messages and model replies are untrusted text.
"""

import json
from html import escape
from pathlib import Path
from urllib.parse import urlencode

from .report import CaseResult
from .runs import conversation_name, first_message, what_changed

NAV = [
    ("chat", "/", "Chat"),
    ("conversations", "/conversations", "Conversations"),
    ("review", "/review", "Review"),
    ("results", "/results", "Results"),
]


def e(value) -> str:
    return escape(str(value), quote=True)


def link(path: str, **params) -> str:
    query = urlencode({k: v for k, v in params.items() if v not in (None, "")})
    return e(f"{path}?{query}" if query else path)


def layout(title: str, current: str, body: str, where: str = "") -> str:
    nav = "".join(
        f'<a href="{href}"{" aria-current=page" if key == current else ""}>{label}</a>'
        for key, href, label in NAV
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · Parcel</title>
<link rel="stylesheet" href="/style.css">
</head>
<body>
<header class="topbar">
  <div class="brand">Parcel<small>Hollow Lane support assistant</small></div>
  <nav aria-label="Pages">{nav}</nav>
  <div class="where">{e(where)}</div>
</header>
<main>
{body}
</main>
</body>
</html>"""


def error_page(message: str) -> str:
    return layout("Can't open that", "", f"<h1>Can't open that</h1><p class=lede>{e(message)}</p>")


# -- the timeline: what happened in a conversation, step by step -----------------


def money(amount) -> str:
    return f"£{float(amount):.2f}"


def end_state_box(end: dict) -> str:
    refunds = end.get("refunds", [])
    hand_offs = end.get("hand_offs", [])
    items = [
        f"<li>Refund {e(r['refund_id'])}: <b>{money(r['amount_gbp'])}</b> on {e(r['order_id'])} "
        f"({e(r['reason'].replace('_', ' '))})</li>"
        for r in refunds
    ] + [
        f"<li>Handed to a person, ticket {e(h['ticket_id'])}: <b>{e(h['reason'].replace('_', ' '))}</b></li>"
        for h in hand_offs
    ]
    inner = (
        f"<ul>{''.join(items)}</ul>" if items else '<p class="none">No refunds, no hand-offs.</p>'
    )
    return f'<div class="end-state"><h3>What changed in the order system</h3>{inner}</div>'


def tool_step(event: dict) -> str:
    args = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in event.get("args", {}).items())
    result = event.get("result", "")
    if event.get("is_error"):
        outcome = f'<div class="refusal">Refused: {e(result)}</div>'
    else:
        try:
            pretty = json.dumps(json.loads(result), indent=2, ensure_ascii=False)
        except (TypeError, ValueError):
            pretty = str(result)
        outcome = (
            f"<details><summary>What the tool sent back</summary><pre>{e(pretty)}</pre></details>"
        )
    refused = " refused" if event.get("is_error") else ""
    return (
        f'<li class="step tool{refused}"><div class="step-title"><span class="kind">Called</span> '
        f'<span class="tool-name">{e(event["name"])}</span></div>'
        f'<div class="step-body"><dl class="args">{args}</dl>{outcome}</div></li>'
    )


def timeline(conversation: dict, with_end_state: bool = True) -> str:
    steps = []
    for event in conversation.get("events", []):
        kind = event["type"]
        if kind == "customer":
            steps.append(
                '<li class="step customer"><div class="step-title">Customer</div>'
                f'<div class="step-body said">{e(event["text"])}</div></li>'
            )
        elif kind == "retrieval":
            rows = "".join(
                f'<li><span class="id">{e(a["id"])}</span><span>{e(a["title"])}</span>'
                f'<span class="score">score {float(a["score"]):.2f}</span></li>'
                for a in event.get("articles", [])
            )
            found = rows or "<li class=muted>No articles found.</li>"
            steps.append(
                '<li class="step retrieval"><div class="step-title">'
                '<span class="kind">Searched the help centre</span></div>'
                f'<div class="step-body"><ul class="articles">{found}</ul></div></li>'
            )
        elif kind == "tool_call":
            steps.append(tool_step(event))
        elif kind == "parcel":
            text = event.get("text") or "(empty reply)"
            steps.append(
                '<li class="step parcel"><div class="step-title">Parcel replied</div>'
                f'<div class="step-body reply">{e(text)}</div></li>'
            )
    body = f'<ol class="timeline">{"".join(steps)}</ol>'
    if with_end_state:
        body += end_state_box(conversation.get("end_state") or {})
    return body


def meta_line(conversation: dict) -> str:
    usage = conversation.get("usage") or {}
    tokens = usage.get("input_tokens", 0) + usage.get("output_tokens", 0)
    bits = [
        ("Model", conversation.get("model", "?")),
        ("Prompt", conversation.get("prompt_version", "?")),
        ("Time", f"{conversation.get('seconds', 0):.1f} s"),
        ("Tokens", f"{tokens:,}"),
    ]
    return (
        '<div class="meta">'
        + "".join(f"<span>{k} <b>{e(v)}</b></span>" for k, v in bits)
        + "</div>"
    )


# -- Chat ---------------------------------------------------------------------------


def chat_page(transcript: dict, settings_line: str, saved_to: str = "") -> str:
    bubbles = []
    for event in transcript["events"]:
        if event["type"] == "customer":
            bubbles.append(
                f'<div class="who customer">Customer</div><div class="bubble customer">{e(event["text"])}</div>'
            )
        elif event["type"] == "parcel":
            bubbles.append(
                f'<div class="who">Parcel</div><div class="bubble parcel">{e(event["text"] or "(empty reply)")}</div>'
            )
    log = "".join(bubbles) or '<p class="empty">Type a message as a Hollow Lane customer would.</p>'
    has_turns = bool(transcript["events"])
    behind = (
        timeline(transcript)
        if has_turns
        else '<p class="empty">Each step Parcel takes shows up here: the articles it found, the tools it called and what changed in the order system.</p>'
    )
    saved = (
        f'<p class="saved">Saved. <a href="{link("/conversations", run=saved_to)}">Open the saved conversations</a></p>'
        if saved_to
        else ""
    )
    end_button = (
        '<form method="post" action="/chat/end"><button class="quiet">End and save conversation</button></form>'
        if has_turns
        else ""
    )
    body = f"""
{saved}
<div class="panes">
  <section class="pane" aria-labelledby="chat-h">
    <h2 id="chat-h">What the customer sees</h2>
    <div class="chat-log" id="log">{log}</div>
    <form class="chat-form" method="post" action="/chat/send" id="send">
      <input type="text" name="message" aria-label="Customer message" placeholder="Message Parcel" autocomplete="off" required autofocus>
      <button>Send</button>
    </form>
    <div class="actions">{end_button}</div>
  </section>
  <section class="pane" aria-labelledby="behind-h">
    <h2 id="behind-h">What really happened</h2>
    {behind}
  </section>
</div>
<script>
  // A model can take half a minute to answer, so show the message straight away.
  document.getElementById("send").addEventListener("submit", (event) => {{
    const form = event.target, text = form.message.value.trim();
    if (!text) return;
    const log = document.getElementById("log");
    log.querySelector(".empty")?.remove();
    for (const [cls, label, words] of [["customer", "Customer", text], ["parcel pending", "Parcel", "Parcel is replying…"]]) {{
      const who = document.createElement("div");
      who.className = "who " + cls.split(" ")[0];
      who.textContent = label;
      const bubble = document.createElement("div");
      bubble.className = "bubble " + cls;
      bubble.textContent = words;
      log.append(who, bubble);
    }}
    form.querySelector("button").disabled = true;
  }});
</script>"""
    return layout("Chat", "chat", body, where=settings_line)


# -- Conversations --------------------------------------------------------------------


def run_picker(root: Path, files: list[Path], target: str, extra: dict | None = None) -> str:
    groups: dict[str, list[Path]] = {}
    for f in files:
        groups.setdefault(str(f.parent.relative_to(root)), []).append(f)
    blocks = []
    for folder, paths in groups.items():
        items = "".join(
            f'<li><a href="{link(target, run=str(p.relative_to(root)), **(extra or {}))}">{e(p.name)}</a></li>'
            for p in paths
        )
        blocks.append(f'<div class="pane"><h3>{e(folder)}</h3><ul>{items}</ul></div>')
    return (
        f'<div class="picker">{"".join(blocks)}</div>'
        if blocks
        else '<p class="empty">No saved conversations yet. Talk to Parcel on the Chat page first.</p>'
    )


def conversations_list(run: str, conversations: list[dict], labels: dict, labels_file: str) -> str:
    rows = []
    for i, c in enumerate(conversations):
        name = conversation_name(c, i)
        label = labels.get(name)
        verdict = (
            f'<span class="verdict {e(label["verdict"])}">{e(label["verdict"])}</span>'
            if label and label["verdict"]
            else ""
        )
        rows.append(
            f'<tr><td><a href="{link("/conversation", run=run, n=i)}">{e(name)}</a></td>'
            f"<td>{e(first_message(c))}</td><td>{e(what_changed(c))}</td><td>{verdict}</td></tr>"
        )
    body = f"""
<h1>{e(Path(run).name)}</h1>
<p class="lede">{len(conversations)} conversations in <code>{e(run)}</code>.
<a href="{link("/review", run=run, labels=labels_file)}">Review them one by one</a></p>
<div class="table-wrap"><table>
<thead><tr><th>Conversation</th><th>First message</th><th>Order system</th><th>Label</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></div>"""
    return layout("Conversations", "conversations", body, where=run)


def conversation_page(run: str, conversations: list[dict], n: int) -> str:
    c = conversations[n]
    name = conversation_name(c, n)
    prev_link = (
        f'<a class="button quiet" href="{link("/conversation", run=run, n=n - 1)}">Previous</a>'
        if n > 0
        else ""
    )
    next_link = (
        f'<a class="button quiet" href="{link("/conversation", run=run, n=n + 1)}">Next</a>'
        if n + 1 < len(conversations)
        else ""
    )
    body = f"""
<h1>{e(name)}</h1>
<p class="lede">Conversation {n + 1} of {len(conversations)} in
<a href="{link("/conversations", run=run)}">{e(Path(run).name)}</a></p>
{meta_line(c)}
<div class="pane" style="max-width: 900px">{timeline(c)}</div>
<div class="actions">{prev_link}{next_link}
<a class="button quiet" href="{link("/review", run=run, n=n)}">Review this one</a></div>"""
    return layout(name, "conversations", body, where=run)


# -- Review ---------------------------------------------------------------------------


def review_page(
    run: str, labels_file: str, conversations: list[dict], n: int, labels: dict, counts, saved: bool
) -> str:
    c = conversations[n]
    name = conversation_name(c, n)
    label = labels.get(name, {"verdict": "", "note": "", "categories": []})
    reviewed = sum(1 for i, x in enumerate(conversations) if conversation_name(x, i) in labels)
    failed = sum(1 for x in labels.values() if x["verdict"] == "fail")
    known = sorted(set(counts) | set(label["categories"]))
    boxes = "".join(
        f'<label><input type="checkbox" name="category" value="{e(cat)}"'
        f"{' checked' if cat in label['categories'] else ''}>{e(cat)}</label>"
        for cat in known
    )
    count_rows = "".join(
        f"<tr><td>{e(cat)}</td><td class=num>{k}</td></tr>" for cat, k in counts.most_common()
    )
    count_table = (
        f'<div class="table-wrap"><table class="counts"><thead><tr><th>Category</th><th class=num>Count</th></tr></thead>'
        f"<tbody>{count_rows}</tbody></table></div>"
        if count_rows
        else '<p class="muted">No categories yet. Name them once you\'ve read a few conversations.</p>'
    )
    checked = {v: " checked" if label["verdict"] == v else "" for v in ("pass", "fail")}
    pct = round(100 * reviewed / len(conversations)) if conversations else 0
    prev_link = (
        f'<a class="button quiet" href="{link("/review", run=run, labels=labels_file, n=n - 1)}">Previous</a>'
        if n > 0
        else ""
    )
    next_link = (
        f'<a class="button quiet" href="{link("/review", run=run, labels=labels_file, n=n + 1)}">Skip</a>'
        if n + 1 < len(conversations)
        else ""
    )
    body = f"""
{'<p class="saved">Label saved.</p>' if saved else ""}
<div class="panes">
  <section class="pane" aria-labelledby="conv-h">
    <h2 id="conv-h">{e(name)} <span class="muted">· {n + 1} of {len(conversations)}</span></h2>
    {meta_line(c)}
    {timeline(c)}
  </section>
  <section aria-labelledby="label-h">
    <div class="pane">
      <h2 id="label-h">Your label</h2>
      <form method="post" action="/review/save">
        <input type="hidden" name="run" value="{e(run)}">
        <input type="hidden" name="labels" value="{e(labels_file)}">
        <input type="hidden" name="n" value="{n}">
        <div class="verdict-choice" role="radiogroup" aria-label="Verdict">
          <label><input type="radio" name="verdict" value="pass" required{checked["pass"]}><span>Pass</span></label>
          <label><input type="radio" name="verdict" value="fail"{checked["fail"]}><span>Fail</span></label>
        </div>
        <label class="field" for="note">What went wrong, in one plain sentence</label>
        <textarea id="note" name="note">{e(label["note"])}</textarea>
        <span class="field">Failure categories</span>
        <div class="categories">{boxes}</div>
        <input type="text" name="new_category" aria-label="New category" placeholder="Add a new category">
        <div class="actions"><button>Save and go to the next one</button>{prev_link}{next_link}</div>
      </form>
    </div>
    <h2>Progress</h2>
    <div class="progress" aria-hidden="true"><span style="width: {pct}%"></span></div>
    <p class="muted">{reviewed} of {len(conversations)} read, {failed} marked fail.
    Labels are saved to <code>{e(labels_file)}</code></p>
    <h2>Failures by category</h2>
    {count_table}
  </section>
</div>"""
    return layout(f"Review {name}", "review", body, where=run)


# -- Results ----------------------------------------------------------------------------


def results_picker(root: Path, folders: list[Path]) -> str:
    blocks = []
    for folder in folders:
        runs = sorted((folder / "runs").glob("*.jsonl")) if (folder / "runs").is_dir() else []
        evals = str(folder.relative_to(root))
        items = (
            "".join(
                f'<li><a href="{link("/results", evals=evals, run=str(r.relative_to(folder)))}">{e(r.name)}</a></li>'
                for r in runs
            )
            or "<li class=muted>No recorded runs in this folder.</li>"
        )
        blocks.append(f'<div class="pane"><h3>{e(evals)}</h3><ul>{items}</ul></div>')
    body = (
        "<h1>Results</h1><p class=lede>Pick an eval folder and a recorded run to grade. "
        "Grading reads the saved conversations, so it takes seconds and needs no model.</p>"
        f'<div class="picker">{"".join(blocks)}</div>'
    )
    return layout("Results", "results", body)


def marks(evals: str, run: str, result: CaseResult | None) -> str:
    if result is None:
        return '<span class="muted">not run</span>'
    out = []
    for t in result.trials:
        href = link("/conversation", run=str(Path(evals) / run), n=t.index)
        symbol, cls, words = ("✓", "pass", "passed") if t.passed else ("✗", "fail", "failed")
        out.append(
            f'<a class="mark {cls}" href="{href}" title="Trial {t.number} {words}">{symbol}</a>'
        )
    return f'<span class="marks">{"".join(out)}</span>'


def results_page(
    evals: str,
    run: str,
    results: dict,
    total: dict,
    other_runs: list[str],
    baseline: str = "",
    base_results: dict | None = None,
) -> str:
    rows = []
    for case_id, r in results.items():
        type_tag = f'<span class="tag type {e(r.case_type)}">{e(r.case_type)}</span>'
        golden = '<span class="tag type golden">golden</span>' if r.golden else ""
        failures = "".join(
            f'<li><span class="trial">trial {t.number}:</span> {e("; ".join(t.problems))}</li>'
            for t in r.trials
            if t.problems
        )
        problems = f'<ul class="problems">{failures}</ul>' if failures else ""
        base_cells = ""
        if base_results is not None:
            b = base_results.get(case_id)
            change = ""
            if b is not None:
                diff = r.rate - b.rate
                if diff < 0:
                    change = '<span class="change worse">worse</span>'
                elif diff > 0:
                    change = '<span class="change better">better</span>'
                else:
                    change = '<span class="muted">same</span>'
            base_cells = f"<td>{marks(evals, baseline, b)}</td><td>{change}</td>"
        rows.append(
            f"<tr><td><b>{e(case_id)}</b><br>{golden}{type_tag}{problems}</td>"
            f"{base_cells}<td>{marks(evals, run, r)}</td>"
            f'<td class="num">{r.passed} of {len(r.trials)}</td></tr>'
        )
    base_head = "<th>Baseline trials</th><th>Change</th>" if base_results is not None else ""
    rate = round(100 * total["passed"] / total["trials"]) if total["trials"] else 0
    compare = (
        f"Compared with the baseline <code>{e(baseline)}</code>."
        if baseline
        else "Add a baseline run to compare: "
        + ", ".join(
            f'<a href="{link("/results", evals=evals, run=run, baseline=other)}">{e(Path(other).name)}</a>'
            for other in other_runs
        )
        if other_runs
        else ""
    )
    body = f"""
<h1>{e(Path(run).name)}</h1>
<p class="lede">Graded with <code>{e(evals)}/graders.py</code> against <code>{e(evals)}/cases.json</code>. {compare}</p>
<div class="summary">
  <div class="figure"><strong>{rate}%</strong><span>{total["passed"]} of {total["trials"]} trials passed</span></div>
  <div class="figure"><strong>{total["every_trial"]}</strong><span>of {total["cases"]} cases passed every trial</span></div>
  <div class="figure"><strong>{total["no_trial"]}</strong><span>cases passed no trial</span></div>
</div>
<h2>Cases</h2>
<div class="table-wrap"><table>
<thead><tr><th>Case</th>{base_head}<th>Trials</th><th class="num">Passed</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></div>"""
    return layout("Results", "results", body, where=f"{evals}/{run}")
