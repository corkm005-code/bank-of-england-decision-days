PYTHON ?= python3.11
VENV := .venv
PY := $(VENV)/bin/python
RAW := data/raw/glcnominalddata.zip data/raw/oisddata.zip data/raw/latest-yield-curve-data.zip data/raw/mpcvoting.xlsx

.PHONY: all venv fetch verify-dates test results clean

## Download the data if it is missing, run the tests, rebuild every output.
all: venv test results

$(PY): requirements.txt
	$(PYTHON) -m venv $(VENV)
	$(PY) -m pip install --quiet --upgrade pip
	$(PY) -m pip install --quiet -r requirements.txt
	touch $(PY)

venv: $(PY)

$(RAW):
	$(MAKE) fetch

## Download the Bank of England files into data/raw/ (not committed).
fetch: venv
	PYTHONPATH=src $(PY) -m mpc.fetch

## Repeat the announcement-date check against the Bank's pages. Overwrites data/announcement_pages.csv.
verify-dates: venv $(RAW)
	PYTHONPATH=src $(PY) -m mpc.fetch --verify-dates

test: venv $(RAW)
	$(PY) -m pytest -q

results: venv $(RAW)
	$(PY) src/run_all.py

clean:
	rm -rf $(VENV) .pytest_cache data/raw data/processed
