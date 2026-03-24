
.PHONY: install install-pip install-script install-wsl help

help:
	@echo "Available targets:"
	@echo "  install        - Install via pip (all platforms)"
	@echo "  install-script - Install via setup.py (auto-detects Windows / WSL / Linux)"
	@echo "  install-wsl    - Install via setup_wsl.sh (WSL / Linux only)"

install:
	pip install -r requirements.txt

install-script:
	python3 setup.py

install-wsl:
	bash setup_wsl.sh
