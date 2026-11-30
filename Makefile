PYTHON ?= python3.12
VENV := .venv
BIN := $(VENV)/bin

.PHONY: setup test lint check-env lock clone clean docker-clean

setup:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install --quiet --upgrade pip
	$(BIN)/pip install --quiet -c requirements.lock -e ".[dev]"

test:
	$(BIN)/python -m pytest -q

# Stub: a real linter is not pinned yet.
lint:
	$(BIN)/python -m compileall -q src tests

check-env:
	@$(BIN)/python -c 'import sys; v=sys.version_info; print("python", sys.version.split()[0]); sys.exit(0 if v >= (3, 12) else "python >= 3.12 required")'
	@git --version
	@docker --version
	@docker info --format 'docker server {{.ServerVersion}} ({{.OSType}}/{{.Architecture}})' || { echo "Docker daemon is not running" >&2; exit 1; }
	@v=$$($(BIN)/harbor --version) && echo "harbor $$v" && case "$$v" in 0.25.*) ;; *) echo "harbor 0.25.x required, got $$v" >&2; exit 1;; esac

lock:
	$(BIN)/pip freeze --exclude-editable > requirements.lock

clone:
	bash scripts/clone_repo.sh

clean:
	rm -rf build dist src/*.egg-info .pytest_cache
	find . -name __pycache__ -type d -prune -not -path "./$(VENV)/*" -exec rm -rf {} +

# Run after each batch of `harbor run --no-delete` jobs (leaves `<trial>__env-main` images).
docker-clean:
	@bash scripts/docker_clean.sh
