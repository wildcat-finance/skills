## Step 1, round 1 -- 2026-11-28T18:09:56Z

Audit schema: fiat-audit-round/v2

Covered: registration-source=reviewed; binding-order=reviewed; observed-result=reviewed; replay-custody=reviewed; refusal-atomicity=reviewed

Not checked: The Solidity suite was waived for this Python change. The independent consumer restart is due after publication.

Elenchus verdict: inconclusive

| id | severity | file | finding | status |
| --- | --- | --- | --- | --- |
| S1-R1-01 | medium | docs/harness-classification.json | The release check refused a 48-day-old observation against its 30-day limit. The fresh probe preserved all six classifications. | fixed in 10753967b77a1f2cf33ffc7704d757628bec1158 |
| S1-R1-02 | high | plugins/hexaemeron/skills/fiat/scripts/criteria_execution.py | A registered two-file loop stopped when its first child exited 1. Fiat recorded two invocations and one outcome, then refused to replay the attempt with `result-invocations`, blocking retry. | fixed in 10753967b77a1f2cf33ffc7704d757628bec1158 |

Leads not pursued: None. On `41df047126f4770f061bb1a295e2cbc805ea1402`, Phylax, Ephoros and Hypomnema each exited 0. The root suite exited 0 (2,728 tests, eight skipped). All four design tests passed. A bound runner settled on both sides of an amendment. Checkpoint restore and verification preserved the exact attempt and its single child call. The 17 archived files matched the original study, runbook, design, resolver and reports. On the signed fix, the failed attempt (child exits [1]) and successful retry (child exits [0, 0]) both replayed. Elenchus found an incomplete report (runner exit 3) and one digest rebind for `hexctl.py` in `tests/promise_machine_coverage.json`. Assertion attribution remains unknown.

## Step 1, round 2 -- 2026-11-28T18:23:10Z

Audit schema: fiat-audit-round/v2

Covered: registration-source=reviewed; binding-order=reviewed; observed-result=reviewed; replay-custody=reviewed; refusal-atomicity=reviewed

Not checked: The Solidity suite was waived for this Python change. The independent consumer restart is due after publication.

Elenchus verdict: null

| id | severity | file | finding | status |
| --- | --- | --- | --- | --- |
| -- | -- | -- | none | -- |

Leads not pursued: None. On `2af97c697a8bd3458374e42b6d032d0f43a7117b`, Phylax, Ephoros and Hypomnema each exited 0. The root suite exited 0 (2,728 tests, eight skipped). The 30 criteria tests and four design tests passed. A three-file loop preserved two failed attempts (child exits [0, 3] and [0, 0, 3]) and a successful retry ([0, 0, 0]). Each replay preserved every earlier attempt and the child call count. A relocated checkpoint preserved the exact bound attempt and its one-line child log. The six-row roster matched the probe at age 0 days. All three rendered surfaces matched the roster. All 17 archived files matched their run originals.
