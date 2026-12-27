format:
	uv run --no-sync black .
	uv run --no-sync isort .

black:
	uv run --no-sync black --check .

isort:
	uv run --no-sync isort --check .

flake8:
	uv run --no-sync flake8 aiosyncthing

pylint:
	uv run --no-sync pylint aiosyncthing

lint: pylint flake8 isort black

test:
	uv run --no-sync pytest

check: lint test

dist:
	rm -rf dist
	uv build

.PHONY: black isort flake8 pylint lint format dist check test
