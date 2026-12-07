"""Start the workbench:  uv run python -m parcel.web [--port 8100] [--backend ollama]

Run it from Parcel's folder: it reads traces/ and course/ from where you start it.
"""

import argparse
from pathlib import Path

from ..config import BACKENDS, Settings
from .server import serve


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m parcel.web", description="Parcel's web pages")
    parser.add_argument("--port", type=int, default=8100)
    parser.add_argument("--backend", choices=BACKENDS, help="overrides PARCEL_BACKEND")
    parser.add_argument("--model", help="overrides PARCEL_MODEL")
    args = parser.parse_args(argv)
    settings = Settings.from_env(backend=args.backend, model=args.model)
    serve(Path.cwd(), settings, args.port)


if __name__ == "__main__":
    main()
