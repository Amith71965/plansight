PYTHON ?= python3
PY := .venv/bin/python

.PHONY: setup verify test demo doctor publish diagrams
setup:
	$(PYTHON) -m venv .venv
	$(PY) -c 'import sys; assert sys.version_info >= (3, 10), "Use Python 3.10 or newer"'

test:
	$(PY) -m unittest discover -s tests -v

verify: test
	$(PY) scripts/check_docs.py
	git diff --check

demo:
	$(PY) -m plansight

doctor:
	bash scripts/doctor.sh

publish:
	bash scripts/publish.sh

diagrams:
	bash scripts/diagrams.sh

.PHONY: media-setup clip
media-setup:
	mkdir -p .cache/tools
	cp media/tools/package*.json .cache/tools/
	npm ci --prefix .cache/tools --cache .cache/npm --ignore-scripts --no-audit --no-fund

clip:
	bash scripts/clip.sh
