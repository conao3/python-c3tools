all:

LINT_TARGETS := src/ tests/

.PHONY: test check
test:
	poetry run python -m unittest discover -s tests

check: test
	poetry run autoflake --check --remove-all-unused-imports --remove-unused-variables -r ${LINT_TARGETS}
	poetry run isort --check-only ${LINT_TARGETS}
	poetry run black --check ${LINT_TARGETS}
	poetry run flake8 ${LINT_TARGETS}

.PHONY: format
format:
	poetry run autoflake -i --remove-all-unused-imports --remove-unused-variables -r ${LINT_TARGETS}
	poetry run isort ${LINT_TARGETS}
	poetry run black ${LINT_TARGETS}
