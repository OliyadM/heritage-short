.PHONY: setup validate smoke script keyframes shots music narration assemble film

PYTHON := python
VENV_PYTHON := .venv/Scripts/python.exe

setup:
	$(PYTHON) -m venv .venv
	$(VENV_PYTHON) -m pip install -r requirements.txt

validate:
	$(VENV_PYTHON) -m pipeline.common
	$(VENV_PYTHON) tests/test_storyboard.py
	$(VENV_PYTHON) tests/test_narration.py

smoke:
	$(VENV_PYTHON) -m pipeline.smoke_test

narration:
	$(VENV_PYTHON) -m pipeline.narration

assemble:
	$(VENV_PYTHON) -m pipeline.assemble

radio: narration assemble

script keyframes shots music:
	$(PYTHON) -c "import sys; print('not built yet'); sys.exit(1)"

film: validate narration keyframes shots music assemble
