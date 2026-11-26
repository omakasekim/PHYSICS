PYTHON ?= python3

.PHONY: test verify clean

test:
	$(PYTHON) -W error scripts/verify_all.py

verify: test

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -prune -exec rm -rf {} +
