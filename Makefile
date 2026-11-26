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
	$(VENV_PYTHON) tests/test_keyframes.py

smoke:
	$(VENV_PYTHON) -m pipeline.smoke_test

narration:
	$(VENV_PYTHON) -m pipeline.narration

assemble:
	$(VENV_PYTHON) -m pipeline.assemble

radio:
	$(VENV_PYTHON) -m pipeline.assemble radio

keyframes:
	$(VENV_PYTHON) -m pipeline.keyframes

script:
	$(VENV_PYTHON) -m pipeline.script

shots:
	$(VENV_PYTHON) -m pipeline.shots

music:
	$(VENV_PYTHON) -m pipeline.music

film: validate script narration keyframes shots music assemble
