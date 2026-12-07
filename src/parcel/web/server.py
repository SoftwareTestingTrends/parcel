"""The web server: routes each address to a page. Standard library only.

It listens on 127.0.0.1, so only your own machine can reach it. Each browser gets
its own chat (kept in memory, keyed by a cookie); everything else is read from files.
"""

import secrets
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from ..assistant import Parcel
from ..config import Settings
from . import pages
from .report import find_eval_folders, grade_run, totals
from .runs import (
    NotAllowed,
    category_counts,
    conversation_name,
    default_labels_path,
    find_run_files,
    load_run,
    read_labels,
    safe_path,
    write_labels,
)

STYLE = Path(__file__).with_name("style.css")


class Workbench:
    """What the server needs to know: where files live, and the open chats."""

    def __init__(self, root: Path, settings: Settings):
        self.root = root.resolve()
        self.settings = settings
        self.chats: dict[str, Parcel] = {}

    def chat(self, session: str) -> Parcel:
        if session not in self.chats:
            self.chats[session] = Parcel(self.settings)
        return self.chats[session]

    def settings_line(self) -> str:
        s = self.settings
        return f"Backend {s.backend}, model {s.model}"


def make_handler(bench: Workbench):
    class Handler(BaseHTTPRequestHandler):
        # -- plumbing ----------------------------------------------------------------

        def log_message(self, format, *args):  # keep the terminal quiet apart from errors
            pass

        def send_page(self, html: str, status: HTTPStatus = HTTPStatus.OK, cookie: str = ""):
            data = html.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            if cookie:
                self.send_header(
                    "Set-Cookie", f"parcel_chat={cookie}; Path=/; HttpOnly; SameSite=Strict"
                )
            self.end_headers()
            self.wfile.write(data)

        def redirect(self, location: str, cookie: str = ""):
            self.send_response(HTTPStatus.SEE_OTHER)
            self.send_header("Location", location)
            if cookie:
                self.send_header(
                    "Set-Cookie", f"parcel_chat={cookie}; Path=/; HttpOnly; SameSite=Strict"
                )
            self.end_headers()

        def session(self) -> tuple[str, str]:
            """The chat id from the cookie, and a new cookie to set if there wasn't one."""
            jar = SimpleCookie(self.headers.get("Cookie", ""))
            if "parcel_chat" in jar:
                return jar["parcel_chat"].value, ""
            new = secrets.token_hex(8)
            return new, new

        def form(self) -> dict[str, list[str]]:
            length = int(self.headers.get("Content-Length", 0))
            return parse_qs(self.rfile.read(length).decode("utf-8"), keep_blank_values=True)

        def run_file(self, relative: str) -> Path:
            path = safe_path(bench.root, relative, ".jsonl")
            if not path.exists():
                raise NotAllowed(f"{relative} doesn't exist")
            return path

        # -- GET ---------------------------------------------------------------------------

        def do_GET(self):
            url = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                if url.path == "/style.css":
                    data = STYLE.read_bytes()
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", "text/css; charset=utf-8")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                elif url.path == "/":
                    session, cookie = self.session()
                    parcel = bench.chat(session)
                    self.send_page(
                        pages.chat_page(
                            parcel.transcript.to_dict(), bench.settings_line(), q.get("saved", "")
                        ),
                        cookie=cookie,
                    )
                elif url.path in ("/conversations", "/review") and "run" not in q:
                    title = "Conversations" if url.path == "/conversations" else "Review"
                    lede = (
                        "Pick a file of saved conversations to read."
                        if url.path == "/conversations"
                        else "Pick a file of saved conversations to label, one at a time."
                    )
                    body = f"<h1>{title}</h1><p class=lede>{lede}</p>" + pages.run_picker(
                        bench.root, find_run_files(bench.root), url.path
                    )
                    self.send_page(pages.layout(title, url.path.strip("/"), body))
                elif url.path == "/conversations":
                    path = self.run_file(q["run"])
                    labels_rel = q.get("labels") or str(
                        default_labels_path(path).relative_to(bench.root)
                    )
                    labels = read_labels(safe_path(bench.root, labels_rel, ".csv"))
                    self.send_page(
                        pages.conversations_list(q["run"], load_run(path), labels, labels_rel)
                    )
                elif url.path == "/conversation":
                    conversations = load_run(self.run_file(q["run"]))
                    n = min(max(int(q.get("n", 0)), 0), len(conversations) - 1)
                    self.send_page(pages.conversation_page(q["run"], conversations, n))
                elif url.path == "/review":
                    self.review(q)
                elif url.path == "/results":
                    self.results(q)
                else:
                    self.send_page(
                        pages.error_page(f"There's no page at {url.path}."), HTTPStatus.NOT_FOUND
                    )
            except (NotAllowed, KeyError, ValueError, IndexError) as err:
                self.send_page(pages.error_page(str(err)), HTTPStatus.BAD_REQUEST)

        def review(self, q: dict):
            path = self.run_file(q["run"])
            labels_rel = q.get("labels") or str(default_labels_path(path).relative_to(bench.root))
            labels_path = safe_path(bench.root, labels_rel, ".csv")
            conversations = load_run(path)
            labels = read_labels(labels_path)
            if "n" in q:
                n = int(q["n"])
            else:  # start at the first conversation nobody has labelled yet
                names = [conversation_name(c, i) for i, c in enumerate(conversations)]
                n = next((i for i, name in enumerate(names) if name not in labels), 0)
            n = min(max(n, 0), len(conversations) - 1)
            self.send_page(
                pages.review_page(
                    q["run"],
                    labels_rel,
                    conversations,
                    n,
                    labels,
                    category_counts(labels),
                    saved=q.get("saved") == "1",
                )
            )

        def results(self, q: dict):
            if "evals" not in q or "run" not in q:
                self.send_page(pages.results_picker(bench.root, find_eval_folders(bench.root)))
                return
            folder = (bench.root / q["evals"]).resolve()
            if not folder.is_relative_to(bench.root) or not (folder / "graders.py").exists():
                raise NotAllowed(f"{q['evals']} isn't an eval folder")
            run = safe_path(folder, q["run"], ".jsonl")
            results = grade_run(folder, run)
            base, base_results = q.get("baseline", ""), None
            if base:
                base_results = grade_run(folder, safe_path(folder, base, ".jsonl"))
            others = [
                str(p.relative_to(folder))
                for p in sorted((folder / "runs").glob("*.jsonl"))
                if p != run
            ]
            self.send_page(
                pages.results_page(
                    q["evals"], q["run"], results, totals(results), others, base, base_results
                )
            )

        # -- POST --------------------------------------------------------------------------

        def do_POST(self):
            url = urlparse(self.path)
            try:
                data = self.form()
                if url.path == "/chat/send":
                    session, cookie = self.session()
                    message = data.get("message", [""])[0].strip()
                    if message:
                        bench.chat(session).ask(message)
                    self.redirect("/", cookie)
                elif url.path == "/chat/end":
                    session, _ = self.session()
                    parcel = bench.chats.pop(session, None)
                    saved = ""
                    if parcel and parcel.transcript.events:
                        saved = str(parcel.save().resolve().relative_to(bench.root))
                    self.redirect(pages.link("/", saved=saved).replace("&amp;", "&"))
                elif url.path == "/review/save":
                    self.save_label(data)
                else:
                    self.send_page(
                        pages.error_page(f"There's no form at {url.path}."), HTTPStatus.NOT_FOUND
                    )
            except (NotAllowed, KeyError, ValueError, IndexError) as err:
                self.send_page(pages.error_page(str(err)), HTTPStatus.BAD_REQUEST)

        def save_label(self, data: dict):
            run_rel, labels_rel = data["run"][0], data["labels"][0]
            conversations = load_run(self.run_file(run_rel))
            labels_path = safe_path(bench.root, labels_rel, ".csv")
            n = int(data["n"][0])
            names = [conversation_name(c, i) for i, c in enumerate(conversations)]
            categories = list(data.get("category", []))
            new = data.get("new_category", [""])[0].strip()
            if new and new not in categories:
                categories.append(new)
            labels = read_labels(labels_path)
            labels[names[n]] = {
                "verdict": data.get("verdict", [""])[0],
                "note": data.get("note", [""])[0].strip(),
                "categories": categories,
            }
            write_labels(labels_path, labels, names)
            next_n = min(n + 1, len(conversations) - 1)
            self.redirect(
                pages.link("/review", run=run_rel, labels=labels_rel, n=next_n, saved=1).replace(
                    "&amp;", "&"
                )
            )

    return Handler


def serve(root: Path, settings: Settings, port: int = 8100) -> None:
    bench = Workbench(root, settings)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(bench))
    print(
        f"Parcel workbench on http://127.0.0.1:{port}  ({bench.settings_line()}). Ctrl+C to stop."
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
    finally:
        server.server_close()
