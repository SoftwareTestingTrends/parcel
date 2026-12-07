"""Parcel's web pages: a local workbench for looking at what Parcel does.

  uv run python -m parcel.web            # then open http://127.0.0.1:8100

Four pages, all built on the traces Parcel already writes:
  Chat           talk to Parcel and watch what really happens (search, tools, end state)
  Conversations  read any saved conversation, step by step
  Review         read conversations one at a time and label them pass or fail, with a note
  Results        grade a recorded run with an eval folder's graders, and compare two runs

It uses only Python's standard library and listens on your own machine only.
"""
