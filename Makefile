PYTHON ?= python

.PHONY: install install-dev lint format typecheck test test-cov check precommit build-package docker-build docker-run

install:
	$(PYTHON) -m pip install -r requirements.txt

install-dev:
	$(PYTHON) -m pip install -r requirements-dev.txt

lint:
	ruff check .

format:
	black .

typecheck:
	mypy src

test:
	$(PYTHON) -m pytest

test-cov:
	$(PYTHON) -m pytest

check: lint typecheck test

precommit:
	pre-commit run --all-files

build-package:
	$(PYTHON) -m build

docker-build:
	docker build -t github-repo-analyzer:local .

docker-run:
	docker run --rm github-repo-analyzer:local
