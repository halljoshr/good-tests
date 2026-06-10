# Compare the two suites. Both commands measure branch coverage of the
# same source — only the tests differ.

.PHONY: cov-bad cov-good test-bad test-good mutation-demo

cov-bad:
	pytest tests_bad --cov=loancalc --cov-report=term-missing

cov-good:
	pytest tests_good --cov=loancalc --cov-report=term-missing

test-bad:
	pytest tests_bad

test-good:
	pytest tests_good

# Inject real bugs into a copy of the source and run both suites against
# each mutant. Watch which suite notices.
mutation-demo:
	python scripts/mutation_demo.py
