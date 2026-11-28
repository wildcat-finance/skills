"""Measure two post-binding designs with the starting-tree gate and a benign child."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path.cwd()
PLUGIN = ROOT / 'plugins/hexaemeron/skills'
RUNNER = 'tests/run_tests.py'
COMMAND = 'python3 tests/run_tests.py --mode check'
PROGRAM = b'''import argparse

def build_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["check"], required=True)
    return parser

if __name__ == "__main__":
    build_parser().parse_args()
    print("checked")
'''
CANDIDATES = ('receipt-projection', 'post-binding-amendment')
UNITS = {'positive-exits': 'boolean', 'existing-pinned': 'boolean', 'refusal-causes': 'boolean',
         'immutable-admission': 'boolean', 'extra-amendments': 'count',
         'extra-runbook-bytes': 'bytes'}


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


gate = module('probe_gate', PLUGIN / 'protasis/scripts/gate_commands.py')
ctl = module('probe_controller', PLUGIN / 'fiat/scripts/hexctl.py')
execution = module('probe_execution', PLUGIN / 'fiat/scripts/criteria_execution.py')
sha = gate.digest(PROGRAM)


def fence(value):
    return ('```command-interfaces\nschema | protasis-command-interfaces/v1\n'
            + RUNNER + ' | build_parser | ' + value + '\n```\n').encode()


def book(value):
    return fence(value) + ('\n## Step 2: Observe\n\n**Exit.** `' + COMMAND + '`\n').encode()


def rejected(action, cause):
    try:
        action()
    except gate.Refusal as exc:
        return str(exc) == cause
    return False


def observe(root, capture):
    inv, = capture['commands'][0]['invocations']
    if inv['result'] != 'interface-valid' or inv['cli']['sha256'] != sha:
        return False
    argv = [sys.executable, *inv['execution_argv'][1:]]
    observed = execution.execute_argv(argv, root, timeout=5)
    return (observed['returncode'] == 0 and observed['status'] == 'completed'
            and observed['stdout']['sha256'] == gate.digest(b'checked\n'))


def evaluate(candidate):
    with tempfile.TemporaryDirectory(prefix='registered-exit-') as raw:
        root = Path(raw).resolve()
        path = root / RUNNER
        path.parent.mkdir()
        deferred = book('step:1')
        origin = gate.validate(root, deferred)
        assert origin['commands'][0]['invocations'][0]['result'] == 'interface-deferred'
        before = copy.deepcopy(origin)
        path.write_bytes(PROGRAM)
        pinned = book(sha)
        positive_pinned = observe(root, gate.validate(root, pinned))
        entries = [
            {'event': 'done:runbook', 'data': {}},
            {'event': 'done:implement', 'data': {'step': 1}},
            {'event': 'done:push', 'data': {'step': 1, 'gate_binding': {
                'paths': [{'path': RUNNER, 'sha256': sha}]}}},
        ]
        suffix = b''
        if candidate == 'post-binding-amendment':
            suffix = b'\n### Amendment -- 2026-11-28\n\n' + fence(sha)
            entries.append({'event': 'amend:runbook', 'data': {}})
        phase = ctl.gate_phase_keywords(ctl.gate_phase(entries))
        active = gate.validate(root, deferred + suffix, **phase)
        positive_bound = observe(root, active)
        gate.replay(root, deferred, origin)
        gate.replay(root, deferred + suffix, active, **phase)
        altered = copy.deepcopy(active)
        altered['commands'][0]['invocations'][0]['cli']['sha256'] = '0' * 64
        try:
            gate.replay(root, deferred + suffix, altered, **phase)
        except gate.Refusal:
            tamper_refused = True
        else:
            tamper_refused = False
        path.write_bytes(PROGRAM + b'\n')
        drift = rejected(lambda: gate.validate(root, deferred + suffix, **phase),
                        'registered-source-drift')
        unknown = rejected(lambda: gate.validate_command(root, COMMAND), 'unregistered-cli')
        return {
            'positive-exits': positive_pinned and positive_bound,
            'existing-pinned': positive_pinned,
            'refusal-causes': drift and unknown,
            'immutable-admission': origin == before and tamper_refused,
            'extra-amendments': sum(e['event'] == 'amend:runbook' for e in entries),
            'extra-runbook-bytes': len(suffix),
        }


def main():
    candidate, criterion, report = sys.argv[1:]
    if criterion == 'controller-lifecycle' and candidate in CANDIDATES:
        tests = (
            'test_pinned_exit_receipt',
            'test_bound_exit_replays_before_amendment',
            'test_drift_and_unknown_do_not_launch',
            'test_replay_rejects_wrong_or_late_binding',
        )
        prefix = 'plugins.hexaemeron.tests.test_registered_criteria_exits.RegisteredExitTests.'
        subprocess.run([sys.executable, '-m', 'unittest', '-v',
                        *(prefix + name for name in tests)], check=True)
        record = {'schema': 'protasis-design-report/v1', 'candidate': candidate,
                  'criterion': criterion, 'value': True, 'unit': 'boolean',
                  'command': 'python3 ' + ' '.join(sys.argv), 'exit': 0}
        Path(report).write_text(json.dumps(record, indent=2) + '\n')
        return
    if candidate not in CANDIDATES or criterion not in UNITS:
        raise SystemExit(2)
    values = evaluate(candidate)
    record = {'schema': 'protasis-design-report/v1', 'candidate': candidate,
              'criterion': criterion, 'value': values[criterion], 'unit': UNITS[criterion],
              'command': 'python3 ' + ' '.join(sys.argv), 'exit': 0}
    Path(report).write_text(json.dumps(record, indent=2) + '\n')


if __name__ == '__main__':
    main()
