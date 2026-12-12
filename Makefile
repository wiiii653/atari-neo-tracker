PYTHON ?= python3
.PHONY: all tracker-kit tracker-native tracker check check-timing

all: tracker-kit

tracker-kit: tracker-native tracker
	$(PYTHON) tools/tracker/build_kit.py

tracker-native:
	$(PYTHON) tools/tracker/build_native.py

tracker:
	$(PYTHON) tools/tracker/build.py

check:
	$(PYTHON) -m unittest discover -s tests -v

check-timing: tracker-kit
	$(PYTHON) tools/tracker/check_timing.py
