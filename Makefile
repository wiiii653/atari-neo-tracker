PYTHON ?= python3
.PHONY: all manual tracker-kit tracker-native tracker check check-timing check-orbit check-echo check-songs

all: tracker-kit

manual:
	$(PYTHON) tools/tracker/build_manual.py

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

check-orbit: tracker-kit
	$(PYTHON) tools/tracker/check_orbit.py

check-echo: tracker-kit
	$(PYTHON) tools/tracker/check_echo.py

check-songs: tracker-kit
	$(PYTHON) tools/tracker/check_songs.py
