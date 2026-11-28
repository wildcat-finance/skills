# Registered success-criterion exits

Assuming, unless corrected, the consuming Step runs on its committed, signed branch tip. A fixed registration names one file and parser builder. A deferred registration gains execution authority only after Step 1's verified push. The caller has authority to repair Fiat in Skills. A separate consumer run supplied the pinned-runner example.

## 1. Problem statement

A developer can receipt a runbook that registers a Python runner and then find that its declared success criterion can never settle. Runbook capture passes the registrations to the gate. At launch, `criteria_execution.execute` asks the gate to validate the same command without its local registrations and masks the refusal as `command-admission`. A successful prototype must launch the exact admitted runner, append one observed result and replay it through `verify` and `done implement`.

Demonstrate this on a pinned runner and a Step 2 runner whose admission predates Step 1's binding. A committed change to the runner must return `registered-source-drift`. An unregistered script must return `unregistered-cli`. Check the child effect and state and ledger bytes around each refusal. On the fixed incumbent and fresh-run fixtures, inspect the actual Exit argv, CLI digest, signed source identity, observed result, attempt count and historical join. Read back the original attempt in a new controller process with no second child launch.

This run uses the built-in Hexaemeron suite as its Exit. The fixed controller exercised in the suite is the checked-in successor, using disposable Git targets and the repository's offline delivery fixtures.

```success-criteria
{"schema":"protasis-success-criteria/v1","criteria":[{"id":"registered-runner-exits","claim":"The Hexaemeron suite passes with native pinned and Step 1-bound criterion execution, refusal and replay guards.","step":1,"command":"python3 plugins/hexaemeron/tests/run_tests.py --jobs 4"}]}
```

## 2. Prior art

The last two merged changes to `criteria_execution.py` were #2056 and #1975. #2056 adds the run's starting-commit module bindings. #1975 binds a deferred runner at the verified Step 1 push and filed the execution gap as #1967. The open work directly relevant here is `criteria-exit-local-registration`. Later controller work on #2073 preserves relocated checkpoint attempts and their interpreter provenance. Keep that behaviour when updating the reviewed execution-adapter digest. [PR 2056](https://github.com/wildcat-finance/skills/pull/2056) · [PR 1975](https://github.com/wildcat-finance/skills/pull/1975) · [PR 2073](https://github.com/wildcat-finance/skills/pull/2073)

The other named carryovers retain their original dispositions. #1968 covers adapter replay and the released 1.6.72 gap, #1969 checkpoint relocation, #1970 interrupted push recovery, #1971 manifest headroom, #1972 harness report writes, and #2054 unlisted base adapters and `run-exit`'s base-adapter handling. Applying an earlier fix to run #1872, Node suites, imported helper pinning and demonstration diagnostics had separate scopes. None requires changing the executable registry for this repair. The two PR bodies preserve all other source diagnostics, test observations and disposition reasons verbatim. [PR 1975 carryovers](https://github.com/wildcat-finance/skills/pull/1975) · [PR 2056 carryovers](https://github.com/wildcat-finance/skills/pull/2056)

The operator observed the same pinned case in an existing consumer run with zero prior attempts. The public source of the deferred case is #1944's Step 2 round 1. The Python standard library's `argparse` and `subprocess` provide, respectively, declaration parsing and the direct argv launch used in the fixture. [Skills issue 1967](https://github.com/wildcat-finance/skills/issues/1967) · [Python subprocess](https://docs.python.org/3.14/library/subprocess.html)

The whole-tree `audit_synopsis.py --check .` passed. The audit views listed below were read from the base. Their source headers retain each round's ids, dispositions, coverage, exclusions, Elenchus verdict and unpursued leads. Legacy missing fields stay unknown. Scope covers the shared controller and plugin records, the initial success-criteria implementation, Step 1 binding and starting-commit admissions. #1944 records the local-runner refusal as a lead. The other records supply existing guard and replay requirements.

- `audit/AUDIT.md`. [Verified synopsis](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/audit/AUDIT_SYNOPSIS.md)
- `plugins/hexaemeron/audit/AUDIT.md`. [Verified synopsis](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/plugins/hexaemeron/audit/AUDIT_SYNOPSIS.md)
- `audit/rounds/fiat-1273-settle-declared-study-criteria-with-recorde.md`. [Verified synopsis](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/audit/rounds/fiat-1273-settle-declared-study-criteria-with-recorde.synopsis.md)
- `audit/rounds/fiat-1944-gate-commands-for-a-repository-with-no-runn.md`. [Verified synopsis](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/audit/rounds/fiat-1944-gate-commands-for-a-repository-with-no-runn.synopsis.md)
- `audit/rounds/fiat-2042-let-supersede-commit-admit-a-run-initialise.md`. [Verified synopsis](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/audit/rounds/fiat-2042-let-supersede-commit-admit-a-run-initialise.synopsis.md)

## 3. Constraints and non-goals

Start from `main` at `6b6406ecd922c4127bc688e0b5122bbe395be0eb`, Python 3.14.6 and Hexaemeron 1.6.108. Use the existing parser, source-digest and starting-commit checks. The child retains the current environment, argv, stream and time limits and signed-source checks. A user can retry a failed observation as a fresh attempt. Verification reads existing observations.

Keep the fix within Fiat. Its governed generation advances relative to the integration base, and its held frontier stays fixed. Bump the Hexaemeron package with the repository release tool, refresh affected portable copies and regenerate the census. Protasis already supplies phase-aware validation through its public gate. Changing its admission semantics would require a separate decision. The global registry, the consumer's source and receipts, inherited helper modules, and the existing platform signing policy fall outside this delivery.

## 4. Design options

**Receipt projection.** Replay admission in the historical phase in which it was captured. For launch, obtain the exact receipted runbook and effective interfaces at the current ledger position, including amendments and any Step 1 push binding. Use the gate to validate these bytes and obtain the consuming Exit's resolved invocations. Check command, step, offset, argv, invocation order and file identity before spawning. A result of `interface-deferred` has no executable CLI digest and refuses. Preserve the old join, the original descriptors, and the observed bound CLI as separate evidence.

A historical `interface-valid` descriptor keeps its exact execution and replay comparisons. Where the original descriptor was deferred, justify the observed CLI with the exact matching command in the admitted Step 1 binding, before the attempt's ledger position. The attested path, argv, builder-derived declarations and source hash must agree. Reconstruct the same relation from the ledger prefix for subsequent live, terminal and checkpoint replay. Refuse absent, late, unrelated, altered or self-attested bindings. Distinguish the distribution adapter from any capsule adapter already pinned for historical relocation.

**Post-binding amendment.** After push, append a concrete-digest interface and capture an `interface-valid` join before launch. It reuses the ordinary exact replay comparison, at the cost of a new runbook and criteria version for every pre-binding admission.

Each candidate was measured on the same disposable two-runner configurations with the starting-tree gate, its receipt-phase decoder and a real benign subprocess. The two positive launches each printed `checked`; both source refusals matched their named cause, replay left the unbound baseline intact and rejected an altered CLI digest. Receipt projection required zero extra amendments and zero runbook bytes. The amendment required one and 197 bytes. The design checker selected `receipt-projection` as the sole non-dominated candidate. These are fixture observations. Native settlement under the successor is due at integration.

Use one implementation step. Retain the recorded parent guard before product edits. Update the executor, controller, existing release tests and governed release surfaces, then run the four real controller fixture tests in the conformance resolver. Preserve the study, runbook, resolver and design evidence together in the project documentation for this change. The runbook's Exit must match section 1 verbatim.

## 5. Risk register seed

```risk-register
registration-source | runbook amendments and current sources | effective pinned and bound runners revalidate exact bytes, unknown paths and changed sources refuse before launch
binding-order | the attempt's ledger prefix and historical descriptor | before-push, later-only, unrelated and altered bindings refuse, and unbound Step 1 cannot launch itself
observed-result | signed consuming branch and child | check exact argv, file digest, interpreter, output, settlement and one appended attempt
replay-custody | original admissions, result versions and checkpoints | old and new records replay without executing, rewriting or accepting substitute source identity
refusal-atomicity | controller state and ledger | compare bytes and absence of child output across admission and execution refusal
```

```known-failure-inventory
{
  "schema": "protasis-known-failure-inventory/v1",
  "source_views": [
    {"id": "shared", "path": "audit/AUDIT_SYNOPSIS.md", "source_sha256": "d0be89aa23e8db7979ac29ff1613e31d59a1ee78d07131147d50eb6268e01d9d", "view_sha256": "82dc1d43e0fa9ee7a4cd7044aadeeb4049a1980e57943486809bc1d14533d0ee"},
    {"id": "hexaemeron", "path": "plugins/hexaemeron/audit/AUDIT_SYNOPSIS.md", "source_sha256": "8acff29ed567c97902941a85d72e41171c10850de6aa898b5d50564248eac28f", "view_sha256": "2e919d920cd952a837bee6069251b710a9543df37514d7248a996d61766138cd"},
    {"id": "criteria", "path": "audit/rounds/fiat-1273-settle-declared-study-criteria-with-recorde.synopsis.md", "source_sha256": "4b85fe8e635ec76efc70a07d8a4929bc74dee5f98e09e205697ecf24be84cf3b", "view_sha256": "5a728f4578e2241a61dcce3376999657a895972c50cc693cec4a2bb951e62d9c"},
    {"id": "deferred", "path": "audit/rounds/fiat-1944-gate-commands-for-a-repository-with-no-runn.synopsis.md", "source_sha256": "7ea24e7366295b19d58c4ef3d163aed7c867b1c8b01641564eea363190ef76b7", "view_sha256": "9fd7b775b70b9889ade718e531429d03717965f9a2e758adde1e4ad6d88e22ad"},
    {"id": "starting", "path": "audit/rounds/fiat-2042-let-supersede-commit-admit-a-run-initialise.synopsis.md", "source_sha256": "f2952a42b0dc3f389ef0cb1a109fca34ccc69e2d3ee010af0fd551bdd9b6531b", "view_sha256": "f80a8343d7f4574af2546f1e5b955258c505c36dd8d880f39c4df89f0ba0386f"}
  ],
  "findings": [
    {
      "id": "kf-1967-registered-exit",
      "source_ref": "deferred:Step 2 round 1 Leads not pursued, authoritative line 80; local runner refused unregistered-cli",
      "failure": "Run-exit refuses an Exit using a valid local command-interface registration after the runbook admits it.",
      "guard_paths": [
        "plugins/hexaemeron/tests/emit_registered_exit_guard.py",
        "plugins/hexaemeron/tests/test_registered_criteria_exits.py"
      ],
      "test_command": "python3 plugins/hexaemeron/tests/emit_registered_exit_guard.py --case kf-1967-registered-exit --report {report}",
      "report_format": "unittest-json-v1",
      "report_file": ".elenchus/registered-criteria-exit.json",
      "expected_guard_verdict": "guarded",
      "green_command": "python3 plugins/hexaemeron/tests/emit_registered_exit_guard.py --case kf-1967-registered-exit --report .elenchus/registered-criteria-exit-green.json",
      "consuming_step": 1
    }
  ],
  "no_known_findings": null
}
```

## 6. Glossary seeds

A **registration** names a runner path, its parser builder and a digest or `step:1`. An **admission** joins a study criterion to an effective runbook Exit. A **binding** is the Step 1 push receipt for an introduced runner. An **attempt** records what the child actually did. **Replay** validates that observation against its own historical sources.

## 7. Sources

The baseline call graph is in `criteria_execution.py`, `hexctl.py` and `gate_commands.py`. `test_gate_deferred_binding.py` already drives the historical admission through push, amendment and refusal. Its two baseline cases, `Criteria.test_run_exit` and `Criteria.test_admission_phase`, both passed against the starting controller. [Executor](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/plugins/hexaemeron/skills/fiat/scripts/criteria_execution.py#L507) · [Controller](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/plugins/hexaemeron/skills/fiat/scripts/hexctl.py#L15615) · [Gate](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/plugins/hexaemeron/skills/protasis/scripts/gate_commands.py#L749) · [Deferred tests](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/plugins/hexaemeron/tests/test_gate_deferred_binding.py#L977)

The measured commands are in the twelve reports named by `.hexaemeron/design-evidence.json`. The selected pending conformance command is `python3 .hexaemeron/measure-1967.py receipt-projection controller-lifecycle .hexaemeron/reports/receipt-projection-controller-lifecycle.json`. The four native controller tests it requires are `test_pinned_exit_receipt`, `test_bound_exit_replays_before_amendment`, `test_drift_and_unknown_do_not_launch` and `test_replay_rejects_wrong_or_late_binding` under `plugins.hexaemeron.tests.test_registered_criteria_exits.RegisteredExitTests`. The exact design checks compare arguments, digests and receipt state. A fixture using fake delivery tools establishes no live hosting or signature-service result.

## 8. Signals, and the questions behind them

Which registered runner did the criterion execute? Read the attempt's criterion id, step, original and resolved argv, CLI source digest, source commit and outcome. Which check refused before launch? Preserve `registered-source-drift` or `unregistered-cli` in stderr. Did verification launch another child? The fixture counts child effects across a fresh verify and confirms that the original attempt bytes survive. Step 1 uses existing controller diagnostics, with no new telemetry service. [Ephoros](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/plugins/hexaemeron/skills/ephoros/SKILL.md)

## 9. Boundaries, per capability

Receipt bytes supply authority for the declaration and binding. The mutable working tree supplies the bytes to check. Paths retain the gate's no-follow reads, bounds, parser-builder restrictions and canonical argv handling. The runbook, a present file, an attempted result and a later receipt cannot independently approve an earlier launch. Keep the existing check after execution for source changes. [Phylax](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/plugins/hexaemeron/skills/phylax/SKILL.md)

## 10. The budget, or its absence

The comparative measures are appended receipt steps and runbook bytes. Re-run `.hexaemeron/measure-1967.py` with the exact command in each report. There is no latency target in #1967. Command, source, attempt, output and duration limits remain those of the controller. Parse or validate the effective Exit once per attempt and use the ordered invocation list for finite command expansion. [Metron](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/plugins/hexaemeron/skills/metron/SKILL.md)

## 11. The fail-closed posture

Retain the pinned runner parent failure as an assertion expecting a real successful receipt. A loader or environment error cannot demonstrate the defect. Compare unchanged state and ledger and zero child effect for invalid sources. Require a native deferred admission followed by a verified binding and a settled attempt without an intervening amendment. Revalidate on restart, at the implementation receipt and at checkpoint replay. An old admission with zero attempts stays eligible for its first observed attempt. A historical built-in attempt keeps its exact bytes. [Elenchus](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/plugins/hexaemeron/skills/elenchus/SKILL.md)

## 12. Decisions and their homes

Fiat owns the decision that an originally deferred Exit may consume its earlier verified push binding. Record the accepted scope in its generation history and execution contract. The study and runbook carry the fixture observations and the named conformance command. No separate admission schema is needed if the controller can reconstruct the pre-attempt authority from the original push receipt. [Hypomnema](https://github.com/wildcat-finance/skills/blob/6b6406ecd922c4127bc688e0b5122bbe395be0eb/plugins/hexaemeron/skills/hypomnema/SKILL.md)

```design-bridge
schema | hypomnema-design-bridge/v1
decision | receipt-projection
record | plugins/hexaemeron/skills/fiat/EVOLUTION.md
```
