set shell := ["powershell", "-NoProfile", "-Command"]

install:
    python -m pip install -r requirements.txt

install-dev:
    python -m pip install -r requirements-dev.txt

lint:
    ruff check .

format:
    black .

typecheck:
    mypy src

test:
    python -m pytest

check:
    ruff check .
    black --check .
    mypy src
    python -m pytest

precommit:
    pre-commit run --all-files

build-package:
    python -m build

docker-build:
    docker build -t github-repo-analyzer:local .

docker-run:
    docker run --rm github-repo-analyzer:local
