.PHONY: all transform merge copy-input copy-output copy-test run-script help

# Default Python interpreter using uv
PYTHON = uv run python

# Directories
SCRIPTS_DIR = scripts
INPUT_DIR = data/input
OUTPUT_DIR = data/output
TEST_DIR = data/test_data

help:
	@echo "Available commands:"
	@echo ""
	@echo "CLI Commands (using main.py):"
	@echo "  make cli-merge       - Merge JSON files using CLI"
	@echo "  make cli-transform   - Transform data using CLI"
	@echo "  make cli-pipeline    - Run full pipeline using CLI"
	@echo "  make cli-info        - Show info about a data file"
	@echo ""
	@echo "Script Commands (direct script execution):"
	@echo "  make transform       - Run the transform_spotify_data.py script"
	@echo "  make merge          - Run the merge_spotify_history.py script"
	@echo "  make run-script     - Run any script from the scripts directory (usage: make run-script SCRIPT=script_name.py)"
	@echo ""
	@echo "Utility Commands:"
	@echo "  make copy-input     - Copy files to audio_history_input directory"
	@echo "  make copy-output    - Copy files to audio_history_output directory"
	@echo "  make copy-test      - Copy files to test_data directory"
	@echo "  make install        - Install the project (enables 'spotify-history' command)"
	@echo "  make help           - Show this help message"

transform:
	$(PYTHON) $(SCRIPTS_DIR)/transform_spotify_data.py

merge:
	$(PYTHON) $(SCRIPTS_DIR)/merge_spotify_history.py

copy-input:
	@echo "Copying files to $(INPUT_DIR)"
	@read -p "Enter the path to the file to copy: " file; \
	if [ -f "$$file" ]; then \
		cp "$$file" $(INPUT_DIR)/; \
		echo "File copied successfully!"; \
	else \
		echo "Error: File not found!"; \
		exit 1; \
	fi

copy-output:
	@echo "Copying files to $(OUTPUT_DIR)"
	@read -p "Enter the path to the file to copy: " file; \
	if [ -f "$$file" ]; then \
		cp "$$file" $(OUTPUT_DIR)/; \
		echo "File copied successfully!"; \
	else \
		echo "Error: File not found!"; \
		exit 1; \
	fi

copy-test:
	@echo "Copying files to $(TEST_DIR)"
	@read -p "Enter the path to the file to copy: " file; \
	if [ -f "$$file" ]; then \
		cp "$$file" $(TEST_DIR)/; \
		echo "File copied successfully!"; \
	else \
		echo "Error: File not found!"; \
		exit 1; \
	fi

run-script:
	@if [ -z "$(SCRIPT)" ]; then \
		echo "Error: Please specify a script to run using SCRIPT=script_name.py"; \
		exit 1; \
	fi
	@if [ -f "$(SCRIPTS_DIR)/$(SCRIPT)" ]; then \
		$(PYTHON) $(SCRIPTS_DIR)/$(SCRIPT); \
	else \
		echo "Error: Script '$(SCRIPT)' not found in $(SCRIPTS_DIR)!"; \
		exit 1; \
	fi

# =============================================================================
# CLI COMMANDS (using main.py)
# =============================================================================

install:
	uv pip install -e .
	@echo ""
	@echo "✅ Project installed! You can now use 'spotify-history' command"
	@echo "Try: spotify-history --help"

cli-merge:
	$(PYTHON) main.py merge $(INPUT_DIR) $(OUTPUT_DIR)

cli-transform:
	@if [ ! -f "$(OUTPUT_DIR)/spotify_streaming_history_combined.json" ]; then \
		echo "❌ Error: No merged file found. Run 'make cli-merge' first."; \
		exit 1; \
	fi
	$(PYTHON) main.py transform $(OUTPUT_DIR)/spotify_streaming_history_combined.json $(OUTPUT_DIR)/transformed_data

cli-pipeline:
	$(PYTHON) main.py pipeline $(INPUT_DIR) $(OUTPUT_DIR) --transform

cli-info:
	@if [ ! -f "$(OUTPUT_DIR)/spotify_streaming_history_combined.json" ]; then \
		echo "❌ Error: No data file found. Run 'make cli-merge' first."; \
		exit 1; \
	fi
	$(PYTHON) main.py info $(OUTPUT_DIR)/spotify_streaming_history_combined.json

# =============================================================================
# ADD NEW CLI COMMANDS HERE
# =============================================================================
# To add a new CLI command to the Makefile:
#
# 1. Add it to the help message above
# 2. Create a new target following this pattern:
#
# cli-your-command:
# 	$(PYTHON) main.py your-command [arguments]
#
# Example:
# cli-stats:
# 	$(PYTHON) main.py stats $(OUTPUT_DIR)/spotify_streaming_history_combined.json
# =============================================================================