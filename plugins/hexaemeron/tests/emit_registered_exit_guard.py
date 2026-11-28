#!/usr/bin/env python3
"""Run the pinned runner case and write its unittest counts."""

import argparse
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tests.emit_run_observation_report import report_target, result_payload, write_report

CASE = 'kf-1967-registered-exit'
TEST = ('plugins.hexaemeron.tests.test_registered_criteria_exits.'
        'RegisteredExitGuardTests.test_pinned_command_admission')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', choices=(CASE,), required=True)
    parser.add_argument('--report', required=True)
    args = parser.parse_args()
    target = report_target([args.report])
    suite = unittest.defaultTestLoader.loadTestsFromName(TEST)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    write_report(target, result_payload(result))
    passed = (result.testsRun == 1 and result.wasSuccessful()
              and not result.skipped and not result.expectedFailures)
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
