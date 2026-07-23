"""
E-Commerce Product Data Extraction and Analysis
Configuration Manager (src/config_manager.py)

This module handles loading and saving application parameters dynamically using JSON.

Author: B.Tech Computer Science Student
Role: Academic Project
"""

import json
import logging

logger = logging.getLogger("ScraperApp.ConfigManager")

class ConfigManager:
    """
    Handles JSON file operations to read and parse application properties.
    """
    
    @staticmethod
    def load_config(file_path: str) -> dict:
        """
        Reads and parses the JSON configuration file.
        Provides hardcoded fallbacks if any standard block is absent.
        
        :param file_path: Path to the config file (e.g. config/config.json).
        :return: Python dictionary containing configuration properties.
        """
        default_config = {
            "scraper": {
                "base_url": "http://books.toscrape.com/",
                "request_timeout": 15,
                "max_retries": 3,
                "backoff_factor": 2,
                "user_agent": "Mozilla/5.0"
            },
            "database": {
                "db_path": "data/database.sqlite"
            },
            "export": {
                "csv_path": "data/products.csv",
                "excel_path": "data/products.xlsx",
                "charts_dir": "data/charts"
            },
            "logging": {
                "log_file": "data/scraper.log",
                "log_level": "INFO"
            }
        }
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                loaded_config = json.load(f)
                
                # Merge the loaded config with defaults to ensure all keys exist
                # (prevents KeyErrors if users delete key-value pairs in config.json)
                for section, keys in default_config.items():
                    if section in loaded_config:
                        for k, v in keys.items():
                            if k not in loaded_config[section]:
                                loaded_config[section][k] = v
                    else:
                        loaded_config[section] = keys
                        
                logger.debug("Configuration parsed and merged successfully.")
                return loaded_config
                
        except (FileNotFoundError, json.JSONDecodeError) as e:
            # If the file is not found or has invalid JSON, use the defaults
            print(f"[Warning] Failed to load configuration from {file_path} ({e}). Using default settings.")
            return default_config
