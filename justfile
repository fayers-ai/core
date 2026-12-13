@_default: lint _local

@_uv:
    uv -V 2> /dev/null || { echo 'Please install uv: https://docs.astral.sh/uv/getting-started/installation/'; exit 1;}

# Fix lint issues and format the code
lint: _uv
    uv run ruff check --fix --show-fixes src/ tests/
    uv run ruff format src/ tests/

# Check lint and format without changing files
lint-check: _uv
    uv run ruff check src/ tests/
    uv run ruff format --check src/ tests/

# Run the type checker
type-check: _uv
    uv run mypy src/ tests/

# Run the tests
test: _uv
    uv run pytest -q

# Run the tests with a coverage report
test-cov: _uv
    uv run pytest -q --cov=. --cov-report=xml

# Fail on non-ASCII characters in Python files
ascii-code:
    git grep -nP '[^\x00-\x7f]' -- '*.py'; test $? -eq 1

[parallel]
_checks: type-check ascii-code

[parallel]
_local: _checks test

[parallel]
ci: lint-check _checks test-cov
