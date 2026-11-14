PY ?= python

.PHONY: all data backtest passthrough forecast calibrate notebooks test lint app

all: data backtest passthrough forecast calibrate notebooks

data:          ## raw ONS / World Bank / BoE files -> monthly panel (data contracts run here)
	$(PY) -m ukgrocery.panel

backtest:      ## rolling-origin backtest, 13 series x 5 models x 12 horizons (~1 min on 2 cores)
	$(PY) -m ukgrocery.backtest

passthrough:   ## local projections by class + VAR impulse responses
	$(PY) -m ukgrocery.passthrough

forecast:      ## live 12-month forecasts, conformal intervals, scenario presets
	$(PY) -m ukgrocery.forecast

calibrate:     ## online coverage check of the intervals
	$(PY) -m ukgrocery.calibrate

notebooks:
	$(PY) scripts/build_notebooks.py

test:
	pytest -q

lint:
	ruff check src tests app scripts notebooks/src

app:
	streamlit run app/streamlit_app.py
