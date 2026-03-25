# Config
ENV_NAME = cadet_challenge
ENV_FILE = environment.yml
PYTHON = python3
MAIN = main.py

.PHONY: help env create update run shell clean

help:
	@echo "Available commands:"
	@echo "  make env	Create conda environment from environment.yml"
	@echo "  make package	Install packages for UI components"
	@echo "  make load	Load data from csvs to database"
	@echo "  make run	Run LangGraph API server in development mode"

# Create environment
env:
	conda env create -f $(ENV_FILE)

package:
	npm install

# Load data from csvs to database
load:
	conda run -n $(ENV_NAME) $(PYTHON) load.py

# Run LangGraph API server in development mode
run: 
	conda run -n $(ENV_NAME) langgraph dev


