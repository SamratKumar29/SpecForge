PYTHON ?= python3.12
VENV := .venv
BIN := $(VENV)/bin

.PHONY: setup test lint check-env clean docker-clean

setup:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install --quiet --upgrade pip
	$(BIN)/pip install --quiet -e ".[dev]"

test:
	$(BIN)/python -m pytest -q

# Stub: a real linter is not pinned yet.
lint:
	$(BIN)/python -m compileall -q src tests

# Stub: S0.2 adds harbor and fails when Docker is not running.
check-env:
	@$(BIN)/python --version
	@git --version
	@docker --version

clean:
	rm -rf build dist src/*.egg-info .pytest_cache
	find . -name __pycache__ -type d -prune -not -path "./$(VENV)/*" -exec rm -rf {} +

# Stub: S1.4 implements this using Harbor's container labels (H6).
docker-clean:
	@echo "docker-clean: not implemented yet (S1.4)"
