# Releasing a change to Parcel

Any change that could change what Parcel says or does (the system prompt, the model, the tools, the
help centre) goes through the release gate before it merges.

1. Make the change. If the system prompt's text changes, change `PROMPT_VERSION` too, and add the
   new version to `prompt_versions.json` with the fingerprint the gate prints.
2. Record the candidate run on a computer with Gemma 4, plugged in and not busy, and of the same kind
   as the one that recorded the baseline (the time budget measures the computer too):
   `PARCEL_BACKEND=ollama uv run python release/run_candidate.py` (about 50 minutes).
3. Commit `release/candidate.jsonl` with the change and open a pull request.
4. The `release-gate` workflow runs the unit tests, then `release/gate.py`, which grades the
   candidate against `release/baseline.jsonl` and fails the check if a rule blocks. The report is
   on the workflow run's summary page.
5. When a change ships, its candidate run becomes the new `baseline.jsonl`.

## The rules

0. **Evidence.** The prompt's text matches its version, and the candidate run used this commit's
   prompt version and Parcel's model, with 3 trials of every case. Otherwise the gate grades nothing.
1. **Golden cases.** Every trial passes, unless `exceptions.json` covers the case.
2. **Regression cases.** A case that passed every baseline trial mustn't fail 2 or more of 3.
3. **Capability cases.** Reported, never blocking.
4. **Budget.** The time 95 in 100 conversations finish within, and the mean tokens per
   conversation, mustn't rise more than 20% above the baseline.

## Exceptions

An exception is a golden failure we've decided to release with. Each one names the case, the
reason, an owner and the date it runs out. When the date passes, the failure blocks again. We never
loosen a rule to get a change through; we write an exception, or we fix the failure.

The cases and graders are the ones from the course's "The improvement loop" lesson. The baseline is
that lesson's run of the shipped prompt (`v2`): 36 cases, 3 trials each, on Gemma 4.
