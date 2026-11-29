# Execute registered success criteria

The study at `.hexaemeron/study.md` has SHA-256 `76729ffbbff9ce2573e71c01f06e87bb3370db778d0fa40a0f26945bcf0bac4f`. The starting commit is `6b6406ecd922c4127bc688e0b5122bbe395be0eb`. Use the pinned Python release, current Elenchus evidence format and existing test tools.

```design-lock
schema | protasis-design-evidence/v1
sha256 | 41c141e7327f18dfae08da2e71355d2e248bb4821f947a03ba02eb3bc102554d
candidate | receipt-projection
```

```version-relations
fiat | plugins/hexaemeron/skills/fiat/EVOLUTION.md | next-generation-after-integration-base
```

## Step 1: Execute and replay registered runner exits

**Goal.** Allow a pinned or subsequently bound runner to execute its admitted success criterion and leave an attempt that a new controller process can verify.

**Entry.** Start at the signed-guard workflow for the study’s known failure. Construct the exact Step branch at the native parent and retain an assertion failure demonstrating a pinned local runner whose Exit the baseline controller refuses. The guard driver must execute the actual named unittest, propagate its status and count failures, errors and skips from its results. Use the native detached-parent runner and signed guard receipt before editing the controller.

Known-failure assignment: `kf-1967-registered-exit` -> Step 1

**Exit.** Implement the receipt-projection design and pass `python3 plugins/hexaemeron/tests/run_tests.py --jobs 4`. Exercise the successor controller against both a pinned runner and a runner introduced in Step 1 and bound by the verified push. Verify its actual child output, source, arguments and recorded disposition. Redo verification from the original receipts, using only evidence already present for that attempt. Preserve replay of pre-existing, amended and relocated histories, built-in test commands and legacy records. Re-run the retained parent case on the fixed version and require its assertions to pass. The integration resolver specified in the study must run the four named successor tests and produce the selected conformance report. Publish the versioned Hexaemeron package with its suite and portable source checks.

**Files.** Change `plugins/hexaemeron/skills/fiat/scripts/criteria_execution.py` and `plugins/hexaemeron/skills/fiat/scripts/hexctl.py`, reusing the existing phase-aware Protasis gate. Add `plugins/hexaemeron/tests/emit_registered_exit_guard.py` and `plugins/hexaemeron/tests/test_registered_criteria_exits.py`. Extend the existing criteria and checkpoint tests where needed. Update the Fiat instructions, execution documentation and generation record, package manifests and indexes. Keep the fixed frontier in the governed ledger. Place copies of the receipted study, runbook, design record, measurement script and selection reports under `docs/registered-criteria-exits/`. Regenerate affected source boundaries, inventories and portable distribution records from their owners.

**Tests.** Check committed source drift, unknown scripts, and pre-binding deferral before child launch. Check one real child process and a valid result per successful attempt, including the deferred admission whose historical descriptor predates the binding. Check the signed source and CLI digest, no second launch during replay, wrong or late binding, old attempts and a restored checkpoint. Use exact refusal causes and compare state and ledger bytes for refused inputs. Include `test_pinned_exit_receipt`, `test_bound_exit_replays_before_amendment`, `test_drift_and_unknown_do_not_launch` and `test_replay_rejects_wrong_or_late_binding` on `RegisteredExitTests`. Record the independently observed signed consumer restart separately after publishing the fix. Elenchus command: `python3 plugins/hexaemeron/tests/run_tests.py --jobs 4 --elenchus-report {report}`; format: `unittest-json-v1`; report file: `.hexaemeron/elenchus-step-1.json`.

**Disciplines.** Phylax keeps the existing source, parser and child execution limits and refuses any mismatch with registered or bound bytes. Ephoros preserves refusal reasons, child status and stdout/stderr evidence for each attempt. Metron compares the selected construction with the measured amendment requirement and retains existing execution budgets. Elenchus establishes the parent assertion failure and verifies the corrected case. Hypomnema records the decision and recovery in the existing Fiat execution contract.
