"""Breaks the simulated ECU in one way after the other. The test that is responsible must fail.

A test that never fails is worth nothing, so run this after a change of the platform tests.
"""

import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parents[1]
DEFECTS = {
    "slow-cycle": ["COM-001"],
    "wrong-checksum": ["COM-004"],
    "ignores-timeout": ["COM-005"],
    "accepts-wrong-checksum": ["COM-007", "COM-012"],
    "accepts-wrong-counter": ["COM-007", "COM-012"],
    "no-bus-off-recovery": ["COM-008"],
    "never-sleeps": ["COM-009"],
    "ignores-invalid": ["COM-010"],
    "no-debounce": ["FM-003"],
    "loses-dtcs": ["FM-005"],
    "no-reaction": ["FM-007"],
    "ignores-conditions": ["FM-008", "FM-013"],
    "no-ageing": ["FM-010"],
    "no-displacement": ["FM-012"],
    "no-session-timeout": ["DIAG-002"],
    "wrong-identifier-length": ["DIAG-004"],
    "write-without-security": ["DIAG-007"],
    "no-lock-time": ["DIAG-009"],
    "answers-functional": ["DIAG-015"],
    "keeps-security": ["DIAG-017"],
    "stuck-output": ["DIAG-018"],
    "high-current": ["BASE-003"],
    "resets": ["BASE-004"],
    "weak-at-low-voltage": ["BASE-006"],
    "hangs-after-slow-drop": ["BASE-007"],
    "floods-bus": ["COM-013"],
    "sends-unknown": ["COM-014"],
    "high-load": ["RES-001"],
    "clips-signals": ["COM-015"],
    "mixes-up-states": ["COM-016"],
    "no-fault-state": ["FM-014"],
    "error-frames": ["COM-017"],
    "stuck-input": ["IO-001"],
    "dead-output": ["IO-002"],
    "wrong-adc": ["IO-003"],
    "wrong-pwm-frequency": ["IO-004"],
    "wrong-pwm-input": ["IO-005"],
    "peripheral-errors": ["IO-006"],
}
# Tests of the customer layer run with the project that uses it
CUSTOMER = {
    "never-sleeps": ["OEMA-NM-001"],
    "wrong-identifier-length": ["OEMA-DIAG-001"],
}
CHECKS = [("demo", *item) for item in DEFECTS.items()]
# On its own, because after a failed BASE test the next one does not start
CHECKS += [("demo", "weak-at-low-voltage", ["BASE-008"])]
CHECKS += [("demo-oem-a", *item) for item in CUSTOMER.items()]


def verdicts(check: tuple[str, str, list[str]]) -> dict[str, set[str]]:
    project, defect, tests = check
    with tempfile.TemporaryDirectory() as folder:
        command = [sys.executable, "-m", "ecu_smoke.cli", "run", "-t", "platform"]
        command += ["-p", f"projects/{project}/project.yaml", "-b", "benches/simulation.yaml"]
        command += ["-o", folder, "--defect", defect, *tests]
        subprocess.run(command, cwd=ROOT, capture_output=True, timeout=120)
        result = Path(folder, "result.json")
        found: dict[str, set[str]] = {}
        for test in json.loads(result.read_text("utf-8"))["tests"] if result.exists() else []:
            found.setdefault(test["id"], set()).add(test["verdict"])
        return found


def main() -> int:
    missed = 0
    with ThreadPoolExecutor(4) as pool:
        for check, found in zip(CHECKS, pool.map(verdicts, CHECKS), strict=True):
            _, defect, tests = check
            for test in tests:
                caught = "failed" in found.get(test, set())
                missed += not caught
                print(f"{'found' if caught else 'MISSED':7} {defect} by {test}")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
