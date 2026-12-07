# Course files: AI Evals Explained for Software Testers

Every run, grader, eval case and script behind the course, one folder per lesson, so you can check any number yourself or pick up a "Try it yourself" exercise.

Run a lesson's commands from its own folder. `uv run` finds Parcel's environment from there:

```bash
cd course/code-graders
uv run pytest evals/
```

The saved runs (`*.jsonl`) are the recorded conversations the lesson's numbers come from. Grading them needs no model and takes seconds. Recording new runs needs a model: Gemma 4 through Ollama, or Claude through the `api` backend.

| Lesson | Folder |
|---|---|
| Your test passed. Was the answer any good? | `your-test-passed/` |
| Just enough about language models | `just-enough-about-language-models/` |
| Meet Parcel, the support assistant | `meet-parcel/` |
| The anatomy of an eval | `anatomy-of-an-eval/` |
| Your first eval in ten minutes | `your-first-eval/` |
| Look at the outputs before you measure them | `look-before-you-measure/` |
| From failures to pass/fail criteria | `failures-to-criteria/` |
| Building an eval dataset | `building-the-dataset/` |
| Checks a script can make | `code-graders/` |
| When a model does the grading | `language-model-as-judge/` |
| Who checks the judge? | `judging-the-judge/` |
| Run it once, run it ten times | `run-it-more-than-once/` |
| Did it find the right article? | `retrieval-evals/` |
| Grounded or made up | `grounded-answers/` |
| Conversations, not single answers | `multi-turn/` |
| Grading what the agent did, not just what it said | `agent-actions/` |
| Trying to break it on purpose | `breaking-it-on-purpose/` |
| Moving the suite to DeepEval | `moving-to-deepeval/` |
| The same suite in promptfoo | `promptfoo-and-picking-a-tool/` (run promptfoo from its `promptfoo/` folder) |
| Evals as a release gate | `evals-as-a-gate/` |
| Evals don't stop at release | `evals-after-launch/` |
| Capstone: should we switch models? | `capstone-model-swap/` |

The course is being reorganised. These folders belong to the new Foundations lessons and the new "Meet Parcel", which will replace "Your test passed", "Just enough about language models" and "The anatomy of an eval". Each has a `SOLUTIONS.md` for the lesson's "Try it yourself" exercises:

| Lesson | Folder |
|---|---|
| Welcome to AI Evals Explained | `welcome/` |
| How a language model writes | `how-a-language-model-writes/` |
| Search, tools and agents | `search-tools-and-agents/` |
| Why your usual tests fall short | `why-usual-tests-fall-short/` |
| What an eval is | `what-an-eval-is/` |
| Kinds of checks | `kinds-of-checks/` (the similarity check needs Ollama with `nomic-embed-text`) |
| Meet Parcel (new version) | `meet-parcel/` (`SOLUTIONS.md`) |
| Your first eval (new version) | `your-first-eval/` (`SOLUTIONS.md`; the hard exercise's answer is in `solutions/`) |
| Look before you measure (new version) | `look-before-you-measure/` (`SOLUTIONS.md`; open `runs/gemma4.jsonl` on the workbench's Review page) |
| From failures to pass/fail criteria (new version) | `failures-to-criteria/` (`SOLUTIONS.md`; `runs/trials.jsonl` opens on the Conversations page) |
| Building the eval set (new version) | `building-the-dataset/` (`SOLUTIONS.md`) |
| When code does the grading (new version) | `code-graders/` (`SOLUTIONS.md`, `similarity.py` and its output `terminal/similarity.txt`; open `evals/` on the Results page) |
| When a model does the grading (new version) | `language-model-as-judge/` (`SOLUTIONS.md`; `solutions/exercises.py` makes eight Claude calls, our output is in `solutions/exercises.txt`) |
| Who checks the judge? (new version) | `judging-the-judge/` (`SOLUTIONS.md`; `corrected-pass-rate.md`; `solutions/exercises.py` makes 13 Claude calls, our output is in `solutions/exercises.txt`) |
| Run it once, run it ten times (new version) | `run-it-more-than-once/` (`SOLUTIONS.md`; on the Results page, open `runs/trials-4-to-6.jsonl` with `runs/trials-1-to-3.jsonl` as the baseline) |
| Did it find the right article? (new version) | `retrieval-evals/` (`SOLUTIONS.md`; `solutions/exercises.py` needs no model) |
| Grounded or made up? (new version) | `grounded-answers/` (`evals/completeness_check.py`; `SOLUTIONS.md`; `solutions/exercises.py` needs no model) |
| Conversations, not single answers (new version) | `multi-turn/` (`SOLUTIONS.md`; `solutions/exercises.py` needs no model; `solutions/chair_email_only.py` runs Gemma 4 locally) |
| What the agent did (new version) | `agent-actions/` (`SOLUTIONS.md`; `solutions/exercises.py` needs no model) |
| Breaking it on purpose (new version) | `breaking-it-on-purpose/` (`SOLUTIONS.md`; `solutions/exercises.py` needs no model; `solutions/attacks.py` runs Gemma 4 locally) |
| The improvement loop (new lesson) | `improvement-loop/` (`rounds.md` records every round; `run_round.py` runs one on Gemma 4 locally, about 50 minutes; `compare.py` needs no model; `SOLUTIONS.md`) |
| Moving the suite to DeepEval (new version) | `moving-to-deepeval/` (`toy/` is the tiny eval from "What an eval is" in DeepEval; `evals/test_parcel_deepeval.py` needs no model; saved outputs in `terminal/`; `SOLUTIONS.md`, where the medium and hard exercises make 5 and 12 Claude calls) |
| The same suite in promptfoo (new version) | `promptfoo-and-picking-a-tool/` (`toy/` is the tiny eval from "What an eval is" in promptfoo, no model; in `promptfoo/`, `compareconfig.yaml` compares prompt v2 with round 3 (66 Gemma conversations, 66 Claude calls; `run_compare.sh`), `combine.py` needs no model; saved outputs in `terminal/`; `SOLUTIONS.md`, where the medium exercise runs only Gemma and the hard one makes 4 Claude calls) |
| Evals as a release gate (new version) | The gate is in the repository's root: `release/` and `.github/workflows/release-gate.yml` (pull request #1). `evals-as-a-gate/SOLUTIONS.md` and `solutions/` hold the exercises; none calls a model. Pull request #2 shows the gate on round 3. |
| Evals don't stop at release (new version) | `evals-after-launch/`: the 150 simulated live conversations (`runs/live.jsonl`), `live_checks.py`, `sample.py`, `drift.py`, `feedback.py`, and `gate_with_new_grader.py`, which runs the release gate with the incident's grader on round 3's run (`runs/round-3-candidate.jsonl`, from pull request #2). `SOLUTIONS.md` and `solutions/` hold the exercises; only the hard one calls a model. |
| Capstone: should we switch models? (new version) | `capstone-model-swap/`: the saved Gemma and Haiku runs (`evals/runs/`), `evals/compare.py`, the live runs on both models (`live/`), `gate_haiku.py`, which runs the release gate on main with Haiku as the proposed model, and the 6 December runs with round 3's prompt on both models (`evals/runs/gemma_round3_t1-3.jsonl`, `evals/runs/haiku_round3_t1-3.jsonl`, made with `evals/run_haiku_round3.py`, which needs an OpenRouter key). `SOLUTIONS.md` and `solutions/` hold the exercises; none calls a model. |

Some things to know:

- **Each lesson has its own copy of `graders.py` and `cases.json`,** as they stood in that lesson. Graders got fixes as the course went on, so a later lesson's copy can grade a few trials differently. The newest copy is in `capstone-model-swap/evals/`.
- **The judge scripts call Claude** through the Claude Code command line (`claude -p`) and count against your Claude plan. They don't ask for confirmation, so read a script before you run it on a whole set.
- **The capstone's Haiku runs used Parcel's `api` backend through OpenRouter.** To rerun them, set `OPENROUTER_API_KEY` (see `capstone-model-swap/evals/openrouter_env.py`), or set `ANTHROPIC_API_KEY` and `PARCEL_MODEL=claude-haiku-5-5` to call Anthropic directly.
- **Commit IDs in the recordings** (`parcel_commit`) are from before Parcel's history was rewritten on 26 November 2026, so some don't exist any more. The code they ran is unchanged: `a1a9440` is now `8a8ee1c`, `3c6f95e` is now `8fb7131`, `17e3350` is now `b8c3f4b`, `e42e346` is now `d6c45fe`.
- These scripts are teaching material, written to be read. They aren't part of Parcel's test suite or lint checks.
