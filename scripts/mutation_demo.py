"""Prove the point: inject real bugs, see which suite catches them.

For each mutation below we copy src/ to a temp directory, change one
line of business logic, and run BOTH test suites against the broken
code. A bug that ships while the suite stays green means the suite
wasn't testing anything.

Run from the repo root: python scripts/mutation_demo.py
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# (description, exact text in calculator.py, buggy replacement)
MUTATIONS = [
    (
        "Interest charged at annual rate / 10 instead of / 12",
        "r = annual_rate / 12",
        "r = annual_rate / 10",
    ),
    (
        "Grace period typo: 10 days becomes 100 days (fees never charged)",
        "if days_late <= 10:",
        "if days_late <= 100:",
    ),
    (
        "DTI cap typo: 0.43 becomes 4.3 (everyone passes the DTI check)",
        "if dti > 0.43:",
        "if dti > 4.3:",
    ),
    (
        "Eligibility inverted: < 640 becomes > 640 (good credit denied)",
        "if credit_score < 640:",
        "if credit_score > 640:",
    ),
]


def run_suite(tests_dir: str, mutant_src: Path) -> bool:
    """Run one suite against the mutated source. True means all green."""
    result = subprocess.run(
        [
            sys.executable, "-m", "pytest", tests_dir,
            "-q", "--no-header", "-p", "no:cacheprovider",
            # Override pyproject's pythonpath so the mutant shadows src/.
            "-o", f"pythonpath={mutant_src}",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def main() -> None:
    print("Mutation demo: one real bug per round, both suites run against it.\n")
    bad_caught = good_caught = 0

    for description, original, buggy in MUTATIONS:
        with tempfile.TemporaryDirectory() as tmp:
            mutant_src = Path(tmp) / "src"
            shutil.copytree(REPO_ROOT / "src", mutant_src)
            target = mutant_src / "loancalc" / "calculator.py"
            code = target.read_text()
            if original not in code:
                raise SystemExit(f"mutation target not found: {original!r}")
            target.write_text(code.replace(original, buggy))

            bad_green = run_suite("tests_bad", mutant_src)
            good_green = run_suite("tests_good", mutant_src)

        bad_caught += not bad_green
        good_caught += not good_green
        print(f"BUG: {description}")
        print(f"  tests_bad  (100% coverage): {'PASSED — bug shipped!' if bad_green else 'FAILED — bug caught'}")
        print(f"  tests_good:                 {'PASSED — bug shipped!' if good_green else 'FAILED — bug caught'}")
        print()

    n = len(MUTATIONS)
    print(f"Score: tests_bad caught {bad_caught}/{n} bugs, tests_good caught {good_caught}/{n}.")


if __name__ == "__main__":
    main()
