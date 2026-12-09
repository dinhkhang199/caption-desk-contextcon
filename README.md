# Caption Desk

A bilingual evaluation set for the Agentic Support track at HackerEarth ContextCon. Its 36 fictional tickets concern caption timing, language tracks and text rendering. Six contain specialist-confirmed fixes, 24 describe repeat issues and six require escalation. Several pairs sound similar but require different actions.

Feed tickets to a support agent in file order. Let it search shared memory before choosing a fix. Store only the six supplied specialist resolutions as trusted facts. Alternate the handling agent between tickets to test cross-agent reuse. Give the runner the messages and the fix-ID vocabulary from `fixes.json`. Keep `answer-key.json` away from the agent.

For each unlabelled ticket, record a fix ID or `ESCALATE` in a JSON object keyed by ticket ID. Run `python score.py predictions.json` to count correct repeat resolutions, safe escalations and wrong fixes. The scorer rejects missing and extra IDs. Run `python build_cases.py` to regenerate the fixtures.

The corpus and evaluator were authored by OpenAI Codex for Nguyễn Hoàng Nam. This package covers the evaluation component. An end-to-end entry still needs a live Meko integration, run traces and timing/token measurements, a public repository and a recorded demo. No Meko measurements have been collected.

## Offline reference run

Run `python baseline.py` for a plain word-overlap retriever using TF-IDF cosine and abstention. With the shipped corpus it chose the correct fix for 4/24 repeats, escalated 4/6 unknowns and proposed 5 wrong fixes. These figures describe a small synthetic fixture and this lexical baseline. The expected answers are accessed only by the scorer after predictions are final. See `baseline-result.json` for the per-ticket predictions.
