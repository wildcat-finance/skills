"""Exercise run-exit after the runbook admits a pinned runner."""

from argparse import Namespace
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

try:
    from .hexctl_harness import hexctl_module
    from .test_gate_deferred_binding import (
        DeferredBindingCase, RUNNER, RUNNER_PROGRAM, STEP_ONE_EXIT, criteria_fence, runbook_text,
    )
except ImportError:
    from hexctl_harness import hexctl_module
    from test_gate_deferred_binding import (
        DeferredBindingCase, RUNNER, RUNNER_PROGRAM, STEP_ONE_EXIT, criteria_fence, runbook_text,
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


class RegisteredExitTests(DeferredBindingCase):
    program = RUNNER_PROGRAM + '''
if __name__ == "__main__":
    from pathlib import Path
    argument = build_parser().parse_args().pattern
    with Path(".hexaemeron/observed-calls").open("a") as log:
        log.write(argument + "\\n")
    print(argument)
'''

    def sign_tip(self):
        # The child invokes native Git with -C and verifies the actual signature.
        # Give this disposable repository its own short-lived SSH signing key.
        key = Path(self.tmp.name, 'criteria-ssh-key')
        if not key.exists():
            subprocess.run(['ssh-keygen', '-q', '-t', 'ed25519', '-N', '', '-f', str(key)],
                           stdin=subprocess.DEVNULL, check=True, timeout=30)
            signers = key.with_suffix('.allowed')
            signers.write_text('fixture@example.invalid ' + key.with_suffix('.pub').read_text())
            self.git('config', 'gpg.format', 'ssh')
            self.git('config', 'user.signingkey', str(key))
            self.git('config', 'gpg.ssh.allowedSignersFile', str(signers))
        self.git('commit', '-q', '-S', '--allow-empty', '-m', 'Sign the criterion fixture')
        self.git('verify-commit', 'HEAD')
        self.fake_refs[self.git('branch', '--show-current').stdout.strip()] = self.head()

    def start_pinned(self, command=STEP_ONE_EXIT):
        digest = hashlib.sha256(self.program.encode()).hexdigest()
        def install():
            self.write(RUNNER, self.program)
            self.git('add', RUNNER)
            self.git('commit', '-qm', 'Add the pinned test runner')
        self.start(rows=(f'{RUNNER} | build_parser | {digest}',),
                   criteria=criteria_fence(1, command), before_runbook=install, first_exit=command)
        self.git('checkout', '-q', self.step_branch(1))
        self.sign_tip()

    def start_bound(self):
        self.start(criteria=True)
        self.create_runner(self.program)
        self.implement_step_one()
        self.audit_step_one()
        self.push()
        self.git('checkout', '-q', '-B', self.step_branch(2), self.head())
        self.sign_tip()

    def observe(self, argument):
        before = self.state()['receipts']['runbook']['success_criteria']['join']
        result = json.loads(self.run_ctl('run-exit', '--criterion', 'runner-exit').stdout)
        expected = (argument + '\n').encode()
        self.assertTrue(result['settled'])
        self.assertEqual(result['source_before']['commit'], self.head())
        self.assertTrue(result['source_before']['signed'])
        self.assertEqual(result['outcomes'][0]['stdout']['sha256'], hashlib.sha256(expected).hexdigest())
        self.assertEqual(result['invocations'][0]['cli']['sha256'], hashlib.sha256(self.program.encode()).hexdigest())
        self.run_ctl('verify')
        stored = self.state()['receipts']['runbook']['success_criteria']
        self.assertEqual(stored['attempts'], [result])
        self.assertEqual(stored['join'], before)
        self.assertEqual(Path(self.target, '.hexaemeron/observed-calls').read_bytes(), expected)
        return result, before

    def test_pinned_exit_receipt(self):
        self.start_pinned()
        self.observe('test_core.py')
        self.implement_step_one()
        self.run_ctl('verify')

    def test_stopped_registered_loop_replays_and_retries(self):
        self.program += '''
if __name__ == "__main__" and argument == "first.py" and not Path(".hexaemeron/allow").exists():
    if Path(".hexaemeron/produce-drift").exists():
        Path("generated-by-fixture.txt").write_text("changed")
    raise SystemExit(1)
'''
        self.start_pinned('for file in first.py second.py; do python3 tests/run_tests.py --pattern "$file"; done')
        root = Path(self.target)
        args = ('run-exit', '--criterion', 'runner-exit')
        failed = json.loads(self.run_ctl(*args).stdout)
        self.assertFalse(failed['settled'])
        self.assertEqual(len(failed['invocations']), 2)
        self.assertEqual([o['returncode'] for o in failed['outcomes']], [1])
        self.run_ctl('verify')
        join = self.state()['receipts']['runbook']['success_criteria']['join']
        adapter = hexctl_module().criteria_execution_module()
        incomplete = deepcopy(failed)
        incomplete['outcomes'][0]['returncode'] = 0
        with self.assertRaisesRegex(adapter.Refusal, 'result-invocation-prefix'):
            adapter.validate_result(incomplete, join)
        incomplete.update(settled=True, status='settled')
        with self.assertRaisesRegex(adapter.Refusal, 'result-invocation-prefix'):
            adapter.validate_result(incomplete, join)
        continued = deepcopy(failed)
        continued['outcomes'].append(deepcopy(failed['outcomes'][0]))
        with self.assertRaisesRegex(adapter.Refusal, 'result-invocation-prefix'):
            adapter.validate_result(continued, join)

        (root / '.hexaemeron/produce-drift').touch()
        drifted = json.loads(self.run_ctl(*args).stdout)
        self.assertEqual(drifted['status'], 'source-drift')
        self.assertEqual(drifted['outcomes'][0]['execution_status'], 'completed')
        self.assertEqual(drifted['source_after']['status'], 'dirty')
        legacy = deepcopy(drifted)
        del legacy['outcomes'][0]['execution_status']
        self.assertIs(adapter.validate_result(legacy, join), legacy)
        (root / 'generated-by-fixture.txt').unlink()
        (root / '.hexaemeron/allow').touch()
        successful = json.loads(self.run_ctl(*args).stdout)
        self.assertTrue(successful['settled'])
        self.assertEqual([o['returncode'] for o in successful['outcomes']], [0, 0])
        self.run_ctl('verify')
        self.assertEqual(self.state()['receipts']['runbook']['success_criteria']['attempts'],
                         [failed, drifted, successful])
        self.assertEqual((root / '.hexaemeron/observed-calls').read_text().splitlines(),
                         ['first.py', 'first.py', 'first.py', 'second.py'])

    def test_bound_exit_replays_before_amendment(self):
        self.start_bound()
        _, join = self.observe('test_*.py')
        declared, = join['criteria'][0]['exit']['source']['invocations']
        self.assertEqual(declared['result'], 'interface-deferred')
        self.run_ctl('done', 'implement', '--branch', self.step_branch(2), '--commit', self.head())
        self.run_ctl('verify')

    def test_unbound_runner_cannot_run_early(self):
        self.start(criteria=criteria_fence(1, STEP_ONE_EXIT))
        self.create_runner(self.program)
        self.sign_tip()
        self.assert_refused_unchanged(lambda: self.run_ctl('run-exit', '--criterion', 'runner-exit', expect=1),
                                     'deferred-runner-unbound')
        self.assertFalse(Path(self.target, '.hexaemeron/observed-calls').exists())

    def test_drift_and_unknown_do_not_launch(self):
        self.start_pinned()
        text = Path(self.target, '.hexaemeron/runbook.md').read_bytes()
        controller = hexctl_module()
        adapter = controller.gate_commands_module()
        declaration = f'{RUNNER} | build_parser | {hashlib.sha256(self.program.encode()).hexdigest()}\n'
        # Independently verify an unregistered path is refused while the file exists.
        with self.assertRaisesRegex(adapter.Refusal, 'unregistered-cli'):
            adapter.validate(Path(self.target), text.replace(
                ('```command-interfaces\nschema | protasis-command-interfaces/v1\n' + declaration + '```\n').encode(), b''))
        self.write(RUNNER, self.program + '\n# revised runner\n')
        self.git('add', RUNNER)
        self.sign_tip()
        self.assert_refused_unchanged(lambda: self.run_ctl('run-exit', '--criterion', 'runner-exit', expect=1),
                                     'registered-source-drift')
        self.assertFalse(Path(self.target, '.hexaemeron/observed-calls').exists())

    def test_replay_rejects_wrong_or_late_binding(self):
        self.start_bound()
        result, join = self.observe('test_*.py')
        controller = hexctl_module()
        adapter = controller.criteria_execution_module()
        entries = controller._intact_ledger_entries(self.target, 'registered_exit')
        push, = [row for row in entries if row['event'] == 'done:push']
        attempt, = [row for row in entries if row['event'] == 'run-exit']
        for history in ([attempt, push], [attempt]):
            with self.assertRaisesRegex(adapter.Refusal, 'deferred-runner-unbound'):
                controller._criteria_bound_validator(history, adapter.validate_result)(result, join)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            controller._criteria_bound_validator([attempt, push, attempt], adapter.validate_result)
        wrong = json.loads(json.dumps(push))
        wrong['data']['gate_binding']['paths'][0]['sha256'] = '0' * 64
        with self.assertRaisesRegex(adapter.Refusal, 'result-invocation-binding'):
            controller._criteria_bound_validator([wrong, attempt], adapter.validate_result)(result, join)
