PY ?= .venv/bin/python

.PHONY: dev test lint format screenshots e2e audit
dev:
	$(PY) manage.py migrate && $(PY) manage.py createcachetable && $(PY) manage.py runserver
test:
	$(PY) -m pytest
lint:
	$(PY) -m ruff check . && $(PY) -m ruff format --check .
format:
	$(PY) -m ruff format . && $(PY) -m ruff check --fix .
screenshots:
	$(PY) -m pytest -m e2e tests/e2e/test_screenshots.py -p no:cacheprovider
e2e:
	$(PY) -m pytest -m e2e tests/e2e
audit:
	$(PY) -m pip_audit -r requirements.txt -r requirements-dev.txt
