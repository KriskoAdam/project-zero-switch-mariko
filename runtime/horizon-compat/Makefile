PYTHON ?= python3

.PHONY: check info demo test

check:
	PYTHONPATH=src $(PYTHON) -m compileall -q src

info:
	PYTHONPATH=src $(PYTHON) -m horizon_compat_runtime

demo:
	@PYTHONPATH=src $(PYTHON) -m horizon_compat_runtime demo --fail-allocation 1

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v
