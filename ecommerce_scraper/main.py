"""
E-Commerce Product Data Extraction and Analysis
Main Entry Point (main.py)

This script acts as the main entry point for the application. It handles:
1. Directory structure initialization.
2. Configuration loading.
3. Logger initialization.
4. SQLite Database table creation (migration).
5. Booting the graphical user interface (GUI) or CLI orchestrator.

Author: B.Tech Computer Science Student
Role: Academic Project
"""

import os
import sys
import logging

# Add the project root to the Python path to ensure clean absolute imports
# This allows us to run the project via: python main.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import custom modules
from src.config_manager import ConfigManager
from src.utils import setup_logger, ScraperException
from src.database import DatabaseManager
from src.gui import ScraperAppGUI

def initialize_directories(config: dict):
    """
    Ensures that the directory structure defined in config.json exists.
    If directories do not exist, they are created automatically.
    """
    # Create the data folder for CSV, Excel, and SQLite files
    data_dir = os.path.dirname(config.get("database", {}).get("db_path", "data/database.sqlite"))
    if data_dir and not os.path.exists(data_dir):
        os.makedirs(data_dir, exist_ok=True)
        print(f"[Init] Created data directory: {data_dir}")

    # Create the charts subfolder inside the data folder
    charts_dir = config.get("export", {}).get("charts_dir", "data/charts")
    if charts_dir and not os.path.exists(charts_dir):
        os.makedirs(charts_dir, exist_ok=True)
        print(f"[Init] Created charts directory: {charts_dir}")

def main():
    """
    Main orchestrator function.
    """
    config_file_path = os.path.join("config", "config.json")
    
    try:
        # 1. Load configurations
        if not os.path.exists(config_file_path):
            raise FileNotFoundError(f"Configuration file not found at: {config_file_path}")
        
        config = ConfigManager.load_config(config_file_path)
        
        # 2. Setup folders
        initialize_directories(config)
        
        # 3. Setup Logger
        # This will write logs to the file path specified in config.json and display them on the console
        log_file = config.get("logging", {}).get("log_file", "data/scraper.log")
        log_level = config.get("logging", {}).get("log_level", "INFO")
        logger = setup_logger(log_file, log_level)
        
        logger.info("=" * 60)
        logger.info("Initializing E-Commerce Scraping & Analysis System")
        logger.info("=" * 60)
        
        # 4. Initialize Database
        db_path = config.get("database", {}).get("db_path", "data/database.sqlite")
        logger.info(f"Initializing SQLite Database at: {db_path}")
        db_manager = DatabaseManager(db_path)
        db_manager.initialize_db()
        
        # 5. Launch GUI
        logger.info("Launching Tkinter Graphical User Interface...")
        app = ScraperAppGUI(config, db_manager)
        app.run()
        
        logger.info("Application closed successfully.")
        
    except FileNotFoundError as e:
        print(f"Startup Error: {e}")
        print("Please check that config/config.json exists in the project root directory.")
        sys.exit(1)
        
    except Exception as e:
        print(f"Critical System Initialization Failure: {e}")
        # Print stack trace for debugging purposes
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
