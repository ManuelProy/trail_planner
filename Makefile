.PHONY: plan zonas monitor calibrate report test

PYTHON ?= python3

plan:
	$(PYTHON) -m trail_planner

zonas:
	$(PYTHON) -m trail_planner --zonas

monitor:
	$(PYTHON) -m trail_planner.monitor

calibrate:
	$(PYTHON) -m trail_planner.calibrate

report:
	$(PYTHON) -m trail_planner.monitor --days 180 --html informe.html

test:
	$(PYTHON) tests/test_plan.py
