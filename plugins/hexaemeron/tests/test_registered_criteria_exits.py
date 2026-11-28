"""Exercise run-exit after the runbook admits a pinned runner."""

from argparse import Namespace
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

try:
    from .hexctl_harness import hexctl_module
    from .test_gate_deferred_binding import (
        RUNNER, RUNNER_PROGRAM, STEP_ONE_EXIT, criteria_fence, runbook_text,
    )
except ImportError:
    from hexctl_harness import hexctl_module
    from test_gate_deferred_binding import (
        RUNNER, RUNNER_PROGRAM, STEP_ONE_EXIT, criteria_fence, runbook_text,
    )


class RegisteredExitGuardTests(unittest.TestCase):
    def test_pinned_command_admission(self):
        controller = hexctl_module()
        adapter = controller.criteria_execution_module()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            metadata = root / '.hexaemeron'
            metadata.mkdir()
            program = RUNNER_PROGRAM + '''
if __name__ == "__main__":
    print(build_parser().parse_args().pattern)
'''
            runner = root / RUNNER
            runner.parent.mkdir()
            runner.write_bytes(program.encode())
            digest = hashlib.sha256(runner.read_bytes()).hexdigest()
            study = criteria_fence(step=1, command=STEP_ONE_EXIT).encode()
            runbook = runbook_text((f'{RUNNER} | build_parser | {digest}',)).encode()

            # Build a fresh controller ledger in process. Elenchus forbids a Git
            # subprocess before the parent reaches the command-admission refusal.
            state = {
                'version': 1, 'phase': 'study', 'steps': [], 'current_step': None,
                'config': controller.DEFAULT_CONFIG, 'receipts': {},
                'contracts': {
                    'design_evidence': controller.DESIGN_EVIDENCE_SCHEMA,
                    'gate_commands': 'protasis-gate-commands/v1',
                    'success_criteria': controller.SUCCESS_CRITERIA_CONTRACT,
                },
            }
            controller.commit(root, state, 'init', {'contracts': state['contracts']})
            for name, data in (('study', study), ('runbook', runbook)):
                path = metadata / (name + '.md')
                path.write_bytes(data)
                receipt = {
                    'artifact': str(path.relative_to(root)),
                    'sha256': hashlib.sha256(data).hexdigest(),
                }
                if name == 'runbook':
                    receipt['gate_commands'] = controller.capture_gate_commands(root, state, data)
                    receipt['success_criteria'] = controller.capture_success_criteria(
                        root, state, study, runbook,
                    )
                    state.update(phase='steps', current_step=1, steps=[
                        {'n': 1, 'phase': 'implement', 'receipts': {}, 'audit': {'rounds': []}},
                        {'n': 2, 'phase': 'pending', 'receipts': {}, 'audit': {'rounds': []}},
                    ])
                else:
                    state['phase'] = 'runbook'
                state['receipts'][name] = receipt
                controller.commit(root, state, 'done:' + name, receipt)

            admitted = controller.success_criteria_admission(state)
            invocation, = admitted['join']['criteria'][0]['exit']['source']['invocations']
            if invocation['result'] != 'interface-valid' or invocation['cli']['sha256'] != digest:
                raise RuntimeError('fixture did not admit the pinned CLI')

            # Only the Git source observation is supplied by this fixture.
            # Admission, process creation, child output and receipt writes are real.
            fixture_snapshot = {
                'root': str(root), 'commit': '1' * 40, 'tree': '2' * 40,
                'status': 'clean', 'signed': True,
            }
            output, errors = io.StringIO(), io.StringIO()
            with (
                patch.object(controller, 'criteria_execution_module', return_value=adapter),
                patch.object(adapter, 'source_snapshot', return_value=fixture_snapshot),
                redirect_stdout(output), redirect_stderr(errors),
            ):
                try:
                    controller.cmd_run_exit(Namespace(dir=str(root), criterion='runner-exit'))
                except SystemExit as exc:
                    reason = errors.getvalue().strip()
                    admission_error = exc.__context__
                    if (
                        exc.code == 1
                        and reason == 'hexctl: error: run-exit refused: command-admission'
                        and str(getattr(admission_error, '__cause__', None)) == 'unregistered-cli'
                    ):
                        self.fail(f'pinned runner admitted by the runbook: {reason}')
                    raise RuntimeError(f'unexpected run-exit refusal: {reason}') from exc

            result = json.loads(output.getvalue())
            outcome, = result['outcomes']
            self.assertEqual(outcome['returncode'], 0)
            expected_output = b'test_core.py\n'
            self.assertEqual(outcome['stdout']['bytes'], len(expected_output))
            self.assertEqual(outcome['stdout']['sha256'], hashlib.sha256(expected_output).hexdigest())
            self.assertEqual(result['status'], 'settled')
            observed, = result['invocations']
            self.assertEqual(observed['original_argv'], invocation['argv'])
            self.assertEqual(observed['cli'], invocation['cli'])
            recorded = controller.success_criteria_admission(controller.load_state(root))
            self.assertEqual(recorded['attempts'], [result])
            entry = controller._intact_ledger_entries(root, 'pinned exit')[-1]
            self.assertEqual((entry['event'], entry['data']), ('run-exit', {'attempt': result}))
