# Caption Desk · Offline routing experiment

This package includes the original English and Vietnamese support tickets and a second router. The new router looks for diagnostic evidence and defers ambiguous cases. A specialist must have supplied the matching instruction earlier. Two simulated workers take turns. Only the six specialist records enter their shared memory. No customer messages are sent anywhere.

## Reproduce with Python 3.10 or newer

    python -m unittest discover -v
    python baseline.py
    python triage.py predictions
    python score.py predictions/decisions.json
    python compare.py evaluation

Use fresh output folders. The router reads only tickets.json and fixes.json. The comparison writes every prediction before invoking the scorer. The trace records which specialist example supports each active decision.

| Method | Repeat fixes | Unknown cases deferred | Wrong fixes | Repeat cases deferred |
| --- | ---: | ---: | ---: | ---: |
| Word overlap | 4/24 | 4/6 | 5 | 17 |
| Symptom rules | 11/24 | 6/6 | 0 | 13 |

The original ticket order has a confound. All 11 supported decisions happen to cite an example seen by the same worker. Removing shared memory leaves those results unchanged. A second control swaps the worker assignment after the six examples, keeping the questions in order. Now the same 11 decisions need the other worker's records. Workers limited to their own records defer all 24 repeats in this control. The shared router still has both sets. This is a deterministic simulation of record access, with no measurement of service performance.

OpenAI Codex designed the rules with knowledge of the six specialist solutions and a preview of the start of the fixture. The two results measure the same small development set. No independent estimate of accuracy, Meko integration, or competition entry is claimed. A new dataset should test negation, regional variants, mixed symptoms and contradictory reports before deployment.

## Evaluation setup


A bilingual evaluation set for the Agentic Support track at HackerEarth ContextCon. Its 36 fictional tickets concern caption timing, language tracks and text rendering. Six contain specialist-confirmed fixes, 24 describe repeat issues and six require escalation. Several pairs sound similar but require different actions.

Feed tickets to a support agent in file order. Let it search shared memory before choosing a fix. Store only the six supplied specialist resolutions as trusted facts. Alternate the handling agent between tickets to test cross-agent reuse. Give the runner the messages and the fix-ID vocabulary from `fixes.json`. Keep `answer-key.json` away from the agent.

For each unlabelled ticket, record a fix ID or `ESCALATE` in a JSON object keyed by ticket ID. Run `python score.py predictions.json` to count correct repeat resolutions, safe escalations and wrong fixes. The scorer rejects missing and extra IDs. Run `python build_cases.py` to regenerate the fixtures.

OpenAI Codex prepared the corpus, evaluator and routing tests for @dinhkhang199. This package covers the evaluation component. An end-to-end entry still needs a live Meko integration, run traces and timing/token measurements, an updated public repository and a recorded demo. No Meko measurements have been collected.

## Word overlap reference

Run `python baseline.py` for a plain word-overlap retriever using TF-IDF cosine and abstention. With the shipped corpus it chose the correct fix for 4/24 repeats, escalated 4/6 unknowns and proposed 5 wrong fixes. These figures describe a small synthetic fixture and this lexical baseline. The expected answers are accessed only by the scorer after predictions are final. See `baseline-result.json` for the per-ticket predictions.

## Input checks

This offline revision of the evaluator was prepared and tested by OpenAI Codex. The original fixtures and lexical baseline are unchanged. Predictions must be a UTF-8 JSON object with one decision for each of the 30 unlabelled IDs. Use the plain predictions object inside baseline-result.json as a format example. Duplicate IDs, including escaped duplicates and identical repeated decisions, abort the run. A missing decision must be expressed explicitly as ESCALATE. The validator checks fixture IDs and consistency of the six labelled examples before scoring.

Run the checks with Python 3.10 or newer.

    python test_score.py -v
    python baseline.py
    python score.py example-predictions.json

A correct repeat is a matching diagnosis. A correct escalation is a deferred unknown case. A wrong fix is an incorrect active decision on either type of case. Deferral on a repeat gives no credit and does not count as a wrong fix. The perfect-response test exercises the evaluator with the answer key. Only the baseline output measures retrieval. No live Meko run or competition submission is represented here.
